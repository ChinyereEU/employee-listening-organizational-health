# Phase 5 · Meridian React frontend

Chinyere E. Ugwuanyi created this independent analytics portfolio for the fictional Meridian Workforce Solutions. All survey responses and comments are synthetic. The original Meridian artwork, attribution and links appear in the React interface. The Streamlit prototype has its own local runtime and packaging workflow. [React guide](../web/README.md) · [Streamlit guide](phase4.md)

The public React application was deployed on December 19, 2026 at 06:34 UTC from `0df546934a8b3726ad165301326f2ed05e07d6ce`. [Open the live Meridian application](https://chinyereeu.github.io/employee-listening-organizational-health/) · [Deployment run](https://github.com/ChinyereEU/employee-listening-organizational-health/actions/runs/50454901057)

## Architecture and design

React and TypeScript implement seven hash-routed pages in `web/`. Hash routes support direct links on static hosts. The header groups the seven routes under the current page name, with a compact menu on phones. App state shares the selected wave on pages that offer a wave control. Shared components implement accessible controls, native dialogs, focusable tables and interval plots. Tailwind provides layout utilities. Interface styles share the navy `#041E3C` tokens and locally hosted Inter font. Recharts renders the department participation bars. Interval plots use a labeled detail scale and offer the full domain for the score or change being displayed.

Employee Experience presents comparative favorability and permits one reporting level and dimension at a time. Longitudinal Trends places overall and matched change intervals on a shared scale. Retention Insights pairs wave-adjusted associations with historical correlations and model validation. AI Feedback separates accepted-comment estimates from review coverage and evaluation scores. Research & Measurement pairs scale reliability with a filterable factor-loading matrix. Data Privacy & Governance states reporting and suppression rules.

## Data lineage and publication boundary

Vite invokes the build-time projection over the reviewed Phase 4 snapshot at `d17c899`. The Node script verifies SHA-256 fingerprints of 14 approved aggregate CSVs and the original artwork. Release tests compare the input bytes with the historical, Phase 2 and Phase 3 analytical outputs. Dates are cross-checked against the survey population generator. The production browser build embeds a field-by-field projection. The output directory includes the HTML entry, compiled JS and CSS, font and original logo. [Projection](../web/scripts/project.mjs) · [Quantitative methods](phase2.md) · [Qualitative methods](phase3.md)

Department and business unit experience means are suppressed. Published subgroup estimates contain only approved favorability shares, intervals and valid counts. Complementary suppression addresses reconstruction across releases. Qualitative estimates use automatically accepted synthetic comments. Human verification is absent and different flag rates can bias comparisons. Confidence intervals, sample sizes and scoring qualifications retain their source interpretation. Treat every value in the compiled bundle as public and review future releases jointly with historical results.

## Verification and limitations

Run `npm ci` and `npm test` from `web/`. The test command regenerates the projection, type-checks, builds and runs release checks. Launch `npm run preview` for local review and run `npm run test:browser` in another terminal with Google Chrome installed. The browser suite checks seven pages at five viewport widths, navigation, keyboard interactions, analytical controls, request destinations and default-view axe checks. It also creates the desktop and mobile gallery. [Test report and screenshots](../web/VALIDATION.md)

Automated Chrome and axe checks cover the tested layouts and states. Physical devices, screen readers and other browser engines remain outside the verified scope. Wide analytical tables use horizontal scrolling on narrow screens. The synthetic data illustrate the methods. Results do not support real employee decisions, causal inferences or actual turnover prediction.
