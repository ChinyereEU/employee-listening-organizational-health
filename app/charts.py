"""Construct minimal Plotly traces, never passing source frames to the browser."""
import plotly.graph_objects as go
import streamlit as st
from privacy import NAMES, HIDDEN, FULL, require

NAVY, SECONDARY = "#235484","#99581f"


def draw(fig, height, axis, bounds=None):
    fig.update_layout(template="none",height=height,margin=dict(l=0,r=10,t=10,b=0),
                      font=dict(family="Arial, sans-serif",size=12,color="#394c64"),
                      paper_bgcolor="white",plot_bgcolor="white",
                      legend=dict(orientation="h",y=-.22),hoverlabel=dict(bgcolor="#041E3C",font_color="white"))
    fig.update_yaxes(automargin=True,showgrid=False,fixedrange=True,zeroline=False,autorange="reversed",ticksuffix="  ")
    fig.update_xaxes(title=axis,title_standoff=10,title_font_size=12,automargin=True,gridcolor="#E5EAF1",range=bounds,
                     zeroline=True,zerolinecolor="#8095AC",fixedrange=True)
    render(fig)


def render(fig):
    fig.update_layout(hoverlabel=dict(bgcolor="#041E3C",font_color="white",font_size=13))
    st.plotly_chart(fig,width="stretch",theme=None,config=dict(displayModeBar=False,scrollZoom=False))


def participation_chart(rows,rate):
    d = rows.sort_values("response_pct")
    require(d.reporting_status.eq(FULL).all())
    st.html(f"""<div class="section"><h2>Participation by department</h2>
    <p>Response rate · <span class="ref"></span> Meridian {rate:.2f}%</p></div>""")
    fig=go.Figure()
    for r in d.itertuples():
        fig.add_shape(type="line",x0=0,x1=100,y0=r.group,y1=r.group,
                      layer="below",line=dict(color="#eef2f7",width=7))
        fig.add_annotation(x=1, xref="paper", y=r.group, text=f"{r.response_pct:.1f}%",
                           showarrow=False, xanchor="left", xshift=5,
                           font=dict(size=12,color="#041E3C"))
    fig.add_bar(y=d.group.tolist(),x=d.response_pct.tolist(),orientation="h",width=.2,
                marker_color="#386393",
                textfont=dict(size=12,color="#041E3C"),cliponaxis=False,
                customdata=d[["usable","invited"]].values.tolist(),
                hovertemplate="%{y}<br>%{x:.2f}% · %{customdata[0]:,} of %{customdata[1]:,} invited<extra></extra>")
    fig.add_vline(x=rate,line_color="#364960",line_width=1.5,line_dash="dot")
    fig.update_layout(template="none",height=354,margin=dict(t=10,l=1,r=50,b=0),
                      font=dict(family="Arial, sans-serif",size=12,color="#394c64"),
                      paper_bgcolor="white",plot_bgcolor="white",
                      hoverlabel=dict(bgcolor="#041E3C",font_color="white"))
    fig.update_yaxes(automargin=True,showgrid=False,ticksuffix="   ",fixedrange=True)
    fig.update_xaxes(range=[0,100],side="top",tickmode="array",tickvals=[0,50,100],ticktext=["0%","50%","100%"],
                     showgrid=False,zeroline=False,automargin=True,fixedrange=True,tickfont_color="#586983")
    render(fig)


def intervals(series, axis, precision=3):
    fig = go.Figure()
    for i,(name,df) in enumerate(series):
        require(not df.get("mean_status",df.reporting_status).eq(HIDDEN).any() and not df.estimate.isna().any())
        x = df.estimate
        labels = [NAMES[m] for m in df.measure]
        y = [j+(i-.5)*.23 if len(series)>1 else j for j in range(len(labels))]
        fig.add_trace(go.Scatter(x=x.tolist(),y=y,mode="markers",name=name,
            marker=dict(color=(NAVY,SECONDARY)[i],size=8,symbol=("circle","diamond")[i]),
            error_x=dict(type="data",symmetric=False,array=(df.upper-x).tolist(),
                         arrayminus=(x-df.lower).tolist(),width=4,thickness=1.6),
            text=labels,customdata=df[["lower","upper"]].values.tolist(),
            hovertemplate=("%{text}<br>"+name+" %{x:."+str(precision)+"f}<br>95% CI "
                           "[%{customdata[0]:.3f}, %{customdata[1]:.3f}]<extra></extra>")))
    fig.update_yaxes(tickvals=list(range(len(labels))),ticktext=labels)
    fig.update_layout(showlegend=False)
    draw(fig,len(labels)*44+65,axis)


def comparison(rows):
    fig = go.Figure()
    require(rows.reporting_status.ne(HIDDEN).all())
    for col,wave,color in [("pct_a","Wave 1",NAVY),("pct_b","Wave 2",SECONDARY)]:
        fig.add_trace(go.Bar(y=[NAMES.get(v,v.title()) for v in rows.label],
            x=rows[col].tolist(),orientation="h",name=wave,marker_color=color,
            hovertemplate="%{y}<br>"+wave+" · %{x:.1f}%<extra></extra>"))
    fig.update_layout(barmode="group",bargap=.46,showlegend=False)
    draw(fig,45*len(rows)+70,"Accepted share (%)",[0,50])
