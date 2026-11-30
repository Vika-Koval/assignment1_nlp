"""Local fictional demo DB and durable session state; never open evaluation DBs."""
from __future__ import annotations
import fcntl,hashlib,json,os,uuid
from contextlib import contextmanager
from datetime import datetime,timezone
from pathlib import Path
from .db_tools import DBTools,GRANTS
from .llm import ROOT
DEFAULT_ROOT=ROOT/'var/demo'
PROFILES={f'DEMO-{c}-01':{'employee_id':f'DEMO-{c}-01','country':c,'timezone':z} for c,z in [('UA','Europe/Kyiv'),('PL','Europe/Warsaw'),('DE','Europe/Berlin')]}

def atomic(path: Path,value: dict) -> None:
    path.parent.mkdir(parents=True,exist_ok=True)
    temporary=path.with_suffix('.tmp')
    with temporary.open('w') as handle:
        json.dump(value,handle,indent=2,ensure_ascii=False);handle.flush();os.fsync(handle.fileno())
    os.chmod(temporary,0o600);temporary.replace(path)

class DemoStore:
    def __init__(self,root: Path=DEFAULT_ROOT):
        self.root=Path(root).resolve()
        if self.root.is_relative_to((ROOT/'evals').resolve()) or self.root.is_relative_to((ROOT/'data/eval').resolve()):
            raise ValueError('Evaluation storage cannot be used by runtime')
        self.root.mkdir(parents=True,exist_ok=True);os.chmod(self.root,0o700)
        self.db_path=self.root/'nordlight-demo.sqlite'
    @contextmanager
    def lock(self):
        with (self.root/'runtime.lock').open('a') as handle:
            fcntl.flock(handle,fcntl.LOCK_EX)
            yield
    def tools(self,timestamp: str,zone: str):return DBTools(self.db_path,timestamp,zone)
    def initialize(self):
        with self.lock():
            tools=self.tools(datetime.now(timezone.utc).isoformat(),'UTC')
            if tools.snapshot()['employees']:return
            balances=[{'employee_id':e['employee_id'],'year':str(y),'leave_type':kind,'grant':GRANTS[e['country']][kind],'opening_used':0,'used':0,'reserved':0} for e in PROFILES.values() for y in [2026,2027] for kind in ['annual','unpaid']]
            tools.load_fixture({'employees':list(PROFILES.values()),'balances':balances,'requests':[],'blackouts':[],'approval_evidence':[]})
    def profile(self,employee: str) -> dict:
        rows=self.tools(datetime.now(timezone.utc).isoformat(),'UTC').snapshot()['employees']
        return next(e for e in rows if e['employee_id']==employee)
    def create_session(self,employee: str) -> str:
        self.profile(employee)
        sid=uuid.uuid4().hex
        self.save_session({'id':sid,'employee_id':employee,'history':[],'submissions':{},'pending':None,'active_operation':None})
        return sid
    def load_session(self,sid: str) -> dict:
        if len(sid)!=32 or any(c not in '0123456789abcdef' for c in sid):raise ValueError('Invalid session')
        return json.loads((self.root/'sessions'/f'{sid}.json').read_text())
    def save_session(self,s: dict):atomic(self.root/'sessions'/f"{s['id']}.json",s)
    def operation_path(self,key: str):return self.root/'operations'/f'{key}.json'
    def operation_key(self,request: dict):return 'demo-'+hashlib.sha256(json.dumps(request,sort_keys=True).encode()).hexdigest()[:32]
