"""Exercise the XPORT boundary without downloading a record."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from nutrition_ml.data import read_numeric_xpt


class TestXptReader(unittest.TestCase):
    @patch("nutrition_ml.data.pd.read_sas")
    def test_zero_is_observed_but_not_a_positive_weight(self, read_sas):
        a = 2.0 ** -260
        near = np.nextafter(a, np.inf)
        read_sas.return_value = pd.DataFrame({
            "WTDR2D": [a, -a, 0., np.nan, near, -near, 1.],
            "INDFMPIR": [a, 0., 1., np.nan, 2., 3., 4.],
            "other": range(7),
        })
        data = read_numeric_xpt(Path("test.XPT"), ["WTDR2D", "INDFMPIR"])
        np.testing.assert_array_equal(data.WTDR2D, [0., 0., 0., np.nan, near, -near, 1.])
        self.assertEqual((data.WTDR2D > 0).sum(), 2)
        self.assertEqual(data.INDFMPIR.eq(0).sum(), 2)
        self.assertEqual(data.INDFMPIR.isna().sum(), 1)
        self.assertNotIn("other", data)
