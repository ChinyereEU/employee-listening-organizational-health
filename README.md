# Employee Listening and Organizational Health Analytics

A synthetic employee-listening analytics project examining employee experience, organizational differences, survey measurement quality, and associations with intent to stay.

**[Open the live Meridian application](https://chinyereeu.github.io/employee-listening-organizational-health/)** · [v2.0.0 release](https://github.com/ChinyereEU/employee-listening-organizational-health/releases/tag/v2.0.0)

## About the Project

**Chinyere E. Ugwuanyi** · [GitHub repository](https://github.com/ChinyereEU/employee-listening-organizational-health) · [LinkedIn](https://www.linkedin.com/in/chinyere-ugwuanyi)

Meridian Workforce Solutions is a fictional organization. Chinyere E. Ugwuanyi created this independent analytics portfolio project using synthetic employee records, survey responses and comments. The project demonstrates survey measurement, longitudinal analysis, model validation and privacy-conscious reporting. Its findings illustrate research methods and do not describe an actual workforce.

## Meridian listening platform

Both applications present the same reviewed Meridian aggregate release. The React frontend and the Streamlit analytical prototype each have their own local launch command.

| Application | Location | Local address | Guide |
|---|---|---|---|
| React, Phase 5 | `web/` | [127.0.0.1:4173](http://127.0.0.1:4173/) | [Architecture and release checks](docs/phase5.md) |
| Streamlit, Phase 4 | `app/` | [127.0.0.1:8501](http://127.0.0.1:8501/) | [Prototype documentation](docs/phase4.md) |

### React frontend

From the repository root, install the locked dependencies and build the production bundle. Node.js 26.7 and npm 11.19 were used for release validation.

```sh
cd web
npm ci
npm test
npm run preview
```

Choose a page from the current page name in the header or from the mobile menu. Only `web/dist/` is needed to serve the built frontend. See the desktop and mobile screenshots and interaction checks in the [React validation report](web/VALIDATION.md).

For release setup and rollback, see the [GitHub Pages runbook](docs/deployment.md) and [v2.0.0 release notes](docs/release-v2.0.md).

### Streamlit analytical prototype

**Phase 4 is the completed Streamlit prototype.** Explore two synthetic employee survey waves through seven pages covering participation, experience, change, intent to stay, experimental text analysis, measurement and privacy. The platform reads precomputed aggregate results. The full repository contains synthetic employee-level source files and historical artifacts, so distribute only the app package.

![Meridian executive overview](docs/screenshots/overview.png)

#### Install and launch Streamlit

From the project root, use a dedicated Python 3.12 environment. The following commands work on macOS or Linux.

```sh
python3.12 -m venv .venv-platform
source .venv-platform/bin/activate
python -m pip install -r app/requirements.txt
cd app
python -m streamlit run main.py --server.address 127.0.0.1 --server.port 8501
```

Open [Meridian locally](http://127.0.0.1:8501). Stop with Control-C. Start inside app/ so Streamlit loads its local configuration. The dashboard requires no paid services, R runtime or language model installation.

#### Using Streamlit

1. Start on Executive Overview and choose a survey wave. The choice carries across Experience and Measurement. Hover over a dimension or focus it with Tab to magnify the 95% interval on a labeled detail scale. On a phone, open **Meridian / Menu** to navigate. Scroll wide tables horizontally.
2. In Employee Experience, select business units or departments and a dimension. Favorability uses scores of at least four. Suppressed means stay hidden to prevent subtraction from earlier results.
3. Compare all respondents with matched employees under Longitudinal Trends. Use Retention Insights to distinguish the original random split from employee-grouped and temporal evaluations.
4. In AI Feedback Analysis, switch between themes and sentiment, then expand the evaluation table. All estimates describe automatically accepted held-out synthetic comments. No prediction was human verified.
5. In Research & Measurement, select an item family to highlight its aligned factor alongside the other loadings. See Data Privacy & Governance for reporting restrictions.

#### Streamlit architecture

Streamlit runs [main.py](app/main.py) and [navigation.py](app/navigation.py). [release.py](app/release.py) checks a fixed set of 14 reviewed CSVs. [privacy.py](app/privacy.py) validates allowed comparisons. [views.py](app/views.py), [components.py](app/components.py) and [charts.py](app/charts.py) share the responsive [stylesheet](app/style.css), wave controls, reporting labels and Plotly chart settings across seven purpose-specific views. [Phase 4 documentation](docs/phase4.md) covers testing, packaging, data lineage, limitations and future work.

Build the standalone local review package with `python -B tests/package_app.py` from the repository root. Extract `meridian-app.zip` and follow the same installation steps in its parent directory. Keep the hidden Streamlit configuration inside `app/`.

#### Streamlit application gallery

| Page | Desktop | Phone |
|---|---|---|
| Executive Overview | [Desktop](docs/screenshots/overview.png) | [Phone](docs/screenshots/mobile/overview.png) |
| Employee Experience | [Desktop](docs/screenshots/experience.png) | [Phone](docs/screenshots/mobile/experience.png) |
| Longitudinal Trends | [Desktop](docs/screenshots/trends.png) | [Phone](docs/screenshots/mobile/trends.png) |
| Retention Insights | [Desktop](docs/screenshots/retention.png) | [Phone](docs/screenshots/mobile/retention.png) |
| AI Feedback Analysis | [Desktop](docs/screenshots/feedback.png) | [Phone](docs/screenshots/mobile/feedback.png) |
| Research & Measurement | [Desktop](docs/screenshots/measurement.png) | [Phone](docs/screenshots/mobile/measurement.png) |
| Data Privacy & Governance | [Desktop](docs/screenshots/governance.png) | [Phone](docs/screenshots/mobile/governance.png) |

### Analytical releases

- [Changelog](CHANGELOG.md) records phase dates and commits.
- [Phase 2 methods](docs/phase2.md) document the three-of-four scoring rule and repeated-employee analysis. Revised grouped RMSE was 0.803 with no overlap. Historical row-split RMSE was 0.794 with 377 overlapping test records. The test samples differ.
- [Phase 3 evaluation](docs/phase3.md) documents performance on new wording, review selection bias and privacy checks. The qualitative estimates cannot be generalized to the workforce.

## Historical project foundation

The remaining sections preserve the original analytical context and benchmark findings.

## Project Overview

This project simulates an internal employee-listening program for Meridian Workforce Solutions, a fictional workforce and people-analytics consulting organization with approximately 3,600 employees.

The analysis uses synthetic employee and survey data representing two survey waves conducted six months apart. The project demonstrates how an internal people analytics team could assess employee experience, evaluate survey measurement quality, identify organizational differences, and examine factors associated with employees' intent to stay.

All data used in this project are synthetic and were created for demonstration purposes. No real employee or organizational data are used.

## Business Question

> What aspects of the employee experience at Meridian are most strongly associated with intent to stay, and which organizational groups may need additional support?

### Objectives

1. Assess employee experience across six core constructs.
2. Identify differences across business units and departments.
3. Examine associations between employee experience and intent to stay.
4. Develop and evaluate a predictive model of intent to stay.
5. Determine whether basic employee characteristics provide additional predictive information beyond employee-experience measures.

## Employee-Experience Dimensions

The survey measures six employee-experience constructs:

- Engagement
- Manager Effectiveness
- Psychological Safety
- Growth & Development
- Workload Sustainability
- Belonging

The survey also includes **Intent to Stay** as the primary outcome for the predictive analysis.

Each employee-experience construct is measured using multiple survey items rather than a single overall satisfaction question.

## Analytical Approach

The project includes:

- Synthetic employee population and survey-data generation
- Survey population and participation processing
- Survey-response validation
- Missing-data assessment
- Likert-scale validation
- Internal consistency assessment using Cronbach's alpha
- Factorability diagnostics
- Exploratory factor analysis
- Composite scale construction
- Organization- and business-unit-level comparisons
- Department-level analysis
- Correlation analysis
- Multiple linear regression
- Train/test model evaluation
- Multicollinearity diagnostics
- Comparison of employee-experience measures with basic employee characteristics
- Privacy-conscious organizational reporting
- Report-ready analytical outputs and visualizations

Statistical relationships are described as associations rather than causal effects.

## Historical baseline results

The final analytical dataset contains **4,344 usable survey responses**, with **4,071 valid Intent to Stay observations**.

Key findings include:

- Overall employee-experience scores were tightly clustered around the midpoint of the five-point scale.
- Growth & Development had the highest overall mean score (3.02), while Belonging had the lowest (2.98).
- Business-unit differences were generally modest.
- Department-level analysis showed greater variation in selected areas, particularly Growth & Development and Manager Effectiveness.
- All six employee-experience constructs were positively associated with Intent to Stay.
- Engagement showed the strongest observed correlation with Intent to Stay (`r = .529`), followed by Manager Effectiveness (`r = .524`) and Belonging (`r = .503`).
- The final predictive model achieved an R² of **.582** on the held-out test set, with RMSE of **.794** and MAE of **.640**.
- Adding job level, manager status, work arrangement, and tenure did not significantly improve model fit (`p = .700`).

Because the data are synthetic, these findings describe patterns within the simulated dataset and should not be interpreted as evidence about real employees or organizations.

## Measurement and Reporting Safeguards

The survey measurement framework was evaluated before substantive analysis.

- Cronbach's alpha values across the six constructs ranged from **0.754 to 0.780** (`outputs/reliability_summary.csv`).
- Overall KMO was **0.90** (`0.8976`, pairwise `n = 4,344`).
- Bartlett's test of sphericity was significant under both the historical baseline (`χ² = 29,381.6`, `df = 276`, `p < .001`, using `total_n = 4,344`) and the Phase 1 complete-case audit (`χ² = 13,927.18`, `df = 276`, `p < .001`, using matching complete-case correlation matrix and `complete_case_n = 2,044`; see `outputs/factorability_diagnostics.csv`).
- Parallel analysis supported a six-factor structure.
- Exploratory factor analysis supported the intended six-construct measurement structure (`outputs/efa_loadings.csv`).

Survey reporting uses a minimum threshold of **10 usable responses** for organizational groups. Groups below the threshold would be suppressed rather than reported.

The threshold is a basic reporting safeguard; real employee-listening programs would require additional protections when examining small demographic or organizational intersections.

## How to Interpret the Results

This is a simulation-based portfolio project, not an empirical study of real employees.

The employee population, survey responses, organizational characteristics, and analytical findings were synthetically generated for demonstration purposes. The results therefore describe relationships within the simulated data-generating process rather than real-world workforce behavior.

The analysis distinguishes between:

- Patterns represented in the synthetic data-generating process
- Relationships recovered through statistical analysis
- Findings that remain uncertain or are not supported by the simulated data

The project does not claim that synthetic findings generalize to real organizations or establish causal relationships.

## Tools

- R (`scripts/R_ENVIRONMENT.md`)
- Python 3.10+ (`ai/requirements.txt`)
- Excel
- Git and GitHub

## Repository Structure

```text
employee-listening-organizational-health/
├── README.md
├── CHANGELOG.md
├── app/                     # Streamlit and approved CSVs only
├── web/                     # React, aggregate projection and release tests
├── tests/                   # App and browser QA
├── ai/
│   ├── README.md
│   ├── requirements.txt
│   ├── phase3/
│   ├── nlp/
│   │   ├── 01_generate_employee_comments.py
│   │   └── 02_validate_generated_employee_comments.py
│   └── outputs/
│       └── private/          # Git-ignored linked synthetic comments
├── assets/
├── data/
│   ├── processed/
│   ├── raw/
│   └── reference/
├── docs/
├── figures/
├── outputs/
│   └── private/              # Git-ignored individual-level test predictions
├── reports/
└── scripts/
    ├── phase2/
    ├── 01_generate_population.R
    ├── 02_generate_survey_population.R
    ├── 03_generate_survey_responses.R
    ├── 04_validate_survey_data.R
    ├── 05_organizational_analysis.R
    ├── 06_predictive_modeling.R
    ├── 07_reporting_outputs.R
    ├── 08_export_reference_csvs.R
    ├── 09_export_processed_csvs.R
    └── R_ENVIRONMENT.md
```

## Privacy & Output Separation (Phase 1)

- Individual-level predictions (`outputs/private/final_test_predictions.csv`) and linked synthetic employee comments (`ai/outputs/private/synthetic_employee_comments.csv`) are stored under Git-ignored `private/` directories.
- Public `outputs/` contains only aggregated, non-identifiable analytical tables, including `reliability_summary.csv`, `factorability_diagnostics.csv`, `efa_loadings.csv`, and `prediction_calibration_summary.csv` (with `n < 10` values actively masked to `NA`).
- Historical v1 baseline results remain preserved unchanged; Phase 2 adds employee-grouped and temporal validation. Phase 3 evaluates synthetic comment classification. Phases 4 and 5 display reviewed aggregate results in Streamlit and React.
