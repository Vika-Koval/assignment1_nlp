"""Clarification-v4 with the SAME explicit Resume grant also forwarded to native leave tools."""
import uuid
from .assistant_v4 import AssistantV4
from .runtime_clients_v3 import RuntimeClientsV3
from .runtime_clients import manifest
from .llm import ROOT

class AssistantV4_1(AssistantV4):
    def __init__(self,store,clients=None,**kwargs):
        super().__init__(store,clients=clients if clients is not None else RuntimeClientsV3(manifest(ROOT/'config/runtime_manifest_v4_1.json')),**kwargs)
    def handle(self,sid,text,submission_id,*,resume=False,resume_action_id=None,**kwargs):
        if not isinstance(self.clients,RuntimeClientsV3):return super().handle(sid,text,submission_id,resume=resume,resume_action_id=resume_action_id,**kwargs)
        action=resume_action_id or (uuid.uuid4().hex if resume else None)
        # Stage clients and inherited _leave must share the persisted one-click grant.
        clients=self._turn_clients(sid,submission_id,resume,action)
        worker=AssistantV4(self.store,clients=clients,retriever=self.retriever,model_path=self.model_path,budget=self.budget)
        return worker.handle(sid,text,submission_id,resume=resume,resume_action_id=action,**kwargs)
