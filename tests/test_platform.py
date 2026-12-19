"""Compare the fixed UI release against originals without reading any microdata."""
from pathlib import Path
import sys
import re
from html import unescape
import shutil
import tempfile
import unittest
from unittest.mock import patch
from streamlit.testing.v1 import AppTest

ROOT=Path(__file__).resolve().parents[1]
APP=ROOT/"app"
sys.path.insert(0,str(APP))
import charts
from release import load, FILES, DATA
from privacy import (validate, InvalidRelease, HIDDEN, scores, participation,
                     number, LEVELS, WAVES, EXPERIENCE, NAMES, CHANGES)


class Release(unittest.TestCase):
    def test_agreement(self):
        data=load()
        for name in FILES:
            file=name+".csv"
            source=[p/file for p in (ROOT/"outputs",ROOT/"outputs/phase2",ROOT/"ai/outputs/phase3")
                    if (p/file).exists()]
            self.assertEqual(len(source),1)
            self.assertEqual(source[0].read_bytes(),(DATA/file).read_bytes())
            self.assertFalse({"employee_id","id","text","comment","predicted_themes","confidence"} & set(data[name]))
        for wave in WAVES:
            for level in LEVELS:
                p=participation(data,wave,level)
                self.assertEqual(p.usable.sum(),participation(data,wave,"Overall").usable.iloc[0])
                for measure in EXPERIENCE:
                    d=scores(data,wave,level,measure)
                    self.assertEqual(len(d),len(p))
                    if level!="Overall":
                        self.assertTrue(d[["estimate","lower","upper"]].isna().all().all())

    def test_fail_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp)/"data"
            shutil.copytree(DATA,folder)
            f=folder/"participation.csv"
            f.rename(folder/"missing")
            with self.assertRaises(InvalidRelease):
                load(folder)
            (folder/"missing").rename(f)
            f.write_text("invalid,incompatible")
            with self.assertRaises(InvalidRelease):
                load(folder)
        d=load()
        for args in [("Wave 3",),("Wave 1","job_level","engagement"),
                     ("Population change","Department","engagement"),("Wave 2","Business_unit","bad"),
                     ("Wave 1","Department",None)]:
            with self.assertRaises(InvalidRelease):
                scores(d,*args)
        s=d["organizational_scores"]
        s.loc[s.mean_status==HIDDEN,"estimate"]=0
        with self.assertRaises(InvalidRelease):
            validate(d)
        self.assertEqual(number(0),"0.00")
        self.assertEqual(number(None),"Unavailable")
        self.assertEqual(number(0,status=HIDDEN),HIDDEN)

    def test_plot_payloads(self):
        data=load()
        def inspect():
            fig=output.call_args.args[0]
            self.assertFalse(output.call_args.kwargs["config"]["displayModeBar"])
            self.assertNotRegex(fig.to_json(),r"employee_id|predicted_themes|comment_01|EMP[0-9]+|Suppressed")
            return fig.data
        with patch.object(charts.st,"plotly_chart") as output:
            for wave in WAVES:
                p=participation(data,wave,"Department")
                charts.participation_chart(p,participation(data,wave,"Overall").iloc[0].response_pct)
                self.assertEqual(list(inspect()[0].x), sorted(p.response_pct))
            series=[(k,scores(data,k)) for k in CHANGES]
            charts.intervals(series,"test")
            for trace,(_,frame) in zip(inspect(),series):
                self.assertEqual(list(trace.x),frame.estimate.tolist())
                self.assertEqual([list(row) for row in trace.customdata],frame[["lower","upper"]].values.tolist())
            for key in ("themes_by_wave","sentiment_by_wave"):
                rows=data[key]
                charts.comparison(rows)
                for trace,col in zip(inspect(),("pct_a","pct_b")):
                    self.assertEqual(list(trace.x),rows[col].tolist())
                    self.assertIsNone(trace.customdata)
            with self.assertRaises(InvalidRelease):
                charts.intervals([("test",scores(data,"Wave 1","Department","engagement"))],"test")

    def test_unavailable_screen(self):
        with patch("release.load",side_effect=InvalidRelease("private error detail")):
            page=AppTest.from_file(str(APP/"main.py")).run()
            self.assertFalse(page.exception)
            self.assertEqual(len(page.error),1)
            self.assertNotIn("private error detail",page.error[0].value)
            self.assertFalse(page.get("plotly_chart"))

    def test_pages(self):
        app=AppTest.from_file(str(APP/"main.py"),default_timeout=15).run()
        d=load()
        def ok():
            self.assertFalse(app.exception)
            self.assertFalse(app.error)
            self.assertEqual(len(app.button),7)
            # AppTest 1.51 serializes even single-selection segments as lists.
            for group in app.get("button_group"):
                if isinstance(group.value,str):
                    group.set_value([group.value])
        def html():
            return " ".join(el.proto.body for el in app.get("html"))
        def displayed(*values):
            page=html()
            for value in values:
                self.assertTrue(str(value) in page, f"Missing displayed result {value}")
        def row_matches(*cells):
            rows=re.findall(r"<tr>(.*?)</tr>",html())
            expected=list(map(str,cells))
            actual=[list(map(unescape,re.findall(r"<td[^>]*>(.*?)</td>",row))) for row in rows]
            self.assertTrue(expected in actual,expected)
        def goto(i):
            app.button[i].click().run()
            ok()
        ok()
        for w in WAVES:
            app.get("button_group")[0].set_value([w]).run()
            ok()
            p=participation(d,w,"Overall").iloc[0]
            displayed(f"{p.usable:,}",f"{p.invited:,}",f"{p.response_pct:.2f}%")
            for r in scores(d,w).itertuples():
                displayed(f"{r.estimate:.2f}",f"{int(r.n_a):,}")
                if r.measure in EXPERIENCE:
                    displayed(f"{r.lower:.2f} – {r.upper:.2f}")
                else:
                    displayed(f"{r.favorable_pct:.1f}%")
            for level in LEVELS[1:]:
                for r in participation(d,w,level).itertuples():
                    row_matches(r.group,r.invited,r.usable,f"{r.response_pct:.2f}%",r.reporting_status)
        goto(1)
        for wave in WAVES:
            app.get("button_group")[0].set_value([wave]).run()
            ok()
            for r in scores(d,wave).itertuples():
                if r.measure in EXPERIENCE:
                    row_matches(NAMES[r.measure],int(r.n_a),f"{r.estimate:.2f}",f"{r.lower:.2f} – {r.upper:.2f}",
                                f"{r.favorable_pct:.1f}%",f"{r.favorable_lower:.1f} – {r.favorable_upper:.1f}%",r.reporting_status)
            for level in LEVELS[1:]:
                app.selectbox[0].set_value(level).run()
                ok()
                for k in EXPERIENCE:
                    app.selectbox[1].set_value(k).run()
                    ok()
                    frame=scores(d,wave,level,k)
                    self.assertEqual(html().count(">Suppressed<"),len(frame))
                    for r in frame.itertuples():
                        row_matches(r.group,int(r.n_a),f"{r.favorable_pct:.1f}%",
                                  f"{r.favorable_lower:.1f} – {r.favorable_upper:.1f}%",r.reporting_status,HIDDEN)
        goto(2)
        for name in CHANGES:
            app.get("button_group")[0].set_value([name]).run()
            ok()
            for r in scores(d,name).itertuples():
                row_matches(NAMES[r.measure],int(r.n_a),int(r.n_b),f"{r.estimate:+.3f}",f"{r.lower:+.3f} to {r.upper:+.3f}",
                          f"{r.favorable_delta_pp:+.2f} pp")
        goto(3)
        for r in d["validation"].itertuples():
            row_matches(r.design,r.test_rows,r.test_employees,r.overlap_rows,f"{r.rmse:.3f}",f"{r.mae:.3f}",f"{r.r2:.3f}")
        for r in d["wave_adjusted_model"].itertuples():
            if r.term in EXPERIENCE:
                corr=d["intent_to_stay_associations"].set_index("construct").loc[r.term,"correlation"]
                row_matches(NAMES[r.term],f"{corr:.3f}",f"{r.estimate:.3f}",f"{r.clustered_se:.3f}",f"{r.lower:.3f} – {r.upper:.3f}")
        goto(4)
        for r in d["metrics"].itertuples():
            if r.scope=="all":
                row_matches("TF-IDF" if r.model=="tfidf" else "Word vectors",r.split.title(),r.n,
                            f"{r.theme_macro_f1:.3f}",f"{r.sentiment_macro_f1:.3f}",f"{r.subset_accuracy:.1%}",f"{r.review_rate:.1%}")
        flags=d["review_by_wave"].iloc[0]
        displayed(flags.n_a-flags.count_a,flags.n_b-flags.count_b,flags.n_a,flags.n_b,
                  flags.count_a,flags.count_b,f"{flags.pct_a:.1f}%",f"{flags.pct_b:.1f}%")
        for mode in ("Themes","Sentiment"):
            app.get("button_group")[0].set_value([mode]).run()
            ok()
            for split in ("test","challenge"):
                app.selectbox[0].set_value(split).run()
                ok()
                for r in d[mode.lower()+"_by_wave"].itertuples():
                    row_matches(NAMES.get(r.label,r.label.title()),f"{r.pct_a:.1f}%",f"{r.pct_b:.1f}%",f"{r.change_pp:+.1f} pp",r.reporting_status)
                for r in d["review_performance"].itertuples():
                    if r.split==split:
                        row_matches(r.model,r.decision.replace("_"," "),f"{r.coverage:.1%}",f"{r.theme_macro_f1:.3f}",f"{r.sentiment_macro_f1:.3f}")
                for r in d["class_scores"].itertuples():
                    if r.split==split:
                        row_matches(NAMES.get(r.label,r.label.title()),r.model,f"{r.precision:.3f}",f"{r.recall:.3f}",f"{r.f1:.3f}")
        goto(5)
        congruence=d["factor_similarity"].set_index("measure").tucker_congruence
        for wave in WAVES:
            app.get("button_group")[0].set_value([wave]).run()
            ok()
            for r in d["measurement"].itertuples():
                if r.wave==wave:
                    row_matches(NAMES[r.measure],r.complete_n,f"{r.raw_alpha:.3f}",f"{r.mean_interitem_r:.3f}",number(r.spearman_brown,".3f"),number(congruence.get(r.measure),".3f"))
            for k in EXPERIENCE:
                app.selectbox[0].set_value(k).run()
                ok()
                loadings=d["factor_loadings"]
                for r in loadings[loadings.wave==wave].nlargest(4,k).itertuples():
                    row_matches(r.item,*(f"{getattr(r,col):.3f}" for col in EXPERIENCE))
        goto(6)
        goto(0)


if __name__=="__main__":
    unittest.main()
