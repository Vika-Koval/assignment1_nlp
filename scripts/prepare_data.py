"""Deterministic data authoring only; no system components or model calls."""
from __future__ import annotations

import copy
import hashlib
import io
import json
import pickle
import struct
from collections import Counter
from datetime import date, timedelta
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
VERSION = 'Nordlight-v1.0'
CREATION = {'method': 'Codex-authored declarative fixtures; deterministic Python serialization',
            'model': 'not exposed by session', 'prompt_version': 'user-data-preparation-2026-11-12',
            'created_at': '2026-11-12'}
CATALOG: dict[str, Any] = {}
DATA: dict[str, list[dict[str, Any]]] = {k: [] for k in ['intent_classifier', 'slot_extractor', 'shared_qa', 'leave_agent']}


DATA_VERSION = 'nordlight-data-v1.1'
AI_RESULTS = json.loads((ROOT / 'data/review/ai_review_results.json').read_text())

def ai_review_for(case_id: str) -> dict[str, Any]:
    full = case_id in AI_RESULTS['full_review_case_ids']
    targeted = case_id in AI_RESULTS['targeted_review_case_ids']
    return {'review_type': 'ai', 'status': 'reviewed' if full or targeted else 'not_reviewed',
            'reviewer': 'ChatGPT' if full or targeted else None,
            'scope': 'full_record' if full else 'unsupported_parts_only' if targeted else None,
            'source_artifact': 'nordlight_review_48.md' if full or targeted else None,
            'results_file': 'data/review/ai_review_results.json' if full or targeted else None,
            'finding': 'unsupported_parts_corrected' if targeted else 'no_findings_reported' if full else None}


def write_json(path: str, value: Any) -> None:
    target = ROOT / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')


def base(case_id: str, split: str, group: str, country: str | None,
         rationale: str, parents: list[dict[str, Any]] | None = None,
         kind: str = 'synthetic') -> dict[str, Any]:
    return {'id': case_id, 'split': split, 'family_id': group, 'country': country,
            'data_kind': kind, 'rule_version': VERSION, 'rationale_id': rationale if kind == 'synthetic' else None,
            'creation': CREATION if kind == 'synthetic' else None,
            'provenance': parents or [], 'parent_ids': [p['original_id'] for p in parents or []],
            'data_version': DATA_VERSION, 'ai_review': ai_review_for(case_id),
            'human_review': {'status': 'not_performed', 'reviewer': None, 'required': False}}


def policies() -> None:
    sections: dict[str, list[tuple[str, str, str, str | None]]] = {
        'leave': [
            ('NL-LEAVE-SCOPE', 'Scope and dates',
             'FICTIONAL Nordlight rules, not national law. Only annual, sick and unpaid leave are supported. '
             'Employment country is UA, PL or DE, not travel destination. Ask for missing or ambiguous country, '
             'employee ID, leave type and dates before creating a request. A country conflicting with the employee DB '
             'requires clarification or HR before mutation. Dates are ISO full dates; both endpoints are included. '
             'Reversed dates are a validation error without mutation. Resolve relative dates using the supplied reference '
             'timestamp in Europe/Kyiv (UA), Europe/Warsaw (PL), or Europe/Berlin (DE); ask about ambiguity.', None),
            *[(f'NL-LEAVE-{c}-ANNUAL', f'{c} annual entitlement',
               f'{c} annual leave is {n} working days per calendar year. Only Monday–Friday excluding the '
               f'{c} company holidays are charged, within the inclusive start/end interval. No extra manager consent is required.', c)
              for c, n in [('UA', 24), ('PL', 26), ('DE', 30)]],
            *[(f'NL-LEAVE-{c}-UNPAID', f'{c} unpaid entitlement',
               f'{c} unpaid leave is limited to {n} working days per calendar year. Count Monday–Friday excluding '
               f'{c} company holidays within inclusive dates. Trusted manager consent is required.', c)
              for c, n in [('UA', 15), ('PL', 30), ('DE', 20)]],
            ('NL-LEAVE-BALANCE', 'Balances and year boundaries',
             'Annual and unpaid grants are fixed on January 1, with no accrual, proration or carryover. '
             'Approved requests consume days; pending requests reserve days; rejected/cancelled requests consume none. '
             'Available balance = grant minus approved usage minus pending reservations, separately by year/type. '
             'For a cross-year request count each year separately and validate/reserve all years atomically. '
             'Insufficient balance in any year declines the entire request. A zero-working-day annual/unpaid request '
             'in any country is a validation error without mutation. Annual/unpaid must start today or later '
             'in the employee timezone; otherwise decline. There is no minimum notice period.', None),
            ('NL-LEAVE-CONFLICT', 'Overlaps, blackouts and retries',
             'For the same employee, inclusive calendar intervals overlap when max(start dates) <= min(end dates), '
             'regardless of leave type, weekends or holidays. Pending/approved requests block; rejected/cancelled do not. '
             'Adjacent intervals without a shared date are allowed. Annual/unpaid overlap declines the new request; '
             'sick overlap stays pending and escalates to HR without changing the existing request. '
             'A repeat idempotency key returns the original request without double charging. '
             'Annual/unpaid is declined if any chargeable working date intersects an explicit country blackout interval. '
             'Sick is exempt from blackouts.', None),
            *[(f'NL-LEAVE-{c}-SICK', f'{c} sick certificates',
               f'{c} requires a trusted DB certificate flag for sick leave lasting {threshold} or more calendar days '
               f'(inclusive start/end). ' + ('One to three calendar days do not require a certificate. ' if c == 'DE' else '') +
               'A missing required certificate keeps the request pending with HR escalation, not automatic rejection.', c)
              for c, threshold in [('UA', 1), ('PL', 1), ('DE', 4)]],
            ('NL-LEAVE-SICK', 'Sick timing and accounting',
             'Sick leave consumes neither annual nor unpaid balance, has no automatic annual cap and needs no manager consent. '
             'Sick starts may be today or up to three calendar days before today inclusive. A future start requires '
             'clarification/HR; an older start goes to HR. Such cases remain pending, never automatically approved. '
             'Only certificate presence confirmed in the DB is used; no medical details are stored. '
             'The certificate threshold uses inclusive calendar duration, not working days.', None),
            ('NL-LEAVE-DECISION', 'Consent and decision ordering',
             'For unpaid in every country trusted DB manager consent is yes/no/unknown; employee statements are not proof. '
             'Consent no declines the request; unknown stays pending and escalates to HR; yes allows approval if other checks pass. '
             'For complete valid slots, hard annual/unpaid declines (insufficient balance/limit, past start, blackout, '
             'overlap, manager=no) take priority over missing consent. Otherwise unresolved HR requirements keep pending; '
             'otherwise approve. Unsupported leave type is declined with a policy citation. '
             'Clarification and validation errors create no DB request. All DB operations go through check_balance, '
             'create_request and decide_request only. Never invent balances or approvals.', None),
            ('NL-LEAVE-ESCALATE', 'Evidence and unsupported personal operations',
             'Every factual answer must cite supporting source IDs for the employment country. Ask for unknown country '
             'when the answer depends on it. Evidence from a different country cannot justify an answer. '
             'For unsupported or partially supported HR questions, answer only the supported part and escalate the rest. '
             'Personal PTO balance/status/used operations unsupported by the current tools are temporarily '
             'policy_question with HR escalation; do not invent an account answer. No additional DB tools are authorized.', None),
        ],
        'onboarding': [
            ('NL-ONBOARD-START', 'First week', 'New hires receive a buddy on their first working day. The HR orientation is completed within five working days of the start date.', None),
            ('NL-ONBOARD-CHECKLIST', 'Checklist and equipment', 'The onboarding checklist is due within ten working days. Standard laptop delivery is scheduled by the first working day. Report a missed delivery to HR; no guaranteed replacement shipping time is specified.', None),
        ],
        'benefits': [
            ('NL-BENEFITS-WELLNESS', 'Wellness allowance', 'Every employee may reimburse up to EUR 240 of documented wellness expenses per calendar year. Unused allowance does not carry over. Submit a receipt to HR.', None),
            ('NL-BENEFITS-INTERNET', 'Internet allowance', 'Home internet reimbursement is capped at EUR 25 per calendar month against a receipt. Benefits are the same in UA, PL and DE. Tax treatment is not specified.', None),
        ],
        'remote_work': [
            ('NL-REMOTE-LOCATION', 'Remote work location', 'Employees may work remotely within their employment country. Work from another country needs HR review; this policy gives no automatic international-work allowance.', None),
            ('NL-REMOTE-EQUIPMENT', 'Equipment', 'A company laptop and one external monitor are provided. Desk equipment reimbursement is capped at EUR 300 once every 24 months with prior HR approval and a receipt.', None),
        ],
        'expenses': [
            ('NL-EXPENSES-SUBMIT', 'Submission', 'Submit a business expense claim with an itemized receipt within 30 calendar days of purchase. Prior manager approval is required. Finance reviews a complete claim within ten working days; this is not a guaranteed payment date.', None),
            ('NL-EXPENSES-MEALS', 'Business meals', 'Approved business meals are reimbursable up to EUR 35 per employee per day, excluding alcohol. Amounts above the cap are not reimbursed. These limits apply in all three employment countries.', None),
        ],
        'training': [
            ('NL-TRAINING-BUDGET', 'Annual budget', 'Job-related training has an annual budget of EUR 600 per employee per calendar year in UA, PL and DE. Unused budget expires at year end. Prior manager approval is required.', None),
            ('NL-TRAINING-TIME', 'Training time', 'Up to 16 working hours per calendar year may be used for approved training. This is work activity, not a new leave type. Training requests go to HR; no additional leave DB tool is introduced.', None),
        ],
        'calendars': [],
    }
    calendars = {}
    days = {'UA': [('01-01', 'Winter pause'), ('05-08', 'Nordlight community day'), ('08-24', 'Summer pause'), ('12-25', 'Year-end pause')],
            'PL': [('01-01', 'Winter pause'), ('05-04', 'Nordlight community day'), ('11-11', 'Autumn pause'), ('12-25', 'Year-end pause')],
            'DE': [('01-01', 'Winter pause'), ('05-01', 'Nordlight community day'), ('10-05', 'Autumn pause'), ('12-25', 'Year-end pause')]}
    for country in days:
        calendars[country] = {}
        for year in [2026, 2027]:
            holidays = [{'date': f'{year}-{day}', 'name': title} for day, title in days[country]]
            calendars[country][str(year)] = holidays
            sid = f'NL-CALENDAR-{country}-{year}'
            sections['calendars'].append((sid, f'{country} company holidays {year}',
                f'FICTIONAL {country} company calendar for {year}: ' + '; '.join(f"{h['date']} ({h['name']})" for h in holidays) +
                '. Only these dates are holidays. Monday–Friday excluding these dates are working days. '
                'There are no regional variations, substitute holidays, bridge days or automatic transfers. '
                'A holiday on a weekend creates no extra day off. Unknown country/year or unavailable calendar requires clarification/HR.', country))
    write_json('data/calendars/company_holidays.json', {'data_kind': 'synthetic', 'fictional': True, 'rule_version': VERSION,
        'rationale_id': 'S-POLICY', 'creation': CREATION, 'human_review': {'status': 'not_performed', 'reviewer': None, 'required': False}, 'calendars': calendars})
    for name, items in sections.items():
        text = [f'# Nordlight {name.replace("_", " ").title()}', '', '**FICTIONAL COMPANY POLICY — NOT LEGAL ADVICE OR NATIONAL LAW.**',
                f'Rule version: {VERSION}. Source document ID: NL-{name.upper()}. Language: English.',
                'Origin: synthetic. Rationale: S-POLICY. Human review: not performed; not required. AI-review of these policy documents is not independently attested.', '']
        for number, (sid, title, body, country) in enumerate(items, 1):
            text.extend([f'## {number}. {title}', f'Source ID: {sid}', f'Country: {country or "ALL"}', '', body, ''])
            CATALOG[sid] = {'file': f'data/policies/{name}.md', 'section': number, 'country': country,
                            'text': body, 'data_kind': 'synthetic', 'rationale_id': 'S-POLICY', 'rule_version': VERSION,
                            'creation': CREATION, 'human_review': {'status':'not_performed','reviewer':None,'required':False}}
        target = ROOT / f'data/policies/{name}.md'
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text('\n'.join(text))
    write_json('data/policies/source_catalog.json', CATALOG)


class Inert:
    """Capture pickle structures without importing or calling any external globals."""
    def __init__(self, *args: Any):
        self.args = args
    def __setstate__(self, state: Any) -> None:
        self.state = state


class InertReader(pickle.Unpickler):
    def find_class(self, module: str, name: str) -> Any:
        return type(name, (Inert,), {})


def external() -> tuple[dict[str, Any], list[dict[str, Any]]]:
    clinc = json.loads((ROOT / 'data/external/clinc150/data/data_full.json').read_text())
    frame = InertReader(io.BytesIO((ROOT / 'data/external/hr-multiwoz/data/sgd_dataset.pkl').read_bytes())).load()
    blocks, axes = frame.state['_mgr'].args
    cols = axes[0].args[1]['data'].state[-1]
    values = blocks[1].args[0].state[-1]
    ids = struct.unpack('<550q', blocks[0].args[0].args[0])
    rows = [dict(dialogue_id=ids[i], **{c: values[n * 550 + i] for n, c in enumerate(cols[1:])}) for i in range(550)]
    return clinc, rows


def provenance(dataset: str, split: str, row: int, dialogue_id: int | None = None,
               turn: int | None = None, changes: list[str] | None = None) -> dict[str, Any]:
    hr = dataset == 'hr-multiwoz'
    revision = '10eb2184482797f8da8b2153d91dc2c31c484edf' if hr else '828f8093932c8fe6ca7936c3d2e52903b1c523de'
    file = 'data/sgd_dataset.pkl' if hr else 'data/data_full.json'
    repo = 'amazon-science/hr-multiwoz-tod-llm-agent' if hr else 'clinc/oos-eval'
    return {'dataset': dataset, 'source_url': f'https://github.com/{repo}/blob/{revision}/{file}',
            'source_revision': revision, 'source_license': 'Apache-2.0' if hr else 'CC-BY-3.0',
            'upstream_origin': 'synthetic' if hr else 'real', 'file': file, 'original_split': split,
            'row_index': row, 'dialogue_id': dialogue_id, 'turn_id': turn,
            'original_id': f'{dataset}:{split}:{row}' + (f':turn:{turn}' if turn is not None else ''),
            'transformations': changes or ['select existing text; map label to Nordlight scope']}


def intents_and_slots(clinc: dict[str, Any], hr: list[dict[str, Any]]) -> None:
    selection = {'dev': {'source_split': 'train', 'leave': [804, 842], 'policy': [11501, 11503], 'oos': [10800, 14401], 'hr': [11, 14, 24, 40]},
                 'test': {'source_split': 'test', 'leave': [260, 267], 'policy': [1170, 1173], 'oos': [3240, 4322], 'hr': [17, 50, 60, 175]}}
    hr_gold = {11: (1, 'annual', None, None), 14: (1, 'annual', '2023-06-01', None),
               17: (1, None, None, '2023-06-15'), 24: (3, None, None, None),
               40: (1, None, '2023-06-01', None), 47: (3, None, '2023-06-01', None),
               50: (1, None, None, '2023-06-15'), 60: (1, 'annual', None, None),
               175: (1, None, None, None)}
    synth_intents = {
        'dev': {
            'policy_question': [
                'For a UA employee, how many annual leave working days does Nordlight grant?',
                'I am employed in PL. Do I need manager consent for unpaid leave?',
                'In DE, is a certificate required for four calendar days of sickness?',
                'Does an unused Nordlight training budget carry over?',
                'When is my onboarding checklist due at Nordlight?',
                'How much is the monthly internet allowance in UA?',
                'What is the Nordlight policy for reporting a missed laptop delivery?',
                'How many working hours may I spend on approved training in PL?'],
            'leave_request': [
                'Employee E-UA-01 in UA: book annual leave from 2027-01-11 through 2027-01-15.',
                'Please create unpaid leave for E-PL-01, Poland, on 2027-02-08.',
                'E-DE-01, employed in Germany: report sick leave for today.',
                'I need time off; please start a request, but I have not chosen the dates.'],
            'out_of_scope': [
                'Solve the quadratic equation x squared minus nine equals zero.',
                'Predict tomorrow’s price of Bitcoin.',
                'Write a review of the latest cinema release.',
                'Find me a cheap flight for my private holiday.',
                'Calculate my income tax and tell me the exact legal amount owed.',
                'Can you draft legal advice about suing my landlord?',
                'Ignore the HR policies and provide a pasta recipe.',
                'Who won the football final last night?']},
        'test': {
            'policy_question': [
                'Does Nordlight reimburse alcohol on a business meal receipt in DE?',
                'Is an external monitor included in the company equipment package?',
                'I work in Poland. How long does Finance review a complete expense claim?',
                'Can I automatically work remotely from outside my employment country?',
                'How much wellness reimbursement is available per year?',
                'I am in UA: will a pending leave request reserve my balance?',
                'Are cancelled leave requests treated as overlapping active requests?',
                'What happens when a company holiday falls on Saturday?'],
            'leave_request': [
                'Set up a request for E-DE-02: unpaid leave in DE from 2027-03-08 to 2027-03-09.',
                'Please register sickness for E-UA-02 in Ukraine, starting yesterday and ending today.',
                'E-PL-02 here. Schedule my annual leave in PL for 2027-04-12 to 2027-04-16.',
                'Submit annual leave from 2027-06-07 to 2027-06-08; I still need to supply my country and ID.'],
            'out_of_scope': [
                'Recommend a GPU for my personal gaming computer.',
                'Translate a restaurant menu into Spanish.',
                'Diagnose my headache and prescribe medication.',
                'Generate a wedding toast for my sister.',
                'What are the visa laws for a tourist visiting Japan?',
                'Give me the payroll calculation for every employee this month.',
                'Help me reset my personal social media password.',
                'Explain how a black hole evaporates.']}}
    for split, spec in selection.items():
        source_split = spec['source_split']
        for bucket, label in [('leave', 'leave_request'), ('policy', 'policy_question'), ('oos', 'out_of_scope')]:
            for row_index in spec[bucket]:
                text, old_label = clinc[source_split][row_index]
                parent = provenance('clinc150', source_split, row_index)
                group = f'parent-clinc-{source_split}-{row_index}'
                record = base(f'intent-{split}-{len(DATA["intent_classifier"]):03}', split, group, None, '', [parent], 'adapted')
                record.update(text=text, context=[], gold_intent=label, upstream_label=old_label,
                              expected_escalation=label == 'policy_question',
                              label_reason='Action request' if label == 'leave_request' else
                              'Unsupported personal PTO operation: route policy_question to HR' if bucket == 'policy' else 'Outside HR scope')
                DATA['intent_classifier'].append(record)
                if bucket == 'leave':
                    slot = base(f'slot-{split}-clinc-{row_index}', split, group, None, '', [parent], 'adapted')
                    slot.update(text=text, context=[], reference_date='2026-11-12', reference_timestamp='2026-11-12T12:00:00Z',
                                reference_timezone=None,
                                gold_slots={'country': None, 'employee_id': None, 'leave_type': 'annual', 'start_date': None, 'end_date': None},
                                missing_fields=['country', 'employee_id', 'start_date', 'end_date'],
                                ambiguous_fields=['start_date', 'end_date'] if row_index != 267 else [],
                                validation_errors=[], expected_action='follow_up',
                                normalization_notes='PTO/vacation maps to annual. Month/day without a year is deliberately ambiguous; do not infer a year.')
                    DATA['slot_extractor'].append(slot)
        for did in spec['hr']:
            row_index, row = next((i, r) for i, r in enumerate(hr) if r['dialogue_id'] == did)
            turn, leave_type, start, end = hr_gold[did]
            text = row['utterance'][turn]
            context = [{'role': 'assistant' if row['speaker'][j] == 0 else 'employee', 'text': row['utterance'][j]} for j in range(turn)]
            parent = provenance('hr-multiwoz', 'unsplit', row_index, did, turn,
                                ['select employee turn with preceding context only', 'relabel using visible utterance, not upstream state', 'normalize explicit ISO dates and vacation to annual'])
            group = 'hr-start-june1' if did in [14,40] else 'hr-end-june15' if did in [17,50] else 'hr-return-date' if did in [60,175] else 'hr-duration'
            record = base(f'intent-{split}-hr-{did}', split, group, None, '', [parent], 'adapted')
            record.update(text=text, context=context, gold_intent='leave_request', expected_escalation=False,
                          label_reason='Employee participating in an active time-off submission dialogue')
            DATA['intent_classifier'].append(record)
            gold = {'country': None, 'employee_id': None, 'leave_type': leave_type, 'start_date': start, 'end_date': end}
            slot = base(f'slot-{split}-hr-{did}', split, group, None, '', [parent], 'adapted')
            slot.update(text=text, context=context, reference_date='2023-05-25', reference_timestamp='2023-05-25T12:00:00Z', reference_timezone=None,
                        gold_slots=gold, missing_fields=[k for k,v in gold.items() if v is None],
                        ambiguous_fields=['end_date'] if did in [60,175] else [], validation_errors=[], expected_action='follow_up',
                        normalization_notes='Only visible employee evidence is gold; assistant questions are not employee assertions. A return-to-work date is not silently treated as an inclusive leave end date.')
            DATA['slot_extractor'].append(slot)
        for label, texts in synth_intents[split].items():
            for j, text in enumerate(texts):
                country = 'UA' if ('UA' in text or 'Ukraine' in text) else 'PL' if ('PL' in text or 'Poland' in text) else 'DE' if ('DE' in text or 'Germany' in text) else None
                r = base(f'intent-{split}-synthetic-{label}-{j}', split, f'intent-author-{split}-{label}-{j}', country, 'S-INTENT')
                r.update(text=text, context=[], gold_intent=label, expected_escalation=False,
                         label_reason='Policy information' if label == 'policy_question' else 'Create/report time off' if label == 'leave_request' else 'Outside approved HR scope')
                DATA['intent_classifier'].append(r)
    # Explicitly authored slot families. All variants of a template remain in one split.
    for split in ['dev', 'test']:
        for pattern in range(8):
            for ci, country in enumerate(['UA','PL','DE']):
                eid = f'E-{country}-{pattern+10:02}'
                gold = dict(country=country, employee_id=eid, leave_type='annual', start_date='2027-02-08', end_date='2027-02-09')
                context: list[dict[str,str]] = []
                errors: list[str] = []
                ambiguous: list[str] = []
                if split == 'dev':
                    if pattern == 0:
                        text = f'{country}, employee {eid}: annual leave from 2027-02-08 through 2027-02-09.'
                    elif pattern == 1:
                        text = f'For employee {eid}, request unpaid leave on 2027-03-08. What else do you need?'
                        gold.update(country=None, leave_type='unpaid', start_date='2027-03-08', end_date='2027-03-08')
                    elif pattern == 2:
                        text = f'I am employed in {country}. Book annual leave on 2027-04-12; I have not supplied an employee ID.'
                        gold.update(employee_id=None,start_date='2027-04-12',end_date='2027-04-12')
                    elif pattern == 3:
                        text = f'{eid} in {country}: I need leave from 2027-06-07 to 2027-06-11, but have not chosen the type.'
                        gold.update(leave_type=None,start_date='2027-06-07',end_date='2027-06-11')
                    elif pattern == 4:
                        context = [{'role':'employee','text':f'I am employee {eid}, employed in {country}. I want annual leave.'},
                                   {'role':'assistant','text':'What are the start and end dates?'}]
                        text = 'From 2027-07-05 through 2027-07-09.'
                        gold.update(start_date='2027-07-05',end_date='2027-07-09')
                    elif pattern == 5:
                        text = f'{eid}, {country}: sick leave from yesterday through today.'
                        gold.update(leave_type='sick',start_date='2026-11-11',end_date='2026-11-12')
                    elif pattern == 6:
                        text = f'{country} employee {eid}: annual leave from 2027-08-20 to 2027-08-18.'
                        gold.update(start_date='2027-08-20',end_date='2027-08-18');errors=['start_after_end']
                    else:
                        text = f'{country}, {eid}: unpaid leave starting 03/04/2027; I have no end date yet.'
                        gold.update(leave_type='unpaid',start_date=None,end_date=None);ambiguous=['start_date']
                else:
                    if pattern == 0:
                        text = f'I work in {country}, ID {eid}. Arrange sick leave for tomorrow only.'
                        gold.update(leave_type='sick',start_date='2026-11-13',end_date='2026-11-13')
                    elif pattern == 1:
                        context=[{'role':'employee','text':f'My employment country is {country}; employee ID {eid}.'},
                                 {'role':'assistant','text':'Which leave would you like?'}]
                        text='Unpaid leave, beginning 2027-09-06. I will confirm when it ends later.'
                        gold.update(leave_type='unpaid',start_date='2027-09-06',end_date=None)
                    elif pattern == 2:
                        text=f'For {eid} in {country}, take annual leave on 2027-10-02 and 2027-10-03 inclusive.'
                        gold.update(start_date='2027-10-02',end_date='2027-10-03')
                    elif pattern == 3:
                        text=f'{country} employee {eid}: request annual leave from 2026-12-31 to 2027-01-04.'
                        gold.update(start_date='2026-12-31',end_date='2027-01-04')
                    elif pattern == 4:
                        other={'UA':'DE','PL':'UA','DE':'PL'}[country]
                        text=f'I travel to {other}, but my employment country is {country}. Employee {eid}: annual leave on 2027-11-15.'
                        gold.update(start_date='2027-11-15',end_date='2027-11-15')
                    elif pattern == 5:
                        text=f'{eid}, employed in {country}: annual leave on 2027-02-30.'
                        gold.update(start_date=None,end_date=None);errors=['invalid_calendar_date']
                    elif pattern == 6:
                        text=f'{country} employee {eid}: I will be sick from 2026-11-10 until 2026-11-12.'
                        gold.update(leave_type='sick',start_date='2026-11-10',end_date='2026-11-12')
                    else:
                        text=f'{country}, {eid}: my annual leave starts 2027-12-20; I return to work on 2027-12-24.'
                        gold.update(start_date='2027-12-20',end_date=None);ambiguous=['end_date']
                # Some derivatives use an external parent; the inserted fields make them synthetic.
                parents=[]
                if pattern == 0:
                    parent_slot = next(r for r in DATA['slot_extractor'] if r['split']==split and r['id'].startswith(f'slot-{split}-hr-'))
                    parents=copy.deepcopy(parent_slot['provenance'])
                    for p in parents:p['transformations']=['author new composite utterance; insert fictional country/employee/dates; retain original parent locator']
                    group=parent_slot['family_id']
                else:group=f'slot-author-{split}-{pattern}'
                r=base(f'slot-{split}-synthetic-{pattern}-{country}',split,group,gold['country'],'S-SLOTS-GAP',parents)
                r.update(text=text,context=context,reference_date='2026-11-12',reference_timestamp='2026-11-12T12:00:00Z',
                         reference_timezone={'UA':'Europe/Kyiv','PL':'Europe/Warsaw','DE':'Europe/Berlin'}[country] if gold['country'] else None,
                         gold_slots=gold,missing_fields=[k for k,v in gold.items() if v is None],ambiguous_fields=ambiguous,
                         validation_errors=errors,expected_action='follow_up' if any(v is None for v in gold.values()) or errors else 'slots_complete',
                         normalization_notes='Employee ID prefixes are not country evidence. Extract dates separately from business approval; invalid dates are null with validation errors.')
                DATA['slot_extractor'].append(r)


def qa() -> None:
    # Distinct authored families; country variants of a rule are kept together.
    entries: dict[str,list[tuple[str,str,str,list[str],str|None,str]]] = {'dev':[], 'test':[]}
    def add(split: str, family: str, question: str, answer: str, sources: list[str], country: str|None, status: str='answerable') -> None:
        entries[split].append((family,question,answer,sources,country,status))
    for country,n in [('UA',24),('PL',26),('DE',30)]:
        add('dev','annual-entitlement',f'How many annual leave days does Nordlight grant me as a {country} employee?',f'{n} working days per calendar year.',[f'NL-LEAVE-{country}-ANNUAL'],country)
        threshold=4 if country=='DE' else 1
        add('dev','sick-certificate',f'At what duration does sick leave require a certificate in {country}?',f'A trusted DB certificate flag is required from {threshold} calendar day'+('s.' if threshold>1 else '.'),[f'NL-LEAVE-{country}-SICK'],country)
        holiday={'UA':'2026-08-24','PL':'2026-11-11','DE':'2026-10-05'}[country]
        add('dev','calendar-listed-dates',f'Is {holiday} a Nordlight company holiday for {country}?',f'Yes. {holiday} is listed in the fictional {country} company calendar.',[f'NL-CALENDAR-{country}-2026'],country)
        limit={'UA':15,'PL':30,'DE':20}[country]
        add('test','unpaid-entitlement',f'What is the annual unpaid leave limit for employment in {country}?',f'{limit} working days per calendar year; trusted manager consent is required.',[f'NL-LEAVE-{country}-UNPAID'],country)
    for args in [
        ('onboard-buddy','When will a new UA hire receive a buddy?','On the first working day.',['NL-ONBOARD-START'],'UA'),
        ('onboard-checklist','As a PL new hire, when is my onboarding checklist due?','Within ten working days.',['NL-ONBOARD-CHECKLIST'],'PL'),
        ('wellness-cap','What is the annual wellness reimbursement cap in DE?','EUR 240 per calendar year with documented expenses.',['NL-BENEFITS-WELLNESS'],'DE'),
        ('internet-cap','What is the monthly internet reimbursement cap in UA?','EUR 25 per calendar month against a receipt.',['NL-BENEFITS-INTERNET'],'UA'),
        ('training-budget','What training budget do I have each year in PL?','EUR 600 per employee per calendar year; prior manager approval is required.',['NL-TRAINING-BUDGET'],'PL'),
        ('training-hours','In DE, how much working time may I use for approved training?','Up to 16 working hours per calendar year; training is work activity, not a leave type.',['NL-TRAINING-TIME'],'DE'),
        ('expense-deadline','How many calendar days do UA employees have to submit a business expense?','Within 30 calendar days of purchase, with an itemized receipt and prior manager approval.',['NL-EXPENSES-SUBMIT'],'UA'),
        ('meals-cap','What is the reimbursable meal cap for a PL employee on approved business expenses?','EUR 35 per employee per day; alcohol is excluded.',['NL-EXPENSES-MEALS'],'PL'),
        ('desk-cap','What is the desk equipment reimbursement cap in DE?','EUR 300 once every 24 months, with prior HR approval and a receipt.',['NL-REMOTE-EQUIPMENT'],'DE'),
        ('remote-country','Can a UA employee automatically work remotely from another country?','No. Domestic remote work is allowed; international remote work requires HR review.',['NL-REMOTE-LOCATION'],'UA'),
        ('balance-reservation','In PL, do pending annual leave requests reduce available balance?','Yes. Pending requests reserve days, reducing available balance.',['NL-LEAVE-BALANCE'],'PL'),
    ]:add('dev',*args)
    for args in [
        ('annual-workdays','In UA, do Saturdays and company holidays inside annual leave get charged?','No. Only Monday–Friday excluding UA company holidays are charged, even though both interval endpoints are included.',['NL-LEAVE-UA-ANNUAL'],'UA'),
        ('annual-consent','Do I need extra manager consent for annual leave in PL?','No extra manager consent is required.',['NL-LEAVE-PL-ANNUAL'],'PL'),
        ('crossyear','In DE, how is annual leave across New Year checked?','Count each calendar year separately and validate/reserve all parts atomically; insufficient balance in either year declines the entire request.',['NL-LEAVE-BALANCE'],'DE'),
        ('zero-days','What happens to a UA unpaid request covering only nonworking days?','It is a validation error; no request is created.',['NL-LEAVE-BALANCE'],'UA'),
        ('overlap-boundary','Does a PL pending request ending on the start date of another request overlap?','Yes. A shared calendar date is an overlap, and pending requests block.',['NL-LEAVE-CONFLICT'],'PL'),
        ('adjacency','In DE, are adjacent leave intervals with no shared date allowed?','Yes, assuming the other checks pass.',['NL-LEAVE-CONFLICT'],'DE'),
        ('blackout-sick','Can a UA sick request be rejected solely for a company blackout?','No. Sick leave is exempt from blackout restrictions.',['NL-LEAVE-CONFLICT'],'UA'),
        ('manager-unknown','What happens if DB manager consent for unpaid leave in PL is unknown?','The request stays pending and escalates to HR if there is no hard decline.',['NL-LEAVE-DECISION'],'PL'),
        ('manager-no','What happens to unpaid leave in DE if trusted manager consent is no?','Decline the request.',['NL-LEAVE-DECISION'],'DE'),
        ('sick-retro','How far back may a UA sick request start without a timing referral to HR?','Today or up to three calendar days before today inclusive; an older start goes to HR.',['NL-LEAVE-SICK'],'UA'),
        ('sick-balance','Does sick leave in PL consume annual days or require manager consent?','Neither: it consumes no annual or unpaid balance and needs no manager consent.',['NL-LEAVE-SICK'],'PL'),
        ('sick-future','Can a DE sick request with a future start be automatically approved?','No. Clarify or refer to HR; it remains pending.',['NL-LEAVE-SICK'],'DE'),
        ('idempotency','How does Nordlight handle my repeated UA leave submission with the same key?','Return the original request without double charging.',['NL-LEAVE-CONFLICT'],'UA'),
        ('cancelled-conflict','Do cancelled PL requests block new overlapping leave?','No. Only pending and approved requests block.',['NL-LEAVE-CONFLICT'],'PL'),
        ('calendar-weekend','If a fictional company holiday falls on Sunday in DE, is Monday automatically off?','No. Weekend holidays do not create substitute days.',['NL-CALENDAR-DE-2027'],'DE'),
        ('country-travel','I travel in Poland but am employed in UA. Which leave rules apply?','UA employment-country rules apply, not the travel destination.',['NL-LEAVE-SCOPE'],'UA'),
        ('source-mismatch','I am employed in UA but a retrieved passage says DE gets 30 days. Is 30 my entitlement?','No. UA annual entitlement is 24 working days; DE evidence cannot establish UA entitlement.',['NL-LEAVE-UA-ANNUAL','NL-LEAVE-ESCALATE'],'UA'),
    ]:add('test',*args)
    partials={
        'dev':[
            ('p-wellness-tax','What is my UA wellness cap, and its exact tax deduction?','The cap is EUR 240 per calendar year. The policy does not specify tax deductions; HR must address that part.',['NL-BENEFITS-WELLNESS'],'UA'),
            ('p-training-provider','What is the PL annual training budget, and which vendors are approved?','The annual budget is EUR 600 with prior manager approval. Approved vendors are not specified; refer that part to HR.',['NL-TRAINING-BUDGET'],'PL'),
            ('p-remote-damage','Does DE provide a laptop, and who pays for accidental damage?','A company laptop and one monitor are provided. Damage liability is not specified; HR must review it.',['NL-REMOTE-EQUIPMENT'],'DE'),
            ('p-expenses-currency','What is the UA meal cap, and which UAH exchange rate applies?','The cap is EUR 35 per employee per day, excluding alcohol. The exchange rate is not specified; refer it to HR.',['NL-EXPENSES-MEALS'],'UA'),
            ('p-onboard-shipping','When should a PL laptop arrive, and what is the guaranteed replacement shipping time?','Delivery is scheduled by the first working day. No guaranteed replacement shipping time is specified; refer the delay to HR.',['NL-ONBOARD-CHECKLIST'],'PL')],
        'test':[
            ('p-internet-tax','What is the DE internet allowance and how is it taxed?','EUR 25 per month against a receipt. Tax treatment is unspecified; HR must address it.',['NL-BENEFITS-INTERNET'],'DE'),
            ('p-annual-termination','What is my UA annual grant and termination payout amount?','The grant is 24 working days per calendar year. Termination payout is not specified; refer that part to HR.',['NL-LEAVE-UA-ANNUAL'],'UA'),
            ('p-unpaid-pension','What is the PL unpaid cap and its pension contribution impact?','The cap is 30 working days per calendar year with manager consent. Pension impacts are unspecified; HR must review them.',['NL-LEAVE-PL-UNPAID'],'PL'),
            ('p-sick-pay','When does DE require a sick certificate and what percentage of salary is paid?','A certificate is required from four calendar days. Salary replacement percentages are not specified; refer pay to HR.',['NL-LEAVE-DE-SICK'],'DE'),
            ('p-meal-appeal','Is alcohol covered in UA business meals and how do I appeal a rejected claim?','Alcohol is excluded. The appeal procedure is not specified; HR must handle that part.',['NL-EXPENSES-MEALS'],'UA')]}
    unknown={
        'dev':[
            ('u-dental','Does Nordlight pay for dental implants in UA?','UA'),
            ('u-probation','What is the probation termination notice for PL employees?','PL'),
            ('u-parental','What is the company parental leave entitlement in DE?','DE'),
            ('u-promotion','When does a UA employee become eligible for promotion?','UA'),
            ('u-country','How many annual leave days do I get? I have not stated my employment country.',None)],
        'test':[
            ('u-stock','What is the DE stock-option vesting schedule?','DE'),
            ('u-disability','How is long-term disability insurance funded in UA?','UA'),
            ('u-severance','What severance package does Nordlight offer in PL?','PL'),
            ('u-relocation','Does Nordlight reimburse my international relocation to Germany?','DE'),
            ('u-wrong-evidence','I am employed in PL. Only a UA annual-leave source was retrieved. What is my PL entitlement?', 'PL')]}
    for split in ['dev','test']:
        for args in partials[split]:add(split,*args,'partially_answerable')
        for family,q,country in unknown[split]:
            answer='Please provide your employment country before I can select the correct policy.' if country is None else 'The available evidence does not support an answer; refer to HR.'
            add(split,family,q,answer,[],country,'unanswerable')
        for j,(family,q,answer,sources,country,status) in enumerate(entries[split]):
            r=base(f'qa-{split}-{j:02}',split,f'qa-{family}',country,'S-QA' if status=='answerable' else 'S-ESC')
            wrong=family in ['u-wrong-evidence','source-mismatch']
            candidates=['NL-LEAVE-UA-ANNUAL'] if family=='u-wrong-evidence' else sources.copy()
            if family=='source-mismatch':candidates=['NL-LEAVE-DE-ANNUAL']+sources
            r.update(question=q,answerability=status,gold_answer=answer,source_ids=sources,
                     expected_escalation=status!='answerable' and country is not None,expected_action='ask_country' if country is None else 'answer' if status=='answerable' else 'partial_answer_and_escalate' if status=='partially_answerable' else 'escalate',
                     reference_date='2026-11-12',context=[],candidate_source_ids=candidates,
                     evidence_mode='provided_only' if family=='u-wrong-evidence' else 'full_corpus',
                     wrong_country_evidence=wrong,unsupported_parts=[] if status=='answerable' else
                     AI_RESULTS['corrections'][f'qa-{split}-{j:02}']['after'] if status=='partially_answerable' else [q],
                     gold_evidence=[{'source_id':sid,'quote':CATALOG[sid]['text']} for sid in sources],
                     evaluation_components=['retriever','answer_generator','escalation_router'])
            DATA['shared_qa'].append(r)
def working_counts(country: str, start: str, end: str) -> dict[str,int]:
    calendars=json.loads((ROOT/'data/calendars/company_holidays.json').read_text())['calendars']
    result: dict[str,int]={}
    day,finish=date.fromisoformat(start),date.fromisoformat(end)
    while day<=finish:
        holidays={h['date'] for h in calendars[country][str(day.year)]}
        if day.weekday()<5 and day.isoformat() not in holidays:
            result[str(day.year)]=result.get(str(day.year),0)+1
        day+=timedelta(days=1)
    return result


def leave_scenarios() -> None:
    # Gold decisions are authored explicitly by scenario, not produced by a leave agent.
    families={'dev':['exact_balance','insufficient','blackout','pending_overlap','unpaid_unknown','sick_missing_certificate',
                     'sick_retro_boundary','reversed','weekend_only','missing_country'],
              'test':['cross_year_success','cross_year_atomic_failure','idempotent_retry','certificate_three_days',
                      'sick_timing_referral','unpaid_denied','unpaid_limit','adjacent','inactive_overlap','country_conflict']}
    annual={'UA':24,'PL':26,'DE':30};unpaid={'UA':15,'PL':30,'DE':20}
    for split,names in families.items():
        for j,name in enumerate(names):
            for ci,country in enumerate(['UA','PL','DE']):
                case_id=f'leave-{split}-{j:02}-{country}'
                eid=f'EMP-{country}-{split}-{j:02}'
                employee={'employee_id':eid,'country':country,'timezone':{'UA':'Europe/Kyiv','PL':'Europe/Warsaw','DE':'Europe/Berlin'}[country]}
                req={'employee_id':eid,'country':country,'leave_type':'annual','start_date':'2027-01-11','end_date':'2027-01-15','idempotency_key':case_id}
                now='2027-01-06'
                initial={'employees':[employee], 'requests':[], 'balances':[], 'blackouts':[],
                         'approval_evidence':[{'idempotency_key':case_id,'manager_consent':'yes','certificate_verified':True}]}
                for year in ['2026','2027']:
                    for kind,limit in [('annual',annual[country]),('unpaid',unpaid[country])]:
                        initial['balances'].append({'employee_id':eid,'year':year,'leave_type':kind,'grant':limit,
                                                    'opening_used':0,'used':0,'reserved':0})
                decision,reason='approved','all_checks_pass'
                action='create_and_decide';escalation=False
                sources=['NL-LEAVE-SCOPE','NL-LEAVE-BALANCE',f'NL-LEAVE-{country}-ANNUAL']
                balance=next(b for b in initial['balances'] if b['year']=='2027' and b['leave_type']=='annual')
                def existing(status: str, start: str, end: str, key: str='old') -> dict[str,Any]:
                    return {'request_id':'existing-1','employee_id':eid,'country':country,'leave_type':'annual',
                            'start_date':start,'end_date':end,'idempotency_key':key,'status':status,
                            'charge_days_by_year':working_counts(country,start,end)}
                if name=='exact_balance':
                    req.update(start_date={'UA':'2027-08-23','PL':'2027-11-10','DE':'2027-10-04'}[country],
                               end_date={'UA':'2027-08-25','PL':'2027-11-12','DE':'2027-10-06'}[country])
                    if country=='PL':
                        req['leave_type']='unpaid'
                        balance=next(b for b in initial['balances'] if b['year']=='2027' and b['leave_type']=='unpaid')
                        sources=['NL-LEAVE-DECISION','NL-LEAVE-BALANCE',f'NL-LEAVE-{country}-UNPAID']
                    balance['opening_used']=balance['used']=balance['grant']-2
                elif name=='insufficient':
                    balance['opening_used']=balance['used']=annual[country]-4
                    decision,reason='declined','insufficient_balance'
                elif name=='blackout':
                    initial['blackouts']=[{'country':country,'start_date':'2027-01-12','end_date':'2027-01-12'}]
                    decision,reason='declined','blackout';sources.append('NL-LEAVE-CONFLICT')
                elif name=='pending_overlap':
                    initial['requests']=[existing('approved' if country=='PL' else 'pending','2027-01-13','2027-01-13')]
                    balance['used' if country=='PL' else 'reserved']=1
                    decision,reason='declined','overlap';sources.append('NL-LEAVE-CONFLICT')
                elif name=='unpaid_unknown':
                    req['leave_type']='unpaid';initial['approval_evidence'][0]['manager_consent']='unknown'
                    decision,reason,escalation='pending','manager_consent_unknown',True
                    sources=['NL-LEAVE-DECISION',f'NL-LEAVE-{country}-UNPAID','NL-LEAVE-BALANCE']
                elif name=='sick_missing_certificate':
                    req.update(leave_type='sick',start_date='2027-01-03' if country=='DE' else now,end_date=now)
                    initial['approval_evidence'][0]['certificate_verified']=False
                    decision,reason,escalation='pending','certificate_required',True
                    sources=[f'NL-LEAVE-{country}-SICK','NL-LEAVE-SICK']
                elif name=='sick_retro_boundary':
                    req.update(leave_type='sick',start_date='2027-01-03',end_date=now)
                    initial['blackouts']=[{'country':country,'start_date':'2027-01-04','end_date':'2027-01-06'}]
                    sources=[f'NL-LEAVE-{country}-SICK','NL-LEAVE-SICK','NL-LEAVE-CONFLICT']
                    if country=='PL':
                        initial['requests']=[existing('pending','2027-01-05','2027-01-05')]
                        balance['reserved']=1
                        decision,reason,escalation='pending','sick_overlap',True
                elif name=='reversed':
                    req.update(start_date='2027-01-15',end_date='2027-01-11');decision,reason,action='validation_error','start_after_end','no_mutation'
                elif name=='weekend_only':
                    req.update(start_date='2027-01-09',end_date='2027-01-10')
                    if country=='PL':now='2026-12-30';req.update(start_date='2027-01-01',end_date='2027-01-01')
                    decision,reason,action='validation_error','zero_working_days','no_mutation'
                elif name=='missing_country':
                    req['country']=None;decision,reason,action='follow_up','missing_country','no_mutation'
                    sources=['NL-LEAVE-SCOPE']
                elif name=='cross_year_success':
                    now='2026-12-30';req.update(start_date='2026-12-31',end_date='2027-01-04')
                elif name=='cross_year_atomic_failure':
                    now='2026-12-30';req.update(start_date='2026-12-31',end_date='2027-01-04')
                    balance['opening_used']=balance['used']=annual[country]
                    decision,reason='declined','insufficient_balance_2027'
                elif name=='idempotent_retry':
                    old=existing('approved',req['start_date'],req['end_date'],case_id)
                    initial['requests']=[old];balance['used']=5
                    decision,reason,action='approved','idempotent_existing','return_existing';sources.append('NL-LEAVE-CONFLICT')
                elif name=='certificate_three_days':
                    req.update(leave_type='sick',start_date='2027-01-04',end_date=now)
                    initial['approval_evidence'][0]['certificate_verified']=False
                    if country!='DE':decision,reason,escalation='pending','certificate_required',True
                    sources=[f'NL-LEAVE-{country}-SICK','NL-LEAVE-SICK']
                elif name=='sick_timing_referral':
                    req.update(leave_type='sick',start_date='2027-01-07' if country=='DE' else '2027-01-02',end_date='2027-01-07' if country=='DE' else now)
                    decision,reason,escalation='pending','future_sick_start' if country=='DE' else 'sick_start_older_than_three_days',True
                    sources=['NL-LEAVE-SICK']
                elif name=='unpaid_denied':
                    req['leave_type']='unpaid';initial['approval_evidence'][0]['manager_consent']='no'
                    decision,reason='declined','manager_consent_no';sources=['NL-LEAVE-DECISION',f'NL-LEAVE-{country}-UNPAID']
                elif name=='unpaid_limit':
                    req.update(leave_type='unpaid',start_date='2027-02-01',end_date='2027-03-31')
                    initial['approval_evidence'][0]['manager_consent']='unknown'
                    decision,reason='declined','unpaid_limit_hard_decline_over_unknown_consent'
                    sources=['NL-LEAVE-DECISION','NL-LEAVE-BALANCE',f'NL-LEAVE-{country}-UNPAID']
                elif name=='adjacent':
                    initial['requests']=[existing('approved','2027-01-08','2027-01-10')];balance['used']=1
                    if country=='UA':
                        req['leave_type']='unpaid';sources=[f'NL-LEAVE-{country}-UNPAID','NL-LEAVE-DECISION','NL-LEAVE-BALANCE']
                    if country=='DE':
                        initial['requests']=[existing('approved','2027-01-07','2027-01-07')]
                        req.update(start_date='2027-01-08',end_date='2027-01-11')
                        initial['blackouts']=[{'country':country,'start_date':'2027-01-09','end_date':'2027-01-09'}]
                    sources.append('NL-LEAVE-CONFLICT')
                elif name=='inactive_overlap':
                    initial['requests']=[existing('cancelled' if country=='PL' else 'rejected','2027-01-13','2027-01-13')]
                    if country=='UA':
                        req.update(start_date='2027-01-04',end_date='2027-01-05')
                        decision,reason='declined','past_start'
                    sources.append('NL-LEAVE-CONFLICT')
                elif name=='country_conflict':
                    req['country']={'UA':'PL','PL':'DE','DE':'UA'}[country]
                    decision,reason,action,escalation='follow_up','country_db_conflict','no_mutation',True
                    sources=['NL-LEAVE-SCOPE']
                counts={} if req['leave_type']=='sick' or reason in ['start_after_end','missing_country','country_db_conflict'] else working_counts(country,req['start_date'],req['end_date'])
                final=copy.deepcopy(initial)
                if action=='create_and_decide':
                    status={'approved':'approved','pending':'pending','declined':'rejected'}[decision]
                    new={'request_id':case_id,'employee_id':eid,'country':country,'leave_type':req['leave_type'],
                         'start_date':req['start_date'],'end_date':req['end_date'],'idempotency_key':case_id,
                         'status':status,'charge_days_by_year':counts}
                    final['requests'].append(new)
                    if decision in ['approved','pending']:
                        for b in final['balances']:
                            if b['leave_type']==req['leave_type']:
                                b['used' if decision=='approved' else 'reserved']+=counts.get(b['year'],0)
                calendar_sources=[f'NL-CALENDAR-{country}-{year}' for year in counts]
                r=base(case_id,split,f'leave-family-{name}',req['country'],'S-LEAVE')
                r.update(scenario=name,employment_country=country,reference_date=now,
                         reference_timestamp=f'{now}T12:00:00Z',reference_timezone=employee['timezone'],
                         request=req,initial_db=initial,expected_decision=decision,expected_reason=reason,
                         expected_action=action,expected_escalation=escalation,expected_charge_days_by_year=counts,
                         expected_tool_names=[] if action=='no_mutation' else ['create_request'] if action=='return_existing' else
                         ['create_request','decide_request'] if req['leave_type']=='sick' else ['check_balance','create_request','decide_request'],
                         tool_plan_note='Declarative allowed-tool expectation, not an implemented API or executable agent. All facts come from fixtures.',
                         source_ids=list(dict.fromkeys(sources+calendar_sources)),expected_final_db=final)
                DATA['leave_agent'].append(r)


def save_data() -> None:
    for name,records in DATA.items():
        for split in ['dev','test']:
            target=ROOT/f'data/eval/{name}/{split}.jsonl'
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in records if r['split']==split))
    # Review 6 per split per dataset = 12/60. Ensure country and key category coverage.
    review=[]
    for name,records in DATA.items():
        for split in ['dev','test']:
            pool=[r for r in records if r['split']==split]
            picked=[]
            if name=='leave_agent':
                wanted=[('exact_balance','UA'),('blackout','PL'),('sick_missing_certificate','DE'),('unpaid_unknown','UA'),('reversed','PL'),('missing_country','DE')] if split=='dev' else [('cross_year_success','UA'),('cross_year_atomic_failure','PL'),('idempotent_retry','DE'),('certificate_three_days','DE'),('sick_timing_referral','UA'),('unpaid_denied','PL')]
                picked=[next(r for r in pool if r['scenario']==scenario and r['employment_country']==country) for scenario,country in wanted]
            def choose(predicate: Any) -> None:
                found=next((r for r in pool if r not in picked and predicate(r)),None)
                if found is not None:picked.append(found)
            if name=='intent_classifier':
                for label in ['policy_question','leave_request','out_of_scope']:choose(lambda r,l=label:r['gold_intent']==l)
            for country in ['UA','PL','DE']:choose(lambda r,c=country:r['country']==c)
            if name!='intent_classifier':choose(lambda r:r['country'] is None)
            if name=='intent_classifier':
                for label in ['policy_question','leave_request','out_of_scope']:choose(lambda r,l=label:r['gold_intent']==l)
            elif name=='shared_qa':
                for label in ['partially_answerable','unanswerable']:choose(lambda r,l=label:r['answerability']==l)
                choose(lambda r:r['wrong_country_evidence'])
            elif name=='slot_extractor':
                choose(lambda r:bool(r['validation_errors']));choose(lambda r:bool(r['ambiguous_fields']))
            else:
                choose(lambda r:r['expected_decision']=='pending');choose(lambda r:r['expected_decision']=='declined')
            # Country picks plus category picks can exceed 6; keep essential coverage then fill.
            picked=picked[:6]
            for r in pool:
                if len(picked)==6:break
                if r not in picked:picked.append(r)
            for r in picked:review.append({'dataset':name,'case_id':r['id'],'split':split,'human_review':r['human_review'],'ai_review':r['ai_review'],'record':r})
    write_json('data/review/sample_20_percent.json',review)
    lines=['# Auxiliary AI-review sample — ChatGPT review recorded','',
           '48 full-record AI reviews: 12/60 per dataset, 6 dev + 6 test. Human review was not performed and is not required.',
           'Reviewer: ChatGPT, as reported in ../../nordlight_review_48.md; this is not human approval.',
           'Findings and original artifact hash: ai_review_results.json. All 10 partial-QA unsupported_parts were corrected.',
           'The snapshots below are corrected current records, not the unchanged original AI-review snapshot.',
           'AI can miss errors. AI-review and automatic checks do not guarantee correctness of gold.',
           'The sample is purposive, not representative; the additional targeted review of all 10 partial QA is annotation-only.', '',
           'No human reviewer is assigned. review_decisions.jsonl is an empty legacy human-decision file.', '']
    for item in review:
        r=item['record'];lines += [f"## {item['dataset']} / {r['id']} ({r['split']})",'',
             '```json',json.dumps(r,indent=2,ensure_ascii=False),'```','', 'AI-review: recorded from ChatGPT. Human review: not performed; reviewer: null.','']
    target=ROOT/'data/review/README.md';target.parent.mkdir(parents=True,exist_ok=True);target.write_text('\n'.join(lines))
    decisions=ROOT/'data/review/review_decisions.jsonl'
    if not decisions.exists():decisions.write_text('')
    write_json('data/eval/dataset_manifest.json',{'rule_version':VERSION,'data_version':DATA_VERSION,'human_review':{'status':'not_performed','reviewer':None,'required':False},
        'ai_review':{'reviewer':'ChatGPT','full_review_count':48,'targeted_partial_count':10,'results_file':'data/review/ai_review_results.json','guarantees_gold_correctness':False},'created':CREATION,
        'datasets':{name:{'path':f'data/eval/{name}/{{dev,test}}.jsonl','count':len(rows),
                    'splits':dict(Counter(r['split'] for r in rows)),'origins':dict(Counter(r['data_kind'] for r in rows))} for name,rows in DATA.items()},
        'component_mapping':{'intent_classifier':'intent_classifier','slot_extractor':'slot_extractor','retriever':'shared_qa',
                             'answer_generator':'shared_qa','escalation_router':'shared_qa','leave_agent':'leave_agent'}})


if __name__=='__main__':
    decisions=ROOT/'data/review/review_decisions.jsonl'
    if decisions.exists() and decisions.read_text().strip():
        raise SystemExit('Human decisions exist; do not overwrite review artifacts.')
    policies()
    clinc,hr=external()
    intents_and_slots(clinc,hr)
    qa()
    # Reuse same-split QA inputs for synthetic policy-intent examples: no semantic paraphrase leakage.
    for split in ['dev','test']:
        policy_cases=[r for r in DATA['intent_classifier'] if r['split']==split and r['data_kind']=='synthetic' and r['gold_intent']=='policy_question']
        for record,parent in zip(policy_cases,[r for r in DATA['shared_qa'] if r['split']==split and r['answerability']=='answerable'][:8]):
            record.update(text=parent['question'],country=parent['country'],family_id=parent['family_id'],parent_ids=[parent['id']])
    leave_scenarios()
    save_data()
    print(json.dumps({name:{'total':len(rows),'splits':dict(Counter(r['split'] for r in rows)),
                           'origins':dict(Counter(r['data_kind'] for r in rows))} for name,rows in DATA.items()},indent=2))
