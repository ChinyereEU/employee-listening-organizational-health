import { useState } from "react";
import { author, pct, signed, number, type Wave } from "./data";
import d from "./generated/reports.json";
import { Links, Switch } from "./ui";
import { Section, Select, Grid, Note } from "./report-ui";
const model = (x: string) => (x === "tfidf" ? "TF-IDF" : "Word vectors");
const f = (v: number | null) => v?.toFixed(3);
export function Feedback() {
  const [mode, set] = useState(0),
    [sample, pick] = useState(0),
    [algorithm, choose] = useState(0);
  const split = sample ? "challenge" : "test";
  return (
    <>
      <Section
        title="Automatic review coverage"
        sub="Held-out synthetic comments · TF-IDF and logistic regression"
      >
        <div className="coverage">
          {d.coverage.map((r, i) => (
            <div key={i}>
              <b>
                Wave {i + 1} · {r.total} comments
              </b>
              <div className="track">
                <div style={{ width: pct(100 - r.rate, 5) }} />
              </div>
              {r.accepted} accepted ({pct(100 - r.rate)}) · {r.flagged} flagged
              ({pct(r.rate)})
            </div>
          ))}
        </div>
        <Note warn>
          <b>No predictions have been human verified.</b> Estimates cover
          automatically accepted comments only. Different flag rates can bias
          comparisons. These results cannot represent the workforce.
        </Note>
      </Section>
      <Section
        title={mode ? "Estimated tone" : "Estimated theme prevalence"}
        actions={
          <Switch
            label="Feedback measure"
            items={["Themes", "Sentiment"]}
            value={mode}
            onChange={set}
          />
        }
        sub={
          mode
            ? "One tone per comment. Suggestions may be neutral."
            : "A comment can mention several themes. Frequency does not indicate approval."
        }
      >
        <Grid
          name="Accepted comments"
          cols={["Label", "Wave 1", "Wave 2", "Change", "Status"]}
          rows={(mode ? d.sentiment : d.themes).map((r) => [
            r.label,
            ...r.shares.map((s, i) => (
              <div className="share">
                <span className="track">
                  <span
                    style={{
                      width: s.pct + "%",
                      background: i ? "#3555ad" : "#839abb",
                    }}
                  />
                </span>
                {pct(s.pct)} ({s.count})
              </div>
            )),
            signed(r.change, 1) + " pp",
            r.caution ? (
              <strong className="caution">Caution</strong>
            ) : (
              "Fully reportable"
            ),
          ])}
        />
        <p className="desc">
          Bars show 0–100% of accepted comments. Counts appear in parentheses.
          Changes use percentage points. Caution indicates a small count or
          complement.
        </p>
      </Section>
      <Section
        title="Generalization to unfamiliar language"
        actions={
          <Switch
            label="Evaluation set"
            items={["Test", "Challenge"]}
            value={sample}
            onChange={pick}
          />
        }
        sub="All predictions including flags · Macro F1 weights labels equally. Challenge scenarios were authored separately and held out from tuning."
      >
        <Grid
          name="Evaluation"
          cols={[
            "Model",
            "Cases",
            "Theme F1",
            "Tone F1",
            "Exact themes",
            "Flagged",
          ]}
          rows={d.performance
            .filter((r) => r.split === split)
            .map((r) => [
              model(r.model),
              r.n,
              f(r.theme),
              f(r.tone),
              pct(r.exact * 100),
              pct(r.flagged * 100),
            ])}
        />
        <Note>
          Word vectors achieved higher theme macro F1. TF-IDF supports
          interpretable, repeatable reporting without a pretrained package.
          Synthetic accuracy cannot establish real-world performance.
        </Note>
        <Grid
          name="Review decisions"
          cols={[
            "Model",
            "Decision",
            "Cases",
            "Coverage",
            "Theme F1",
            "Tone F1",
          ]}
          rows={d.decisions
            .filter((r) => r.split === split)
            .map((r) => [
              model(r.model),
              r.flagged ? "Flagged" : "Auto-accepted",
              r.n,
              pct(100 * r.coverage),
              f(r.theme),
              f(r.tone),
            ])}
        />
        <details>
          <summary>Performance by label</summary>
          <Switch
            label="Classifier"
            items={["TF-IDF", "Word vectors"]}
            value={algorithm}
            onChange={choose}
          />
          <Grid
            name="Label results"
            cols={["Label", "Precision", "Recall", "F1"]}
            rows={d.classes
              .filter(
                (r) =>
                  r.split === split &&
                  r.model === (algorithm ? "vectors" : "tfidf"),
              )
              .map((r) => [r.label, f(r.precision), f(r.recall), f(r.f1)])}
          />
        </details>
      </Section>
    </>
  );
}
export function Measurement({ wave }: { wave: Wave }) {
  const names = wave.dimensions.map((r) => r.label);
  const [family, set] = useState("All items");
  return (
    <>
      <Section
        title="Scale reliability"
        sub="Complete item sets per measure · Tucker congruence compares aligned factors across waves"
      >
        <Grid
          name="Reliability"
          cols={[
            "Measure",
            "Complete n",
            "Raw α",
            "Mean item r",
            "Spearman–Brown",
            "Congruence",
          ]}
          rows={d.reliability
            .filter((r) => r.wave === wave.wave)
            .map((r) => [
              r.label,
              number(r.n),
              f(r.alpha),
              f(r.interitem),
              f(r.spearman),
              f(r.congruence),
            ])}
        />
        <Note>
          Spearman–Brown applies to two-item intent only. Experience scores
          require three of four items. Intent requires both. Usable surveys
          require 22 of 27 Likert items. Favorable scores start at 4 of 5.
        </Note>
      </Section>
      <Section
        title="Factor loading matrix"
        actions={
          <Select
            name="Item family"
            choices={["All items", ...names]}
            value={family}
            change={set}
          />
        }
        sub="Polychoric correlations · Minimum residual extraction · Oblimin rotation. Deeper blue indicates larger absolute loadings."
      >
        <Grid
          name="Loadings"
          cols={[
            "Item",
            "Engagement",
            "Manager",
            "Safety",
            "Growth",
            "Workload",
            "Belonging",
          ]}
          rows={d.loadings
            .filter((r) => r.wave === wave.wave)
            .filter(
              (_, i) =>
                family === "All items" ||
                Math.floor(i / 4) === names.indexOf(family),
            )
            .map((r) => [
              r.item,
              ...r.values.map((v) => (
                <span
                  className="heat"
                  style={{
                    background: "rgba(66,116,199," + Math.abs(v) * 0.45 + ")",
                  }}
                >
                  {f(v)}
                </span>
              )),
            ])}
        />
        <Note>
          Congruence alone cannot establish measurement invariance. The
          simulation links intent to experience without persistent individual
          traits. Missing items and changing response composition may affect
          estimates.
        </Note>
      </Section>
    </>
  );
}
export function Governance() {
  return (
    <>
      <Section
        title="When results can be shared"
        sub="Thresholds use distinct respondents with a valid score. Comparisons require both sides to qualify, including enough pairs for matched changes."
      >
        <div className="rules">
          {[
            ["Below 10", "Suppressed", "Values and intervals are withheld."],
            [
              "10–19",
              "Use caution",
              "Small counts can produce unstable estimates.",
            ],
            [
              "20 or more",
              "Reportable after review",
              "Related results may still require suppression.",
            ],
          ].map(([a, b, c]) => (
            <div key={b}>
              <strong>{a}</strong>
              <b>{b}</b>
              {c}
            </div>
          ))}
        </div>
        <Note>
          Unavailable means a measure was inapplicable or absent. Suppressed
          means deliberately withheld. A displayed zero is a measured result at
          the stated precision.
        </Note>
      </Section>
      <Section title="Disclosure safeguards">
        {[
          [
            "Why are subgroup means suppressed?",
            "Combining pooled historical values with wave results could reveal scores from very small groups by subtraction. Complementary suppression protects business unit and department experience means and their population changes. Approved favorability remains available.",
          ],
          [
            "Which comparisons are allowed?",
            "Choose one level and dimension at a time. Job level, manager status, tenure and work arrangement overlap the approved hierarchy and require a new disclosure review.",
          ],
          [
            "How is feedback protected?",
            "Only aggregate estimates from automatically accepted held-out synthetic comments are reported. Small predicted counts or complements trigger protection. Flags indicate uncertainty. No prediction is human verified. Never rank or intervene with individuals using these results.",
          ],
          [
            "What reaches the browser?",
            "The build checks a fixed aggregate release. No employee records, raw comments, individual predictions, live models, uploads or export controls are provided. Public aggregates can be copied. Each new release requires joint review with historical results.",
          ],
        ].map(([q, a], i) => (
          <details key={q} open={i === 0}>
            <summary>{q}</summary>
            <p>{a}</p>
          </details>
        ))}
      </Section>
      <Section
        title="About the project"
        sub={
          author +
          " created this independent analytics portfolio. Meridian Workforce Solutions is fictional. All employee records, survey responses and comments are synthetic. Findings illustrate research methods and cannot support decisions about actual employees."
        }
      >
        <Links />
      </Section>
    </>
  );
}
