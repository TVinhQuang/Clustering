"""Bảo vệ dữ liệu tham chiếu và tính độc lập của mười lần chia WDBC."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import numpy as np
import pandas as pd

from src import extension04 as team, sensitivity04 as tau, wdbc
from src.data import ROOT
from src.experiment04 import OUTPUT
from src.search04 import internal


class FrozenGridTests(TestCase):
    def test_supplement_tracking_is_explicit_and_local(self):
        from src.tracking import log_supplement
        with patch.dict("os.environ", {"WANDB_MODE": "online"}):
            self.assertIsNone(log_supplement("stability", OUTPUT))
            with self.assertRaises(ValueError):
                log_supplement("stability", OUTPUT, mode="online")

    def test_reference_bytes_and_target(self):
        self.assertEqual(len(tau.read_grid().columns), len(tau.COLUMNS))
        expected = "f268a783f5841ef601282577a70e4b96a3d7cfd04fdf4f2db0b8ac53667c744b"
        self.assertEqual(tau.REFERENCE, ROOT / "data/reference04/parameter_search.csv")
        self.assertEqual(sha256(tau.REFERENCE.read_bytes()).hexdigest(), expected)
        self.assertFalse(tau.REFERENCE.samefile(OUTPUT / "parameter_search.csv"))
        self.assertEqual(len(tau.read_grid()), 834)

    def test_corrupt_reference_fails_closed_and_rerun_is_explicit(self):
        raw = (OUTPUT / "parameter_search.csv").read_bytes()
        scratch = ROOT / ".tmp"
        scratch.mkdir(exist_ok=True)
        with TemporaryDirectory(dir=scratch) as work:
            other = Path(work) / "parameter_search.csv"
            other.write_bytes(raw + b"\n")
            with patch.object(tau, "REFERENCE", other):
                with self.assertRaisesRegex(ValueError, "SHA-256"):
                    tau.read_grid()
            self.assertEqual(len(tau.read_grid(other, source="rerun")), 834)
            with self.assertRaises(ValueError):
                tau.read_grid(other, source="invalid")
            with self.assertRaises(ValueError):
                tau.read_grid(other, source="reference")

    def test_rerun_never_targets_reference(self):
        from src.outputs import result_dir
        with patch.dict("os.environ", {"CLASSIX_OUTPUT": ""}):
            self.assertEqual(result_dir(OUTPUT), OUTPUT / "rerun")
            self.assertEqual(result_dir(OUTPUT, OUTPUT), OUTPUT / "rerun")
            for path in (ROOT / "data/reference04", ROOT / "data/real", OUTPUT / "supplement"):
                with self.assertRaises(ValueError):
                    result_dir(OUTPUT, path)

    def test_invalid_internal_inputs_and_constant_features(self):
        for x, labels in [(np.empty((0, 2)), []), (np.ones((3, 1)), [0, 1])]:
            with self.assertRaises(ValueError):
                internal(x, np.array(labels))
        with self.assertRaises(ValueError):
            wdbc.zscore(np.empty((0, 2)))
        with self.assertRaises(ValueError):
            team.scale_split(np.ones((5, 2)), [0, 1, 2], [3, 4])


class RepeatedSplitTests(TestCase):
    def test_all_ten_splits_disjoint_and_stratified(self):
        from src import stability04 as rep
        y = wdbc.target()
        self.assertEqual(tuple(rep.SEEDS), tuple(range(2026, 2036)))
        visited = set()
        for seed in rep.SEEDS:
            train, test = team.split(y, seed)
            self.assertEqual(len(train), 455)
            self.assertEqual(len(set(train) | set(test)), 569)
            self.assertEqual(np.bincount(y[test]).tolist(), [42, 72])
            visited.add(tuple(test))
        self.assertEqual(len(visited), 10)

    def test_first_seed_reproduces_existing_holdout(self):
        from src import stability04 as rep
        detail, summary, config = rep.run(seeds=[2026])
        ref = pd.read_csv(OUTPUT / "supplement/generalization.csv")
        keys = ["method", "split"]
        cols = ["radius", "min_pts", "samples", "clusters", *rep.METRICS]
        pd.testing.assert_frame_equal(detail.set_index(keys)[cols].sort_index(),
                                      ref.set_index(keys)[cols].sort_index(), check_dtype=False)
        self.assertTrue(summary["std"].isna().all())
        self.assertEqual(config["seeds"], [2026])
        self.assertTrue((detail.status == "ok").all())

    def test_no_train_candidate_records_both_splits(self):
        from src import stability04 as rep
        with patch.object(team, "options", return_value=()):
            detail, summary, _ = rep.run(seeds=[2027])
        self.assertEqual(len(detail), 4)
        self.assertTrue((detail.status == "no_valid_train").all())
        self.assertTrue(detail.ARI.isna().all())
        self.assertTrue((summary.valid == 0).all())
        paired = summary.query("split == 'test_20pct' and metric == 'ARI'")
        self.assertEqual(paired.paired.tolist(), [0, 0])
        self.assertTrue(summary.drop(index=paired.index).paired.isna().all())

    def test_train_lock_ignores_test_values_and_labels(self):
        from threadpoolctl import threadpool_limits
        raw = wdbc.features().to_numpy()
        train, test = team.split(wdbc.target())
        opts = list(team.options("distance"))
        with threadpool_limits(limits=1), patch.object(team, "options", return_value=opts), \
             patch.object(wdbc, "target", side_effect=AssertionError("target accessed")):
            x, _ = team.scale_split(raw, train, test)
            a, _ = team.select_train(x, "distance")
            raw[test] *= -99
            x2, _ = team.scale_split(raw, train, test)
            b, _ = team.select_train(x2, "distance")
        self.assertIsNotNone(a)
        self.assertEqual(a, b)

    def test_sample_sd_and_paired_ties(self):
        from src import stability04 as rep
        rows = [dict(seed=i, method=m, split="test_20pct", status="ok",
                     **dict.fromkeys(rep.METRICS, v))
                for i, pair in enumerate([(0., .5), (1., 1.), (.5, np.nan)])
                for m, v in zip(rep.METHODS, pair)]
        agg = rep.summarize(pd.DataFrame(rows))
        r = agg[(agg.method == "distance") & (agg.metric == "ARI")].iloc[0]
        self.assertEqual((r.valid, r.paired, r.wins, r.ties), (3, 2, 0, 1))
        self.assertAlmostEqual(r["std"], .5)
        self.assertEqual((r["min"], r["mean"], r["median"], r["max"]), (0, .5, .5, 1))
