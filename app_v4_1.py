"""Local fictional Nordlight chat. Only public orchestrator results are rendered."""
import os,uuid
from pathlib import Path
import streamlit as st
from src.assistant_v4_1 import AssistantV4_1 as Assistant
from src.llm import LLMError
from src.demo_store import DemoStore,PROFILES
st.set_page_config(page_title='Nordlight HR Assistant',page_icon='❄',layout='centered')
st.title('Nordlight HR Assistant')
st.caption('Fictional company · Local demo · English chat · No messages are sent to HR')
store=DemoStore();store.initialize()
if 'sid' not in st.session_state:
    candidate=st.query_params.get('session')
    try:
        saved=store.load_session(candidate) if candidate else None
    except (ValueError,OSError):saved=None
    st.session_state.sid=candidate if saved else store.create_session('DEMO-UA-01')
session=store.load_session(st.session_state.sid)
with st.sidebar:
    st.subheader('Demo employee')
    employee=st.selectbox('Selected profile',list(PROFILES),index=list(PROFILES).index(session['employee_id']))
    st.caption('The chat cannot act as another employee or change trusted approvals/certificates.')
    if st.button('Start separate employee session'):
        st.session_state.sid=store.create_session(employee);st.query_params['session']=st.session_state.sid;st.rerun()
    st.caption('Saved on this machine. This is a local demo without authentication; do not expose it publicly.')
    st.session_state.new_topic=st.checkbox('Start a new question with my next message',value=False)
st.query_params['session']=st.session_state.sid
if session.get('pending') and session['pending'].get('requested_fields'):
    st.caption('Please provide: '+', '.join(f.replace('_',' ') for f in session['pending']['requested_fields']))
try:
    assistant=Assistant(store,model_path=Path(os.environ['NORDLIGHT_EMBEDDINGS_PATH']) if os.environ.get('NORDLIGHT_EMBEDDINGS_PATH') else None)
except LLMError:
    st.error('The pinned runtime configuration is unavailable or has changed. Restore the approved component files; no fallback model is used.')
    st.stop()

def render(result):
    st.markdown(result['text'])
    if result.get('request_id'):st.caption('Request ID: '+result['request_id'])
    if result.get('hr_required'):st.info('HR follow-up required. No message has been sent; contact HR yourself.')
    for source in result.get('sources',[]):
        with st.expander(source['source_id']):st.write(source['text'])

for turn in session['submissions'].values():
    if turn.get('public'):
        with st.chat_message('user'):st.write(turn['text'])
        with st.chat_message('assistant'):render(turn['public'])
if session.get('pending_change') and st.button('Confirm a new leave request (keep the previous one)'):
    with st.spinner('Processing your confirmed request…'):
        assistant.handle(session['id'],'Confirm the changed leave request.',uuid.uuid4().hex,confirm_change=True)
    st.rerun()
if session.get('active_operation') and st.button('Show the same leave result again'):
    with st.chat_message('assistant'):render(assistant.repeat(session['id']))
last=list(session['submissions'].items())[-1:] 
if last and last[0][1].get('public',{}).get('action')=='error' and st.button('Resume the same operation'):
    with st.spinner('Resuming saved progress…'):
        assistant.handle(session['id'],last[0][1]['text'],last[0][0],resume=True)
    st.rerun()
message=st.chat_input('Ask a policy question or request annual, sick or unpaid leave')
if message:
    with st.spinner('Checking your request…'):
        assistant.handle(session['id'],message,uuid.uuid4().hex,new_topic=st.session_state.new_topic)
    st.rerun()
