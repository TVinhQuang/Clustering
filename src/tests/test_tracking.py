"""Không kết nối mạng trong bộ kiểm thử."""

import unittest
from tempfile import TemporaryDirectory

import pandas as pd

from src.experiment01 import run_experiment
from src.tracking import log_results


class TrackingTests(unittest.TestCase):
    def test_disabled_by_default_and_invalid_mode(self):
        result = run_experiment()
        self.assertIsNone(log_results(result, mode="disabled"))
        with self.assertRaises(ValueError):
            log_results(result, mode="invalid")

    def test_saved_comparison_contains_recomputed_values(self):
        from pathlib import Path
        result = run_experiment()
        scratch = Path(__file__).resolve().parents[2] / ".tmp"
        scratch.mkdir(exist_ok=True)
        with TemporaryDirectory(dir=scratch) as work:
            result.save(work)
            frame = pd.read_csv(Path(work) / "comparison.csv")
            pd.testing.assert_frame_equal(frame, result.comparison, check_exact=False)
            self.assertTrue(frame.same_at_2dp.all())
