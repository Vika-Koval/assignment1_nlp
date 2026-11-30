"""Code-only terminal preflight; unchanged native LLM loop for eligible requests."""
from __future__ import annotations
from .leave_agent import (initial_state as original_initial_state,consume_turn,recover_tools,
                         TOOLS,MAX_STEPS,MAX_TOOL_CALLS,FINAL_SCHEMA)
from .llm import validate_schema
VERSION='leave-agent-v1.1'


def initial_state(request,reference_timestamp,reference_timezone,tools):
    state=original_initial_state(request,reference_timestamp,reference_timezone,tools)
    validation=state['input_validation']
    state['branch']='llm_tool_calling'
    state['clarification']=None
    if validation is not None and validation['decision'] in ('follow_up','validation_error'):
        final={field:validation[field] for field in FINAL_SCHEMA['required']}
        validate_schema(final,FINAL_SCHEMA)
        state.update(status='completed',final=final,branch='deterministic_preflight')
        if validation['decision']=='follow_up':
            reason=validation['reason']
            field=reason.removeprefix('missing_') if reason.startswith('missing_') else None
            question=('What is your employment country: UA, PL or DE?' if field=='country'
                      else f'Please provide {field.replace("_"," ")}.' if field
                      else 'Please clarify the request: '+reason.replace('_',' ')+'.')
            state['clarification']={'fields':[field] if field else [],'question':question}
    return state


def advance(state,client,tools,checkpoint):
    """No model/tool call is possible for an already terminal preflight result."""
    if state['status']!='running':return state
    turn=client.tool_turn(state['messages'],TOOLS)
    consume_turn(state,turn,tools,checkpoint)
    return state
