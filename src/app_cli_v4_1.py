"""Public local assistant CLI; diagnostic src.cli remains separate."""
import argparse,json,os
from pathlib import Path
from .assistant_v4_1 import AssistantV4_1 as Assistant
from .llm import LLMError
from .demo_store import DemoStore,PROFILES

def main():
    parser=argparse.ArgumentParser();parser.add_argument('message',nargs='?');parser.add_argument('--init-db',action='store_true')
    parser.add_argument('--employee',choices=PROFILES,default='DEMO-UA-01');parser.add_argument('--session');parser.add_argument('--submission',default=None)
    parser.add_argument('--new-topic',action='store_true');parser.add_argument('--confirm-change',action='store_true');parser.add_argument('--resume',action='store_true')
    args=parser.parse_args();store=DemoStore();store.initialize()
    if args.init_db:print('Fictional demo DB initialized; evaluation DBs are not used.');return
    sid=args.session or store.create_session(args.employee)
    if not args.message:parser.error('message is required')
    import uuid
    try:
        result=Assistant(store,model_path=Path(os.environ['NORDLIGHT_EMBEDDINGS_PATH']) if os.environ.get('NORDLIGHT_EMBEDDINGS_PATH') else None).handle(sid,args.message,args.submission or uuid.uuid4().hex,new_topic=args.new_topic,confirm_change=args.confirm_change,resume=args.resume)
    except LLMError:
        print('The pinned runtime configuration is unavailable or changed; no fallback model is used.');return
    print('Session:',sid);print(result['text'])
    if result.get('request_id'):print('Request:',result['request_id'])
    if result.get('hr_required'):print('HR follow-up required. No message has been sent.')
    for source in result['sources']:print(source['source_id']+': '+source['text'])
if __name__=='__main__':main()
