import { useState } from "react";
import { waves, number, ci, pct, uncertain, type Wave } from "./data";
import d from "./generated/reports.json";
import { Switch, type Open } from "./ui";
import { Section, Grid, RangePlot, Note } from "./report-ui";
export function People({ wave, open }: { wave: Wave; open: Open }) {
  const [level, set] = useState(0),
    [label, pick] = useState(wave.dimensions[0].label);
  const levels = ["Business unit", "Department"];
  const groups = d.grouped
    .filter(
      (r) =>
        r.wave === wave.wave && r.level === levels[level] && r.label === label,
    )
    .sort((a, b) => b.favorable.value - a.favorable.value);
  return (
    <>
      <Section
        title="Organization-wide scores"
        sub="Select a dimension for group comparisons. Favorable means a score of at least 4 out of 5."
      >
        <div className="dimensions">
          {wave.dimensions.map((r) => (
            <button
              key={r.label}
              aria-pressed={label === r.label}
              onClick={() => pick(r.label)}
            >
              {r.label}
              <strong>{r.mean.value.toFixed(2)}</strong>
              {pct(r.favorable.value)} favorable<small>n = {number(r.n)}</small>
            </button>
          ))}
        </div>
      </Section>
      <Section
        title={label}
        actions={
          <Switch
            items={levels}
            value={level}
            onChange={set}
            label="Reporting level"
          />
        }
        sub="Fully reportable favorable shares · Valid scores per group"
      >
        <RangePlot
          rows={groups.map((r) => ({
            label: r.group,
            detail: "n = " + number(r.n),
            points: [r.favorable],
          }))}
          domain={[0, 48]}
          full={[0, 100]}
          unit="%"
          decimals={1}
          title="Favorable"
        />
        <Note warn>
          Group means are suppressed. Combined with historical results they
          could reveal small groups. Comparisons are exploratory.
        </Note>
      </Section>
      <Section
        title="Score details"
        sub="Select a name for scoring rules and population changes."
      >
        <Grid
          name="Overall scores"
          cols={[
            "Dimension",
            "Valid n",
            "Mean",
            "95% CI",
            "Favorable",
            "95% CI (%)",
          ]}
          rows={wave.dimensions.map((r) => [
            <button className="links" onClick={() => open(r)}>
              {r.label}
            </button>,
            number(r.n),
            r.mean.value.toFixed(2),
            ci(r.mean),
            pct(r.favorable.value),
            ci(r.favorable, 1),
          ])}
        />
      </Section>
    </>
  );
}
export function Trends() {
  const [mode, set] = useState(0);
  const k = mode ? "favorable" : "mean";
  const series = waves.map((w) => [...w.dimensions, w.intent]);
  const rows = d.matched.map((r, i) => ({
    label: r.label,
    detail:
      series.map((w) => number(w[i].n)).join(" / ") +
      " · " +
      number(r.n) +
      " pairs",
    points: [series[1][i].change![k], r[k]],
  }));
  return (
    <Section
      title="Wave 2 minus Wave 1"
      actions={
        <Switch
          label="Change measure"
          items={["Mean", "Favorable"]}
          value={mode}
          onChange={set}
        />
      }
      sub="Counts show Wave 1 / Wave 2 and matched pairs. The dashed line marks no change."
    >
      <RangePlot
        title={mode ? "Change (pp)" : "Points"}
        rows={rows}
        domain={mode ? [-10, 10] : [-0.2, 0.2]}
        full={mode ? [-100, 100] : [-4, 4]}
        decimals={mode ? 2 : 3}
        legend={["All valid respondents", "Matched employees"]}
      />
      <Note>
        {rows.every((r) => r.points.every(uncertain)) && (
          <b>All intervals include zero. </b>
        )}
        Population intervals account for repeat respondents. Matched results use
        valid scores in both waves. Each interval covers one comparison.
        Favorable changes use percentage points (pp).
      </Note>
    </Section>
  );
}
export function Retention() {
  const [mode, set] = useState(0);
  const effects = [...d.effects].sort(
      (a, b) => b.coefficient.value - a.coefficient.value,
    ),
    top = effects[0];
  return (
    <>
      <Section
        title="Associations with intent to stay"
        sub={
          number(top.records) +
          " records · " +
          number(top.employees) +
          " employees · Adjusted for wave and other dimensions"
        }
        actions={
          <Switch
            label="Associations"
            value={mode}
            onChange={set}
            items={["Slopes", "Details"]}
          />
        }
      >
        {mode ? (
          <Grid
            name="Coefficients"
            cols={[
              "Dimension",
              "Historical r",
              "Slope",
              "Clustered SE",
              "95% CI",
            ]}
            rows={effects.map((r) => [
              r.label,
              r.correlation.toFixed(3),
              r.coefficient.value.toFixed(3),
              r.se.toFixed(3),
              ci(r.coefficient, 3),
            ])}
          />
        ) : (
          <RangePlot
            title="Slope"
            domain={[0, 0.32]}
            rows={effects.map((r) => ({
              label: r.label,
              detail: "Clustered SE " + r.se.toFixed(3),
              points: [r.coefficient],
            }))}
          />
        )}
        <Note>
          <b>{top.label} has the largest adjusted slope.</b> Slopes estimate
          differences in self-reported intent per scale point with
          employee-clustered uncertainty. Historical correlations use original
          scoring. Revised slopes require three of four items. Associations
          cannot establish causality or predict actual exits.
        </Note>
      </Section>
      <Section
        title="Prediction across test populations"
        sub="Lower RMSE and MAE indicate smaller errors. R² uses the test mean. Overlap counts test rows from employees seen during training."
      >
        <Grid
          name="Validation"
          cols={[
            "Design",
            "Train rows",
            "Test rows",
            "Employees",
            "Overlap",
            "RMSE",
            "MAE",
            "R²",
          ]}
          rows={d.tests.map((r) => [
            r.design,
            r.train,
            r.n,
            r.employees,
            r.overlap,
            ...[r.rmse, r.mae, r.r2].map((x) => x.toFixed(3)),
          ])}
        />
        <Note>
          Grouped splits separate employees. Temporal validation applies Wave 1
          coefficients to Wave 2 experiences to estimate same-wave intent.
          Unseen employees include prior respondents excluded from training and
          first responses. Subsets overlap totals. Different test populations
          limit direct comparisons.
        </Note>
      </Section>
    </>
  );
}
