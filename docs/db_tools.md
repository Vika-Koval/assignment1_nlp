# Fictional Nordlight SQLite tool contract

Only `src/db_tools.py` executes SQL. Three externally callable functions are exposed
through `DBTools.execute(name,args,call_id)`; there is no arbitrary SQL/status/evidence tool.

| Tool | Required arguments | Result / mutation |
|---|---|---|
| check_balance | employee_id,leave_type annual/unpaid,year (string) | grant,used,reserved,available,source_ids; read-only |
| create_request | employee_id,country,leave_type,start_date,end_date,idempotency_key | validates trusted employee/country and input/calendar; stages intent; never approves |
| decide_request | request_id | deterministic decision,reason,per-year charges,rule sources; atomic business request + balance update |

All keys are required; nullable request fields allow safe clarification. Extra arguments
(including approved,manager_consent,certificate_verified) are rejected. Agent additionally
binds tool calls to the exact authorized request, preventing silent date/employee/type
substitution. Dates are full ISO. Reference timestamp is trusted caller context, not a
tool argument the model can override. Source of rules: Nordlight-v1.0, fictional, not law.

Annual/unpaid inclusive intervals charge Monday–Friday excluding employee-country
company holidays. Sick duration/certificate thresholds and all interval overlaps use
inclusive calendar days. Unknown calendars require follow-up without mutation. Balances
are split by year; approved usage and pending reservations both reduce availability.
Hard declines (balance/limit,past start,blackout,annual/unpaid overlap,manager=no) precede
unresolved consent. Sick is exempt from blackouts,never consumes annual/unpaid,requires
trusted certificate by country threshold; overlap/out-of-window dates/missing required
certificate remain pending for HR. Employee statements never change trusted evidence.

Business tables match fixtures: employees,requests,balances,blackouts,approval_evidence.
Internal staging,decision and mutation receipt tables implement the tools and are not
new external capabilities. `create_request` makes internal staging only; `decide_request`
uses BEGIN IMMEDIATE and commits final business status,all-year accounting and receipt
in one transaction. Validation/follow-up writes neither stage nor mutation receipt.
The five-table snapshot retains every business field; internal staging/receipt invariants
are checked separately. Fixture opening_used is historical usage,not reconstructed from
only the recent requests. All initial fixture rows are preserved.

Allowed current transitions: staged intent -> approved/pending/rejected; repeated
idempotency key returns original request/receipt,with no second debit/reservation. A
collision with different request fields is validation_error. Previously decided states
are not arbitrarily rewritten; external HR evidence ingestion/redecision is not added
in this increment. Pending is an HR-review outcome,not implied approval.

A mutating tool call receipt and its mutation share a transaction. Recovery can replay
an identical call_id to retrieve that exact result; collision with different name/args
fails. Raw LLM responses and step state are checkpointed before tools. Prepared tool
calls recovered after a commit use the durable receipt,not another debit. Unknown
network outcomes are never blindly regenerated. SQLite files must be retained for resume.

These are implementation contracts. Passing deterministic tool/fixture tests does not
establish LLM-agent tool selection or decision accuracy; real native API evaluation is
reported separately in docs/eval_report.md.
