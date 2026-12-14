import json
from pathlib import Path
import sys
import unittest

import numpy as np
from scipy.optimize import root
from scipy.special import expit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from methods import ipw_mean
from weighting import fit_response, one_sample, weighted_mean


class WeightingTests(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(303)
        self.z = np.column_stack([np.ones(200), rng.normal(size=(200, 2))])
        self.p = expit(self.z @ [.2, -.8, -.6])
        self.r = rng.random(200) < self.p
        self.y = np.where(self.r, self.z[:, 1] + rng.normal(size=200), np.nan)

    def test_known_model_agrees_with_core_estimator(self):
        mu, influence, _ = weighted_mean(self.y, self.r, self.p)
        ref = ipw_mean(np.nan_to_num(self.y), self.r, self.p)
        self.assertAlmostEqual(ref[0], mu, 12)
        self.assertAlmostEqual(ref[1], influence.std(ddof=1) / np.sqrt(200), 12)

    def test_fitted_influence_by_independent_case_weight_derivative(self):
        # Refit a case-weighted logit using a different solver. Both respondent
        # and nonrespondent perturbations must propagate through the weights.
        for z in (self.z, self.z[:, :2]):
            p = fit_response(z, self.r)
            np.testing.assert_allclose(z.T @ (self.r - p), 0., atol=1e-8)
            mu, influence, _ = weighted_mean(self.y, self.r, p, z)

            def refit(i, delta):
                freq = np.ones(len(z))
                freq[i] += delta
                fit = root(lambda b: z.T @ (freq * (self.r - expit(z @ b))),
                           np.zeros(z.shape[1]), tol=1e-11)
                self.assertTrue(fit.success)
                w = freq[self.r] / expit(z[self.r] @ fit.x)
                return np.average(self.y[self.r], weights=w)

            self.assertAlmostEqual(refit(0, 0.), mu, 10)
            for i in (np.flatnonzero(self.r)[0], np.flatnonzero(~self.r)[0]):
                h = 1e-4
                derivative = len(z) * (refit(i, h) - refit(i, -h)) / (2 * h)
                self.assertAlmostEqual(derivative, influence[i], 6)

    def test_missing_outcomes_cannot_change_fit(self):
        p = fit_response(self.z, self.r)
        changed = np.where(self.r, self.y, 1e10)
        before = weighted_mean(self.y, self.r, p, self.z)
        after = weighted_mean(changed, self.r, p, self.z)
        for a, b in zip(before, after):
            np.testing.assert_allclose(a, b)

    def test_invalid_inputs_fail_explicitly(self):
        with self.assertRaises(ValueError):
            fit_response(self.z, np.ones(len(self.z), dtype=bool))
        with self.assertRaises(ValueError):
            weighted_mean(self.y, self.r, np.zeros(len(self.r)))

    def test_scenarios_are_paired_and_reproducible(self):
        design = json.loads((ROOT / "config/weighting.json").read_text())
        for scenario in design["scenarios"]:
            got = one_sample(design, scenario, 0)
            self.assertEqual(got, one_sample(design, scenario, 0))
            self.assertNotEqual(got, one_sample(design, scenario, 1))
            self.assertEqual(len({a[6] for a in got.values()}), 1)
            for _, se, lower, upper, maximum, ess, observed in got.values():
                self.assertTrue(se > 0 and lower < upper)
                self.assertTrue(maximum > 1 and 1 < ess <= observed)


if __name__ == "__main__":
    unittest.main()
