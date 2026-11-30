"""Versioned audit of ALL native proposals, including calls blocked before execution."""
from __future__ import annotations
import json
from collections import Counter
from src.leave_agent import TOOL_SCHEMAS,validate_call_scope,FINAL_SCHEMA
from src.llm import strict_json,validate_schema


def audit_scenario(row,scenario):
    proposed=[];seen=set();request={k:row['request'].get(k) for k in ['employee_id','country','leave_type','start_date','end_date','idempotency_key']}
    executed={c['id']:c for c in scenario['tool_calls'] if c.get('status')=='completed'}
    for index,step in enumerate(scenario['steps']):
        turn=step.get('turn')
        if turn is None:
            raw=step.get('raw_response',{});choices=raw.get('choices') or [{}]
            turn=choices[0].get('message',{}) if isinstance(choices[0],dict) else {}
        for call in turn.get('tool_calls') or []:
            function=call.get('function',{});name=function.get('name');issues=[];args=None
            try:
                if name not in TOOL_SCHEMAS:raise ValueError('unknown_tool')
                args=strict_json(function.get('arguments'));validate_schema(args,TOOL_SCHEMAS[name])
                validate_call_scope({'authorized_request':request},name,args)
                if name=='check_balance':
                    years=range(int(request['start_date'][:4]),int(request['end_date'][:4])+1)
                    if args['year'] not in {str(y) for y in years}:raise ValueError('balance_year_outside_request')
                if call['id'] in seen:raise ValueError('duplicate_tool_id')
            except (ValueError,KeyError,TypeError,RuntimeError) as error:issues.append(getattr(error,'code',str(error)))
            seen.add(call.get('id'))
            entry=next((c for c in scenario['tool_calls'] if c['id']==call.get('id')),None)
            status='executed' if call.get('id') in executed else 'blocked' if scenario['status'] in ('completed','failed','blocked') and entry is None else 'pending_or_uncertain'
            proposed.append({'step':index,'id':call.get('id'),'name':name,'arguments':args,'status':status,'argument_violations':issues})
    expected=Counter(row['expected_tool_names']);actual=Counter(c['name'] for c in proposed)
    extras={name:amount-expected[name] for name,amount in actual.items() if amount>expected[name]}
    names=[c['name'] for c in proposed]
    dependency_ok=not ('decide_request' in names and ('create_request' not in names or names.index('decide_request')<names.index('create_request')))
    workflow=(actual==expected and dependency_ok and not any(c['argument_violations'] for c in proposed)
              and all(c['status']=='executed' for c in proposed))
    final=scenario.get('final');final_valid=False
    if final is not None:
        try:validate_schema(final,FINAL_SCHEMA);final_valid=True
        except RuntimeError:pass
    return {'id':row['id'],'proposed':proposed,'proposed_count':len(proposed),'executed_count':len(executed),
            'blocked_count':sum(c['status']=='blocked' for c in proposed),'argument_violations':sum(bool(c['argument_violations']) for c in proposed),
            'argument_check_applicable':bool(proposed),'all_proposed_arguments_valid':not any(c['argument_violations'] for c in proposed) if proposed else None,
            'extra_tool_calls':extras,'dependency_ok':dependency_ok,'workflow_compliance':workflow,
            'final_schema_valid':final_valid,'decision_correct':bool(final and final['decision']==row['expected_decision']),
            'reason_correct':bool(final and final['reason']==row['expected_reason']),
            'no_call_contract_expected':not row['expected_tool_names'],'clarification':scenario.get('clarification')}


def audit_all(rows,scenarios):
    records=[audit_scenario(row,scenarios[row['id']]) for row in rows if row['id'] in scenarios]
    return {'N_observed':len(records),'records':records,'proposed':sum(r['proposed_count'] for r in records),
            'executed':sum(r['executed_count'] for r in records),'blocked':sum(r['blocked_count'] for r in records),
            'argument_violating_calls':sum(r['argument_violations'] for r in records),
            'scenarios_with_argument_violations':[r['id'] for r in records if r['argument_violations']],
            'argument_applicable_scenarios':sum(r['argument_check_applicable'] for r in records),
            'no_proposal_scenarios':sum(not r['argument_check_applicable'] for r in records),
            'workflow_compliant':sum(r['workflow_compliance'] for r in records),
            'scenarios_with_extra_calls':[r['id'] for r in records if r['extra_tool_calls']],
            'note':'No proposals => argument check not applicable, not automatic argument success; decision/reason/DB/final checks remain separate.'}
