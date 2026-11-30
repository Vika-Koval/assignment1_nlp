"""Component6: LLM chooses native DB tool calls; tool code alone decides/mutates."""
from __future__ import annotations
import json
from typing import Any
from .contracts import object_schema,read_prompt
from .llm import ToolCallingClient,strict_json,validate_schema,ResponseError
from .db_tools import DBTools,REQUEST_FIELDS

STRING={'type':'string'}
REQUEST_SCHEMA=object_schema({k:{'type':['string','null']} for k in REQUEST_FIELDS})
TOOL_SCHEMAS={'check_balance':object_schema({'employee_id':STRING,'leave_type':{'type':'string','enum':['annual','unpaid']},'year':STRING}),
 'create_request':REQUEST_SCHEMA,'decide_request':object_schema({'request_id':STRING})}
TOOLS=[{'type':'function','function':{'name':name,'description':description,'strict':True,'parameters':TOOL_SCHEMAS[name]}} for name,description in [
 ('check_balance','Read authoritative balance and reservations for one employee/year/type; no mutation.'),
 ('create_request','Validate and stage request; never approves. Employee assertions are not trusted consent/certificate.'),
 ('decide_request','Atomically apply deterministic Nordlight decision and year-wise ledger using trusted DB evidence. No model-supplied status.')]]
FINAL_SCHEMA=object_schema({'decision':{'type':'string','enum':['approved','pending','declined','follow_up','validation_error']},'reason':STRING,'request_id':{'type':['string','null']},'source_ids':{'type':'array','items':STRING}})
MAX_STEPS=6
MAX_TOOL_CALLS=12


def initial_state(request:dict,reference_timestamp:str,reference_timezone:str|None,tools:DBTools)->dict:
 visible={k:request.get(k) for k in REQUEST_FIELDS}
 # Untrusted employee assertions remain visible but cannot alter tools' trusted evidence.
 assertions={k:v for k,v in request.items() if k not in REQUEST_FIELDS}
 invalid=tools.preflight(visible)
 context={'request':visible,'employee_assertions':assertions,'reference_timestamp':reference_timestamp,
          'reference_timezone':reference_timezone,'input_validation':invalid}
 return {'messages':[{'role':'system','content':read_prompt('leave_agent')},
                     {'role':'user','content':json.dumps(context)}],
         'authorized_request':visible,'steps':[],'tool_calls':[],'status':'running','final':None,'input_validation':invalid}


def validate_call_scope(state:dict,name:str,args:dict)->None:
    request=state['authorized_request']
    if name=='create_request' and args!=request:
        raise ResponseError('request_argument_mismatch','Tool creation must preserve the authorized request exactly.')
    if name=='decide_request' and args['request_id']!=request['idempotency_key']:
        raise ResponseError('request_argument_mismatch','Cannot decide a different request.')
    if name=='check_balance' and (args['employee_id']!=request['employee_id'] or args['leave_type']!=request['leave_type']):
        raise ResponseError('request_argument_mismatch','Balance read must match the authorized employee/type.')


def consume_turn(state:dict,turn:dict,tools:DBTools,checkpoint)->None:
 """Checkpoint the received assistant response BEFORE tool execution."""
 calls=turn.get('tool_calls',[])
 if calls:
  state['messages'].append(turn)
  for call in calls:
   if any(c['id']==call['id'] for c in state['tool_calls']):
    raise ResponseError('duplicate_tool_id','Repeated tool call ID; no repeated mutation.')
   if len(state['tool_calls'])>=MAX_TOOL_CALLS:raise ResponseError('tool_budget','Tool-call ceiling exceeded.')
   name=call['function']['name'];args=strict_json(call['function']['arguments']);validate_schema(args,TOOL_SCHEMAS[name])
   validate_call_scope(state,name,args)
   item={'id':call['id'],'name':name,'arguments':args,'status':'prepared'}
   state['tool_calls'].append(item);checkpoint()
   result=tools.execute(name,args,call['id'])
   item.update(status='completed',result=result);checkpoint()
   state['messages'].append({'role':'tool','tool_call_id':call['id'],'content':json.dumps(result)});checkpoint()
 else:
  final=strict_json(turn.get('content'));validate_schema(final,FINAL_SCHEMA)
  invalid=state['input_validation']
  trusted=invalid or next((c['result'] for c in reversed(state['tool_calls']) if c.get('status')=='completed' and (c['name']=='decide_request' or c['result'].get('decision') in ['follow_up','validation_error'])),None)
  if trusted and trusted['decision'] in ['follow_up','validation_error'] and tools.internal_pending():
   raise ResponseError('unverified_final','Cannot finish clarification/validation with a staged mutation outstanding.')
  if trusted and trusted['request_id'] not in [None,state['authorized_request']['idempotency_key']]:
   raise ResponseError('request_argument_mismatch','Receipt belongs to a different request.')
  if trusted is None or any(final[k]!=trusted[k] for k in ['decision','reason','request_id']):
   raise ResponseError('unverified_final','Final decision must equal a trusted validation/tool receipt.')
  if not final['source_ids'] or not set(final['source_ids'])<=set(trusted['source_ids']):
   raise ResponseError('unverified_citations','Final rule citations must be from trusted receipt.')
  state.update(final=final,status='completed');state['messages'].append(turn);checkpoint()


def recover_tools(state:dict,tools:DBTools,checkpoint)->None:
 """Recover committed tool receipts without duplicate mutations or tool messages."""
 for step in state['steps']:
  turn=step.get('turn')
  if not turn or not turn.get('tool_calls'):continue
  if turn not in state['messages']:state['messages'].append(turn)
  for call in turn['tool_calls']:
   item=next((x for x in state['tool_calls'] if x['id']==call['id']),None)
   if item is None:
    name=call['function']['name'];args=strict_json(call['function']['arguments'])
    validate_schema(args,TOOL_SCHEMAS[name]);validate_call_scope(state,name,args)
    item={'id':call['id'],'name':name,'arguments':args,'status':'prepared'}
    state['tool_calls'].append(item);checkpoint()
   if item['status']!='completed':
    validate_call_scope(state,item['name'],item['arguments'])
    item['result']=tools.execute(item['name'],item['arguments'],item['id'])
    item['status']='completed';checkpoint()
   if not any(m.get('tool_call_id')==call['id'] for m in state['messages']):
    state['messages'].append({'role':'tool','tool_call_id':call['id'],'content':json.dumps(item['result'])});checkpoint()
