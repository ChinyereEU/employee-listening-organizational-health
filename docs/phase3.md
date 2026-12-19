# Phase 3 | AI-assisted qualitative analysis

**Review finding.** Both local models recognize some synthetic topics. When the wording shifts to separately written scenarios, performance falls sharply. Treat the models as experimental coding aids. The results do not establish accuracy on real comments, employee sentiment or the effectiveness of an intervention.

## Reproduce the analysis

Run from the Git repository root in the tested Python 3.12 environment.

```sh
python3.12 -B ai/phase3/run.py
```

The [runner](../ai/phase3/run.py) generates v2, checks duplicate boundaries, fits the models, scores the held-out and challenge sets, runs [Python checks](../ai/phase3/tests.py) and executes [R reporting and privacy tests](../ai/phase3/report.R). Use a regular interpreter with assertions enabled. Git must ignore the private destination. The command rewrites Phase 3 products only. It does not call an API or install dependencies.

- [Pinned packages](../ai/phase3/requirements.txt) and the [execution manifest](../ai/outputs/phase3/manifest.csv) identify the tested environment. Use CPython 3.12.0 with the listed packages from an approved local environment. The original project virtual environment uses a different Python. R 4.5.1 needs ggplot2 4.0.0 and ragg 1.5.0 plus the existing Phase 2 privacy code and score file.
- The optional comparison uses the already installed spaCy 3.8.7 and local en_core_web_md 3.8.0 model package. If unavailable the runner fits TF-IDF only. To explicitly skip the optional packages use `python3.12 -B ai/phase3/run.py --baseline-only`. This rewrites Phase 3 results with the selected configuration. The standard command restores both models where installed. The baseline also passed in an isolated environment with neither spaCy nor its model importable. It never downloads model weights. Use the same model package for the full comparison. The runner sets numerical library thread counts to one and uses seed 20261218.
- The preserved original AI file is read from the ignored private directory. A fresh checkout can reproduce it through the unmodified original generator with its output redirected to a private replica. The original AI file has 51 distinct texts. The separate survey field comment_01 has nine and is never a predictor.
- In a new analysis, fit the [Pipeline](../ai/phase3/models.py) with training strings and reference targets, set its review threshold with separate development strings, then call review with new strings. No fitted estimator needs to be distributed. Refit from the frozen inputs to reproduce this benchmark.

## Corpus and evaluation design

[Version 2](../ai/phase3/generate.py) generates one comment for each of 4,344 usable submissions from 3,025 synthetic employees. The six experience domains follow the [survey constructs](survey_constructs.md). Engagement covers purpose and interest. Manager effectiveness covers supervision and guidance. Psychological safety covers speaking up and mistakes. Growth and development covers learning and progression. Workload sustainability covers capacity and recovery. Belonging covers social inclusion. Other includes facilities, payroll and feedback with no clear domain.

The generator selects a primary domain uniformly, independently of scores. For an experience domain it draws a different second domain with probability .38. Other is exclusive in this version. Each clause gets a positive, negative or neutral label. Starting probabilities are .36, .34 and .30. A one-point score increase above 3 transfers .105 probability from negative to positive, with the converse below 3. The historical composite supplies this simulation parameter only. Other uses 3. In single-domain evaluative comments a second opposing clause is added with probability .24. Both polarities yield mixed. A neutral request alone stays neutral, and neutral alongside one polarity takes that polarity.

Six scenario families vary context, specificity, questions, conjunctions and sentence count. The 126 base clauses produce 1,389 multi-theme records. Word counts range from 2 to 24. There are no uniqueness suffixes or resampling until distinct. Some combinations can sound formulaic or internally inconsistent, particularly opposing clauses. These reference labels describe author intent and can be ambiguous to a reader.

| Set | Rows | Employees | Purpose |
|---|---:|---:|---|
| Training | 2,606 | 1,815 | Fit vocabulary, IDF and coefficients using three families |
| Development | 645 | 454 | Set review margin using one reserved family |
| Test | 1,093 | 756 | Two further families, both waves |
| Challenge | 84 | None | Separately authored scenario bank, 24 multi-theme cases |

The split shuffles sorted employee IDs before generation and keeps both waves together. No reference label, score, identifier, wave or generation field enters the text vectorizer. Factor loadings and quantitative model predictions are never used. Text-only replay, vocabulary checks, clause isolation and disjoint employee sets are tested.

The [challenge bank](../ai/phase3/challenge.py) is independent of the generator and scoring rules. It keys three scenarios per tone per domain in advance, including colloquialisms, indirect criticism and requests. One of three scenarios in each experience-domain cell combines two themes. Each tone has 21 cases. Some clauses recur within this set, so its cases are dependent. The labels were authored separately from model predictions by the same project author. There is no independent human panel, inter-rater reliability estimate or real employee validation. Freeze these probes for regression testing and use fresh external evaluation before deployment.

### Duplicate audit

| Measure | Original AI | v2 |
|---|---:|---:|
| Distinct raw strings | 51 | 2,199 |
| Repeat rows beyond first occurrence | 98.83% | 49.38% |
| Rows belonging to normalized exact-repeat groups | 99.93% | 62.41% |
| Rows with a similar but nonidentical neighbor | 0.00% | 73.09% |

[Duplicate checks](../ai/phase3/safety.py) lowercase and retain ASCII alphanumeric tokens separated by spaces. Near duplicates are distinct normalized strings with binary character-trigram cosine at least .80. Matching runs in sparse blocks across unique strings. The near and exact membership percentages overlap. Zero original near matches reflects heavy exact repetition. There were 1,674 v2 near pairs. No cross-partition employee, family, normalized string or qualifying near pair remained. All 210 base and challenge clauses passed a separate comparison. No quarantine was needed. Within the generated sample, cross-set matches exclude the lower-priority employee across both waves, preserving test, then development, then training. A challenge overlap fails validation without changing the fit. Tests include a deliberately similar pair and a second wave.

This is a lexical definition. It cannot rule out semantic paraphrases, shared sentence structures or shortcuts such as question words. Distinct-text scores downweight exact repetition but still include related phrases. A single fixed split and small challenge set do not support precise estimates of real-world performance.

### Challenge isolation

The runner fits every configured estimator and fixes both review cutoffs before constructing the 84 challenge records. No search over hyperparameters occurs. Automated checks independently refit the seven theme estimators and sentiment classifier on the training features, compare coefficients and intercepts, and recompute the 25th percentile on development text only. The challenge contributes only to evaluation and duplicate checks. The earlier joint duplicate audit removed zero rows. Checksums for the generated corpus, challenge file, individual predictions and original benchmark tables remained identical after separating this audit.

## Models, errors and human review

TF-IDF uses word unigrams and bigrams with sublinear term frequency. The comparison averages pretrained spaCy token vectors into 300-dimensional documents and L2 normalizes them. Both fit class-balanced logistic regression with C=4 and up to 1,000 iterations. There is one binary estimator per theme and a separate four-class sentiment estimator. There is no test-time selection or tuning. Inspect the private top positive TF-IDF coefficients for potential shortcuts.

The six theme outputs use .50 thresholds. Other is the fallback when no experience label clears the threshold. A fallback without sufficient other evidence triggers review, as does conflict between other and any experience label. Sentiment uses the highest class probability. The smaller of twice the nearest theme threshold distance and the gap between the two highest sentiment probabilities defines a ranking margin. The development first quartile sets each cutoff (.118 TF-IDF, .040 vectors). Empty text, detected identifiers, conflicts, unsupported fallback or low margin route a record to review. These margins are uncalibrated. Private provisional predictions support error analysis. Only unflagged predictions enter wave summaries. No human adjudication has occurred.

![Comparison of local models](../ai/outputs/phase3/model_comparison.png)

| Model and sample | Theme macro F1 | Micro F1 | Exact label set | Jaccard | Sentiment macro F1 | Review |
|---|---:|---:|---:|---:|---:|---:|
| TF-IDF test | .629 | .654 | .498 | .615 | .552 | 41.5% |
| Vectors test | .660 | .640 | .391 | .580 | .424 | 29.3% |
| TF-IDF challenge | .282 | .297 | .262 | .300 | .526 | 69.0% |
| Vectors challenge | .384 | .388 | .298 | .377 | .410 | 42.9% |

Macro F1 equally weights all seven labels including other. Micro F1 pools label decisions. Exact accuracy requires every label to match. Sample Jaccard averages intersection over union. Hamming loss counts erroneous label decisions divided by all decisions. Missing-class scores use zero. The headline results include provisional decisions on flagged records to avoid inflating performance through abstention.

![Theme-specific evaluation](../ai/outputs/phase3/theme_f1.png)

- On the 582 distinct test strings TF-IDF theme macro F1 was .601 versus .629 per record. Exact-set accuracy fell from .498 to .385. Vectors scored .658 per distinct text but achieved only .332 exact-set accuracy.
- TF-IDF manager effectiveness F1 reached .979 in the test set and .538 on the challenge. TF-IDF growth recall was .206 on test and .063 on challenge. The vector comparison recovered more psychological safety cases on test (.645 versus .300 recall).
- TF-IDF called 140 of 299 negative test records positive. Vectors called 106 of 333 positive records negative. Among 143 neutral single-valence request examples selected by wording, the negative rates were 20.3% and 25.9%. This post-hoc error slice covers only a subset of suggestions. Never equate a request with dissatisfaction.
- On TF-IDF test records, accepted versus flagged theme macro F1 was .767 versus .458 and sentiment macro F1 was .642 versus .417. On the challenge, accepted TF-IDF sentiment accuracy was only .500. Even accepted comments can require human correction. A reviewer should examine the redacted text, record all applicable domains and tone, and escalate uncertainty. No production threshold is justified.

### Challenge coverage and classification performance

[Review performance](../ai/outputs/phase3/review_performance.csv) reports coverage as a share of each model’s 84 challenge cases. **Automatically accepted** means the software used the provisional prediction without flagging it. **Flagged** means the software withheld it from the illustrative report. **Human verified** requires an actual reviewer to check the labels. Zero predictions in either set were human verified. Challenge labels are scenario keys and do not constitute human verification of predictions.

| Model | Decision | Cases | Coverage | Theme macro F1 | Theme micro F1 | Exact theme set | Sentiment macro F1 | Sentiment accuracy |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| TF-IDF | Automatically accepted | 26 | 31.0% | .567 | .596 | .500 | .519 | .500 |
| TF-IDF | Flagged | 58 | 69.0% | .147 | .174 | .155 | .536 | .517 |
| Vectors | Automatically accepted | 48 | 57.1% | .500 | .500 | .354 | .445 | .458 |
| Vectors | Flagged | 36 | 42.9% | .226 | .235 | .222 | .336 | .389 |

The models accept different subsets. TF-IDF accepts fewer than one in three cases and misses the exact theme set on half of those. Its accepted sentiment accuracy is slightly lower than its flagged accuracy. A high margin cannot establish correctness.

### Why TF-IDF supplies the wave tables

The reporting demonstration prioritizes inspectable term weights, reproducibility without a pretrained package and a stable definition of the reported series across installations. TF-IDF also had stronger held-out sentiment macro F1 (.552 versus .424) and exact theme-set accuracy (.498 versus .391). Vectors had stronger theme macro F1 on both evaluations and accepted more comments. Using the baseline sacrifices some topic recall, particularly for growth and psychological safety. The fixed reporting choice is an operational trade-off. Challenge results did not select the model or its thresholds.

## Privacy and quantitative comparison

The [redactor](../ai/phase3/safety.py) runs before feature extraction. Planted examples of email, URL, phone, employee code, US Social Security number format, street address and context-marked name passed individual and combined tests. A benign numeric sentence passed unchanged. This small fixture suite does not measure detection recall. Unmarked names, international formats, indirect identifiers and distinctive incidents can escape detection. Raw inputs and provisional decisions stay private. Git ignore provides no encryption or access control. No individual comments, predictions, model terms or linked tables are approved for display.

The [reporter](../ai/phase3/report.R) reuses the Phase 2 privacy module. The wave tables describe model estimates for automatically accepted held-out synthetic comments. They cannot represent the workforce or even all test responses. Within each wave each respondent contributes once. Review counts use the test denominator. Sentiment and overlapping theme rates use accepted respondents. The reporter checks both waves, nonempty event and complementary counts, and the disjoint wave-only and repeated membership counts for the populations. A small cell blocks the linked family across waves including differences. Counts of 10–19 carry caution, including low event counts. Tests cover a recoverable sibling and a small complement. Full confusion matrices stay private.

No subgroup, theme intersection, individual quantitative join, matched score subset or score total is added. Quantitative values copy only published company-wide Phase 2 means. They add no new independent equation for reconstructing masked subgroup score sums. Benchmark metrics describe synthetic evaluation sets, not organizational subgroups. No arbitrary filters are approved. Additional releases, combinations with external information or raw synthetic sources require a new disclosure assessment.

| Held-out sample and separate survey context | Wave 1 | Wave 2 |
|---|---:|---:|
| Held-out comments | 572 | 521 |
| Flagged without human verification | 227 (39.69%) | 227 (43.57%) |
| Automatically accepted | 345 (60.31%) | 294 (56.43%) |
| Engagement mentions among accepted | 23.19% | 34.69% |
| Phase 2 engagement mean across valid survey responses | 3.003 | 2.991 |
| Negative tone among accepted | 21.74% | 27.21% |

**Selection bias.** The same 227 flags per wave excluded a larger fraction in Wave 2. Ambiguity, unfamiliar language and label conflicts affect which comments pass. The resulting difference of 3.88 percentage points in review rates can change the mixture of topics and tone even with unchanged workforce experience. No weighting corrects for this selection. The model-estimated negative share increased 5.47 percentage points among automatically accepted comments. Its direction and magnitude cannot be generalized beyond those records.

The engagement mention increase of 11.51 percentage points measures topic frequency. It gives no evidence of higher engagement. Among accepted comments the synthetic reference frequency rose from 19.71% to 27.89%, a smaller change. The corresponding quantitative mean remained close to 3. Different denominators, random topic draws, changing review coverage and misclassification all affect the comparison. The growth mention result carries caution because only 18 accepted Wave 2 comments received that tag. Trends are descriptive and unpaired. Simulated valence depends partly on survey scores by construction, so correspondence is neither independent validation nor evidence of causality.

## File contract

All CSVs are UTF-8 with headers. [Aggregate outputs](../ai/outputs/phase3/) are the only Phase 3 inputs intended for later reporting. The plots are PNG.

| File | Grain and measures |
|---|---|
| partitions.csv | Partition, retained rows, employees, quarantines, multi-theme records and word-count range |
| duplicates.csv | Corpus, distinct counts, repeat and neighbor percentages, distinct near-pair count |
| metrics.csv | Model, split and scope (all, unique_text, accepted, review), sample size, full-split review rate, cutoff, theme and tone metrics on 0–1 scales |
| class_scores.csv | Model, split, task and label with reference support, precision, recall and F1 |
| neutral_requests.csv | Model and test slice with denominator and neutral and negative classification fractions |
| redaction_checks.csv | Planted category, planted and detected counts |
| manifest.csv | Seed, Python and package versions, survey SHA-256, pretrained_model and pretrained_version validated against the loaded model and installed package. Baseline-only runs record none and an empty version |
| review_performance.csv | Model, split, automatic decision, count, fraction of split, human_verified_n and conditional performance |
| review_by_wave.csv | Review count and percentage of all test comments |
| sentiment_by_wave.csv | Mutually exclusive predicted tone counts and percentages among accepted records |
| themes_by_wave.csv | Overlapping predicted theme counts, percentages and already published quantitative means where applicable |
| model_comparison.png, theme_f1.png | Macro and per-theme benchmark results before review |

In metrics.csv, accepted denotes automatic acceptance and review denotes flags. In wave tables, population specifies the model and inclusion rule and human_verified records whether human verification took place. Column suffix a means Wave 1 and b means Wave 2. Each n is the denominator, count the event numerator, pct the percentage and change_pp the second percentage minus the first. Blank fields denote suppression or inapplicability. Respect reporting_status, preserve caution notices and never infer missing cells.

The export tests enforce a fixed list of aggregate files, check for identifiers and raw comment values, validate plot inputs at the benchmark grain and reject unexpected PNG metadata. Both charts were visually checked. No fitted classifiers or vectorizers are serialized. The Git-ignored ai/outputs/private/phase3/ directory holds comments_v2.csv and challenge.csv with source IDs where applicable, split, scenario families, raw and redacted text, labels, clause tones, synthetic provenance and quarantine flags. predictions.csv adds model, provisional labels, confidence, review and reason. Multi-label fields use a vertical bar. sentiment_confusion.csv stores the detailed confusion matrix. tfidf_terms.csv contains the strongest positive coefficients. legacy_replica.csv is used for the original-generator fallback. Do not distribute this directory.
