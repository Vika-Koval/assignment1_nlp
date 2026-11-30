"""Offline data quality checks. Does not run or implement any pipeline component."""
from __future__ import annotations
import copy
import hashlib
import json
import re
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path
from typing import Any

ROOT=Path(__file__).resolve().parents[1]
ERRORS: list[str]=[]
CHECKS: Counter[str]=Counter()

def check(condition: bool, category: str, message: str) -> None:
    CHECKS[category]+=1
    if not condition:ERRORS.append(f'{category}: {message}')

def read(path: str) -> Any:
    return json.loads((ROOT/path).read_text())

CATALOG=read('data/policies/source_catalog.json')
CAL=read('data/calendars/company_holidays.json')['calendars']
AI=read('data/review/ai_review_results.json')

def dates(start: str,end: str) -> list[date]:
    first,last=date.fromisoformat(start),date.fromisoformat(end)
    return [first+timedelta(days=i) for i in range(max(0,(last-first).days+1))]

def charges(country: str,start: str,end: str) -> dict[str,int]:
    result: Counter[str]=Counter()
    for d in dates(start,end):
        excluded={x['date'] for x in CAL[country][str(d.year)]}
        if d.weekday() in [0,1,2,3,4] and str(d) not in excluded:result[str(d.year)]+=1
    return dict(result)


def check_leave(r: dict[str,Any]) -> None:
    """Independent assertions on authored outcomes; not a runnable decision component."""
    initial,final,req=r['initial_db'],r['expected_final_db'],r['request']
    country=r['employment_country'];now=date.fromisoformat(r['reference_date']);eid=req['employee_id']
    prefix=r['id'];decision=r['expected_decision'];action=r['expected_action']
    for db in [initial,final]:
        for b in db['balances']:
            limit={'annual':{'UA':24,'PL':26,'DE':30},'unpaid':{'UA':15,'PL':30,'DE':20}}[b['leave_type']][country]
            check(b['grant']==limit,'leave_grants',prefix)
            usage=sum(old['charge_days_by_year'].get(b['year'],0) for old in db['requests'] if old['leave_type']==b['leave_type'] and old['status']=='approved')
            held=sum(old['charge_days_by_year'].get(b['year'],0) for old in db['requests'] if old['leave_type']==b['leave_type'] and old['status']=='pending')
            check(b['used']==b['opening_used']+usage and b['reserved']==held,'fixture_ledger',prefix)
            check(0<=b['used']+b['reserved']<=b['grant'],'balance_bounds',prefix)
    if action=='no_mutation':
        check(initial==final,'no_mutation',prefix)
        reason=r['expected_reason']
        if reason=='start_after_end':check(req['start_date']>req['end_date'],'leave_validation',prefix)
        elif reason=='zero_working_days':check(not charges(country,req['start_date'],req['end_date']),'leave_validation',prefix)
        elif reason=='missing_country':check(req['country'] is None,'leave_validation',prefix)
        elif reason=='country_db_conflict':check(req['country']!=country,'leave_validation',prefix)
        else:check(False,'leave_validation',prefix+' unknown no-mutation reason')
        return
    if action=='return_existing':
        check(final==initial,'idempotency',prefix)
        check(any(q['idempotency_key']==req['idempotency_key'] and q['status']==decision for q in initial['requests']),'idempotency',prefix)
        return
    computed={} if req['leave_type']=='sick' else charges(country,req['start_date'],req['end_date'])
    check(computed==r['expected_charge_days_by_year'],'leave_workday_gold',prefix)
    check(len(final['requests'])==len(initial['requests'])+1,'request_count',prefix)
    new=final['requests'][-1]
    check(new['status']=={'approved':'approved','declined':'rejected','pending':'pending'}[decision],'request_status',prefix)
    check(new['charge_days_by_year']==computed,'request_charge',prefix)
    expected=copy.deepcopy(initial);expected['requests'].append(new)
    for b in expected['balances']:
        if req['leave_type']==b['leave_type'] and decision in ['pending','approved']:
            b['reserved' if decision=='pending' else 'used']+=computed.get(b['year'],0)
    check(final==expected,'full_final_state',prefix)
    overlap=any(o['status'] in ['pending','approved'] and max(o['start_date'],req['start_date'])<=min(o['end_date'],req['end_date']) for o in initial['requests'])
    evidence=initial['approval_evidence'][0]
    if req['leave_type']=='sick':
        duration=len(dates(req['start_date'],req['end_date']))
        cert_required=duration>=(4 if country=='DE' else 1)
        timing_ok=now-timedelta(days=3)<=date.fromisoformat(req['start_date'])<=now
        must_wait=(cert_required and not evidence['certificate_verified']) or overlap or not timing_ok
        check(decision==('pending' if must_wait else 'approved'),'sick_gold',prefix)
        check(r['expected_escalation']==must_wait,'sick_escalation',prefix)
        check(final['balances']==initial['balances'],'sick_no_annual_charge',prefix)
    else:
        insufficient=any(b['grant']-b['used']-b['reserved']<computed.get(b['year'],0) for b in initial['balances'] if b['leave_type']==req['leave_type'])
        blocked=any(d.weekday()<5 and str(d) not in {h['date'] for h in CAL[country][str(d.year)]} and
                    any(o['start_date']<=str(d)<=o['end_date'] for o in initial['blackouts']) for d in dates(req['start_date'],req['end_date']))
        consent=evidence['manager_consent']
        hard_decline=insufficient or blocked or overlap or date.fromisoformat(req['start_date'])<now or (req['leave_type']=='unpaid' and consent=='no')
        expected_decision='declined' if hard_decline else 'pending' if req['leave_type']=='unpaid' and consent=='unknown' else 'approved'
        check(decision==expected_decision,'annual_unpaid_gold',prefix)
        check(r['expected_escalation']==(expected_decision=='pending'),'annual_unpaid_escalation',prefix)


def partial_annotation_valid(record: dict[str, Any]) -> bool:
    parts = record.get('unsupported_parts')
    normalize = lambda text: re.sub(r'\W+', ' ', text.casefold()).strip()
    return (isinstance(parts, list) and bool(parts)
            and all(isinstance(part, str) and bool(part.strip())
                    and normalize(part) != normalize(record['question']) for part in parts))


def run() -> None:
    # Compare registry text back to the actual English policy files.
    check(len(list((ROOT/'data/policies').glob('*.md')))==7,'policy_count','expected 7')
    for sid,section in CATALOG.items():
        body=(ROOT/section['file']).read_text()
        check('FICTIONAL' in body and f'Source ID: {sid}' in body and section['text'] in body,'source_registry',sid)
        check(f"## {section['section']}." in body,'numbered_sections',sid)
    for c,limit in [('UA',24),('PL',26),('DE',30)]:
        text=CATALOG[f'NL-LEAVE-{c}-ANNUAL']['text']
        check(f'{limit} working days' in text and 'Monday–Friday' in text,'annual_policy_gold',c)
        for year in ['2026','2027']:
            holidays=CAL[c][year]
            check(len({h['date'] for h in holidays})==len(holidays),'calendar_uniqueness',c+year)
            for h in holidays:
                check(str(date.fromisoformat(h['date']).year)==year,'calendar_year',h['date'])
                check(h['date'] in CATALOG[f'NL-CALENDAR-{c}-{year}']['text'],'calendar_policy_gold',h['date'])
    for f in read('data/external/manifest.json'):
        payload=(ROOT/f['path']).read_bytes()
        check(len(payload)==f['bytes'] and hashlib.sha256(payload).hexdigest()==f['sha256'],'external_hash',f['path'])
    rows_by_dataset={}
    global_groups: dict[str,set[str]]=defaultdict(set)
    global_parents: dict[str,set[str]]=defaultdict(set)
    text_splits: dict[str,set[str]]=defaultdict(set)
    all_ids=set()
    from prepare_data import external
    clinc,hr=external()
    for dataset in ['intent_classifier','slot_extractor','shared_qa','leave_agent']:
        rows=[]
        for split in ['dev','test']:
            parsed=[json.loads(line) for line in (ROOT/f'data/eval/{dataset}/{split}.jsonl').read_text().splitlines()]
            check(len(parsed)==30,'split_counts',dataset+split)
            check(all(r['split']==split for r in parsed),'split_labels',dataset+split)
            rows+=parsed
        rows_by_dataset[dataset]=rows
        texts=[]
        for r in rows:
            check(r['id'] not in all_ids,'unique_ids',r['id']);all_ids.add(r['id'])
            check(r['country'] in ['UA','PL','DE',None],'country_schema',r['id'])
            check(r['rule_version']=='Nordlight-v1.0','rule_version',r['id'])
            check(r['human_review']=={'status':'not_performed','reviewer':None,'required':False},'no_false_human_attribution',r['id'])
            full=r['id'] in AI['full_review_case_ids'];targeted=r['id'] in AI['targeted_review_case_ids']
            review=r['ai_review']
            check(review['status']==('reviewed' if full or targeted else 'not_reviewed'),'ai_review_scope',r['id'])
            check(review['reviewer']==('ChatGPT' if full or targeted else None),'ai_reviewer_attribution',r['id'])
            check(review['scope']==('full_record' if full else 'unsupported_parts_only' if targeted else None),'ai_review_scope',r['id'])
            check(r['data_version']=='nordlight-data-v1.1','data_version',r['id'])
            global_groups[r['family_id']].add(r['split'])
            if r['data_kind']=='synthetic':check(bool(r['rationale_id']) and bool(r['creation']),'synthetic_rationale',r['id'])
            else:check(r['data_kind']=='adapted' and bool(r['provenance']),'adapted_provenance',r['id'])
            for p in r['provenance']:
                check(all(p.get(k) is not None for k in ['source_url','source_revision','source_license','upstream_origin','original_id','original_split','row_index','transformations']),'provenance_schema',r['id'])
                parent_group=f"{p['dataset']}:{p['dialogue_id']}" if p['dialogue_id'] is not None else p['original_id']
                global_parents[parent_group].add(r['split'])
                if r['data_kind']=='adapted':
                    if p['dataset']=='clinc150':original=clinc[p['original_split']][p['row_index']][0]
                    else:
                        row=hr[p['row_index']];original=row['utterance'][p['turn_id']]
                        check(p['dialogue_id']==row['dialogue_id'],'hr_locator',r['id'])
                        check(len(r['context'])==p['turn_id'],'no_future_context',r['id'])
                    check(r['text']==original,'adapted_text_fidelity',r['id'])
            for sid in r.get('source_ids',[]):
                check(sid in CATALOG,'citation_exists',r['id']+sid)
                if sid in CATALOG:check(CATALOG[sid]['country'] in [None,r['country']],'citation_country',r['id']+sid)
            if dataset!='leave_agent':
                text=r.get('text',r.get('question',''))
                full_input=text+json.dumps(r.get('context',[]),sort_keys=True)
                normalized=re.sub(r'\W+',' ',full_input.lower()).strip()
                texts.append(normalized);text_splits[normalized].add(r['split'])
            if dataset=='slot_extractor':
                fields={'country','leave_type','employee_id','start_date','end_date'}
                check(set(r['gold_slots'])==fields,'slot_schema',r['id'])
                check(set(r['missing_fields'])=={k for k,v in r['gold_slots'].items() if v is None},'slot_missing',r['id'])
                check(r['context'] is not None and bool(r['reference_date']) and bool(r['reference_timestamp']),'slot_context_reference',r['id'])
                for f in ['start_date','end_date']:
                    if r['gold_slots'][f] is not None:
                        try:date.fromisoformat(r['gold_slots'][f])
                        except ValueError:check(False,'valid_slot_date',r['id'])
                if r['gold_slots']['start_date'] and r['gold_slots']['end_date']:
                    reversed_dates=r['gold_slots']['start_date']>r['gold_slots']['end_date']
                    check(reversed_dates==('start_after_end' in r['validation_errors']),'slot_date_order',r['id'])
                visible=' '.join([r['text']]+[t['text'] for t in r['context'] if t['role']=='employee'])
                gold=r['gold_slots']
                if gold['employee_id'] is not None:check(gold['employee_id'] in visible,'slot_employee_evidence',r['id'])
                if gold['leave_type'] is not None:
                    aliases={'annual':['annual','vacation','pto'],'sick':['sick'],'unpaid':['unpaid']}
                    check(any(word in visible.lower() for word in aliases[gold['leave_type']]),'slot_type_evidence',r['id'])
                for field in ['start_date','end_date']:
                    value=gold[field]
                    if value is None:continue
                    parsed=date.fromisoformat(value)
                    natural=bool(re.search(r'June '+str(parsed.day)+r'(?:st|nd|rd|th)?, 2023',visible)) if parsed.year==2023 and parsed.month==6 else False
                    relative=False
                    reference=date.fromisoformat(r['reference_date'])
                    for token,offset in [('yesterday',-1),('today',0),('tomorrow',1)]:
                        relative=relative or (token in visible.lower() and parsed==reference+timedelta(days=offset))
                    check(value in visible or natural or relative,'slot_date_evidence',r['id']+':'+field)
                if r['data_kind']=='synthetic' and r['gold_slots']['country'] is not None:
                    visible=' '.join([r['text']]+[t['text'] for t in r['context'] if t['role']=='employee'])
                    check(r['gold_slots']['country'] in visible,'slot_country_evidence',r['id'])
                check(r['gold_slots']['leave_type'] in [None,'annual','sick','unpaid'],'slot_leave_type',r['id'])
            if dataset=='shared_qa':
                supported=r['answerability']=='answerable'
                if r['answerability']=='partially_answerable':
                    check(partial_annotation_valid(r),'partial_unsupported_annotation',r['id'])
                    check(r['unsupported_parts']==AI['corrections'][r['id']]['after'],'partial_review_correction',r['id'])
                check(r['expected_escalation']==(not supported and r['country'] is not None),'qa_escalation',r['id'])
                check(bool(r['gold_answer']),'qa_answer_present',r['id'])
                check([e['source_id'] for e in r['gold_evidence']]==r['source_ids'],'qa_evidence_ids',r['id'])
                for e in r['gold_evidence']:
                    check(e['quote'] in CATALOG[e['source_id']]['text'],'qa_evidence_quote',r['id'])
                check(bool(r['source_ids'])==(r['answerability']!='unanswerable'),'qa_support',r['id'])
                for sid in r['candidate_source_ids']:check(sid in CATALOG,'candidate_exists',r['id'])
                if r['wrong_country_evidence']:
                    check(any(CATALOG[s]['country'] not in [None,r['country']] for s in r['candidate_source_ids']),'wrong_country_case',r['id'])
                if r['country'] is None:check(r['expected_action']=='ask_country','missing_country_qa',r['id'])
                # All concrete numeric/date gold claims must occur in cited policy text.
                evidence=' '.join(CATALOG[s]['text'] for s in r['source_ids'])
                for number in re.findall(r'\b\d+(?:–\d+)?\b',r['gold_answer']):
                    check(number in evidence,'qa_numeric_grounding',r['id']+':'+number)
            if dataset=='leave_agent':
                check_leave(r)
                payload=json.dumps({'request':r['request'],'initial_db':r['initial_db'],'reference_date':r['reference_date']},sort_keys=True)
                payload=payload.replace(r['request']['employee_id'],'EMPLOYEE').replace(r['request']['idempotency_key'],'CASE-KEY')
                texts.append(payload)
                text_splits[payload].add(r['split'])
        check(len(texts)==len(set(texts)),'within_dataset_duplicates',dataset)
        if dataset=='intent_classifier':
            for split in ['dev','test']:check(Counter(r['gold_intent'] for r in rows if r['split']==split)=={'policy_question':10,'leave_request':10,'out_of_scope':10},'intent_balance',split)
        if dataset=='shared_qa':
            for split in ['dev','test']:check(Counter(r['answerability'] for r in rows if r['split']==split)=={'answerable':20,'partially_answerable':5,'unanswerable':5},'qa_balance',split)
    for label,groups in [('family_leakage',global_groups),('parent_leakage',global_parents),('text_leakage',text_splits)]:
        for key,splits in groups.items():check(len(splits)==1,label,key)
    id_split={r['id']:r['split'] for rows in rows_by_dataset.values() for r in rows}
    for rows in rows_by_dataset.values():
        for r in rows:
            for parent in r['parent_ids']:
                if parent in id_split:check(id_split[parent]==r['split'],'internal_parent_split',r['id'])
    review=read('data/review/sample_20_percent.json')
    check(len(review)==48,'review_count','48/240')
    source=(ROOT/AI['source_artifact']).read_bytes()
    check(hashlib.sha256(source).hexdigest()==AI['source_sha256'],'ai_review_source_integrity',AI['source_artifact'])
    reported_ids=re.findall(r'^### `([^`]+)`',source.decode(),re.M)
    check(len(reported_ids)==48 and set(reported_ids)==set(AI['full_review_case_ids']),'ai_review_imported_ids','source report')
    check(set(AI['full_review_case_ids'])=={r['case_id'] for r in review},'ai_review_sample_scope','48 full cases')
    check(len(AI['targeted_review_case_ids'])==10 and set(AI['targeted_review_case_ids'])=={r['id'] for r in rows_by_dataset['shared_qa'] if r['answerability']=='partially_answerable'},'ai_targeted_scope','10 partial annotations')
    check(AI['human_review']=={'status':'not_performed','reviewer':None,'required':False},'no_false_human_attribution','AI review summary')
    for item in review:
        check(item['human_review']==item['record']['human_review'] and item['ai_review']==item['record']['ai_review'],'review_metadata_fidelity',item['case_id'])
    for dataset,rows in rows_by_dataset.items():
        selected=[r for r in review if r['dataset']==dataset]
        check(len(selected)==12 and Counter(r['split'] for r in selected)=={'dev':6,'test':6},'review_stratification',dataset)
        countries={r['record']['country'] for r in selected}
        check({'UA','PL','DE'}<=countries,'review_countries',dataset)
        for item in selected:check(item['record'] in rows,'review_fidelity',item['case_id'])
    report={'status':'passed' if not ERRORS else 'failed','scope':'data quality only; not component performance or human review',
            'checks':dict(CHECKS),'errors':ERRORS,'data_version':'nordlight-data-v1.1',
            'human_review':{'status':'not_performed','reviewer':None,'required':False},
            'ai_review':{'reviewer':'ChatGPT','full_review_count':48,'targeted_partial_count':10,'source':'data/review/ai_review_results.json'},'records':{k:len(v) for k,v in rows_by_dataset.items()},
            'review_records':len(review),'limitations':['AI may miss errors. Auxiliary AI-review and automatic checks do not guarantee gold correctness; no human review was performed.',
                'Family/parent grouping and exact normalized duplicate checks do not prove absence of all semantic paraphrases.',
                'Leave arithmetic assertions validate fixture gold only; no system component was executed.']}
    target=ROOT/'data/validation/report.json';target.parent.mkdir(parents=True,exist_ok=True);target.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
    if ERRORS:raise SystemExit(1)

if __name__=='__main__':run()
