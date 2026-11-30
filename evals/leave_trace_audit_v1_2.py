"""Evaluator-only workflow multiplicity amendment; immutable v1.1 proposal parser reused."""
from __future__ import annotations
from collections import Counter
import json
from pathlib import Path
from evals.leave_trace_audit_v1_1 import audit_scenario as legacy_scenario
from src.db_tools import DBTools, ROOT


def required_years(request: dict) -> set[str]:
    # Reuse the existing pure calendar calculation; do not open or modify any DB.
    calculator = object.__new__(DBTools)
    calculator.calendars = json.loads((ROOT / 'data/calendars/company_holidays.json').read_text())['calendars']
    counts, _ = calculator.charge(request)
    if counts is None:
        raise ValueError('Cannot establish required balance years with an unknown calendar')
    return set(counts)


def audit_scenario(row: dict, scenario: dict) -> dict:
    result = legacy_scenario(row, scenario)
    proposals = result['proposed']
    expected = Counter(row['expected_tool_names'])
    years = required_years(row['request']) if expected['check_balance'] else set()
    # Names identify required tool types. Each distinct affected year needs its own read.
    expected['check_balance'] = len(years)
    actual = Counter(p['name'] for p in proposals)
    observed_years = Counter()
    for p in proposals:
        if p['name'] == 'check_balance':
            year = (p['arguments'] or {}).get('year')
            observed_years[year] += 1
            if year not in years:
                p['argument_violations'].append('balance_year_not_required')
    extras = {name: count - expected[name] for name, count in actual.items()
              if name != 'check_balance' and count > expected[name]}
    extra_balances = sum(max(0, count - (1 if year in years else 0))
                         for year, count in observed_years.items())
    if extra_balances:
        extras['check_balance'] = extra_balances
    missing = {name: count - actual[name] for name, count in expected.items()
               if name != 'check_balance' and count > actual[name]}
    missing_years = sorted(years - set(observed_years))
    if missing_years:
        missing['check_balance'] = len(missing_years)
    names = [p['name'] for p in proposals]
    dependency = result['dependency_ok']
    if 'decide_request' in names:
        prefix = proposals[:names.index('decide_request')]
        checked = {(p['arguments'] or {}).get('year') for p in prefix
                   if p['name'] == 'check_balance' and not p['argument_violations']}
        dependency = dependency and years <= checked
    terminal = scenario['status'] in ('completed', 'failed', 'blocked')
    violations = sum(bool(p['argument_violations']) for p in proposals)
    workflow = (scenario['status'] == 'completed' and result['final_schema_valid']
                and not extras and not missing and dependency and not violations
                and all(p['status'] == 'executed' for p in proposals)) if terminal else None
    result.update(required_balance_years=sorted(years), missing_balance_years=missing_years,
                  missing_tool_calls=missing, extra_tool_calls=extras, dependency_ok=dependency,
                  argument_violations=violations,
                  all_proposed_arguments_valid=not violations if proposals else None,
                  workflow_compliance=workflow, terminal=terminal)
    return result


def audit_all(rows: list[dict], scenarios: dict) -> dict:
    records = [audit_scenario(row, scenarios[row['id']]) for row in rows if row['id'] in scenarios]
    return {'version': 'leave-trace-audit-v1.2', 'N_planned': len(rows),
            'N_observed': len(records), 'N_terminal': sum(r['terminal'] for r in records),
            'records': records, 'proposed': sum(r['proposed_count'] for r in records),
            'executed': sum(r['executed_count'] for r in records),
            'blocked': sum(r['blocked_count'] for r in records),
            'argument_violating_calls': sum(r['argument_violations'] for r in records),
            'argument_applicable_scenarios': sum(r['argument_check_applicable'] for r in records),
            'no_proposal_scenarios': sum(not r['argument_check_applicable'] for r in records),
            'workflow_compliant': sum(r['workflow_compliance'] is True for r in records),
            'workflow_compliance': sum(r['workflow_compliance'] is True for r in records) / len(rows)
                if all(r['terminal'] for r in records) and len(records) == len(rows) else None,
            'note': 'Distinct required year reads allowed in any order before decision. Duplicate same-year, missing/year/scope/dependency errors retained. Pending workflow=null; no-proposal argument quality is not applicable. Decision/reason/DB remain separate.'}
