# Phase 2 review | Meridian synthetic survey

Run from the repository root with the packages recorded in [environment.txt](../outputs/phase2/environment.txt).

```sh
Rscript --vanilla scripts/phase2/run.R
```

The entry point sources all modules, checks the frozen CSV inputs against their MD5 fingerprints, regenerates only [outputs/phase2](../outputs/phase2/) and runs regression and privacy tests. A changed input requires a new review of cohorts, historical releases and expected counts. No generation scripts or private prediction files are needed.

## Validation

The six-predictor linear model estimates same-wave intent to stay. For the temporal test it learns coefficients in October 2025 and uses April 2026 experiences to estimate April intent. This evaluates transfer over time. Forecasting future intent from earlier experiences or predicting actual exits would require a different design.

| Evaluation | Test rows | Rows from training employees | RMSE | MAE | R² |
|---|---:|---:|---:|---:|---:|
| Historical random rows | 815 | 377 | .7942 | .6402 | .5819 |
| Grouped, historical scoring | 807 | 0 | .8039 | .6420 | .5830 |
| Grouped, revised scoring | 788 | 0 | .8033 | .6424 | .5819 |
| Wave 2 overall | 1,890 | 1,102 | .7956 | .6383 | .5696 |
| Seen during training | 1,102 | 1,102 | .8045 | .6417 | .5719 |
| Unseen during training | 788 | 0 | .7830 | .6335 | .5660 |

### Training boundary and test populations

All six predictors and both scoring rules were fixed before evaluation. Usability, within-row means and complete-case eligibility apply separately to each submission. They learn no parameters across employees. Ordinary least squares fits only training rows. There is no learned preprocessing, imputation, feature selection or tuning. Reliability, factor analysis and the pooled inference model use broader samples solely for description and inference. They supply no features or parameters to validation. Tests independently refit both grouped designs from training matrices and check the temporal model's training rows.

The grouped designs sample 80% of sorted baseline employee IDs without replacement using seed 123. Both use the same assignment before complete-case filtering. The temporal test uses all 2,065 complete Wave 1 records. Prior response uses the population response flag before any usability or completeness filter. Of the 788 employees unseen by the temporal model, 96 previously responded but lacked complete training data and 692 first responded in Wave 2 within this two-wave study. Only the 1,102 training returners overlap by design. The historical benchmark retains its original row overlap for comparison. [Validation results](../outputs/phase2/validation.csv) include both subsets and differences from the historical benchmark. Subsets overlap with their parent rows.

The historical test includes 815 records from 764 people. The grouped historical test includes 807 records from 582 people. Revised scoring removes 19 of those records and leaves 788 records from 575 people. Only 162 employee-wave records are shared between the historical row test and revised grouped test. The temporal unseen subset also happens to have 788 records, all from distinct Wave 2 employees. It is a different sample. Performance deltas mix changes in case composition, training sets and scoring.

R² uses the test mean as reference. Errors are in score units with no clipping. Historical overlap prevents an independent employee test. The small differences across these single splits cannot isolate the effect of overlap or establish superiority. Different test variances can produce lower error and lower R² together.

## Measurement and inference

Keep the 22-of-27 survey rule. Require three of four experience items to retain at least 75% of each scale's content and both intent items. Average available items within those limits. The old rule accepted one experience item. [Pooled scoring comparisons](../outputs/phase2/scoring_impact.csv) show absolute shifts below .004 points. Model records fell from 4,071 to 3,955. Missingness can change sample composition.

[Wave-specific reliability](../outputs/phase2/measurement.csv) uses complete item sets per scale. Experience raw alpha ranged from .751 to .784. For two-item intent, Pearson correlations were .473 and .440. Spearman–Brown estimates were .642 and .611, close to raw alpha. This modest consistency limits precision. Spearman–Brown equals standardized two-item alpha and assumes parallel items.

[Exploratory loadings](../outputs/phase2/factor_loadings.csv) use separate six-factor minimum-residual models with pairwise polychoric correlations and oblimin rotation on 24 items. Factors are aligned by the largest average absolute loading per intended scale and signs oriented positively. Duplicate assignments stop execution. [Tucker congruence](../outputs/phase2/factor_similarity.csv) exceeded .99 throughout. Similar patterns alone cannot establish measurement invariance.

The [pooled association model](../outputs/phase2/wave_adjusted_model.csv) adds a Wave 2 indicator and uses employee-clustered HC1 covariance with finite-cluster correction and t intervals with 2,852 degrees of freedom. Ordinary SEs on the same data provide a comparison. Engagement had the largest adjusted slope (.268, 95% CI .242 to .294). The adjusted wave difference was .001 (−.049 to .051). The generator builds intent from weighted experiences and draws fresh latent scores per record without explicit employee persistence. Treat associations and changes as synthetic demonstrations.

## Organizational results

[Participation](../outputs/phase2/participation.csv) divides usable submissions by eligible invitations. Overall rates were 62.39% and 62.31%. Wave 2 department rates ranged from 54.70% in Customer Support to 70.47% in Data and Analytics. Differences in who responds can affect comparisons.

[Organizational scores](../outputs/phase2/organizational_scores.csv) cover the company, three units and nine departments. Each wave uses unique valid respondents for that measure. A single wave uses n_a. Differences use B minus A, with Wave 2 versus Wave 1 or the named group versus everyone outside it in the same wave. Matched rows restrict both samples to common IDs. Favorable means a respondent composite of at least 4. Differences are percentage points.

Mean intervals use t critical values. Wave differences combine centered contributions for each employee across both waves, retaining covariance for repeat respondents and using the smaller sample size minus one for approximate degrees of freedom. For matched employees this reproduces a paired t interval. Group comparisons use Welch intervals. Favorable intervals use Wilson limits for single waves and normal approximations with employee-level covariance for differences. All intervals are pointwise 95%, without multiplicity adjustment or nonresponse weighting. Subgroup results are exploratory.

For each overall change, the tests independently recompute variance as the two sample variances divided by their respective counts, summed, minus twice the estimated covariance. The covariance sums products of wave-centered values over shared IDs only and divides by √[n₁(n₁−1)n₂(n₂−1)]. This uses all valid wave records and accounts for overlap. Tests compare both endpoints for all seven mean and seven favorable changes, plus a separate matched t-test.

### Reporting scope

Job level, manager status, tenure group and work arrangement are excluded from both participation and score exports. Each cuts across the fixed department hierarchy. Job level and tenure group produce respectively 16 and 3 nonempty department-by-wave intersections below ten respondents. Tenure groups also use a fixed roster classification across dates. Manager status and work arrangement have no such small cells at that simple intersection, but joint filters and matched subsets would need a separate disclosure review. The current safeguards assume a single nested hierarchy. These exclusions are release decisions, not a claim that every standalone breakdown is unsafe.

Intent fell from 3.032 to 2.999 and favorability from 32.28% to 29.88%. The population difference was −.033 (−.108 to .041). Among 1,164 matched respondents it was −.007 (−.105 to .091). All seven overall change intervals included zero in both analyses.

![Population and matched changes](../outputs/phase2/change.png)

## Disclosure controls

[Privacy functions](../scripts/phase2/privacy.R) implement the [existing rules](reporting_privacy_rules.md). Below 10 unique valid respondents all numeric results are blank. Counts of 10–19 carry caution and 20 or more are fully reportable. Contrasts use the smaller count. Blank fields can also indicate an inapplicable statistic. Charts use protected data only.

Only a fixed nested hierarchy with stable membership is supported. If any nonempty department partition (first wave only, second only or both) has fewer than 10 contributors, the entire related measure family is withheld across levels and waves. Participation also checks nonrespondents. Tests exercise these cases even though the current organizational samples are large.

Historical pooled department means could reveal excluded scores by subtraction. For all six experience measures the release therefore masks subgroup wave means, group-minus-rest mean differences and their bounds across siblings and parent units. Check **mean_status** for these fields and **reporting_status** for favorability and counts. Even with masked means, when nobody is excluded a historical pooled mean and wave counts plus a population difference determine both wave means. We therefore also withhold subgroup population mean changes and their intervals for these six measures. Matched changes, favorable percentages and their differences remain available. Overall results and subgroup intent results are unaffected. Pooled scoring comparisons use the excluded employee count for caution. No historical wave means are released alongside corrected means.

The combined-release test verifies historical department and unit totals against the original records. It represents unknown score sums by department, wave and matched, single-wave or excluded membership. The test includes historical pooled totals, overall wave totals and matched differences. Each masked wave total, population difference and nonempty excluded sum must increase the equation matrix rank, showing it cannot be solved by linear combination. Group-versus-rest differences are equivalent to group means given overall totals and counts. Historical ranges and rounded report summaries repeat existing aggregates. The historical plots show overall scores and prediction pairs. The new chart uses only published overall changes. Favorability counts describe threshold crossings and do not supply score sums.

This check addresses additive reconstruction in these outputs. It gives no general guarantee against inference with external information, nonlinear attacks or access to row-level sources. These safeguards cover this fixed release. They cannot protect synthetic records already present in source files or arbitrary new cross-tabs. Do not distribute the repository as a de-identified survey extract. Review any new filters or releases jointly with earlier outputs.
