import os,uuid,httpx,streamlit as st
st.title('LLMOps Live Operations Cockpit')
if 'session' not in st.session_state: st.session_state.session=str(uuid.uuid4()); st.session_state.runs=[]
message=st.text_input('Query','How to reset a password?'); bypass=st.checkbox('Force Cache Bypass')
if st.button('Send'):
    try:
        r=httpx.post(os.getenv('API_URL','http://localhost:8000')+'/api/chat',json=dict(message=message,session_id=st.session_state.session,force_refresh=bypass),timeout=90); r.raise_for_status(); st.session_state.runs.append(r.json())
    except Exception as e: st.error(str(e))
runs=st.session_state.runs
if runs:
    r=runs[-1]; st.subheader('CACHE HIT' if r['cached'] else 'CACHE MISS'); st.write(r['response']); st.json(r)
    st.metric('Total queries',len(runs)); st.metric('Cache hit rate',f'{sum(x["cached"] for x in runs)/len(runs):.0%}'); st.metric('Estimated generation dollars saved',f'${sum(x.get("estimated_cost_saved",0) for x in runs):.6f}')
    st.metric('Estimated latency saved (seconds)',round(sum(max(0,x.get('previous_latency_ms',0)-x['latency_ms']) for x in runs if x['cached'])/1000,3))
