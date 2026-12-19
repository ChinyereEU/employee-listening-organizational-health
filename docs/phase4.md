# Meridian employee listening platform

Phase 4 is a local portfolio application for a fictional organization. It uses the reviewed outputs at `2637d62`. No survey collection, free-text input, model fitting or external AI service runs inside the app.

## About the Project

**Chinyere E. Ugwuanyi** · [GitHub repository](https://github.com/ChinyereEU/employee-listening-organizational-health) · [LinkedIn](https://www.linkedin.com/in/chinyere-ugwuanyi)

Meridian Workforce Solutions is a fictional organization. Chinyere E. Ugwuanyi created this independent analytics portfolio project using synthetic employee records, survey responses and comments. The project demonstrates survey measurement, longitudinal analysis, model validation and privacy-conscious reporting. Its findings illustrate research methods and do not describe an actual workforce.

The sidebar credits the author on every page. Data Privacy & Governance includes the full project description. Both use the links in `app/components.py`. These links open only on user action. The original Meridian artwork remains separate from the author credit.

## Design and operation

The sidebar and favicon use the original Meridian M and wordmark from the report. The packaged PNG matches the full-size logo embedded in the Pages document byte for byte. Its original typography and proportions remain intact. The raster contains slight color variations. The most frequent dark blue pixel in the source logo is RGB (4, 30, 60), or #041E3C. It anchors navigation, headings, series and controls. Light gray dividers separate the summary, analytical workspace and findings. Amber distinguishes a second series or a caution. Text labels, numeric tables and distinct marker shapes supplement color. Charts support hover, while tables provide the same analytical values without a pointer. At smaller widths chart and table columns stack and tables scroll horizontally with the first column fixed. A single session remembers the selected survey wave across the overview, experience and measurement pages. Both-wave comparisons have their own fixed denominators.

Run from the repository root in a dedicated Python 3.12 environment.

```sh
python3.12 -m venv .venv-platform
source .venv-platform/bin/activate
python -m pip install -r app/requirements.txt
cd app
python -m streamlit run main.py --server.address 127.0.0.1 --server.port 8501
```

Open [the local application](http://127.0.0.1:8501). Stop it with Control-C. Run from app/ to load the local Streamlit configuration. Restart after code changes because the file watcher is disabled. The analysis environment, spaCy, R and the original project datasets are unnecessary at runtime.

## Pages and evidence

| Page | What to inspect | Source files under app/data |
|---|---|---|
| Executive overview | Choose a wave, hover over response rates, open unit and department participation counts | participation, organizational_scores |
| Employee experience | Compare the six overall means and confidence intervals. Select a level and construct for favorability | organizational_scores |
| Longitudinal trends | Compare population and matched changes with zero. Switch the table to see paired sample sizes | organizational_scores |
| Retention insights | Read the historical correlations alongside the revised adjusted slopes, then compare test populations | intent_to_stay_associations, wave_adjusted_model, validation |
| AI feedback analysis | Switch between themes and tone. Expand label metrics to compare test and challenge decisions | themes_by_wave, sentiment_by_wave, review_by_wave, metrics, review_performance, class_scores |
| Research & measurement | Change wave and item family to examine reliability and the aligned loading matrix | measurement, factor_similarity, factor_loadings |
| Data privacy & governance | Interpret suppression, exclusion, availability and review rules | [Reporting policy](reporting_privacy_rules.md), [Phase 2](phase2.md), [Phase 3](phase3.md) |

The overview compares the highest and lowest reported department rates. Wave 2 differences use neutral text. Wave 1 has no prior comparison. The experience profile places each mean and its 95% interval on the full 1–5 scale. Hover or keyboard focus opens a labeled 2.8–3.2 detail scale with the same endpoints. A range check guards against clipping a future interval. Trends check whether every reported interval includes zero. Retention identifies the largest adjusted experience slope. The application uses deterministic summaries of the selected rows. It never sends survey information to a language model.

### Shared interface

The 215 px light sidebar collapses to a menu. The shared title component keeps a wave selection across single-wave pages. Separate segmented controls change the trend table population and the feedback measure. Neither control creates new reporting groups. The trend plot keeps both populations visible with different symbols and a zero reference line.

The shared table component escapes values, keeps row labels visible during horizontal scrolling and uses text for disclosure status. Retention pairs the coefficient plot with exact estimates and clustered uncertainty. Feedback pairs a two-wave comparison with status labels and separates coverage from accuracy. The loading matrix highlights the selected family’s aligned column regardless of the magnitude of individual entries. The governance page groups thresholds separately from disclosure scenarios. Shared styles cover keyboard focus, mobile spacing and reduced motion.

### Reading historical and revised findings

The original model randomly split records, and 377 of 815 test rows came from training employees. Its RMSE was 0.794. The revised employee-grouped model required three of four items per experience construct and achieved RMSE 0.803 over 788 records from 575 unseen employees. The temporal evaluation used Wave 1 coefficients with Wave 2 experiences to estimate Wave 2 intent. It included 1,890 test cases and achieved RMSE 0.796. The samples differ. None of these analyses establish turnover risk.

In Wave 2 the survey received 2,098 usable responses from 3,367 invitations. Intent to stay averaged 2.999 among 1,958 complete responses. The change was −0.033 across wave populations and −0.007 among matched employees. Both intervals include zero. The two approaches address different populations and the population comparison accounts for overlapping IDs upstream.

The TF-IDF reporting baseline automatically accepted 345 of 572 held-out Wave 1 comments and 294 of 521 Wave 2 comments. No predictions received human verification. A comment can contribute multiple themes but only one sentiment class. Different acceptance rates, simulated wording and the challenge performance limit interpretation. These estimates describe the accepted sample. They cannot establish workforce prevalence.

## Architecture and privacy

- **main.py and navigation.py** initialize Streamlit, apply the theme, select the page and provide a safe error state.
- **release.py** lists 14 approved files and their SHA-256 fingerprints. Input paths come only from this list. The loader rejects symlinks, missing files, extra files and altered bytes before parsing. The fingerprints bind this version to an exact snapshot. They do not authenticate an untrusted copy of the code.
- **privacy.py** validates the release and restricts lookups to predefined levels, waves, dimensions and change types. It checks the complementary suppression pattern and quantitative and qualitative denominators. New data with a different suppression pattern must undergo release review before use.
- **views.py, components.py, charts.py and style.css** render pages, escaped tables, accessible text and narrowly scoped Plotly traces. Charts receive only displayed aggregate values and their interval endpoints. The app disables Plotly mode bars, provides no export action and uses no interactive grid with hidden columns. The browser can still copy visible aggregates.
- **app/data** contains byte-identical copies of seven Phase 2 files, six Phase 3 files and one historical association table. Only app/ is the runtime package. Do not distribute the entire repository as an app. Include the hidden .streamlit/config.toml file, exclude caches and local environments, and keep all source data, comments, fitted models, credentials and private directories outside the package.

The reporting floor is ten unique valid respondents per measure. Groups of 10–19 carry caution. Phase 3 also applies caution to small predicted counts or complements. A group above the floor can still require complementary suppression. In particular, subgroup experience means and population mean changes could reveal excluded scores when combined with historical results. The approved snapshot blanks those values and their bounds before they reach the app. The interface uses only approved favorability for those comparisons. It offers no hierarchy intersections, comments, matched subgroup filtering, individual scoring, custom uploads or arbitrary queries.

Suppressed values remain hidden even if a numeric value is passed to the display helper. Unavailable denotes an inapplicable or absent statistic, such as two-item reliability for a four-item scale. Numeric zero remains a numeric display. Counts and scores use the relevant row denominator. The original sources remain read-only.

### Release refresh

Review future aggregate outputs jointly with historical disclosures. Repeat the Phase 2 reconstruction and Phase 3 coverage checks before approving any replacement. Copy only reviewed files, update the fingerprint map and validation logic together, rerun the application suite and review every screenshot. A mismatched release displays a recovery message and no partial data. No refresh is required to run the current application.

## Quality assurance

Run from the repository root with the virtual environment activated. The browser test uses an installed Chrome and starts a temporary loopback server on port 8517. It refreshes screenshots.

```sh
python -m pip install -r tests/requirements.txt
python -B tests/test_platform.py
python -B tests/preview.py
```

The automated suite compares every packaged input byte for byte to the original release. It exercises both waves, both reporting levels, all six dimensions, population and matched results, both feedback modes and evaluation sets, and all item families. It rejects invalid cross-filters, missing and incompatible inputs and a planted value in a suppressed cell. It checks that suppressed, unavailable and zero displays differ. The Chrome suite visits all seven pages and returns to the overview at 1440 × 900 and 390 × 844. It checks the sidebar credit and About section and exercises segmented controls, interval magnification and chart tooltips. It checks chart counts, desktop table fit, page overflow, mobile table scrolling, application errors and absence of download controls. Screenshots retain the tested widths and extend the height to capture each page. See the [gallery](../README.md#application-gallery).

Testing caught a misapplied privacy field on coefficient charts, a hidden navigation control on narrow screens, and clipped chart titles. The revised interface uses the relevant status field, a visible mobile menu and shorter axis labels. Final visual review also prompted a wider coefficient table and more space around methodological notes.

## Known limitations and next steps

- The two-wave simulation lacks explicit employee-level persistence. Model coefficients describe associations. Confidence intervals are pointwise and unadjusted for multiple comparisons.
- The challenge set is separately authored, small and lacks independent human adjudication. Human labeling and external validation would be needed before operational use.
- Chrome viewport checks are not a complete accessibility audit. Further work includes keyboard and screen-reader review, physical touch devices and additional browsers. Streamlit-specific styling requires regression checks when upgrading dependencies.
- The immutable snapshot deliberately limits filtering and exports. Additional subgroups would require new disclosure testing. No authentication, access logging, hosting configuration or production approval is included. A future deployment requires a separate review.

### Phase 5 continuity

Keep this Streamlit prototype, its package builder and its tests reproducible. The planned React frontend will consume the same reviewed aggregates and preserve the reporting restrictions without changing the statistical or NLP pipelines. Reuse the sidebar credit, About the Project wording, repository and LinkedIn links above in React. Check both layouts for attribution when reviewing the new frontend.

### Local distribution archive

From the repository root, `python -B tests/package_app.py` validates the snapshot and writes the ignored local file `meridian-app.zip`. The archive contains 25 allowlisted files under app/, including the Streamlit configuration, source, stylesheet, original brand artwork, dependency pins and 14 aggregate CSVs. The builder verifies the ZIP member list and integrity. It never scans the repository for data to include. Extract locally and run the installation steps from the folder containing app/. No publishing step runs.
