# What changes when response probabilities must be estimated?

Each row summarizes 2,000 synthetic samples of 800 people. Methods within a scenario see identical samples. The population mean is zero. A positive or negative bias is in outcome units, not percentage points.

## Accuracy and interval coverage

| Selection | Response model | Bias (MCSE) | 95% coverage | Monte Carlo 95% interval |
|---|---|---:|---:|---:|
| Moderate selection | Known | -0.005 (0.002) | 93.9% | 92.8% to 94.9% |
| Moderate selection | Fit both | -0.004 (0.001) | 93.8% | 92.7% to 94.8% |
| Moderate selection | Omit X2 | -0.131 (0.001) | 40.8% | 38.6% to 42.9% |
| Stronger selection | Known | -0.007 (0.003) | 91.7% | 90.4% to 92.8% |
| Stronger selection | Fit both | -0.007 (0.002) | 90.4% | 89.0% to 91.6% |
| Stronger selection | Omit X2 | -0.214 (0.001) | 12.2% | 10.8% to 13.7% |

Known uses the generating probabilities. Fit both estimates the correctly specified logistic model. Omit X2 fits a model without the second predictor of both response and outcome. The fitted models' standard errors account for estimating the weights. The last column quantifies simulation uncertainty about coverage, not uncertainty about an individual's outcome.

## How much information remains?

| Selection | Response model | Mean respondents | Median ESS | 5th percentile ESS | Median maximum weight | 95th percentile maximum weight |
|---|---|---:|---:|---:|---:|---:|
| Moderate selection | Known | 432.7 | 345.7 | 302.8 | 9.1 | 17.1 |
| Moderate selection | Fit both | 432.7 | 343.6 | 285.9 | 9.3 | 18.9 |
| Moderate selection | Omit X2 | 432.7 | 381.7 | 343.6 | 6.3 | 10.9 |
| Stronger selection | Known | 425.7 | 215.2 | 85.4 | 23.0 | 74.2 |
| Stronger selection | Fit both | 425.7 | 212.4 | 84.2 | 23.0 | 73.9 |
| Stronger selection | Omit X2 | 425.7 | 306.5 | 234.3 | 12.1 | 25.3 |

ESS is the effective sample size from unequal weights. Each maximum is computed within a sample before taking percentiles across samples. No weights were trimmed.

## Interpretation

The model omitting X2 produces less extreme weights and larger effective samples, yet it misses the population mean more often. Weight stability alone does not establish that the right predictors were included.

Stronger selection leaves fewer effective observations even with known probabilities. Compare the nominal 95% target with the observed coverage before relying on a large-sample interval. These mechanisms are synthetic, not a ranking of methods for other surveys.

[Design and derivation](../docs/weighting.md) · [Full results and paired comparisons](weighting.csv) · [Core study](report.md)
