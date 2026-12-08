"""Small visual system: basketball operations, not a generic metric dashboard."""
import html
import streamlit as st

def style():
    st.markdown('''<style>
    @import url('https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;600;700&family=IBM+Plex+Sans:wght@400;500;600&display=swap');
    html,body,[class*="css"],.stApp{font-family:'IBM Plex Sans',Arial,sans-serif}
    .block-container{padding-top:2.3rem;padding-bottom:2rem;max-width:1550px}
    [data-testid="stSidebar"]{border-right:1px solid #30353a;background:#15181b}
    [data-testid="stSidebar"] .block-container{padding-top:1rem}
    header[data-testid="stHeader"]{background:transparent}
    h1,h2,h3{font-family:'Barlow Condensed','Arial Narrow',Arial,sans-serif!important;letter-spacing:.02em}
    h1{font-size:2.4rem!important}h2{font-size:1.7rem!important}h3{font-size:1.25rem!important}
    .stApp{background:#101214;color:#f5f3ed}
    button{border-radius:3px!important}
    button[kind='primary']{background:#cfb87c!important;color:#101214!important;border-color:#cfb87c!important;font-weight:600}
    input[type='radio'],input[type='checkbox']{accent-color:#cfb87c}
    [data-testid='stSlider'] [role='slider']{background:#cfb87c!important} [data-testid="stMetric"]{border-bottom:1px solid #30353a;padding:10px 0}
    [data-testid="stMetricValue"]{font-family:'Barlow Condensed',Arial,sans-serif;font-size:2rem}
    .eyebrow{color:#cfb87c;font-size:11px;font-weight:600;letter-spacing:.16em;text-transform:uppercase}
    .brand{font-family:'Barlow Condensed',Arial,sans-serif;font-size:24px;letter-spacing:.06em;font-weight:700;line-height:1.05}
    .muted{color:#9ba3aa;font-size:12px}.matchup{display:flex;align-items:center;gap:24px;padding:22px 0 20px;border-top:1px solid #cfb87c;border-bottom:1px solid #30353a;margin:10px 0 18px}
    .team-mark{font-family:'Barlow Condensed',Arial,sans-serif;font-size:48px;line-height:1;color:#cfb87c;font-weight:700;min-width:64px}
    .matchup h1{margin:2px 0 6px;padding:0;line-height:1.05}.context-strip{display:flex;gap:20px;flex-wrap:wrap;color:#acb3b8;font-size:12px;margin-bottom:18px}
    .brief{border-left:2px solid #cfb87c;padding:10px 18px;margin:12px 0 22px;background:#181c1f}
    .brief b{font-size:14px;font-weight:500}.brief p{font-size:13px;color:#c2c8cc;margin:8px 0 0;line-height:1.6}
    .rule{height:1px;background:#30353a;margin:18px 0}.status{font-size:11px;letter-spacing:.1em;color:#cfb87c}
    [data-testid="stDataFrame"]{border:1px solid #30353a}.stTabs [data-baseweb="tab"]{font-size:13px}
    [data-testid="stExpander"]{border-radius:3px!important;border-color:#30353a}
    @media(min-width:641px) and (max-width:1100px){
      [data-testid='stHorizontalBlock']{flex-wrap:wrap}
      [data-testid='stHorizontalBlock'] > [data-testid='stColumn']{flex:1 1 100%!important;width:100%!important;min-width:100%!important}
      [data-testid='stHorizontalBlock']:has(> [data-testid='stColumn']:nth-child(4)) > [data-testid='stColumn']{flex:1 1 45%!important;width:45%!important;min-width:45%!important}
    }
    @media(max-width:800px){.block-container{padding-top:1.2rem}.matchup{gap:12px}.matchup h1{font-size:1.8rem!important}.team-mark{font-size:34px}}
    </style>''',unsafe_allow_html=True)

def header(opponent,source,scenario,minutes,current):
    esc=html.escape
    st.markdown(f'''<div class="eyebrow">Colorado basketball decision intelligence</div><div class="matchup"><div class="team-mark">CU</div><div><div class="eyebrow">Matchup study · 2026–27</div><h1>COLORADO <span style="color:#727b82;font-size:.6em">vs</span> {esc(opponent.upper())}</h1><span class="muted">Allocate the available five. Plan the next substitution. Test the tradeoff.</span></div></div><div class="context-strip"><span>ROSTER / {esc(source)}</span><span>SCENARIO / {esc(scenario)}</span><span>HORIZON / {minutes} min</span><span>{'CURRENT SOLUTION' if current else 'RUN REQUIRED'}</span></div>''',unsafe_allow_html=True)

def brief(title,text):st.markdown(f'<div class="brief"><b>{html.escape(title)}</b><p>{html.escape(text)}</p></div>',unsafe_allow_html=True)
def chart(fig,key,on_select='ignore'):
    return st.plotly_chart(fig,width='stretch',theme=None,key=key,on_select=on_select,selection_mode='points',config={'displayModeBar':False,'scrollZoom':False})
