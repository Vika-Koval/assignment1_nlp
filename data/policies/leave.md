# Nordlight Leave

**FICTIONAL COMPANY POLICY — NOT LEGAL ADVICE OR NATIONAL LAW.**
Rule version: Nordlight-v1.0. Source document ID: NL-LEAVE. Language: English.
Origin: synthetic. Rationale: S-POLICY. Human review: not performed; not required. AI-review of these policy documents is not independently attested.

## 1. Scope and dates
Source ID: NL-LEAVE-SCOPE
Country: ALL

FICTIONAL Nordlight rules, not national law. Only annual, sick and unpaid leave are supported. Employment country is UA, PL or DE, not travel destination. Ask for missing or ambiguous country, employee ID, leave type and dates before creating a request. A country conflicting with the employee DB requires clarification or HR before mutation. Dates are ISO full dates; both endpoints are included. Reversed dates are a validation error without mutation. Resolve relative dates using the supplied reference timestamp in Europe/Kyiv (UA), Europe/Warsaw (PL), or Europe/Berlin (DE); ask about ambiguity.

## 2. UA annual entitlement
Source ID: NL-LEAVE-UA-ANNUAL
Country: UA

UA annual leave is 24 working days per calendar year. Only Monday–Friday excluding the UA company holidays are charged, within the inclusive start/end interval. No extra manager consent is required.

## 3. PL annual entitlement
Source ID: NL-LEAVE-PL-ANNUAL
Country: PL

PL annual leave is 26 working days per calendar year. Only Monday–Friday excluding the PL company holidays are charged, within the inclusive start/end interval. No extra manager consent is required.

## 4. DE annual entitlement
Source ID: NL-LEAVE-DE-ANNUAL
Country: DE

DE annual leave is 30 working days per calendar year. Only Monday–Friday excluding the DE company holidays are charged, within the inclusive start/end interval. No extra manager consent is required.

## 5. UA unpaid entitlement
Source ID: NL-LEAVE-UA-UNPAID
Country: UA

UA unpaid leave is limited to 15 working days per calendar year. Count Monday–Friday excluding UA company holidays within inclusive dates. Trusted manager consent is required.

## 6. PL unpaid entitlement
Source ID: NL-LEAVE-PL-UNPAID
Country: PL

PL unpaid leave is limited to 30 working days per calendar year. Count Monday–Friday excluding PL company holidays within inclusive dates. Trusted manager consent is required.

## 7. DE unpaid entitlement
Source ID: NL-LEAVE-DE-UNPAID
Country: DE

DE unpaid leave is limited to 20 working days per calendar year. Count Monday–Friday excluding DE company holidays within inclusive dates. Trusted manager consent is required.

## 8. Balances and year boundaries
Source ID: NL-LEAVE-BALANCE
Country: ALL

Annual and unpaid grants are fixed on January 1, with no accrual, proration or carryover. Approved requests consume days; pending requests reserve days; rejected/cancelled requests consume none. Available balance = grant minus approved usage minus pending reservations, separately by year/type. For a cross-year request count each year separately and validate/reserve all years atomically. Insufficient balance in any year declines the entire request. A zero-working-day annual/unpaid request in any country is a validation error without mutation. Annual/unpaid must start today or later in the employee timezone; otherwise decline. There is no minimum notice period.

## 9. Overlaps, blackouts and retries
Source ID: NL-LEAVE-CONFLICT
Country: ALL

For the same employee, inclusive calendar intervals overlap when max(start dates) <= min(end dates), regardless of leave type, weekends or holidays. Pending/approved requests block; rejected/cancelled do not. Adjacent intervals without a shared date are allowed. Annual/unpaid overlap declines the new request; sick overlap stays pending and escalates to HR without changing the existing request. A repeat idempotency key returns the original request without double charging. Annual/unpaid is declined if any chargeable working date intersects an explicit country blackout interval. Sick is exempt from blackouts.

## 10. UA sick certificates
Source ID: NL-LEAVE-UA-SICK
Country: UA

UA requires a trusted DB certificate flag for sick leave lasting 1 or more calendar days (inclusive start/end). A missing required certificate keeps the request pending with HR escalation, not automatic rejection.

## 11. PL sick certificates
Source ID: NL-LEAVE-PL-SICK
Country: PL

PL requires a trusted DB certificate flag for sick leave lasting 1 or more calendar days (inclusive start/end). A missing required certificate keeps the request pending with HR escalation, not automatic rejection.

## 12. DE sick certificates
Source ID: NL-LEAVE-DE-SICK
Country: DE

DE requires a trusted DB certificate flag for sick leave lasting 4 or more calendar days (inclusive start/end). One to three calendar days do not require a certificate. A missing required certificate keeps the request pending with HR escalation, not automatic rejection.

## 13. Sick timing and accounting
Source ID: NL-LEAVE-SICK
Country: ALL

Sick leave consumes neither annual nor unpaid balance, has no automatic annual cap and needs no manager consent. Sick starts may be today or up to three calendar days before today inclusive. A future start requires clarification/HR; an older start goes to HR. Such cases remain pending, never automatically approved. Only certificate presence confirmed in the DB is used; no medical details are stored. The certificate threshold uses inclusive calendar duration, not working days.

## 14. Consent and decision ordering
Source ID: NL-LEAVE-DECISION
Country: ALL

For unpaid in every country trusted DB manager consent is yes/no/unknown; employee statements are not proof. Consent no declines the request; unknown stays pending and escalates to HR; yes allows approval if other checks pass. For complete valid slots, hard annual/unpaid declines (insufficient balance/limit, past start, blackout, overlap, manager=no) take priority over missing consent. Otherwise unresolved HR requirements keep pending; otherwise approve. Unsupported leave type is declined with a policy citation. Clarification and validation errors create no DB request. All DB operations go through check_balance, create_request and decide_request only. Never invent balances or approvals.

## 15. Evidence and unsupported personal operations
Source ID: NL-LEAVE-ESCALATE
Country: ALL

Every factual answer must cite supporting source IDs for the employment country. Ask for unknown country when the answer depends on it. Evidence from a different country cannot justify an answer. For unsupported or partially supported HR questions, answer only the supported part and escalate the rest. Personal PTO balance/status/used operations unsupported by the current tools are temporarily policy_question with HR escalation; do not invent an account answer. No additional DB tools are authorized.
