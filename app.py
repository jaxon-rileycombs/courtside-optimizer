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
    # ---- Welcome card: first screen for new sessions; collapses into an "About" bar ----
    def welcome_card():
        import base64
        logo=Path(__file__).parent/'assets'/'cu_logo.png'
        bg=(f", url(data:image/png;base64,{base64.b64encode(logo.read_bytes()).decode()}) right 4% center / auto 78% no-repeat" if logo.exists() else '')
        st.markdown(f'''<style>
        .st-key-welcome{{padding:26px 34px 10px 34px;background:#0e1013}}
        .st-key-welcome_bar{{padding:6px 34px 0 34px;background:#0e1013}}
        .cs-hero{{font-family:Inter,Arial,sans-serif;border:1px solid #2b3139;border-bottom:4px solid #cfb87c;border-radius:14px;padding:30px 38px 26px;background:linear-gradient(90deg,rgba(16,18,20,.95) 0%,rgba(16,18,20,.88) 55%,rgba(16,18,20,.70) 100%){bg},#3a3a3a}}
        .cs-hero .k{{color:#a79974;font-size:11px;letter-spacing:3px;font-weight:700}}
        .cs-hero h1{{color:#cfb87c;font-size:34px;margin:6px 0 12px;padding:0;letter-spacing:.3px}}
        .cs-hero p.lead{{color:#eeeae1;font-size:15.5px;line-height:1.65;max-width:900px;margin:0}}
        .cs-steps{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin-top:22px;max-width:1100px}}
        .cs-steps div{{background:rgba(20,23,27,.92);border:1px solid #2b3139;border-top:3px solid #cfb87c;border-radius:8px;padding:12px 14px}}
        .cs-steps b{{color:#cfb87c;font-size:12px;letter-spacing:1.5px}}
        .cs-steps span{{display:block;color:#c9cfd6;font-size:13px;line-height:1.5;margin-top:4px}}
        .cs-hero .fine{{color:#89939f;font-size:12px;margin-top:16px;line-height:1.6}}
        @media (max-width:900px){{.cs-steps{{grid-template-columns:1fr 1fr}}}}
        </style>''',unsafe_allow_html=True)
        if st.session_state.get('welcome_open',True):
            with st.container(key='welcome'):
                st.markdown('''<div class="cs-hero">
<div class="k">COLORADO MEN'S BASKETBALL &middot; BIG 12 DECISION SUPPORT</div>
<h1>Courtside Optimizer</h1>
<p class="lead">Colorado went 17-16 in 2025-26 (7-11 in the Big 12), and in high-stakes conference games the staff faces the same question night after night: <b>go small, spread the floor with shooters, or play two bigs?</b> Courtside Optimizer is designed to help head coach Tad Boyle and his staff choose five-man combinations against specific Big 12 opponents, and to re-plan the rotation as the game unfolds. It combines Colorado's published statistics (data cutoff December 7, 2026) with the coach's own priorities, and solves with Gurobi.</p>
<div class="cs-steps">
<div><b>1 &middot; SCOUT</b><span>Matchup workspace: opponent tendencies, Four Factors and personnel set the scouting priorities.</span></div>
<div><b>2 &middot; CONFIGURE</b><span>Player workspace and settings: availability, ratings, roles, minute caps and foul-outs.</span></div>
<div><b>3 &middot; OPTIMIZE</b><span>Gurobi picks a legal five for every 2-minute stint, maximizing preference value minus a cost per player entry, with handler/interior coverage, minutes, run and rest limits.</span></div>
<div><b>4 &middot; RE-PLAN</b><span>Record what actually happened; the rest of the game is re-solved from real minutes, runs and rest.</span></div>
</div>
<div class="fine">The <b>Model &amp; evidence</b> workspace shows the formulation, objective breakdown and independent feasibility checks. Scores express coaching preferences, not predicted points or win probability. Independent academic project (MSBC 5680), not affiliated with or endorsed by CU Athletics.</div>
</div>''',unsafe_allow_html=True)
                if st.button('Enter the workstation  →',type='primary',key='welcome_enter'):
                    st.session_state.welcome_open=False
                    st.rerun()
        else:
            with st.container(key='welcome_bar'):
                if st.button('ⓘ  About this app & how it works',type='tertiary',key='welcome_reopen'):
                    st.session_state.welcome_open=True
                    st.rerun()
    welcome_card()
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
