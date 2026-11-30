"""Frozen final-test scorer. Reports incomplete denominators,never fabricated judge scores."""
import json
from pathlib import Path
from src.demo_store import atomic
from src.db_tools import DBTools
from evals.metrics import classification,slots
from evals.eval_retriever import retrieval_metrics
from evals.eval_slot_nemotron_full import difference
from evals.leave_trace_audit_v1_1 import audit_all

def canon(d):return {k:sorted(v,key=lambda r:json.dumps(r,sort_keys=True)) for k,v in d.items()}
def confusion(pairs):
 tp=sum(bool(e) and bool(p) for e,p in pairs);fp=sum(not e and bool(p) for e,p in pairs);fn=sum(bool(e) and not p for e,p in pairs);tn=sum(not e and not p for e,p in pairs)
 return {'N':len(pairs),'TP':tp,'FP':fp,'FN':fn,'TN':tn,'precision':tp/(tp+fp) if tp+fp else None,'recall':tp/(tp+fn) if tp+fn else None}

def write_reports(state,rows,folder):
 out={'phase':'Evaluation','release':'RC1','status':state['status'],'budget':state['budget'],'evaluator_defects':state['evaluator_defects'],'component_results':{},'integration':'Separate historical smoke;not an E2E test benchmark','human_review':'not_performed','AI_judge':'Frozenv1.2,same-model bias/known limitations retained'}
 for name,key in [('intent_classifier','classifier'),('slot_extractor','slots')]:
  records=state[key];dataset=rows[name];terminal=sum(records.get(r['id'],{}).get('status')=='completed' for r in dataset);complete=terminal==30
  cases=[]
  for row in dataset:
   c={**records.get(row['id'],{'status':'not_run'}),'id':row['id']}
   if name=='intent_classifier':c.update(expected=row['gold_intent'],correct=c.get('prediction')==row['gold_intent'])
   else:
    if c['status']=='completed':c['differences']=difference(row,c.get('output'))
   cases.append(c)
  metric=classification([r['gold_intent'] for r in dataset],[records[r['id']].get('prediction') for r in dataset]) if complete and key=='classifier' else slots([r['gold_slots'] for r in dataset],[records[r['id']]['output']['slots'] if records[r['id']].get('output') else None for r in dataset]) if complete else None
  valid=sum(c.get('prediction') is not None if key=='classifier' else c.get('output') is not None for c in cases)
  report={'N':30,'N_terminal':terminal,'valid_outputs':valid,'status':'completed' if complete else 'partial' if terminal else 'not_run','metrics':metric,'per_example':cases,'target':{'metric':'macro_f1' if key=='classifier' else 'field_f1','minimum':.90},'failure_analysis':[c for c in cases if c['status']=='completed' and (not c['correct'] if key=='classifier' else c.get('differences'))][:5]}
  if key=='slots':report['diagnostics']={f:{'mismatches':sum(f in c.get('differences',{}) for c in cases),'N_terminal':terminal,'ids':[c['id'] for c in cases if f in c.get('differences',{})]} for f in ['missing_fields','ambiguous_fields','validation_errors','expected_action']}
  out['component_results'][name]=report;atomic(folder/(name+'.json'),report)
 retrieval=state.get('retrieval',[])
 retr={'status':'stopped_evaluator_defect' if 'qa_annotations' in state['evaluator_defects'] else 'completed' if len(retrieval)==30 else 'not_run','N_total':30,'full_corpus':{'metrics':retrieval_metrics([c for c in retrieval if c['evidence_mode']=='full_corpus']),'per_example':[c for c in retrieval if c['evidence_mode']=='full_corpus']},'provided_only':{'metrics':retrieval_metrics([c for c in retrieval if c['evidence_mode']=='provided_only']),'per_example':[c for c in retrieval if c['evidence_mode']=='provided_only']},'excluded_no_gold':[{'id':c['id'],'mode':c['evidence_mode'],'reason':c['excluded_reason']} for c in retrieval if not c['gold_source_ids']],'target_recall_at_3':.85}
 out['component_results']['retriever']=retr;atomic(folder/'retriever.json',retr)
 qa=state['qa'];qrows=rows['shared_qa'];complete=sum(qa.get(r['id'],{}).get('status')=='completed' for r in qrows)==30
 scored=[qa[r['id']]['judge'] for r in qrows if qa.get(r['id'],{}).get('judge')]
 fields=[a+'_'+b for a in ['draft','final'] for b in ['faithfulness','citation_attribution','completeness','correctness']]
 generation={'N':30,'N_terminal':sum(qa.get(r['id'],{}).get('status')=='completed' for r in qrows),'N_judged_valid':len(scored),'status':'stopped_evaluator_defect' if state['evaluator_defects'].get('qa_annotations') else 'completed' if complete else 'partial','judge_controls_passed':state.get('controls_passed'),'metrics':{f:sum(int(v[f]) for v in scored)/30 for f in fields} if complete and len(scored)==30 else None,'correctness_success_rate_all30':{stage:sum(int(v[stage+'_correctness'])>=4 for v in scored)/30 for stage in ['draft','final']} if complete and state.get('controls_passed') else None,'targets':{'faithfulness_mean':4.0,'correctness_success_rate':.80},'not_a_full_score':'No numeric judge score imputed for missing/API-failed judgment;all30 means null until coverage30.'}
 out['component_results']['answer_generator']=generation;atomic(folder/'answer_generator.json',generation)
 pairs=[];validpairs=[];unanswerable=[];matched=0;fallbacks=0
 for row in qrows:
  c=qa.get(row['id'],{});prediction=c.get('router')
  if prediction:
   p=bool(prediction['escalate']);e=bool(row['expected_escalation']);pairs.append((e,p));fallbacks+=bool(c.get('router_fallback'));matched+=not c.get('router_fallback') and prediction['action']==row['expected_action']
   if not c.get('router_fallback'):validpairs.append((e,p))
   if row['answerability']=='unanswerable' and e:unanswerable.append(p)
 routing={'N':30,'N_operational_predictions':len(pairs),'N_valid_gate':len(validpairs),'N_API_fallback':fallbacks,'status':'completed' if complete else 'partial','metrics':{'strict_action_match':matched/30,'matches':matched,'operational_confusion':confusion(pairs),'valid_gate_only_confusion':confusion(validpairs),'unsupported_unanswerable_recall':{'N_positive':len(unanswerable),'recall':sum(unanswerable)/len(unanswerable) if unanswerable else None}} if complete else None,'target_unanswerable_recall':.90,'note':'Operational failclosed fallback explicitly flagged;not a model-quality success. Missing-country negatives excluded from unanswerable-positive target.'}
 out['component_results']['escalation_router']=routing;atomic(folder/'escalation_router.json',routing)
 qa_outputs=[{'id':r['id'],'question':r['question'],'country':r['country'],'expected_action':r['expected_action'],'expected_escalation':r['expected_escalation'],'answerability':r['answerability'],'source_ids_gold_evaluator_only':r['source_ids'],**qa.get(r['id'],{'status':'not_run'})} for r in qrows]
 atomic(folder/'qa_outputs.json',{'outputs':qa_outputs,'controls':state['controls']})
 leave=[]
 for row in rows['leave_agent']:
  sc=state['leave'].get(row['id'])
  if sc is None:continue
  db=DBTools(folder/'dbs'/f"{row['id']}.sqlite",row['reference_timestamp'],row['reference_timezone']);actual=db.snapshot();final=sc.get('final');charges=next((c['result']['charge_days_by_year'] for c in reversed(sc['tool_calls']) if 'charge_days_by_year' in c.get('result',{})),{})
  with db.connect() as sql:receipts=[dict(r) for r in sql.execute('SELECT * FROM mutation_receipts ORDER BY call_id')]
  leave.append({'id':row['id'],'branch':sc['branch'],'status':sc['status'],'final':final,'expected_decision':row['expected_decision'],'expected_reason':row['expected_reason'],'decision_correct':bool(final and final['decision']==row['expected_decision']),'reason_correct':bool(final and final['reason']==row['expected_reason']),'full_db_match':canon(actual)==canon(row['expected_final_db']),'actual_final_db':actual,'expected_final_db':row['expected_final_db'],'charges_match':charges==row['expected_charge_days_by_year'],'actual_charges':charges,'expected_charges':row['expected_charge_days_by_year'],'receipts':receipts,'staging_remaining':db.internal_pending(),'error':sc.get('error')})
 complete_leave=len(leave)==30 and all(c['status'] in ['completed','failed','blocked'] for c in leave)
 audit=audit_all(rows['leave_agent'],state['leave'])
 lm={'N':30,'decision_accuracy':sum(c['decision_correct'] for c in leave)/30,'reason_accuracy':sum(c['reason_correct'] for c in leave)/30,'full_db_matches':sum(c['full_db_match'] for c in leave),'charges_matches':sum(c['charges_match'] for c in leave),'workflow_compliance':audit['workflow_compliant']/30,'proposed':audit['proposed'],'blocked':audit['blocked'],'executed':audit['executed'],'argument_violating_calls':audit['argument_violating_calls'],'argument_applicable_N':audit['argument_applicable_scenarios'],'no_proposal_N':audit['no_proposal_scenarios']} if complete_leave else None
 lr={'N':30,'N_terminal':sum(c['status'] in ['completed','failed','blocked'] for c in leave),'status':'completed' if complete_leave else 'partial','metrics':lm,'proposal_audit':audit,'per_example':leave,'target_decision_accuracy':.95,'failure_analysis':[c for c in leave if c['status'] in ['failed','blocked'] or c['status']=='completed' and not (c['decision_correct'] and c['reason_correct'] and c['full_db_match'] and c['charges_match'])][:5]}
 out['component_results']['leave_agent']=lr;atomic(folder/'leave_agent.json',lr)
 atomic(folder/'summary.json',out)
