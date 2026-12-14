# Response weighting: design and uncertainty

**Question.** When participation depends on observed predictors, is a large effective sample evidence that the outcome mean is well estimated? This extension changes only the missing-data experiment and runs independently of the [core study](methods.md). It is a fixed simulation design, not a preregistered study.

## Generating process

Draw independent standard normal X1, X2 and E for 800 people. Both predictors are always observed. The outcome is Y = 0.5 X1 + 0.5 X2 + E, so the target population mean is zero. Respondent status R is Bernoulli with:

- **Moderate selection:** logit(p) = 0.2 − 0.8 X1 − 0.6 X2.
- **Stronger selection:** logit(p) = 0.2 − 1.44 X1 − 1.08 X2.

Given the two predictors, response does not depend on Y. This is missing at random. Unlike the core experiment, these probabilities are not clipped, so the fitted logistic model can be correctly specified and small response probabilities can produce large weights.

Every method uses the same observed outcomes; unavailable outcomes are replaced by missing values **before** estimation. Compare the known probabilities, a fitted logistic regression on both predictors and a fitted logistic regression omitting X2. Both regressions include an intercept and use all response indicators. These are response weights, not treatment or complex-survey weights.

## How fitting the weights enters the standard error

The self-normalized estimate is `mu = sum(w Y) / sum(w)`, with `w = R / p`. Terms involving unobserved outcomes are zero. For known probabilities the influence value is `w (Y − mu) / mean(w)`.

For estimated probabilities, stack the logistic score and the weighted residual equation. Let Z denote the fitted column vector of predictors including the intercept. With averages over **all** people, compute:

~~~text
I = mean[p (1 − p) Z Z']
d = mean[w (Y − mu) (1 − p) Z]
s = (R − p) Z
influence = [w (Y − mu) − d' inverse(I) s] / mean(w)
~~~

The correction comes from differentiating the weighted residual with respect to the logit coefficients. It includes nonrespondents through the response score. This estimates sampling variability about the fitted estimator's limit; it does not remove bias when the model omits X2. The [tests](../tests/test_weighting.py) perturb individual respondent and nonrespondent case weights, refit with a separate numerical solver and compare the derivatives with the analytic influence values.

The standard error is the sample SD of the influence values divided by the square root of 800. Coverage is the share of normal 95% intervals containing the true population mean. These large-sample intervals can under-cover under strong selection, even with known probabilities.

## Reading the evidence

The [configuration](../config/weighting.json) fixes 2,000 repetitions per scenario and independent streams indexed by seed, scenario ID and repetition. Unexpected fits or nonfinite results stop the run. No individual observations are saved.

- The [report](../outputs/weighting.md) gives bias with Monte Carlo standard error (MCSE), coverage with a Wilson interval, and percentiles of the within-sample maximum weight and effective size. Effective size is `sum(w)^2 / sum(w^2)`, a measure of weight concentration, not a guarantee of unbiased estimation.
- In the [CSV](../outputs/weighting.csv), `paired_vs_known` averages each method's estimate minus the known-probability estimate on the same sample. Bias and paired-difference MCSE use the respective standard deviation divided by the square root of the repetition count. Coverage MCSE uses the binomial formula.
- To reproduce from the Lab root, run `python projects/methods-stress-test/scripts/run_weighting.py --check` in the [study environment](../requirements.txt). It compares all numeric fields with relative and absolute tolerance 1e-8 and the rendered Markdown exactly. Running without the flag updates only the two weighting outputs.
