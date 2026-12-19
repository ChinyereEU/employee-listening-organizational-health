# Meridian Employee Listening v2.0.0

Deployed on December 19, 2026 at 06:34 UTC from `0df546934a8b3726ad165301326f2ed05e07d6ce`. [Open the live Meridian application](https://chinyereeu.github.io/employee-listening-organizational-health/) · [Deployment run](https://github.com/ChinyereEU/employee-listening-organizational-health/actions/runs/50454901057)

Meridian Workforce Solutions is a fictional organization. Chinyere E. Ugwuanyi created the project as an independent analytics portfolio using synthetic data.

## Five phases

| Phase | Release highlight |
|---|---|
| 1 · Reproducibility and privacy | Added privacy checks, validation and reproducibility guidance. Separated private linked outputs from aggregate reporting. |
| 2 · Statistical rigor | Added employee-grouped and temporal model evaluation, employee-clustered inference, matched and population comparisons, and complementary suppression. |
| 3 · AI feedback analysis | Added held-out synthetic feedback evaluation, redaction checks, TF-IDF and word-vector comparison, and review coverage. Automatically accepted estimates reflect model decisions. Human verification is absent. |
| 4 · Streamlit | Delivered the seven-page analytical prototype with a fixed aggregate snapshot, local installation and a standalone package builder. |
| 5 · React | Delivered seven responsive pages with dated wave controls, keyboard-accessible navigation, confidence interval displays, and the original Meridian identity. A locked build projects the approved aggregate data into static assets. |

## Public verification

- All seven pages passed Chrome checks at 320, 390, 768, 1024 and 1440 CSS pixels. Checks covered navigation, filters, charts, deep links and asset loading.
- All seven public files matched the audited production build. The browser bundle contains approved aggregate data. Tested source-data and private paths returned HTTP 404.

The historical baseline is preserved by the annotated `v1.0.0` tag at `40adad2`. Streamlit remains available for local analysis. [Streamlit guide](https://github.com/ChinyereEU/employee-listening-organizational-health/blob/main/docs/phase4.md) · [React guide](https://github.com/ChinyereEU/employee-listening-organizational-health/blob/main/docs/phase5.md) · [Pages runbook](https://github.com/ChinyereEU/employee-listening-organizational-health/blob/main/docs/deployment.md)
