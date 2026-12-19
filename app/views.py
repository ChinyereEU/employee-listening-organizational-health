"""Page content. All displayed observations come from the frozen tables."""
import streamlit as st
from privacy import (NAMES, WAVES, CHANGES, EXPERIENCE, LEVELS, CAUTION, FULL, require,
                     number, scores, participation)
from components import title,head,note,metrics,table,choice,policies,caption,attribution
from charts import participation_chart,intervals,comparison


def summary(data,wave):
    a,b = [participation(data,w,"Overall").iloc[0] for w in WAVES]
    intent = scores(data,wave,measure="intent_to_stay").iloc[0]
    change = scores(data,"Population change",measure="intent_to_stay").iloc[0]
    latest = wave==WAVES[-1]
    p = b if latest else a
    def metric(label,value,detail,delta):
        return label,value,detail,delta if latest else None
    tiles = [
        metric("Response rate",f"{p.response_pct:.2f}%",f"{p.invited:,} invitations",f"{b.response_pct-a.response_pct:+.2f} pp"),
        metric("Usable responses",f"{p.usable:,}","Survey submissions",f"{b.usable-a.usable:+,}"),
        metric("Intent to stay",f"{intent.estimate:.2f}<em> / 5</em>",f"{int(intent.n_a):,} valid scores",f"{change.estimate:+.3f}"),
        metric("Favorable intent",f"{intent.favorable_pct:.1f}%","Score of 4 or higher",f"{change.favorable_delta_pp:+.1f} pp")]
    metrics(*tiles)
    return p,change


def profile(data,wave):
    frame = scores(data,wave)
    frame = frame[frame.measure.isin(EXPERIENCE)]
    require(frame.mean_status.eq(FULL).all() and frame.reporting_status.eq(FULL).all())
    ticks = "".join(f'<span>{i}</span>' for i in range(1,6))
    rows = []
    for r in frame.itertuples():
        # A linear axis from 1 to 5, including the original CI endpoints.
        low,mean,high = [(value-1)*25 for value in (r.lower,r.estimate,r.upper)]
        # A separate, explicitly labeled detail scale makes narrow intervals readable.
        require(2.8 <= r.lower <= r.estimate <= r.upper <= 3.2)
        zoom = (r.lower-2.8)*250
        rows.append(f"""<div class="scaleRow pointRow" tabindex="0">
        <div class="construct">{NAMES[r.measure]}<small>n = {int(r.n_a):,}</small></div>
        <div class="axis" aria-hidden="true"><i style="left:{low}%;width:{high-low}%"></i>
        <b style="left:{mean}%"></b>
        <div class="detail"><div class="ticks"><span>2.8</span><span>3</span><span>3.2</span></div>
        <i style="left:{zoom}%;width:{(r.upper-r.lower)*250}%"></i>
        <b style="left:{(r.estimate-2.8)*250}%"></b></div></div>
        <div class="avg">{r.estimate:.2f}<small>{r.lower:.2f} – {r.upper:.2f}</small></div></div>""")
    st.html(f"""<div class="section"><h2>Employee experience</h2>
    <p>Six dimensions · All fully reportable</p></div>
    <div class="scaleRow scaleHeader"><span>Dimension</span><div class="ticks">{ticks}</div>
    <span>Mean · 95% CI</span></div>{"".join(rows)}
    <div class="legend"><span class="dot"></span> Mean &nbsp; <span class="whisker"></span> 95% CI &nbsp; · &nbsp; Focus a row to magnify the interval.</div>""")


def overview(data):
    wave=title("Executive overview", lambda w: "Wave 2 vs Wave 1 · pp = percentage points"
               if w==WAVES[-1] else "Baseline wave · No earlier comparison available",wave=True)
    p,change=summary(data,wave)
    left,right=st.columns([1.18,1])
    with left:
        profile(data,wave)
    with right:
        participation_chart(participation(data,wave,"Department"),p.response_pct)
    rates = participation(data,wave,"Department").sort_values("response_pct")
    low, high = rates.iloc[0], rates.iloc[-1]
    if wave==WAVES[-1]:
        require(change.lower <= 0 <= change.upper and change.favorable_lower <= 0 <= change.favorable_upper)
        finding = (f"Intent to stay changed by {change.estimate:+.3f} points "
                   f"(95% CI {change.lower:+.3f} to {change.upper:+.3f}). "
                   "Both intent and favorability intervals include zero, so the direction of change is uncertain.")
    else:
        intent = scores(data,wave,measure="intent_to_stay").iloc[0]
        finding = (f"Baseline intent averaged {intent.estimate:.2f} out of 5 "
                   f"(95% CI {intent.lower:.2f} to {intent.upper:.2f}). No earlier wave is available.")
    st.html(f"""<div class="finding"><h2>Key findings</h2>
        <div><strong>Participation</strong>{high.group} had the highest response rate ({high.response_pct:.1f}%)
        and {low.group} the lowest ({low.response_pct:.1f}%).</div>
        <div><strong>Intent to stay</strong>{finding}</div></div>""")
    with st.expander("Participation counts & reporting status"):
        for level in LEVELS[1:]:
            table([level.replace("_"," "),"Invited","Usable","Rate","Status"],
                  [(r.group,r.invited,r.usable,f"{r.response_pct:.2f}%",r.reporting_status)
                   for r in participation(data,wave,level).itertuples()])


def experience(data):
    wave=title("Employee experience","Six dimensions of the survey, with 95% confidence intervals.",wave=True)
    exp=scores(data,wave)
    exp=exp[exp.measure.isin(EXPERIENCE)]
    with st.container(key="panel_exp"):
        head("Organization-wide scores","Favorable means a composite score of at least 4 out of 5.")
        table(["Dimension","Valid n","Mean","95% CI","Favorable","95% CI","Status"],
              [(NAMES[r.measure],int(r.n_a),f"{r.estimate:.2f}",f"{r.lower:.2f} – {r.upper:.2f}",
                f"{r.favorable_pct:.1f}%",f"{r.favorable_lower:.1f} – {r.favorable_upper:.1f}%",r.reporting_status)
               for r in exp.itertuples()])
    with st.container(key="panel_compare"):
        head("Compare groups","Each group uses its own valid response count.")
        a,b=st.columns(2)
        level=a.selectbox("Reporting level",LEVELS[1:],format_func=lambda v:v.replace("_"," ").capitalize())
        topic=b.selectbox("Dimension",EXPERIENCE,format_func=NAMES.get)
        groups=scores(data,wave,level,topic).sort_values("favorable_pct",ascending=False)
        table([level.replace("_"," "),"Valid n","Favorable","95% CI","Favorability status","Mean"],
              [(r.group,int(r.n_a),f"{r.favorable_pct:.1f}%",f"{r.favorable_lower:.1f} – {r.favorable_upper:.1f}%",
                r.reporting_status,number(r.estimate,status=r.mean_status)) for r in groups.itertuples()])
        note("Group means are suppressed. Combining them with historical results could reveal scores from very small groups. Favorability is still reportable.",True)


def trends(data):
    title("Longitudinal trends","Change in mean scores from Wave 1 to Wave 2 across Meridian.")
    sets=[scores(data,k) for k in CHANGES]
    with st.container(key="panel_trends"):
        head("Change and uncertainty","<b style='color:#235484'>● &nbsp;All valid respondents</b> &nbsp; &nbsp; "
             "<b style='color:#99581f'>◆ &nbsp;Matched employees</b> &nbsp; · &nbsp; Lines show 95% intervals.")
        intervals(list(zip(["Population","Matched"],sets)),"Wave 2 − Wave 1")
    if all(((d.lower<=0)&(d.upper>=0)).all() for d in sets):
        note("<b>Every interval includes zero.</b> These results leave the direction of change uncertain. "
             "Matched comparisons use employees with valid scores in both waves.")
    with st.container(key="panel_sample"):
        head("Comparison details","Population intervals account for people who responded twice. Matched counts vary by measure.")
        kind=choice("Respondent population",CHANGES,"population")
        table(["Measure","Wave 1 n","Wave 2 n","Change","95% CI","Favorable change"],
              [(NAMES[r.measure],int(r.n_a),int(r.n_b),f"{r.estimate:+.3f}",
                f"{r.lower:+.3f} to {r.upper:+.3f}",f"{r.favorable_delta_pp:+.2f} pp")
               for r in sets[CHANGES.index(kind)].itertuples()])
        caption("pp = percentage points. Each confidence interval covers a single comparison.")


def retention(data):
    title("Retention insights","The outcome is self-reported intent to stay. The model does not predict actual exits.")
    coef=data["wave_adjusted_model"].rename(columns={"term":"measure"})
    coef=coef[coef.measure.isin(EXPERIENCE)].sort_values("estimate",ascending=False)
    assoc=data["intent_to_stay_associations"].set_index("construct").correlation
    top=coef.iloc[0]
    with st.container(key="panel_effect"):
        head("Associations with intent to stay","Change in intent per scale point, adjusted for wave · 95% intervals clustered by employee")
        plot,details=st.columns([1,1.28])
        with plot:
            intervals([("Slope",coef)],"Adjusted slope")
        with details:
            table(["Dimension","Historical r","Adjusted slope","Clustered SE","95% CI"],
                  [(NAMES[r.measure],f"{assoc[r.measure]:.3f}",f"{r.estimate:.3f}",f"{r.clustered_se:.3f}",
                    f"{r.lower:.3f} – {r.upper:.3f}") for r in coef.itertuples()])
        note(f"<b>{NAMES[top.measure]}</b> had the largest adjusted slope ({top.estimate:.3f}). "
                 f"The model used {top.records:,} records from {top.employees:,} employees. These associations cannot establish causality.")
        caption("Historical correlations (r) use original scoring. Adjusted slopes use the revised three-of-four rule.")
    with st.container(key="panel_models"):
        head("Predictive validation","Lower RMSE and MAE indicate smaller errors. R² uses the test sample mean.")
        v=data["validation"]
        table(["Design","Test rows","Employees","Overlap rows","RMSE","MAE","R²"],
              [(r.design,r.test_rows,r.test_employees,r.overlap_rows,f"{r.rmse:.3f}",f"{r.mae:.3f}",f"{r.r2:.3f}")
               for r in v.itertuples()])
        caption("Overlap counts test rows from training employees. Grouped splits separate employees. "
                   "Temporal models apply Wave 1 coefficients to Wave 2 experiences and estimate same-wave intent. "
                   "Employees unseen during training include prior respondents excluded from the model and first-time respondents. Temporal subsets overlap their totals. Test populations differ across designs.")


def feedback(data):
    title("AI feedback analysis","Model estimates from held-out synthetic comments.")
    note("<b>No predictions have been human verified.</b> The model flags uncertain results for review. "
         "Different acceptance rates can skew comparisons. These estimates cannot represent the workforce.",True)
    review=data["review_by_wave"].iloc[0]
    themes=data["themes_by_wave"]
    first=themes.iloc[0]
    metrics(("Wave 1 accepted",str(first.n_a),f"Of {review.n_a} held out",None),
            ("Wave 1 flagged",f"{review.pct_a:.1f}%",f"{review.count_a} comments",None),
            ("Wave 2 accepted",str(first.n_b),f"Of {review.n_b} held out",None),
            ("Wave 2 flagged",f"{review.pct_b:.1f}%",f"{review.count_b} comments",None))
    with st.container(key="panel_themes"):
        head("Automatically accepted estimates","<b style='color:#235484'>■ Wave 1</b> &nbsp; &nbsp; "
             "<b style='color:#99581f'>■ Wave 2</b> &nbsp; · &nbsp; TF-IDF and logistic regression")
        mode=choice("Feedback measure",["Themes","Sentiment"],"mode")
        rows=themes if mode=="Themes" else data["sentiment_by_wave"]
        if mode=="Themes":
            caption("A comment can mention more than one theme. Mention rates measure frequency. They do not indicate approval.")
        else:
            caption("Each comment receives one tone. Suggestions can be neutral.")
        plot,details=st.columns([1,1.28])
        with plot:
            comparison(rows)
        with details:
            table(["Label","Wave 1","Wave 2","Change","Reporting status"],
                  [(NAMES.get(r.label,r.label.title()),f"{r.pct_a:.1f}%",f"{r.pct_b:.1f}%",
                    f"{r.change_pp:+.1f} pp",r.reporting_status) for r in rows.itertuples()])
        if rows.reporting_status.eq(CAUTION).any():
            caption("Caution indicates a small count in at least one wave. Interpret the change carefully.")
    with st.container(key="panel_ai"):
        head("Generalization to unfamiliar language","Macro F1 gives each label equal weight. All predictions include flagged cases.")
        m=data["metrics"]
        table(["Model","Evaluation","Cases","Theme F1","Tone F1","Exact themes","Flagged"],
              [("TF-IDF" if r.model=="tfidf" else "Word vectors",r.split.title(),r.n,
                f"{r.theme_macro_f1:.3f}",f"{r.sentiment_macro_f1:.3f}",f"{r.subset_accuracy:.1%}",
                f"{r.review_rate:.1%}") for r in m[m.scope=="all"].itertuples()])
        caption("The challenge set uses separately authored scenarios. TF-IDF supports interpretable, repeatable reporting without a pretrained package. Word vectors achieved higher theme macro F1.")
    with st.expander("Performance by label and automatic decision"):
        sample=st.selectbox("Evaluation set",["test","challenge"],format_func=str.title)
        results=data["review_performance"]
        table(["Model","Decision","Coverage","Theme F1","Tone F1"],
              [(r.model,r.decision.replace("_"," "),f"{r.coverage:.1%}",f"{r.theme_macro_f1:.3f}",
                f"{r.sentiment_macro_f1:.3f}") for r in results[results.split==sample].itertuples()])
        cls=data["class_scores"]
        table(["Label","Model","Precision","Recall","F1"],
              [(NAMES.get(r.label,r.label.title()),r.model,f"{r.precision:.3f}",f"{r.recall:.3f}",f"{r.f1:.3f}")
               for r in cls[cls.split==sample].itertuples()])


def research(data):
    wave=title("Research & measurement","Reliability and factor structure of the synthetic survey.",wave=True)
    m=data["measurement"]
    m=m[m.wave==wave]
    sim=data["factor_similarity"].set_index("measure").tucker_congruence
    with st.container(key="panel_rel"):
        head("Scale reliability",f"{wave} · Complete item sets per scale. Congruence compares both waves.")
        table(["Measure","Complete n","Raw α","Mean item r","Spearman–Brown","Congruence"],
              [(NAMES[r.measure],r.complete_n,f"{r.raw_alpha:.3f}",f"{r.mean_interitem_r:.3f}",
                number(r.spearman_brown,".3f"),number(sim.get(r.measure),".3f")) for r in m.itertuples()])
        caption("Spearman–Brown is reported only for two-item intent to stay. Congruence applies only to the six experience factors.")
    note("A usable survey needs 22 of 27 Likert items. Experience means require three of four items. Intent to stay requires both items. A favorable score is at least 4 out of 5.")
    with st.container(key="panel_fac"):
        head("Exploratory factor loadings","Minimum residual extraction · Polychoric correlations · Oblimin rotation")
        label=st.selectbox("Item family",EXPERIENCE,format_func=NAMES.get)
        prefix=dict(zip(EXPERIENCE,["eng","mgr","psy","grw","wrk","blg"]))[label]
        d=data["factor_loadings"]
        d=d[(d.wave==wave)&d["item"].str.startswith(prefix+"_")]
        table(["Item","Engagement","Manager","Safety","Growth","Workload","Belonging"],
              [[r.item]+[f"{getattr(r,k):.3f}" for k in EXPERIENCE] for r in d.itertuples()],
              highlight=EXPERIENCE.index(label)+1)
        caption("Shading marks the selected family’s aligned factor. High similarity alone cannot establish measurement invariance.")
    note("<b>Interpretation limits.</b> The simulation links intent to experience by design and does not model persistent individual traits across waves. "
             "Missing items and shifts in who responds can change estimates. Subgroup comparisons are exploratory.")


def governance(data):
    title("Data privacy & governance","What the platform displays, withholds and leaves unavailable.")
    policies([
        ("Fewer than 10 · Suppressed","The threshold uses distinct respondents with a valid score. A comparison requires enough respondents on both sides. A matched change also requires enough pairs."),
        ("10–19 · Use caution","Small samples produce less precise estimates. The feedback tables also flag small predicted counts or complements in either wave."),
        ("20 or more · Reportable","A large denominator alone does not guarantee publication. Related results may still reveal a small group by subtraction."),
        ("Why a mean may be hidden","Pooled historical results and new wave totals can reveal excluded scores. Business unit and department experience means and their population changes remain suppressed."),
        ("Unavailable or zero","Unavailable means the statistic was not computed or does not apply. Suppressed means it was deliberately withheld. A displayed zero is a measured value at the stated precision."),
        ("Approved comparisons","Select one organizational level and one dimension at a time. Job level, manager status, tenure and work arrangement overlap the approved hierarchy and require separate review."),
        ("Responsible use of AI","Estimates cover automatically accepted test comments. Flags await human review. Never use a prediction to classify, rank or intervene with an individual."),
        ("Data boundary","The app reads a fixed set of aggregate tables. It has no comment search, employee records, downloads or live model calls. New releases require a fresh disclosure review.")
    ])
    note("Use these synthetic findings to explore research methods and organizational patterns. They provide no basis for decisions about a person.")
    with st.container(key="panel_about"):
        attribution(about=True)
