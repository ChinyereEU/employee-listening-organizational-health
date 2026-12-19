# Phase 5 React validation · December 19, 2026

**Chinyere E. Ugwuanyi** · Independent synthetic analytics portfolio · [Local preview](http://127.0.0.1:4173/)

The prototype uses the approved Meridian artwork and the aggregate release from Phase 4 commit `d17c899`. Survey dates are October 15, 2025 and April 15, 2026, confirmed in [the survey population generator](../scripts/02_generate_survey_population.R). This is a local review build.

| Live page | Desktop | Mobile | Main interaction |
|---|---|---|---|
| [Executive overview](http://127.0.0.1:4173/#overview) | [1440](screenshots/desktop.png) | [390](screenshots/mobile.png) | Switch waves, inspect KPIs, sort departments and compare [changes](screenshots/change.png) |
| [Employee experience](http://127.0.0.1:4173/#experience) | [1440](screenshots/experience.png) | [390](screenshots/experience-mobile.png) | Select a dimension and reporting level |
| [Longitudinal trends](http://127.0.0.1:4173/#trends) | [1440](screenshots/trends.png) | [390](screenshots/trends-mobile.png) | Compare matched and population intervals for means and favorable shares |
| [Retention insights](http://127.0.0.1:4173/#retention) | [1440](screenshots/retention.png) | [390](screenshots/retention-mobile.png) | Inspect adjusted slopes, correlations and evaluation populations |
| [AI feedback analysis](http://127.0.0.1:4173/#feedback) | [1440](screenshots/feedback.png) | [390](screenshots/feedback-mobile.png) | Switch themes, sentiment, evaluation sets and classifiers |
| [Research & measurement](http://127.0.0.1:4173/#measurement) | [1440](screenshots/measurement.png) | [390](screenshots/measurement-mobile.png) | Filter the loading matrix by item family and wave |
| [Data privacy & governance](http://127.0.0.1:4173/#governance) | [1440](screenshots/governance.png) | [390](screenshots/governance-mobile.png) | Expand disclosure explanations |

## Results

- All six Node tests passed. The build checks the pinned SHA-256 fingerprints and tests verify byte agreement with the historical, Phase 2 and Phase 3 originals. Independent checks cover the dates, overview values, 144 subgroup favorability rows, matched changes, model coefficients and errors, reliability, factor loadings, comment denominators and review rates. This checks the published results without retraining any models.
- All seven pages passed Chrome checks at 320, 390, 768, 1024 and 1440 CSS pixels. Tests checked navigation, switching, dialogs, focus, sorting, table access, layout overflow and browser requests. Screenshots use full scroll height.
- Axe-core reported zero violations for WCAG 2.0 and 2.1 A and AA rules on the seven default page views at 390 and 1440 pixels. The first run led to a correction to the page selector’s accessible name. Narrow displays retain horizontal scrolling within wide numerical tables. This scan excludes some interactive states and does not certify conformance. Screen-reader, physical touch device and other browser testing remain open.
- Only approved fields are emitted. Group results are limited to valid counts, favorable percentages and intervals by one level and measure. The build rejects populated protected cells. Tests injected additional private fields, invalid counts, suppressed statuses and missing bounds. No raw CSVs or source maps appear in the build. Browser tests restricted requests to loopback HTML and bundled assets. External author links are user-initiated.
- No new cross-release disclosure assessment was performed on raw records. This interface relies on the reviewed historical release boundaries. New groups or future waves need fresh disclosure review. AI results describe automatically accepted synthetic test comments. No human verification is implied.

See [local instructions](README.md) to reproduce the build, tests and screenshots. Only the React directory changed.
