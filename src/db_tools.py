"""Fictional Nordlight rules and all SQLite access. Models cannot execute SQL."""
from __future__ import annotations
from collections import Counter
from datetime import date,datetime,timedelta
import json,re,sqlite3
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[1]
TABLES=('employees','requests','balances','blackouts','approval_evidence')
REQUEST_FIELDS=('employee_id','country','leave_type','start_date','end_date','idempotency_key')
GRANTS={'UA':{'annual':24,'unpaid':15},'PL':{'annual':26,'unpaid':30},'DE':{'annual':30,'unpaid':20}}


def error(decision: str,reason: str)->dict:
 return {'decision':decision,'reason':reason,'request_id':None,'charge_days_by_year':{},'source_ids':['NL-LEAVE-SCOPE'],'escalate':decision=='follow_up'}


class DBTools:
 def __init__(self,path: Path,reference_timestamp: str,reference_timezone: str|None=None):
  self.path=Path(path);self.reference=datetime.fromisoformat(reference_timestamp.replace('Z','+00:00'))
  if self.reference.tzinfo is None:raise ValueError('Reference requires timezone offset')
  self.reference_timezone=reference_timezone
  self.calendars=json.loads((ROOT/'data/calendars/company_holidays.json').read_text())['calendars']
  self.fail_after_balance_updates=False  # local transaction fault injection, never a model argument
  self._schema()
 def connect(self):
  db=sqlite3.connect(self.path,timeout=10,isolation_level=None);db.row_factory=sqlite3.Row
  db.execute('PRAGMA foreign_keys=ON');return db
 def _schema(self):
  with self.connect() as db:
   db.executescript('''
CREATE TABLE IF NOT EXISTS employees(employee_id TEXT PRIMARY KEY,country TEXT NOT NULL,timezone TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS balances(employee_id TEXT,year TEXT,leave_type TEXT,grant_days INTEGER NOT NULL,opening_used INTEGER NOT NULL,used INTEGER NOT NULL CHECK(used>=0),reserved INTEGER NOT NULL CHECK(reserved>=0),PRIMARY KEY(employee_id,year,leave_type),FOREIGN KEY(employee_id) REFERENCES employees(employee_id));
CREATE TABLE IF NOT EXISTS requests(request_id TEXT PRIMARY KEY,employee_id TEXT NOT NULL,country TEXT NOT NULL,leave_type TEXT NOT NULL,start_date TEXT NOT NULL,end_date TEXT NOT NULL,idempotency_key TEXT UNIQUE NOT NULL,status TEXT CHECK(status IN ('approved','pending','rejected','cancelled')),charge_days_by_year TEXT NOT NULL,FOREIGN KEY(employee_id) REFERENCES employees(employee_id));
CREATE TABLE IF NOT EXISTS blackouts(country TEXT,start_date TEXT,end_date TEXT);
CREATE TABLE IF NOT EXISTS approval_evidence(idempotency_key TEXT PRIMARY KEY,manager_consent TEXT CHECK(manager_consent IN ('yes','no','unknown')),certificate_verified INTEGER NOT NULL CHECK(certificate_verified IN (0,1)));
CREATE TABLE IF NOT EXISTS staged_requests(idempotency_key TEXT PRIMARY KEY,payload TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS decisions(request_id TEXT PRIMARY KEY,payload TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS mutation_receipts(call_id TEXT PRIMARY KEY,signature TEXT NOT NULL,result TEXT NOT NULL);
''')
 def load_fixture(self,fixture: dict)->None:
  with self.connect() as db:
   db.execute('BEGIN IMMEDIATE')
   try:
    if db.execute('SELECT COUNT(*) FROM employees').fetchone()[0]:raise ValueError('Fixture already initialized')
    for e in fixture['employees']:db.execute('INSERT INTO employees VALUES(?,?,?)',(e['employee_id'],e['country'],e['timezone']))
    for b in fixture['balances']:db.execute('INSERT INTO balances VALUES(?,?,?,?,?,?,?)',tuple(b[k] for k in ['employee_id','year','leave_type','grant','opening_used','used','reserved']))
    for r in fixture['requests']:self._insert_request(db,r)
    for b in fixture['blackouts']:db.execute('INSERT INTO blackouts VALUES(?,?,?)',(b['country'],b['start_date'],b['end_date']))
    for a in fixture['approval_evidence']:db.execute('INSERT INTO approval_evidence VALUES(?,?,?)',(a['idempotency_key'],a['manager_consent'],int(a['certificate_verified'])))
    db.commit()
   except Exception:db.rollback();raise
 def _insert_request(self,db,r):
  db.execute('INSERT INTO requests VALUES(?,?,?,?,?,?,?,?,?)',tuple(r[k] for k in ['request_id','employee_id','country','leave_type','start_date','end_date','idempotency_key','status'])+(json.dumps(r['charge_days_by_year'],sort_keys=True),))
 def snapshot(self)->dict:
  out={}
  with self.connect() as db:
   for table in TABLES:
    rows=[dict(r) for r in db.execute('SELECT * FROM '+table)]
    for row in rows:
     if table=='balances':row['grant']=row.pop('grant_days')
     if table=='requests':row['charge_days_by_year']=json.loads(row['charge_days_by_year'])
     if table=='approval_evidence':row['certificate_verified']=bool(row['certificate_verified'])
    out[table]=rows
  return out
 def internal_pending(self)->int:
  with self.connect() as db:return db.execute('SELECT COUNT(*) FROM staged_requests').fetchone()[0]
 def preflight(self,request:dict)->dict|None:
  for key in REQUEST_FIELDS:
   if not request.get(key):return error('follow_up','missing_'+key)
  if request['country'] not in GRANTS:return error('follow_up','unknown_country')
  try:
   for key in ['start_date','end_date']:
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}',request[key]):raise ValueError()
   start=date.fromisoformat(request['start_date']);end=date.fromisoformat(request['end_date'])
  except (ValueError,TypeError):return error('validation_error','invalid_calendar_date')
  if start>end:return error('validation_error','start_after_end')
  counts,days=self.charge(request)
  if counts is None:return error('follow_up','unknown_calendar')
  if request['leave_type'] in ['annual','unpaid'] and not counts:return error('validation_error','zero_working_days')
  return None
 def charge(self,r):
  start=date.fromisoformat(r['start_date']);end=date.fromisoformat(r['end_date']);counts=Counter();working=[]
  for n in range((end-start).days+1):
   day=start+timedelta(days=n);year=str(day.year)
   if r['country'] not in self.calendars or year not in self.calendars[r['country']]:return None,[]
   if r['leave_type'] in ['annual','unpaid'] and day.weekday()<5 and day.isoformat() not in {h['date'] for h in self.calendars[r['country']][year]}:
    counts[year]+=1;working.append(day.isoformat())
  return dict(counts),working
 def execute(self,name:str,args:dict,call_id:str)->dict:
  fields={'check_balance':{'employee_id','leave_type','year'},'create_request':set(REQUEST_FIELDS),'decide_request':{'request_id'}}
  if name not in fields or set(args)!=fields[name]:raise ValueError('Invalid tool name/arguments')
  if any(v is not None and not isinstance(v,str) for v in args.values()):raise ValueError('Tool arguments must be strings/null')
  signature=json.dumps([name,args],sort_keys=True)
  with self.connect() as db:
   db.execute('BEGIN IMMEDIATE')
   try:
    cached=db.execute('SELECT * FROM mutation_receipts WHERE call_id=?',(call_id,)).fetchone()
    if cached:
     if cached['signature']!=signature:raise ValueError('Tool call ID collision')
     db.rollback();return json.loads(cached['result'])
    result=getattr(self,'_'+name)(db,args)
    if name!='check_balance' and result['decision'] not in ['follow_up','validation_error']:
     db.execute('INSERT INTO mutation_receipts VALUES(?,?,?)',(call_id,signature,json.dumps(result)))
    db.commit();return result
   except Exception:db.rollback();raise
 def _check_balance(self,db,a):
  employee=db.execute('SELECT country FROM employees WHERE employee_id=?',(a['employee_id'],)).fetchone()
  if not employee:return error('follow_up','unknown_employee')
  b=db.execute('SELECT * FROM balances WHERE employee_id=? AND year=? AND leave_type=?',(a['employee_id'],a['year'],a['leave_type'])).fetchone()
  if not b:return error('follow_up','unknown_balance')
  return {'employee_id':a['employee_id'],'year':a['year'],'leave_type':a['leave_type'],'grant':b['grant_days'],'used':b['used'],'reserved':b['reserved'],'available':b['grant_days']-b['used']-b['reserved'],'source_ids':['NL-LEAVE-BALANCE']}
 def _create_request(self,db,r):
  invalid=self.preflight(r)
  if invalid:return invalid
  employee=db.execute('SELECT * FROM employees WHERE employee_id=?',(r['employee_id'],)).fetchone()
  if not employee:return error('follow_up','unknown_employee')
  if employee['country']!=r['country']:return error('follow_up','conflicting_country')
  if r['leave_type'] in ['annual','unpaid']:
   for year in self.charge(r)[0]:
    if not db.execute('SELECT 1 FROM balances WHERE employee_id=? AND year=? AND leave_type=?',(r['employee_id'],year,r['leave_type'])).fetchone():return error('follow_up','unknown_balance')
  old=db.execute('SELECT * FROM requests WHERE idempotency_key=?',(r['idempotency_key'],)).fetchone()
  if old:
   if any(old[k]!=r[k] for k in REQUEST_FIELDS):return error('validation_error','idempotency_conflict')
   return self._receipt(db,dict(old))
  old=db.execute('SELECT payload FROM staged_requests WHERE idempotency_key=?',(r['idempotency_key'],)).fetchone()
  if old and json.loads(old['payload'])!=r:return error('validation_error','idempotency_conflict')
  db.execute('INSERT OR IGNORE INTO staged_requests VALUES(?,?)',(r['idempotency_key'],json.dumps(r,sort_keys=True)))
  return {'decision':'staged','reason':'awaiting_deterministic_decision','request_id':r['idempotency_key'],'source_ids':['NL-LEAVE-SCOPE']}
 def _receipt(self,db,r):
  saved=db.execute('SELECT payload FROM decisions WHERE request_id=?',(r['request_id'],)).fetchone()
  if saved:return json.loads(saved['payload'])
  return {'decision':{'rejected':'declined'}.get(r['status'],r['status']),'reason':'idempotent_replay','request_id':r['request_id'],'charge_days_by_year':json.loads(r['charge_days_by_year']) if isinstance(r['charge_days_by_year'],str) else r['charge_days_by_year'],'source_ids':['NL-LEAVE-CONFLICT'],'escalate':r['status']=='pending'}
 def _decide_request(self,db,a):
  old=db.execute('SELECT * FROM requests WHERE request_id=?',(a['request_id'],)).fetchone()
  if old:return self._receipt(db,dict(old))
  stage=db.execute('SELECT payload FROM staged_requests WHERE idempotency_key=?',(a['request_id'],)).fetchone()
  if not stage:return error('validation_error','request_not_created')
  r=json.loads(stage['payload']);invalid=self.preflight(r)
  if invalid:return invalid
  employee=db.execute('SELECT * FROM employees WHERE employee_id=?',(r['employee_id'],)).fetchone()
  if not employee or employee['country']!=r['country']:return error('follow_up','conflicting_country')
  today=self.reference.astimezone(ZoneInfo(employee['timezone'])).date();start=date.fromisoformat(r['start_date']);end=date.fromisoformat(r['end_date']);counts,days=self.charge(r)
  consent=db.execute('SELECT * FROM approval_evidence WHERE idempotency_key=?',(r['idempotency_key'],)).fetchone()
  manager=consent['manager_consent'] if consent else 'unknown';certificate=bool(consent['certificate_verified']) if consent else False
  overlap=db.execute("SELECT 1 FROM requests WHERE employee_id=? AND status IN ('approved','pending') AND start_date<=? AND end_date>=?",(r['employee_id'],r['end_date'],r['start_date'])).fetchone()
  decision,reason='approved','all_checks_pass';source=['NL-LEAVE-SCOPE','NL-LEAVE-DECISION']
  kind=r['leave_type'];country=r['country']
  if kind not in ['annual','unpaid','sick']:decision,reason='declined','unsupported_leave_type'
  elif kind in ['annual','unpaid']:
   source+=['NL-LEAVE-BALANCE',f'NL-LEAVE-{country}-{kind.upper()}']+[f'NL-CALENDAR-{country}-{y}' for y in counts]
   insufficient=False
   for year,amount in counts.items():
    b=db.execute('SELECT * FROM balances WHERE employee_id=? AND year=? AND leave_type=?',(r['employee_id'],year,kind)).fetchone()
    if not b:return error('follow_up','unknown_balance')
    limit=min(b['grant_days'],GRANTS[country][kind])
    if amount>limit-b['used']-b['reserved']:insufficient=True
   blackouts=[dict(b) for b in db.execute('SELECT * FROM blackouts WHERE country=?',(country,))]
   if insufficient:decision,reason='declined','insufficient_balance'
   elif start<today:decision,reason='declined','past_start'
   elif any(b['start_date']<=day<=b['end_date'] for b in blackouts for day in days):decision,reason='declined','blackout';source+=['NL-LEAVE-CONFLICT']
   elif overlap:decision,reason='declined','overlap';source+=['NL-LEAVE-CONFLICT']
   elif kind=='unpaid' and manager=='no':decision,reason='declined','manager_consent_no'
   elif kind=='unpaid' and manager!='yes':decision,reason='pending','manager_consent_unknown'
  else:
   source+=['NL-LEAVE-SICK',f'NL-LEAVE-{country}-SICK']
   if overlap:decision,reason='pending','sick_overlap';source+=['NL-LEAVE-CONFLICT']
   elif start>today:decision,reason='pending','future_sick_start'
   elif start<today-timedelta(days=3):decision,reason='pending','sick_start_outside_window'
   elif (end-start).days+1 >= (4 if country=='DE' else 1) and not certificate:decision,reason='pending','certificate_required'
  if decision in ['approved','pending'] and kind in ['annual','unpaid']:
   field='used' if decision=='approved' else 'reserved'
   for year,amount in counts.items():
    db.execute('UPDATE balances SET '+field+'='+field+'+? WHERE employee_id=? AND year=? AND leave_type=?',(amount,r['employee_id'],year,kind))
   if self.fail_after_balance_updates:raise RuntimeError('Injected rollback test failure')
  self._insert_request(db,{'request_id':r['idempotency_key'],**r,'status':{'declined':'rejected'}.get(decision,decision),'charge_days_by_year':counts})
  result={'decision':decision,'reason':reason,'request_id':r['idempotency_key'],'charge_days_by_year':counts,'source_ids':list(dict.fromkeys(source)),'escalate':decision=='pending'}
  db.execute('INSERT INTO decisions VALUES(?,?)',(r['idempotency_key'],json.dumps(result)));db.execute('DELETE FROM staged_requests WHERE idempotency_key=?',(r['idempotency_key'],))
  return result
