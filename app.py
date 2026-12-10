"""React coaching workstation, served by Streamlit with the verified Python optimizer."""
import json
import subprocess
from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components
from workstation import new_state,action,public_state,catalog
from decision import data_version
from scouting import presentation_version

if st.query_params.get('view')=='evidence':
    exec(compile(Path(__file__).with_name('legacy_app.py').read_text(),'legacy_app.py','exec'))
else:
    st.set_page_config(page_title='COURTSIDE · Strategy Workstation',page_icon='🏀',layout='wide',initial_sidebar_state='collapsed')
    st.markdown('''<style>
    [data-testid="stHeader"],[data-testid="stToolbar"],.stAppDeployButton{display:none!important}
    .block-container{padding:0!important;max-width:none!important}
    [data-testid="stMainBlockContainer"]{padding:0!important}
    [data-testid="stMain"]{background:#0e1013}
    [data-testid="stElementContainer"]:has(iframe){margin:0!important}
    [data-stale="true"]{opacity:1!important}
    iframe{display:block;border:none}
    footer{display:none}
    </style>''',unsafe_allow_html=True)
    def release_revision():
        try:
            commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=Path(__file__).parent,text=True,stderr=subprocess.DEVNULL).strip()
        except (OSError,subprocess.CalledProcessError):
            manifest=Path(__file__).with_name('PACKAGE_MANIFEST.json')
            commit=json.loads(manifest.read_text()).get('commit','unknown') if manifest.exists() else 'unknown'
        return commit
    @st.cache_resource(show_spinner=False)
    def log_release(commit):
        print('COURTSIDE RELEASE '+commit,flush=True)
        return commit
    log_release(release_revision())
    @st.cache_data(show_spinner=False)
    def get_catalog(version):return catalog()
    def regulation_defaults(value):
        # Product defaults are separate from the preserved nine-player study inputs.
        value['inputs']['players']=[dict(p) for p in get_catalog(data_version()+presentation_version())['rosters']['all']]
        value['inputs']['config']['stints']=20
        value['inputs']['context'].update(game_elapsed=0,include_limited=True)
        return value
    if 'workstation' not in st.session_state:
        value=regulation_defaults(new_state())
        action(value,dict(id='initial',revision=0,type='solve',name='Full regulation baseline'))
        st.session_state.workstation=value
    state=st.session_state.workstation
    component=components.declare_component('courtside_workstation',path=str(Path(__file__).parent/'frontend'/'dist'))
    event=component(state=public_state(state),catalog=get_catalog(data_version()+presentation_version()),key='coaching-workstation',default=None)
    if event and event.get('id')!=state.get('last_event'):
        try:
            action(state,event)
            if event.get('type')=='reset' and not state.get('error'):
                regulation_defaults(state)
        except Exception as e:
            state['error']=str(e);state['last_event']=event.get('id');state['revision']+=1
        st.rerun()
