"""Independent MAR extension: known versus estimated response probabilities."""
import numpy as np
from scipy.special import expit

from methods import result


def fit_response(z, observed):
    """Logistic MLE via Newton updates; fail instead of clipping or dropping a fit."""
    if not np.isfinite(z).all() or not 0 < observed.sum() < len(observed):
        raise ValueError("Need finite predictors and both response classes")
    beta = np.zeros(z.shape[1])
    for _ in range(50):
        p = expit(z @ beta)
        info = z.T @ (z * (p * (1 - p))[:, None])
        step = np.linalg.solve(info, z.T @ (observed - p))
        beta += step
        if np.max(np.abs(step)) < 1e-10:
            return expit(z @ beta)
    raise RuntimeError("Response model did not converge")


def weighted_mean(y, observed, p, z=None):
    """Return the Hájek mean, its influence values and unnormalized weights.

    With fitted probabilities, z is the exact design matrix used in the logit.
    The stacked score correction uses all records, including nonrespondents.
    """
    if (not np.isfinite(p).all() or np.any((p <= 0) | (p >= 1))
            or not observed.any() or not np.isfinite(y[observed]).all()):
        raise ValueError("Need finite observed outcomes and probabilities in (0, 1)")
    w = observed / p
    mu = np.average(y[observed], weights=w[observed])
    residual = w * np.where(observed, y - mu, 0.)
    if z is not None:
        info = z.T @ (z * (p * (1 - p))[:, None])
        derivative = z.T @ (residual * (1 - p))
        residual -= (observed - p) * (z @ np.linalg.solve(info, derivative))
    return mu, residual / w.mean(), w


def one_sample(design, scenario, repetition):
    rng = np.random.default_rng(np.random.SeedSequence(
        [design["seed"], scenario["id"], repetition]))
    n = design["n"]
    x1, x2, error = rng.normal(size=(3, n))
    z = np.column_stack([np.ones(n), x1, x2])
    probability = expit(z @ scenario["log_odds"])
    observed = rng.random(n) < probability
    y = np.where(observed, .5 * x1 + .5 * x2 + error, np.nan)

    estimates = {}
    for label, predictors in [("Known", None), ("Fit both", z), ("Omit X2", z[:, :2])]:
        p = probability if predictors is None else fit_response(predictors, observed)
        mu, influence, w = weighted_mean(y, observed, p, predictors)
        se = influence.std(ddof=1) / np.sqrt(n)
        estimates[label] = (*result(mu, se), w.max(), w.sum() ** 2 / (w @ w), observed.sum())
    return estimates
