# Meridian Employee Listening · React platform

An independent analytics portfolio by **Chinyere E. Ugwuanyi** · [GitHub](https://github.com/ChinyereEU/employee-listening-organizational-health) · [LinkedIn](https://www.linkedin.com/in/chinyere-ugwuanyi)

Meridian Workforce Solutions is fictional. All survey data are synthetic. The Phase 5 prototype includes seven pages. Open the current page name in the header or use the mobile menu to navigate. The [Streamlit prototype](../docs/phase4.md) remains separate and independently runnable.

[Validation and screenshot gallery](VALIDATION.md) · [Desktop](screenshots/desktop.png) · [Mobile](screenshots/mobile.png) · [Change intervals](screenshots/change.png)

## Local preview

Run from this directory in the project checkout with a current Node.js installation (tested with Node 26.7 and npm 11.19). Dependencies are locked. No API keys or database are needed.

```sh
npm ci
npm test
npm run preview
```

Open [the local preview](http://127.0.0.1:4173/). The preview serves the compiled assets on loopback. Run `npm run build` again after editing. Stop with Control-C. In a second terminal in this directory, run `npm run test:browser` with Google Chrome installed. The test refreshes the screenshots.

## Exploring the overview

- Switch waves to update the organization-wide KPIs, plots, counts and findings. Wave 1 is the baseline. Select a KPI for denominators and interpretation.
- Select Mean or Favorable. The initial detail axes magnify small differences. Show full scale switches to 1–5 or 0–100%. Hover or focus a row for its interval. Select it for exact estimates and scoring rules.
- Choose Change in Wave 2 to see population mean changes in score points. Counts are Wave 1 / Wave 2. The dashed line marks zero. These are pointwise intervals with repeat-respondent covariance, distinct from matched-employee estimates.
- Sort departments by rate or name. Bars extend over a 0–100% track with a dashed organization reference. Select a department or open View counts for exact participation. Differences use unrounded source values.
- Methodology explains revised scoring, coverage, interval methods, simulation limits and complementary suppression. About links to the author. Links open only on user action.

## Scope and data boundary

The Vite build runs `scripts/project.mjs` from the repository checkout. It checks the exact Phase 4 fingerprints of fourteen aggregate tables and the original logo, rejects changed or linked inputs and validates approved rows. It writes an ignored projection under `src/generated/`. The browser receives the reviewed projections described in the validation report. They exclude protected subgroup means, subgroup changes, individual records, comments and predictions. All shipped values must be considered public even when a control is inactive. New outputs require joint disclosure review with prior releases before updating the fingerprints.

The release unit is **only dist/** after a successful build and tests. Never serve the repository root, source tree or Vite development environment publicly. See the [GitHub Pages runbook](../docs/deployment.md) for the proposed release workflow and production-path checks. The original artwork and Inter font are served locally. The full logo is retained byte for byte.

Shared UI and navigation are in `src/ui.tsx`, design tokens and responsive rules in `src/style.css`, shared report components in `src/report-ui.tsx`, report layouts in `src/reports.css`, page logic in `src/quantitative.tsx` and `src/research.tsx`, figures in `src/charts.tsx`, and interpretation in `src/details.tsx`. Tailwind utilities handle layout. Native dialogs and controls provide keyboard operation. Recharts renders participation and a custom interval plot preserves both confidence bounds.

## Verification and limitations

The release tests independently compare each published series with the Phase 2 originals, exercise invalid and suppressed inputs, and inspect the compiled asset list and logo. Browser checks cover widths of 320, 390, 768, 1024 and 1440 CSS pixels, mode changes, sorting, dialogs, keyboard focus, overflow and request destinations. This is a Chrome viewport check. Physical device testing, cross-browser testing and a formal accessibility audit remain open. Synthetic results do not support decisions about actual employees.
