"""A closed set of views over the reviewed release. Never aggregate new groups."""
import pandas as pd

NAMES = dict(engagement="Engagement", manager_effectiveness="Manager effectiveness",
             psychological_safety="Psychological safety", growth_development="Growth & development",
             workload_sustainability="Workload sustainability", belonging="Belonging",
             intent_to_stay="Intent to stay", other="Other")
EXPERIENCE = tuple(NAMES)[:6]
MEASURES = (*EXPERIENCE, "intent_to_stay")
WAVES = ("Wave 1", "Wave 2")
LEVELS = ("Overall", "Business_unit", "Department")
CHANGES = ("Population change", "Matched change")
HIDDEN, CAUTION, FULL = "Suppressed", "Reportable with caution", "Fully reportable"


class InvalidRelease(ValueError):
    pass


def require(ok):
    if not ok:
        raise InvalidRelease("Outside the approved release")


def validate(tables):
    for df in tables.values():
        if "reporting_status" in df:
            require(df.reporting_status.isin([FULL, CAUTION]).all())  # fixed release, no suppressed rows
    s = tables["organizational_scores"]
    require(s.level.isin(LEVELS).all() and s.measure.isin(MEASURES).all())
    require(not s.duplicated(["level","group","measure","comparison"]).any())
    require((s.n_a >= 10).all() and (s.n_b.dropna() >= 10).all())
    protected = (s.level != "Overall") & s.measure.isin(EXPERIENCE) & (s.comparison != "Matched change")
    require((s.mean_status == HIDDEN).equals(protected))
    require(s.loc[protected, ["estimate","lower","upper"]].isna().all().all())
    require(s.loc[~protected, ["estimate","lower","upper"]].notna().all().all())
    p = tables["participation"]
    require((p.usable >= 10).all() and (p.usable <= p.invited).all())
    require((p.response_pct - 100*p.usable/p.invited).abs().max() < 1e-8)
    for key in ("sentiment_by_wave", "themes_by_wave","review_by_wave"):
        t = tables[key]
        require((t.human_verified=="no").all())
        for suffix in ("a","b"):
            n, k = t["n_"+suffix], t["count_"+suffix]
            require((k>=10).all() and (n-k>=10).all())
            require((t["pct_"+suffix]-100*k/n).abs().max() < 1e-8)
            require((t.loc[k<20,"reporting_status"]==CAUTION).all())
    require((tables["review_performance"].human_verified_n==0).all())


def scores(tables, comparison, level="Overall", measure=None):
    require(level in LEVELS and comparison in WAVES+CHANGES)
    require(measure is None or measure in MEASURES)
    require(level=="Overall" or (comparison in WAVES and measure is not None))
    s = tables["organizational_scores"]
    view = s[(s.level==level) & (s.comparison==comparison)]
    if measure:
        view = view[view.measure==measure]
    require(not view.empty)
    return view.copy()


def participation(tables, wave, level):
    require(level in LEVELS and wave in WAVES)
    p = tables["participation"]
    return p[(p.wave==wave) & (p.level==level)].copy()


def number(x, spec=".2f", status=FULL, suffix=""):
    if status==HIDDEN:
        return HIDDEN
    if pd.isna(x):
        return "Unavailable"
    return format(x,spec)+suffix
