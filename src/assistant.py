"""Six-component local orchestration. Only public gate/receipt outputs leave this module."""
from __future__ import annotations
import hashlib,json
from datetime import datetime,timezone
from pathlib import Path
from . import intent_classifier,slot_extractor,answer_generator,escalation_router
from .db_tools import REQUEST_FIELDS
from .demo_store import DemoStore,PROFILES,atomic
from .runtime_clients import RuntimeClients,RuntimeBlocked,manifest
from .leave_agent_v1_1 import initial_state,consume_turn,recover_tools,TOOLS,MAX_STEPS
from .llm import LLMError
from .retriever import Retriever,load_chunks


def load_retriever(model_path: Path) -> Retriever:
    from model2vec import StaticModel
    spec=manifest()['components']['retriever']
    for name,digest in spec['model_files_sha256'].items():
        if hashlib.sha256((model_path/name).read_bytes()).hexdigest()!=digest:
            raise RuntimeBlocked('embedding_hash_mismatch','Pinned local embeddings differ or are incomplete.')
    return Retriever(load_chunks(),StaticModel.from_pretrained(str(model_path)))


class ScopedTools:
    """Server-owned employee boundary in addition to unchanged agent argument guards."""
    def __init__(self,tools,profile):self.tools,self.employee,self.profile=tools,profile['employee_id'],profile
    def preflight(self,request):return self.tools.preflight(request)
    def internal_pending(self):return self.tools.internal_pending()
    def execute(self,name,args,call_id):
        if name in ('check_balance','create_request') and args.get('employee_id')!=self.employee:
            raise RuntimeBlocked('employee_scope','Cannot operate as another demo employee.')
        if name=='create_request':
            owner=self.profile
            if args.get('country')!=owner['country']:raise RuntimeBlocked('employee_scope','Employment country does not match the demo profile.')
        if name=='decide_request':
            if args['request_id']!=getattr(self,'request_id',None):raise RuntimeBlocked('employee_scope','Cannot decide another request.')
        return self.tools.execute(name,args,call_id)


class Assistant:
    def __init__(self,store: DemoStore,clients=None,retriever=None,model_path: Path|None=None,budget: dict|None=None):
        self.store=store;self.clients=clients if clients is not None else RuntimeClients()
        self.retriever=retriever;self.model_path=model_path;self.budget=budget
        self.catalog=json.loads((Path(__file__).resolve().parents[1]/'data/policies/source_catalog.json').read_text())

    def sources(self,ids):
        return [{'source_id':sid,'text':self.catalog[sid]['text']} for sid in ids if sid in self.catalog]

    def public(self,text,action,ids=(),**kwargs):
        return {'text':text,'action':action,'sources':self.sources(ids),**kwargs}

    def handle(self,sid: str,text: str,submission_id: str,*,new_topic=False,confirm_change=False,
               timestamp: str|None=None,resume=False) -> dict:
        if not isinstance(text,str) or not text.strip() or len(text)>8000:raise ValueError('Enter a message of 1–8000 characters.')
        if not submission_id or len(submission_id)>100:raise ValueError('Invalid submission identifier')
        with self.store.lock():
            session=self.store.load_session(sid);profile=self.store.profile(session['employee_id'])
            turn=session['submissions'].get(submission_id)
            if turn and turn['text']!=text:raise ValueError('Submission identifier cannot change its message.')
            if turn and turn.get('public') and (not resume or turn['public']['action']!='error'):return turn['public']
            # A second browser submit of the same message returns its durable result.
            if turn is None and not new_topic and not confirm_change and session['history']:
                last=next(reversed(session['submissions'].values()),None)
                if last and last['text']!=text:last=None
                if last and last['public']['action']!='error':return last['public']
            if turn is None:
                if new_topic:
                    session['pending']=None;session['topic_start']=len(session['history'])
                context=[{'role':h['role'],'text':h['text']} for h in session['history'][session.get('topic_start',0):][-24:]]
                turn={'text':text,'timestamp':timestamp or datetime.now(timezone.utc).isoformat(),'context':context,'calls':{},'stages':{},'public':None}
                session['submissions'][submission_id]=turn
            def save():self.store.save_session(session)
            save()
            def client(name,stage):
                return self.clients.client(name,turn['calls'].setdefault(stage,{}),save,self.budget)
            try:
                context=turn['context']
                if confirm_change and session.get('pending_change'):
                    result=self._leave(session,turn,session['pending_change'],profile,save,confirmed=True)
                else:
                    if 'intent' not in turn['stages']:
                        turn['stages']['intent']=intent_classifier.classify(text,context=context,client=client('intent_classifier','intent')).intent;save()
                    intent=turn['stages']['intent']
                    if intent=='out_of_scope':result=self.public('I can help with fictional Nordlight HR policies and annual, sick or unpaid leave.','out_of_scope')
                    else:
                        if 'slots' not in turn['stages']:
                            turn['stages']['slots']=slot_extractor.extract(text,context=context,task=intent,reference_timestamp=turn['timestamp'],reference_timezone=profile['timezone'],client=client('slot_extractor','slots')).to_dict();save()
                        extracted=turn['stages']['slots'];slots=dict(extracted['slots'])
                        # Trusted selected identity is server context, not a fact inferred from text.
                        if intent=='leave_request' and slots['employee_id'] not in (None,profile['employee_id']):
                            result=self.public('This chat can submit leave only for the selected demo employee. Start a separate demo session to change employees.','validation_error')
                        elif intent=='leave_request' and slots['country'] not in (None,profile['country']):
                            result=self.public('The requested employment country conflicts with the selected demo profile. Please correct the country or start a separate demo session.','follow_up')
                        else:
                            if intent=='leave_request' and slots['employee_id'] is None and 'employee_id' not in extracted['ambiguous_fields']:slots['employee_id']=profile['employee_id']
                            missing=[f for f in extracted['required_fields'] if slots[f] is None]
                            if missing or extracted['ambiguous_fields'] or (extracted['expected_action']=='follow_up' and not (extracted['missing_fields']==['employee_id'] and not extracted['validation_errors'])):
                                labels=list(dict.fromkeys(missing+extracted['ambiguous_fields']))
                                question='Please clarify '+', '.join(x.replace('_',' ') for x in labels)+'.' if labels else 'Please correct the dates or conflicting details in your request.'
                                if labels==['country']:question='What is your employment country: UA, PL or DE?'
                                result=self.public(question,'follow_up');session['pending']={'intent':intent,'question':(session.get('pending') or {}).get('question',text)}
                            elif intent=='leave_request':
                                result=self._leave(session,turn,slots,profile,save,confirmed=confirm_change)
                            else:
                                pending=session.get('pending');query=text
                                if pending and context:
                                    previous=pending.get('question')
                                    if previous:query=previous+'\nLatest employee clarification: '+text
                                result=self._policy(turn,query,context,slots['country'],client,save)
                                session['pending']={'intent':intent,'question':query} if result['action']=='ask_country' else None
            except (LLMError,OSError,ValueError,KeyError,ImportError) as error:
                code=getattr(error,'code',type(error).__name__)
                component=next(reversed(turn['calls']),None)
                conf=self.clients.spec['components'].get({'intent':'intent_classifier','slots':'slot_extractor','generator':'answer_generator','gate':'escalation_router'}.get(component,''),{}) if hasattr(self.clients,'spec') else {}
                model=conf.get('model')
                detail=(' The configured classifier endpoint '+model+' is unavailable.' if code=='endpoint_unavailable' and component=='intent' and model else '')
                result=self.public('The assistant could not complete this operation.'+detail+' No policy answer or successful leave decision is being claimed. A request may already be saved if processing stopped after a tool call; resume the same operation.','error',error_code=code)
            self._publish(session,turn,submission_id,result)
            save();return result

    @staticmethod
    def _publish(session,turn,submission_id,result):
        previous=turn.get('public')
        if result['action']=='error' or (previous and previous!=result):
            turn.setdefault('audit_trail',[]).append({'at':datetime.now(timezone.utc).isoformat(),
                'event':'error' if result['action']=='error' else 'resumed_public_replacement',
                'previous_public':previous,'current_public':result})
        if not turn.get('published'):
            turn['history_index']=len(session['history'])
            session['history'].extend([{},{}]);turn['published']=True
        elif 'history_index' not in turn:
            # Deterministic migration of original two-messages-per-published-turn layout.
            earlier=0
            for key,value in session['submissions'].items():
                if key==submission_id:break
                earlier+=bool(value.get('published'))
            turn['history_index']=2*earlier
        index=turn['history_index']
        if index+1>=len(session['history']):raise RuntimeBlocked('history_corrupt','Saved history cannot be aligned safely.')
        turn['id']=submission_id
        session['history'][index]={'id':submission_id+':employee','turn_id':submission_id,'role':'employee','text':turn['text']}
        session['history'][index+1]={'id':submission_id+':assistant','turn_id':submission_id,'role':'assistant','text':result['text']}
        turn['public']=result

    def _policy(self,turn,question,context,country,client,save):
        stages=turn['stages']
        if 'sources' not in stages:
            if self.retriever is None:
                if self.model_path is None:raise RuntimeBlocked('embeddings_unavailable','Set NORDLIGHT_EMBEDDINGS_PATH to the pinned local model.')
                self.retriever=load_retriever(self.model_path)
            stages['sources']=self.retriever.search(question,country,method='hybrid',k=3);save()
        if 'draft' not in stages:
            stages['draft']=answer_generator.generate(question,country,stages['sources'],context=context,client=client('answer_generator','generator'));save()
        if 'gate' not in stages:
            stages['gate']=escalation_router.route(question,country,stages['sources'],stages['draft'],context=context,client=client('escalation_router','gate'));save()
        verdict=stages['gate']
        return self.public(verdict['answer'],verdict['action'],verdict['source_ids'],hr_required=verdict['escalate'])

    def _leave(self,session,turn,slots,profile,save,confirmed=False):
        request={k:slots[k] for k in ['employee_id','country','leave_type','start_date','end_date']}
        # Recheck at the server boundary, including confirmation/resume paths.
        if request['employee_id']!=profile['employee_id'] or request['country']!=profile['country']:raise RuntimeBlocked('employee_scope','Request owner differs from session.')
        key=self.store.operation_key(request)
        if session.get('active_operation') not in (None,key) and not confirmed:
            session['pending_change']=request
            return self.public('These details change your previous leave request. Confirm a new request explicitly; the previous request will remain unchanged.','confirm_change')
        session['active_operation']=key;session['pending_change']=None;session['pending']=None;save()
        path=self.store.operation_path(key)
        operation=json.loads(path.read_text()) if path.exists() else {'request':{**request,'idempotency_key':key},'timestamp':turn['timestamp'],'state':None,'calls':{},'public':None}
        def op_save():atomic(path,operation);save()
        if operation['public']:return operation['public']
        tools=ScopedTools(self.store.tools(operation['timestamp'],profile['timezone']),profile);tools.request_id=key
        if operation['state'] is None:operation['state']=initial_state(operation['request'],operation['timestamp'],profile['timezone'],tools);op_save()
        state=operation['state']
        for step in state['steps']:
            if step.get('processed'):continue
            client=self.clients.client('leave_agent',operation['calls'].setdefault(str(step['index']),{}),op_save,self.budget)
            if not step.get('turn'):step['turn']=client.tool_turn(state['messages'],TOOLS);op_save()
            if step['turn'].get('tool_calls'):
                existing={c['id'] for c in state['tool_calls']}
                if len(existing | {c['id'] for c in step['turn']['tool_calls']})>12:raise RuntimeBlocked('tool_ceiling','Tool budget exhausted.')
                recover_tools(state,tools,op_save)
            else:consume_turn(state,step['turn'],tools,op_save)
            step['processed']=True;op_save()
        while state['status']=='running':
            if len(state['steps'])>=MAX_STEPS:raise RuntimeBlocked('step_ceiling','Leave processing reached its fixed six-turn ceiling.')
            step={'index':len(state['steps']),'processed':False};state['steps'].append(step);op_save()
            client=self.clients.client('leave_agent',operation['calls'].setdefault(str(step['index']),{}),op_save,self.budget)
            step['turn']=client.tool_turn(state['messages'],TOOLS);op_save()
            consume_turn(state,step['turn'],tools,op_save);step['processed']=True;op_save()
        final=state['final'];reason=final['reason'].replace('_',' ')
        operation['public']=self.public(f"Leave status: {final['decision']}. Reason: {reason}.",final['decision'],final['source_ids'],leave_status=final['decision'],reason=final['reason'],request_id=final['request_id'],hr_required=final['decision']=='pending')
        if state.get('clarification'):operation['public']['text']=state['clarification']['question']
        op_save();return operation['public']

    def repeat(self,sid: str) -> dict:
        with self.store.lock():
            session=self.store.load_session(sid);key=session.get('active_operation')
            if key and self.store.operation_path(key).exists():
                operation=json.loads(self.store.operation_path(key).read_text())
                if operation.get('public'):return operation['public']
            return self.public('No completed leave operation is available to repeat.','follow_up')
