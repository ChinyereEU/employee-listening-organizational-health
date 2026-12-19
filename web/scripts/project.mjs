// Build-time only. Never mount the repository or serve the source CSVs.
import { createHash } from "node:crypto";
import { readFileSync, mkdirSync, writeFileSync, realpathSync } from "node:fs";
import { resolve } from "node:path";
import { parse } from "csv-parse/sync";
import assert from "node:assert/strict";
import { pathToFileURL } from "node:url";

const labels = {
  engagement: "Engagement",
  manager_effectiveness: "Manager effectiveness",
  psychological_safety: "Psychological safety",
  growth_development: "Growth & development",
  workload_sustainability: "Workload sustainability",
  belonging: "Belonging",
  intent_to_stay: "Intent to stay",
};
const files = {
  "data/validation.csv":
    "cacfb320d0a9f075ead5277c96967434f2771723d6a50e5cbda7ecd4bbf3a544",
  "data/wave_adjusted_model.csv":
    "e8c853f577e4ba1659f3ab7fe9818233cc661d9c449b13651ec90145b0fe50ec",
  "data/measurement.csv":
    "8126a694fa988e7652489d80932e3a0aedec3389e1eb607c7ae205248f1e1e82",
  "data/factor_similarity.csv":
    "dc5e01d68c4fe039a0c59628a938e15c085659bce0215cc849e49e056dc55fc0",
  "data/factor_loadings.csv":
    "69253d3be9e5e78eef215ced715682c89e88b41ce06bf78e42c71d813d44c3c5",
  "data/intent_to_stay_associations.csv":
    "397f1675f7f60f6d0b59faa7d772858c04175bdaf0902fa0f30e057a0e5a915a",
  "data/themes_by_wave.csv":
    "1836d1576abb4290e09cadcaeeb52f58c3b1c1f9e4078bc4ab02170a70cb51e9",
  "data/sentiment_by_wave.csv":
    "03caf5b587433fd6deb445e9a6c7406596888aa2dcc737ae071097f3e289de7c",
  "data/review_by_wave.csv":
    "8ac35e4ece6ce54f07ef9ac5d1743597d3d29da8571a9d77180fdf954beb4ec7",
  "data/review_performance.csv":
    "faf98066e654c2e40d25cdecd5ea52fff5ebe8b9fad3868d880902055dc5c6a2",
  "data/metrics.csv":
    "f7f09ef3cd8a2917b65c64f826085391c45763d5203595f28d7d9d4bc1961370",
  "data/class_scores.csv":
    "6982fd1e99c44531c125aadbb2fdc58fe606ac8da8c6ad552d7d6b712b902394",

  "data/participation.csv":
    "b72a8a2d5c67f442eb612893859aa7de322fb8a1965bcde7ce39c88c7092b1e7",
  "data/organizational_scores.csv":
    "d124065e595f1fed82c9dda4d19bedabb70f23837afa82ce83248d4cf86f112a",
  "meridian_brand_logo.png":
    "97553868321d425a6b5000d0dbb098a793e0b3bd469b51447d7ae67a2e5cbf02",
};
export function verified(file) {
  assert(Object.hasOwn(files, file));
  const path = resolve("../app", file);
  assert.equal(realpathSync(path), path);
  const bytes = readFileSync(path);
  assert.equal(
    createHash("sha256").update(bytes).digest("hex"),
    files[file],
    "Unreviewed release",
  );
  return bytes;
}
export const source = (name) =>
  parse(verified("data/" + name + ".csv"), { columns: true });
const num = (value) => {
  assert(value?.trim() && Number.isFinite(+value));
  return +value;
};
const count = (value) => {
  const n = num(value);
  assert(Number.isInteger(n) && n >= 20);
  return n;
};
const approved = (r) => assert.equal(r.reporting_status, "Fully reportable");
function one(rows) {
  assert.equal(rows.length, 1);
  return rows[0];
}
function interval(mid, low, high, min, max) {
  const value = num(mid),
    lower = num(low),
    upper = num(high);
  assert(min <= lower && lower <= value && value <= upper && upper <= max);
  return { value, lower, upper };
}
function score(r) {
  approved(r);
  assert.equal(r.mean_status, "Fully reportable");
  const delta = ["Population change", "Matched change"].includes(r.comparison);
  return {
    label: labels[r.measure],
    n: count(r.n_a),
    mean: interval(r.estimate, r.lower, r.upper, delta ? -4 : 1, delta ? 4 : 5),
    favorable: interval(
      delta ? r.favorable_delta_pp : r.favorable_pct,
      r.favorable_lower,
      r.favorable_upper,
      delta ? -100 : 0,
      100,
    ),
  };
}
function participation(r) {
  approved(r);
  const usable = count(r.usable),
    invited = count(r.invited),
    rate = num(r.response_pct);
  assert(usable <= invited && Math.abs((100 * usable) / invited - rate) < 1e-8);
  return { label: r.group, usable, invited, rate };
}
export function project(rates, scores) {
  const waves = ["Wave 1", "Wave 2"].map((wave) => {
    const p = rates.filter((r) => r.wave === wave);
    const total = participation(
      one(p.filter((r) => r.level === "Overall" && r.group === "All")),
    );
    const departments = p
      .filter((r) => r.level === "Department")
      .map(participation);
    assert.equal(departments.length, 9);
    assert.equal(new Set(departments.map((r) => r.label)).size, 9);
    for (const k of ["usable", "invited"])
      assert.equal(
        departments.reduce((s, r) => s + r[k], 0),
        total[k],
      );
    const rows = Object.keys(labels).map((measure) => {
      const get = (period) =>
        one(
          scores.filter(
            (r) =>
              r.level === "Overall" &&
              r.group === "All" &&
              r.measure === measure &&
              r.comparison === period,
          ),
        );
      const current = score(get(wave));
      assert(current.n <= total.usable);
      if (wave === "Wave 1") return { ...current, change: null };
      const raw = get("Population change"),
        delta = score(raw);
      const prior = score(get("Wave 1"));
      assert.equal(count(raw.n_b), current.n);
      assert.equal(delta.n, prior.n);
      for (const k of ["mean", "favorable"])
        assert(
          Math.abs(current[k].value - prior[k].value - delta[k].value) < 1e-8,
        );
      return {
        ...current,
        change: { mean: delta.mean, favorable: delta.favorable },
      };
    });
    return {
      wave,
      total,
      departments,
      dimensions: rows.slice(0, -1),
      intent: rows.at(-1),
    };
  });
  return waves;
}
// Only allowlisted fields are projected, even when a row is already aggregated.
const dimensions = Object.keys(labels).slice(0, 6);
const titles = {
  ...labels,
  other: "Other",
  positive: "Positive",
  negative: "Negative",
  neutral: "Neutral",
  mixed: "Mixed",
};
const fraction = (x) => {
  const v = num(x);
  assert(v >= 0 && v <= 1);
  return v;
};
function evaluation(r) {
  assert(
    ["tfidf", "vectors"].includes(r.model) &&
      ["test", "challenge"].includes(r.split),
  );
  return { model: r.model, split: r.split };
}
function macro(r) {
  return {
    ...evaluation(r),
    n: count(r.n),
    theme: fraction(r.theme_macro_f1),
    tone: fraction(r.sentiment_macro_f1),
    exact: fraction(r.subset_accuracy),
  };
}
export function reports(read = source) {
  const scores = read("organizational_scores");
  const grouped = scores
    .filter(
      (r) =>
        ["Business_unit", "Department"].includes(r.level) &&
        dimensions.includes(r.measure) &&
        ["Wave 1", "Wave 2"].includes(r.comparison),
    )
    .map((r) => {
      approved(r);
      assert(
        r.mean_status === "Suppressed" &&
          r.estimate === "" &&
          r.lower === "" &&
          r.upper === "",
      );
      return {
        wave: r.comparison,
        level: r.level === "Department" ? "Department" : "Business unit",
        group: r.group,
        label: labels[r.measure],
        n: count(r.n_a),
        favorable: interval(
          r.favorable_pct,
          r.favorable_lower,
          r.favorable_upper,
          0,
          100,
        ),
      };
    });
  assert.equal(grouped.length, 144);
  const matched = Object.keys(labels).map((key) => {
    const r = one(
      scores.filter(
        (r) =>
          r.level === "Overall" &&
          r.group === "All" &&
          r.comparison === "Matched change" &&
          r.measure === key,
      ),
    );
    assert.equal(r.n_a, r.n_b);
    return score(r);
  });
  const historical = read("intent_to_stay_associations");
  const effects = read("wave_adjusted_model")
    .filter((r) => dimensions.includes(r.term))
    .map((r) => {
      approved(r);
      return {
        label: labels[r.term],
        coefficient: interval(r.estimate, r.lower, r.upper, -4, 4),
        se: num(r.clustered_se),
        employees: count(r.employees),
        records: count(r.records),
        correlation: num(
          one(historical.filter((h) => h.construct === r.term)).correlation,
        ),
      };
    });
  const tests = read("validation").map((r) => {
    approved(r);
    return {
      design: r.design,
      train: count(r.train_rows),
      n: count(r.test_rows),
      employees: count(r.test_employees),
      overlap: num(r.overlap_rows),
      rmse: num(r.rmse),
      mae: num(r.mae),
      r2: num(r.r2),
    };
  });
  const similarities = read("factor_similarity");
  const reliability = read("measurement").map((r) => {
    approved(r);
    const intent = r.measure === "intent_to_stay";
    const sim = intent
      ? null
      : one(similarities.filter((s) => s.measure === r.measure));
    if (sim) approved(sim);
    return {
      wave: r.wave,
      label: labels[r.measure],
      n: count(r.complete_n),
      alpha: num(r.raw_alpha),
      interitem: num(r.mean_interitem_r),
      spearman: intent ? num(r.spearman_brown) : null,
      congruence: sim ? num(sim.tucker_congruence) : null,
    };
  });
  const loadings = read("factor_loadings").map((r) => {
    approved(r);
    return {
      wave: r.wave,
      item: r.item,
      values: dimensions.map((key) => num(r[key])),
    };
  });
  const review = one(read("review_by_wave"));
  approved(review);
  assert(
    review.human_verified === "no" &&
      review.population === "tfidf_held_out_all",
  );
  const coverage = ["a", "b"].map((k) => {
    const total = count(review["n_" + k]),
      flagged = count(review["count_" + k]);
    assert(total - flagged >= 20);
    return {
      total,
      flagged,
      accepted: total - flagged,
      rate: num(review["pct_" + k]),
    };
  });
  function mentions(r) {
    assert(
      r.human_verified === "no" &&
        r.population === "tfidf_held_out_auto_accepted" &&
        Object.hasOwn(titles, r.label),
    );
    let caution = false;
    const shares = ["a", "b"].map((k, i) => {
      const n = count(r["n_" + k]),
        v = num(r["count_" + k]),
        p = num(r["pct_" + k]);
      assert(
        n === coverage[i].accepted &&
          Number.isInteger(v) &&
          Math.min(v, n - v) >= 10 &&
          Math.abs(p - (100 * v) / n) < 1e-8,
      );
      if (Math.min(v, n - v) < 20) caution = true;
      return { count: v, pct: p };
    });
    assert.equal(
      r.reporting_status,
      caution ? "Reportable with caution" : "Fully reportable",
    );
    return {
      label: titles[r.label],
      shares,
      change: num(r.change_pp),
      caution,
    };
  }
  const performance = read("metrics")
    .filter((r) => r.scope === "all")
    .map((r) => ({ ...macro(r), flagged: fraction(r.review_rate) }));
  const decisions = read("review_performance").map((r) => {
    assert(
      r.human_verified_n === "0" &&
        ["auto_accepted", "flagged"].includes(r.decision),
    );
    return {
      ...macro(r),
      flagged: r.decision === "flagged",
      coverage: fraction(r.coverage),
    };
  });
  const classes = read("class_scores").map((r) => {
    assert(Object.hasOwn(titles, r.label));
    return {
      ...evaluation(r),
      label: titles[r.label],
      precision: fraction(r.precision),
      recall: fraction(r.recall),
      f1: fraction(r.f1),
    };
  });
  return {
    grouped,
    matched,
    effects,
    tests,
    reliability,
    loadings,
    coverage,
    themes: read("themes_by_wave").map(mentions),
    sentiment: read("sentiment_by_wave").map(mentions),
    performance,
    decisions,
    classes,
  };
}
if (import.meta.url === pathToFileURL(process.argv[1]).href) {
  const data = project(
    source("participation"),
    source("organizational_scores"),
  );
  const pages = reports();
  const logo = verified("meridian_brand_logo.png");
  mkdirSync("src/generated", { recursive: true });
  writeFileSync("src/generated/reports.json", JSON.stringify(pages));
  writeFileSync("src/generated/overview.json", JSON.stringify(data));
  writeFileSync("src/generated/meridian.png", logo);
}
