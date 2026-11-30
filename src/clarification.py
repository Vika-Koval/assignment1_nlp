"""Pending-task state and narrowly scoped explicit country replies;no model/policy rules."""
from __future__ import annotations
import copy,re
from .contracts import FIELDS

COUNTRIES={'ua':'UA','ukraine':'UA','україна':'UA','украина':'UA','pl':'PL','poland':'PL','polska':'PL','польща':'PL','польша':'PL','de':'DE','germany':'DE','deutschland':'DE','німеччина':'DE','германия':'DE'}
CANCEL={'cancel','cancel that','never mind','nevermind','stop this request','скасувати'}
NEW_TOPIC=re.compile(r'^(?:new (?:question|topic)|switch (?:question|topic))(?:\s*[:.!—-]\s*|\s+)',re.I)
CORRECTION=re.compile(r'^(?:actually|correction|i meant|change (?:the )?country to)\s*[:,]?\s*',re.I)
COUNTRY_PREFIX=re.compile(r'^(?:my employment country is|my country is|employment country|country)\s*[:=]?\s*',re.I)

def country_reply(text: str) -> dict:
    """Caller must first establish that country was requested. Never parse arbitrary chat."""
    if '?' in text:return {'country':None,'status':'ambiguous'}
    raw=text.strip().strip('.! ');corrected=bool(CORRECTION.match(raw))
    value=CORRECTION.sub('',raw,count=1);value=COUNTRY_PREFIX.sub('',value,count=1).strip().casefold()
    if value in COUNTRIES:return {'country':COUNTRIES[value],'explicit_correction':corrected,'status':'clear'}
    words=re.findall(r'[^\W\d_]+',value,flags=re.UNICODE)
    mentioned={COUNTRIES[w] for w in words if w in COUNTRIES}
    if len(mentioned)>1 or any(w in {'not','or','або','не'} for w in words):return {'country':None,'status':'ambiguous'}
    return {'country':None,'status':'unrecognized'}

def new_pending(task: str,text: str,submission: str) -> dict:
    return {'version':1,'task':task,'intent':task,'original_input':{'text':text,'submission_id':submission},'question':text,
            'requested_fields':[],'required_fields':[],'known_values':dict.fromkeys(FIELDS),'provenance':{},'value_history':[],
            'ambiguous_fields':[],'validation_errors':[]}

def set_value(state: dict,field: str,value,source: dict) -> None:
    prior=state['known_values'].get(field)
    if prior is not None and prior!=value:state['value_history'].append({'field':field,'value':prior,'provenance':copy.deepcopy(state['provenance'].get(field))})
    state['known_values'][field]=value
    if value is not None:state['provenance'][field]=copy.deepcopy(source)
    else:state['provenance'].pop(field,None)

def merge_extraction(state: dict,output: dict,submission: str) -> dict:
    result=copy.deepcopy(state)
    error_fields={'invalid_calendar_date':['start_date','end_date'],'start_after_end':['start_date','end_date'],'ambiguous_reference':['start_date','end_date'],'conflicting_country':['country'],'conflicting_employee_id':['employee_id'],'unsupported_leave_type':['leave_type']}
    uncertain=set(output['ambiguous_fields'])
    for error in output['validation_errors']:uncertain.update(error_fields.get(error,[]))
    for field,value in output['slots'].items():
        if (value is not None or field in uncertain) and (value!=result['known_values'].get(field) or (value is not None and field not in result['provenance'])):
            set_value(result,field,value,{'method':'slot_extractor','submission_id':submission,'employee_message_id':submission+':employee','trace_stage':'slots','scope':'visible employee conversation,not DB/gold'})
    result['ambiguous_fields']=list(output['ambiguous_fields']);result['validation_errors']=list(output['validation_errors'])
    result['required_fields']=list(output['required_fields'])
    return result
