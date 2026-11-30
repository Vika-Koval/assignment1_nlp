"""Versioned pending clarification orchestration;reuse all frozen components and v3 transport."""
from __future__ import annotations
import copy,hashlib,uuid
from datetime import datetime,timezone
from .assistant import Assistant
from .runtime_clients_v3 import RuntimeClientsV3,ResumeGrant
from .runtime_clients import manifest,RuntimeBlocked
from .llm import ROOT,LLMError
from . import intent_classifier,slot_extractor
from .clarification import (new_pending,merge_extraction,set_value,country_reply,CANCEL,NEW_TOPIC)

class AssistantV4(Assistant):
    def __init__(self,store,clients=None,**kwargs):
        super().__init__(store,clients=clients if clients is not None else RuntimeClientsV3(manifest(ROOT/'config/runtime_manifest_v4.json')),**kwargs)
    def _turn_clients(self,sid,submission,resume,action):
        if not isinstance(self.clients,RuntimeClientsV3):return self.clients
        grant=None
        if resume:
            action=action or uuid.uuid4().hex
            if not isinstance(action,str) or not action or len(action)>120:raise ValueError('Invalid Resume action')
            key=hashlib.sha256((sid+'\0'+submission+'\0'+action).encode()).hexdigest()
            grant=ResumeGrant(self.store.root/'resume_actions'/f'{key}.json',{'session':sid,'submission':submission},action)
        return RuntimeClientsV3(self.clients.spec,grant)
    @staticmethod
    def _archive_pending(session,reason):
        if session.get('pending'):session.setdefault('pending_archive',[]).append({'reason':reason,'state':copy.deepcopy(session['pending'])})
        session['pending']=None
    @staticmethod
    def _normalize(state):
        return slot_extractor.normalize({'slots':state['known_values'],'country_required':'country' in state['required_fields'],
            'ambiguous_fields':state['ambiguous_fields'],'validation_errors':state['validation_errors']},state['task']).to_dict()
    def handle(self,sid,text,submission_id,*,new_topic=False,confirm_change=False,timestamp=None,resume=False,resume_action_id=None):
        if not isinstance(text,str) or not text.strip() or len(text)>8000:raise ValueError('Enter1–8000 characters.')
        if not submission_id or len(submission_id)>100:raise ValueError('Invalid submission ID')
        with self.store.lock():
            session=self.store.load_session(sid);profile=self.store.profile(session['employee_id']);turn=session['submissions'].get(submission_id)
            if turn and turn['text']!=text:raise ValueError('A submission cannot change its message.')
            if turn and turn.get('public') and (not resume or turn['public']['action']!='error'):return turn['public']
            if turn is None:
                last=next(reversed(session['submissions'].values()),None)
                if last and last.get('public') and last['text']==text and last['public']['action']!='error' and not new_topic and not confirm_change:return last['public']
                cancelled=text.strip().strip('.!').casefold() in CANCEL
                changed_topic=new_topic or bool(NEW_TOPIC.match(text))
                if changed_topic or cancelled:
                    self._archive_pending(session,'cancelled' if cancelled else 'new_topic');session['topic_start']=len(session['history'])
                context=[{'role':h['role'],'text':h['text']} for h in session['history'][session.get('topic_start',0):][-24:]]
                turn={'text':text,'timestamp':timestamp or datetime.now(timezone.utc).isoformat(),'context':context,'calls':{},'stages':{},'public':None,
                    'pending_before':copy.deepcopy(session.get('pending')),'cancelled':cancelled,'new_topic':changed_topic}
                session['submissions'][submission_id]=turn
            def save():self.store.save_session(session)
            save();clients=self._turn_clients(sid,submission_id,resume,resume_action_id)
            def client(name,stage):return clients.client(name,turn['calls'].setdefault(stage,{}),save,self.budget)
            try:
                if turn['cancelled']:
                    result=self.public('Cancelled the pending task. No existing leave request was cancelled or changed.','cancelled')
                elif confirm_change and session.get('pending_change'):
                    result=self._leave(session,turn,session['pending_change'],profile,save,confirmed=True)
                else:
                    state=turn.get('working_pending')
                    if state is None:
                        previous=turn['pending_before']
                        if previous:
                            state=copy.deepcopy(previous);turn['stages']['intent']=state['task'];turn['intent_source']='pending_task'
                        else:
                            query=NEW_TOPIC.sub('',text,count=1) if turn['new_topic'] else text
                            if 'intent' not in turn['stages']:turn['stages']['intent']=intent_classifier.classify(query,context=turn['context'],client=client('intent_classifier','intent')).intent;save()
                            state=new_pending(turn['stages']['intent'],query,submission_id);turn['intent_source']='classifier'
                        if state['task']=='out_of_scope':
                            turn['working_pending']=state
                        else:
                            direct=None
                            if previous and 'country' in state['requested_fields']:direct=country_reply(text)
                            if direct and direct['status']!='clear' and state['requested_fields']==['country']:
                                turn['clarification_issue']=direct['status'];turn['working_pending']=state
                            elif direct and direct['status']=='ambiguous':
                                turn['clarification_issue']='ambiguous';turn['working_pending']=state
                            elif direct and direct['status']=='clear':
                                prior=state['known_values']['country'];value=direct['country']
                                if prior is not None and prior!=value and not direct['explicit_correction']:
                                    turn['clarification_issue']='conflicting_country_reply'
                                else:
                                    set_value(state,'country',value,{'method':'explicit_country_reply','submission_id':submission_id,'employee_message_id':submission_id+':employee','text':text})
                                    state['ambiguous_fields']=[f for f in state['ambiguous_fields'] if f!='country'];state['validation_errors']=[e for e in state['validation_errors'] if e!='conflicting_country']
                                turn['working_pending']=state
                            else:
                                if 'slots' not in turn['stages']:
                                    turn['stages']['slots']=slot_extractor.extract(text,context=turn['context'],task=state['task'],reference_timestamp=turn['timestamp'],reference_timezone=profile['timezone'],client=client('slot_extractor','slots')).to_dict();save()
                                state=merge_extraction(state,turn['stages']['slots'],submission_id);turn['working_pending']=state
                        save()
                    state=turn['working_pending'];task=state['task']
                    if task=='out_of_scope':
                        result=self.public('I can help with fictional Nordlight HR policies and annual, sick or unpaid leave.','out_of_scope');session['pending']=None
                    elif turn.get('clarification_issue'):
                        state['requested_fields']=list(dict.fromkeys(['country']+state['requested_fields']));session['pending']=copy.deepcopy(state)
                        result=self.public('Please specify one employment country: UA, PL or DE. If correcting an earlier value, say “Correction: …”.','follow_up')
                    else:
                        if task=='leave_request' and state['known_values']['employee_id'] is None and 'employee_id' not in state['ambiguous_fields']:
                            set_value(state,'employee_id',profile['employee_id'],{'method':'trusted_selected_employee','employee_id':profile['employee_id']})
                        normalized=self._normalize(state);turn['resolved_slots']=normalized;values=normalized['slots']
                        if task=='leave_request' and values['employee_id'] not in (None,profile['employee_id']):
                            session['pending']=copy.deepcopy(state);result=self.public('This session can submit leave only for the selected demo employee.','validation_error')
                        elif task=='leave_request' and values['country'] not in (None,profile['country']):
                            state['requested_fields']=['country'];session['pending']=copy.deepcopy(state);result=self.public('The employment country conflicts with the selected demo profile. Please explicitly correct the country or start a separate employee session.','follow_up')
                        elif normalized['expected_action']=='follow_up':
                            fields=list(dict.fromkeys(normalized['missing_fields']+normalized['ambiguous_fields']))
                            if not fields:fields=['start_date','end_date'] if normalized['validation_errors'] else list(state['required_fields'])
                            state['requested_fields']=fields;session['pending']=copy.deepcopy(state)
                            question='What is your employment country: UA, PL or DE?' if fields==['country'] else 'Please clarify '+', '.join(f.replace('_',' ') for f in fields)+'.'
                            result=self.public(question,'follow_up')
                        elif task=='leave_request':
                            state['requested_fields']=[];result=self._leave(session,turn,values,profile,save,confirmed=confirm_change)
                        else:
                            state['requested_fields']=[];session['pending']=copy.deepcopy(state);save()
                            visible_context=turn['context']+[{'role':'employee','text':text}]
                            result=self._policy(turn,state['original_input']['text'],visible_context,values['country'],client,save)
                            if result['action']=='ask_country':state['required_fields']=['country'];state['requested_fields']=['country'];session['pending']=copy.deepcopy(state)
                            else:session['pending']=None
                        save()
            except (LLMError,OSError,ValueError,KeyError,ImportError) as error:
                result=self.public('The assistant could not complete this operation. No policy answer or successful leave decision is being claimed. Resume the same operation to preserve any saved tool results.','error',error_code=getattr(error,'code',type(error).__name__))
            turn.setdefault('state_transitions',[]).append({'action':result['action'],'task':turn['stages'].get('intent'),'pending_fields':list((session.get('pending') or {}).get('requested_fields',[]))})
            self._publish(session,turn,submission_id,result);save();return result
