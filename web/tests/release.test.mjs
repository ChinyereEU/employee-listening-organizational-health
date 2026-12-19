import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync, readdirSync } from "node:fs";
import { parse } from "csv-parse/sync";
import { source, project, verified } from "../scripts/project.mjs";

const released = JSON.parse(readFileSync("src/generated/overview.json"));
const original = (name) =>
  parse(readFileSync("../outputs/phase2/" + name + ".csv"), { columns: true });
test("every displayed series, n and interval matches Phase 2 independently", () => {
  assert.equal(released.length, 2);
  const rates = original("participation");
  const scores = original("organizational_scores");
  for (const [i, w] of released.entries()) {
    assert.equal(w.wave, "Wave " + (i + 1));
    const rows = rates.filter(
      (x) => x.wave === w.wave && ["Overall", "Department"].includes(x.level),
    );
    assert.deepEqual(
      [w.total, ...w.departments],
      rows.map((r) => ({
        label: r.group,
        usable: +r.usable,
        invited: +r.invited,
        rate: +r.response_pct,
      })),
    );
    const dims = [...w.dimensions, w.intent];
    const labels = [
      "Engagement",
      "Manager effectiveness",
      "Psychological safety",
      "Growth & development",
      "Workload sustainability",
      "Belonging",
      "Intent to stay",
    ];
    assert.deepEqual(
      dims.map((r) => r.label),
      labels,
    );
    const ordered = scores.filter(
      (r) => r.level === "Overall" && r.comparison === w.wave,
    );
    const range = (value, lower, upper) => ({
      value: +value,
      lower: +lower,
      upper: +upper,
    });
    for (const [j, s] of ordered.entries()) {
      const d = scores.find(
        (r) =>
          r.level === "Overall" &&
          r.comparison === "Population change" &&
          r.measure === s.measure,
      );
      const row = dims[j];
      assert.deepEqual(row, {
        n: +s.n_a,
        label: labels[j],
        mean: range(s.estimate, s.lower, s.upper),
        favorable: range(s.favorable_pct, s.favorable_lower, s.favorable_upper),
        change: i
          ? {
              mean: range(d.estimate, d.lower, d.upper),
              favorable: range(
                d.favorable_delta_pp,
                d.favorable_lower,
                d.favorable_upper,
              ),
            }
          : null,
      });
      if (j < 6) {
        if (i)
          assert(
            row.change.mean.lower >= -0.16 && row.change.mean.upper <= 0.16,
          );
        assert(row.mean.lower >= 2.8 && row.mean.upper <= 3.2);
        assert(row.favorable.lower >= 15 && row.favorable.upper <= 35);
      }
    }
  }
});
test("only approved shapes reach the client", () => {
  const rates = source("participation"),
    scores = source("organizational_scores");
  assert.deepEqual(project(rates, scores), released);
  for (const r of [...rates, ...scores]) r.employee_id = "NEVER_PUBLISH";
  for (const r of scores.filter((r) => r.level !== "Overall"))
    r.estimate = "NEVER_PUBLISH";
  assert.deepEqual(project(rates, scores), released);
  for (const mutate of [
    (r, s) => (s[0].mean_status = "Suppressed"),
    (r, s) => (s[0].lower = ""),
    (r, s) => (s[0].n_a = "9"),
    (r, s) =>
      (r.find((x) => x.level === "Department").reporting_status =
        "Reportable with caution"),
    (r, s) => s.push(s[0]),
    (r, s) => (r[0].usable = "1"),
  ]) {
    const a = structuredClone(rates),
      b = structuredClone(scores);
    mutate(a, b);
    assert.throws(() => project(a, b));
  }
});
test("static build has only entry, bundled code, font and unchanged logo", () => {
  assert.deepEqual(readdirSync("dist").sort(), ["assets", "index.html"]);
  const files = readdirSync("dist/assets");
  assert.equal(files.filter((f) => f.endsWith(".png")).length, 1);
  for (const file of files) {
    assert.match(
      file,
      /^(index|charts|react|inter-latin-wght-normal|meridian)-[\w-]+\.(js|css|woff2|png)$/,
    );
    const bytes = readFileSync("dist/assets/" + file);
    if (file.endsWith(".png"))
      assert.deepEqual(bytes, verified("meridian_brand_logo.png"));
    if (file.endsWith(".js"))
      assert.doesNotMatch(
        bytes.toString(),
        /employee_id|predicted_themes|comment_text|EMP\d{5}|Business_unit|Matched change|mean_status|organizational_scores|\.csv\b|outputs\/private/,
      );
  }
});

import { reports } from "../scripts/project.mjs";
const d = JSON.parse(readFileSync("src/generated/reports.json"));
test("wave dates and all fourteen immutable sources agree with project originals", () => {
  const generator = readFileSync(
    "../scripts/02_generate_survey_population.R",
    "utf8",
  );
  const labels = readFileSync("src/data.ts", "utf8");
  for (const [i, date] of ["2025-10-15", "2026-04-15"].entries()) {
    assert(
      generator.includes("wave_" + (i + 1) + '_date = as.Date("' + date + '")'),
    );
    assert(
      labels.includes(
        new Date(date).toLocaleDateString("en-US", {
          timeZone: "UTC",
          month: "short",
          day: "numeric",
          year: "numeric",
        }),
      ),
    );
  }
  const files = new Set();
  assert.deepEqual(
    reports((name) => {
      files.add(name);
      return source(name);
    }),
    d,
  );
  files.add("participation");
  assert.equal(files.size, 14);
  for (const name of files) {
    const paths = [
      "../outputs/",
      "../outputs/phase2/",
      "../ai/outputs/phase3/",
    ];
    const folder = paths.find((p) => readdirSync(p).includes(name + ".csv"));
    assert.deepEqual(
      verified("data/" + name + ".csv"),
      readFileSync(folder + name + ".csv"),
    );
  }
});
test("group release excludes means, hidden fields, intersections and small counts", () => {
  assert.equal(d.grouped.length, 144);
  const all = original("organizational_scores");
  for (const r of d.grouped) {
    const key = r.label.toLowerCase().replace(" & ", " ").replaceAll(" ", "_");
    const s = all.find(
      (x) =>
        x.measure === key && x.group === r.group && x.comparison === r.wave,
    );
    assert.equal(s.mean_status, "Suppressed");
    assert.deepEqual(Object.keys(r), [
      "wave",
      "level",
      "group",
      "label",
      "n",
      "favorable",
    ]);
    assert.deepEqual(r.favorable, {
      value: +s.favorable_pct,
      lower: +s.favorable_lower,
      upper: +s.favorable_upper,
    });
    assert.equal(r.n, +s.n_a);
    assert(r.favorable.upper < 48);
  }
  for (const field of ["estimate", "lower", "upper", "mean_status", "n_a"]) {
    assert.throws(() =>
      reports((name) => {
        const rows = source(name);
        if (name === "organizational_scores")
          rows.find((x) => x.mean_status === "Suppressed")[field] = "1";
        return rows;
      }),
    );
  }
  assert.throws(() =>
    reports((name) => {
      const rows = source(name);
      if (name === "themes_by_wave") rows[0].count_a = "9";
      return rows;
    }),
  );
  assert.deepEqual(
    reports((name) =>
      source(name).map((r) => ({
        ...r,
        employee_id: "private",
        comment: "private",
      })),
    ),
    d,
  );
});
test("paired changes, regression, reliability, loadings and feedback estimates", () => {
  const pairs = original("organizational_scores").filter(
    (r) => r.level === "Overall" && r.comparison === "Matched change",
  );
  for (const [i, r] of d.matched.entries()) {
    const s = pairs[i];
    assert.deepEqual(
      [
        r.n,
        r.mean.value,
        r.mean.lower,
        r.mean.upper,
        r.favorable.value,
        r.favorable.lower,
        r.favorable.upper,
      ],
      [
        s.n_a,
        s.estimate,
        s.lower,
        s.upper,
        s.favorable_delta_pp,
        s.favorable_lower,
        s.favorable_upper,
      ].map(Number),
    );
  }
  for (const [i, r] of d.effects.entries()) {
    const s = original("wave_adjusted_model")[i + 1];
    assert.deepEqual(
      [r.coefficient.value, r.coefficient.lower, r.coefficient.upper, r.se],
      [s.estimate, s.lower, s.upper, s.clustered_se].map(Number),
    );
  }
  for (const [i, r] of d.tests.entries()) {
    const s = original("validation")[i];
    assert.deepEqual(
      [r.rmse, r.mae, r.r2, r.n, r.overlap],
      [s.rmse, s.mae, s.r2, s.test_rows, s.overlap_rows].map(Number),
    );
  }
  for (const [i, r] of d.reliability.entries()) {
    const s = original("measurement")[i];
    assert.equal(r.alpha, +s.raw_alpha);
    assert.equal(r.n, +s.complete_n);
  }
  for (const [i, r] of d.loadings.entries()) {
    const s = original("factor_loadings")[i];
    assert.deepEqual(r.values, Object.values(s).slice(2, 8).map(Number));
  }
  for (const r of [...d.themes, ...d.sentiment]) {
    assert(Math.abs(r.change - (r.shares[1].pct - r.shares[0].pct)) < 1e-8);
    r.shares.forEach((x, i) =>
      assert(Math.abs(x.pct - (100 * x.count) / d.coverage[i].accepted) < 1e-8),
    );
  }
  for (const r of d.performance) {
    const decisions = d.decisions.filter(
      (x) => x.model === r.model && x.split === r.split,
    );
    assert.equal(
      decisions.reduce((n, x) => n + x.n, 0),
      r.n,
    );
    assert.equal(r.flagged, decisions.find((x) => x.flagged).coverage);
  }
});
