"""Coordinated coach-facing visualizations. Court coordinates are illustrative."""
import math
import plotly.graph_objects as go
GOLD='#CFB87C';WHITE='#F5F3ED';MUTED='#9BA3AA';BG='#101214';GRID='#30353A';BLUE='#789BAC'
def base(fig,height=340):
    fig.update_layout(height=height,paper_bgcolor=BG,plot_bgcolor=BG,font=dict(family='Arial, sans-serif',color=WHITE,size=12),margin=dict(l=12,r=20,t=20,b=30),legend=dict(orientation='h',y=1.13,x=0),hoverlabel=dict(bgcolor='#20262B',font_color=WHITE))
    fig.update_xaxes(gridcolor=GRID,zerolinecolor=GRID,automargin=True);fig.update_yaxes(gridcolor=GRID,zerolinecolor=GRID,automargin=True)
    return fig

def court(players,lineup,minutes,coefficients,selected=None):
    byid={p['id']:p for p in players};fig=go.Figure()
    line=dict(color='#8A7855',width=1.5)
    fig.add_shape(type='rect',x0=0,y0=0,x1=50,y1=47,line=line,fillcolor='#1C2021')
    fig.add_shape(type='rect',x0=17,y0=0,x1=33,y1=19,line=line,fillcolor='#282A25')
    fig.add_shape(type='circle',x0=19,y0=13,x1=31,y1=25,line=line)
    fig.add_shape(type='line',x0=22,y0=4,x1=28,y1=4,line=dict(color=WHITE,width=2))
    fig.add_shape(type='circle',x0=23.5,y0=4,x1=26.5,y1=7,line=dict(color=GOLD,width=2))
    fig.add_shape(type='line',x0=3,y0=0,x1=3,y1=5.5,line=line);fig.add_shape(type='line',x0=47,y0=0,x1=47,y1=5.5,line=line)
    angles=[j*math.pi/100 for j in range(101)]
    fig.add_trace(go.Scatter(x=[25+22*math.cos(a) for a in angles],y=[5.5+22*math.sin(a) for a in angles],mode='lines',line=line,hoverinfo='skip',showlegend=False))
    fig.add_shape(type='circle',x0=19,y0=41,x1=31,y1=53,line=line)
    # Display slots do not encode positions, locations or responsibilities chosen by the optimizer.
    slots=[(25,35),(9,25),(41,25),(13,10),(37,10)]
    rows=[byid[i] for i in lineup]
    fig.add_trace(go.Scatter(x=[q[0] for q in slots],y=[q[1] for q in slots],mode='markers+text',text=[f"#{p['id'][2:] if p['id'].startswith('CU') else p['id'][1:]}<br>{p['name'].split()[-1]}" for p in rows],textposition='bottom center',textfont=dict(size=13,color=WHITE),customdata=[[p['id'],p['name'],minutes[p['id']],coefficients[p['id']]] for p in rows],marker=dict(size=[42 if p['id']==selected else 35 for p in rows],color=GOLD,line=dict(color=WHITE,width=1)),hovertemplate='<b>%{customdata[1]}</b><br>Planned: %{customdata[2]} minutes<br>Preference coefficient: %{customdata[3]:.3f}<extra></extra>',showlegend=False))
    fig.update_shapes(layer='below')
    base(fig,490);fig.update_xaxes(range=[-2,52],visible=False,constrain='domain');fig.update_yaxes(range=[-2,49],visible=False,scaleanchor='x',scaleratio=1)
    fig.update_layout(clickmode='event+select',dragmode=False,margin=dict(l=4,r=4,t=4,b=4))
    return fig

def timeline(players,result,c):
    names=[p['name'].split()[-1] for p in players];n=len(result['lineups']);d=c['duration']
    z=[[int(p['id'] in q) for q in result['lineups']] for p in players]
    fig=go.Figure(go.Heatmap(z=z,x=[d*(t+.5) for t in range(n)],y=names,zmin=0,zmax=1,colorscale=[[0,'#202529'],[1,GOLD]],showscale=False,xgap=2,ygap=4,customdata=[[[p['name'],d*t,d*(t+1),'On court' if p['id'] in q else 'Bench'] for t,q in enumerate(result['lineups'])] for p in players],hovertemplate='%{customdata[0]}<br>%{customdata[1]}–%{customdata[2]} min · %{customdata[3]}<extra></extra>'))
    base(fig,max(330,len(players)*32));fig.update_xaxes(title='Game minutes from planning boundary',tickmode='linear',dtick=d,range=[0,d*n],showgrid=False);fig.update_yaxes(autorange='reversed',showgrid=False)
    return fig

def allocation(players,optimized,baseline=None):
    rows=sorted(players,key=lambda p:optimized[p['id']])
    fig=go.Figure()
    if baseline:fig.add_trace(go.Bar(name='Minutes-balancing policy',y=[p['name'].split()[-1] for p in rows],x=[baseline[p['id']] for p in rows],orientation='h',marker_color='#586169',hovertemplate='%{y}: %{x} minutes<extra>Benchmark</extra>'))
    fig.add_trace(go.Bar(name='Optimized',y=[p['name'].split()[-1] for p in rows],x=[optimized[p['id']] for p in rows],orientation='h',marker_color=GOLD,hovertemplate='%{y}: %{x} minutes<extra>Optimized</extra>'))
    base(fig,max(330,len(rows)*37));fig.update_layout(barmode='group');fig.update_xaxes(title='Additional minutes',rangemode='tozero');fig.update_yaxes(showgrid=False)
    return fig

def deltas(players,values):
    rows=sorted(players,key=lambda p:values[p['id']]);fig=go.Figure(go.Bar(y=[p['name'].split()[-1] for p in rows],x=[values[p['id']] for p in rows],orientation='h',marker_color=[GOLD if values[p['id']]>=0 else BLUE for p in rows],hovertemplate='%{y}: %{x:+} minutes<extra></extra>'))
    base(fig,350);fig.update_xaxes(title='Candidate minus reference minutes',zerolinewidth=2);fig.update_yaxes(showgrid=False);return fig

def matchup_chart(cu,opp):
    labels=['Effective field-goal %','Three-point attempt share %','Offensive rebound %']
    keys=['efg','three_share','offensive_rebound_pct'];fig=go.Figure()
    for name,values,color in [('Colorado',cu,GOLD),('Opponent',opp,BLUE)]:fig.add_trace(go.Bar(y=labels,x=[values[k] for k in keys],orientation='h',name=name,marker_color=color,hovertemplate='%{y}: %{x:.1f}%<extra>'+name+'</extra>'))
    base(fig,270);fig.update_layout(barmode='group');fig.update_xaxes(title='Percent · same-game observed values',range=[0,100]);fig.update_yaxes(showgrid=False);return fig
