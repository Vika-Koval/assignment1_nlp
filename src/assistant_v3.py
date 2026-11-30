"""Versioned caller-only explicit Resume authorization;v2 orchestrator is unchanged."""
import hashlib,uuid
from .assistant import Assistant
from .runtime_clients_v3 import RuntimeClientsV3,ResumeGrant

class AssistantV3(Assistant):
    def __init__(self,store,clients=None,**kwargs):
        super().__init__(store,clients=clients if clients is not None else RuntimeClientsV3(),**kwargs)
    def handle(self,sid,text,submission_id,*,resume=False,resume_action_id=None,**kwargs):
        if not isinstance(self.clients,RuntimeClientsV3):
            return super().handle(sid,text,submission_id,resume=resume,**kwargs)
        grant=None
        if resume:
            action_id=resume_action_id or uuid.uuid4().hex
            if not isinstance(action_id,str) or not action_id or len(action_id)>120:raise ValueError('Invalid Resume action identifier')
            scope={'session':sid,'submission':submission_id}
            key=hashlib.sha256((sid+'\0'+submission_id+'\0'+action_id).encode()).hexdigest()
            grant=ResumeGrant(self.store.root/'resume_actions'/f'{key}.json',scope,action_id)
        # Per-call client avoids sharing a click grant across concurrent logical turns.
        caller=Assistant(self.store,clients=RuntimeClientsV3(self.clients.spec,grant),retriever=self.retriever,model_path=self.model_path,budget=self.budget)
        return caller.handle(sid,text,submission_id,resume=resume,**kwargs)
