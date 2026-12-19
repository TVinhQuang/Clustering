"""Kiểm tra hợp đồng đo lường và cách ly nhãn của 03–04."""
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.datasets import load_breast_cancer
from sklearn.metrics import (calinski_harabasz_score, davies_bouldin_score,
                             silhouette_score)

from src import wdbc
from src.config04 import grids
from src.metrics import noise_metrics
from src.search04 import internal, select, search, fit_locked, posthoc
from src.runtime03 import benchmark
from src.timing import order, summarize


class TimingTests(unittest.TestCase):
    def test_alternating(self):
        schedule = list(order(("a", "b")))
        self.assertEqual(len(schedule), 23)
        self.assertEqual([x for _, x in schedule][::2], [("a", "b")] * 12)
        self.assertEqual(sum(i >= 0 and x[0] == "b" for i, x in schedule), 10)

    def test_quartiles(self):
        frame = pd.DataFrame(dict(dataset="x", method="a", fit_ms=[1, 2, 3, 4, 5]))
        row = summarize(frame).iloc[0]
        self.assertEqual((row.q1_ms, row.median_ms, row.q3_ms, row.iqr_ms), (2, 3, 4, 2))

    def test_benchmark_matches_fixed_assignments(self):
        with tempfile.TemporaryDirectory() as folder:
            summary = benchmark(folder, figures=False)
            samples = pd.read_csv(Path(folder) / "runtime_samples.csv")
            self.assertEqual(len(samples), 360)
            self.assertEqual(len(summary), 9 * 2 * 4)
            self.assertTrue((samples.groupby(["dataset", "method", "position"]).size() == 10).all())
            np.testing.assert_allclose(samples.branch_ms, samples.representative_ms +
                                       samples.merging_ms + samples.outliers_ms)


class WDBCTests(unittest.TestCase):
    def test_uci_order_features_only(self):
        ref = load_breast_cancer()
        data = wdbc.features()
        self.assertEqual(data.shape, (569, 30))
        self.assertEqual(list(data), [n.replace(" ", "_") for n in ref.feature_names])
        np.testing.assert_array_equal(data, ref.data)
        np.testing.assert_array_equal(wdbc.target(), ref.target)
        self.assertEqual(np.bincount(wdbc.target()).tolist(), [212, 357])

    def test_checksum_rejects_change(self):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "WDBC.csv").write_bytes(b"id,diagnosis")
            with self.assertRaises(ValueError):
                wdbc.features(Path(folder))

    def test_zscore(self):
        x = wdbc.zscore(wdbc.features())
        self.assertTrue(np.isfinite(x).all())
        np.testing.assert_allclose(x.mean(0), 0, atol=1e-12)
        np.testing.assert_allclose(x.std(0), 1, atol=1e-12)
        for bad in ([[1], [1]], [[1], [np.inf]]):
            with self.assertRaises(ValueError):
                wdbc.zscore(bad)


class SelectionTests(unittest.TestCase):
    def test_invalid_partitions(self):
        for labels, why in [([-1]*9, "all_noise"), ([1]*9, "single_cluster"),
                            (list(range(9)), "fragmented"), ([0, 1, 2]*2 + [3]*3, "fragmented"),
                            ([1, 1, 2, 2]+[-1]*5, "low_coverage")]:
            row = internal(np.arange(9.)[:, None], np.array(labels))
            self.assertEqual(row["reason"], why)
            self.assertTrue(np.isnan(row["objective"]))
        with self.assertRaises(ValueError):
            select(pd.DataFrame([row]))

    def test_metrics_noise(self):
        x = np.array([0, 1, 8, 9, 20])[:, None]
        labels = np.array([0, 0, 1, 1, -1])
        row = internal(x, labels)
        self.assertEqual(row["n_internal"], 4)
        self.assertAlmostEqual(row["objective"], .8 * (1 + row["silhouette"]) - 1)
        for key, metric in [("silhouette", silhouette_score), ("DB", davies_bouldin_score),
                            ("CH", calinski_harabasz_score)]:
            self.assertAlmostEqual(row[key], metric(x[:-1], labels[:-1]))
        score = noise_metrics([1, 1, 2, 2, 2], labels)
        self.assertEqual(score["ACC_strict"], row["coverage"])
        self.assertEqual(row["coverage"], .8)

    def test_tie_break(self):
        t = pd.DataFrame(dict(candidate=[2, 1, 0], objective=[.5, .5-1e-14, .5],
                              coverage=[1., 1., .7], ARI=[1, 0, 0]))
        self.assertEqual(select(t), 1)

    def test_undefined_silhouette_excluded(self):
        with patch("src.search04.silhouette_score", return_value=np.nan):
            row = internal(np.arange(4.)[:, None], np.array([0, 0, 1, 1]))
        self.assertEqual(row["reason"], "undefined")
        self.assertTrue(np.isnan(row["objective"]))

    def test_wdbc_grid_does_not_read_labels(self):
        from threadpoolctl import threadpool_limits
        from src.experiment04 import OUTPUT, paired_merging

        x = wdbc.zscore(wdbc.features())
        with patch.object(wdbc, "target", side_effect=AssertionError("label leakage")), \
                threadpool_limits(limits=1):
            study = search(x)
            fitted = fit_locked(x, study)
        # Ép đối chiếu với kết quả đã lưu, không ghi ngược vào kết quả.
        expected = pd.read_csv(OUTPUT / "predictions.csv")
        reference = pd.read_csv(OUTPUT / "scores.csv").set_index("method")
        self.assertEqual(len(paired_merging(study)), 510)
        for method, model in fitted.items():
            np.testing.assert_array_equal(model.labels_, expected[method])
            self.assertEqual(study.selected[method], reference.loc[method, "candidate"])
            self.assertAlmostEqual(internal(x, model.labels_)["objective"],
                                   reference.loc[method, "objective"])
        locked = study.locked()
        shuffled = np.random.default_rng(2026).permutation(wdbc.target())
        ari = posthoc(study, shuffled).set_index("candidate").ARI
        self.assertEqual(study.locked(), locked)
        self.assertTrue(all(ari[i] != reference.loc[m, "ARI"] for m, i in study.selected.items()))

    def test_runtime_summary_and_public_tables(self):
        from src.experiment04 import OUTPUT, TABLES

        self.assertNotIn("predictions", TABLES)
        raw = pd.read_csv(OUTPUT / "runtime_samples.csv")
        report = pd.read_csv(OUTPUT / "runtime.csv")
        self.assertTrue((raw.groupby("method").size() == 20).all())
        pd.testing.assert_frame_equal(summarize(raw), report, check_exact=False)
        for k in TABLES:
            table = pd.read_csv(OUTPUT / f"{k}.csv")
            self.assertFalse({"sample", "diagnosis", "truth", "id"}.intersection(table))

    def test_grid_size(self):
        grid = grids(wdbc.zscore(wdbc.features()))
        self.assertEqual([len(grid[k]) for k in ("dbscan", "distance", "density")],
                         [222, 510, 102])
        self.assertTrue(all("scale" not in opt for opt in grid["density"]))

    def test_label_permutation_reproducibility_and_refit(self):
        x = np.array([[i, t] for i in (0., 10., 20.) for t in (0., .1, .2, .3)])
        y = np.repeat([0, 1, 2], 4)
        grid = {"dbscan": [{"eps": v, "min_samples": 2} for v in (.11, .4, 30)]}
        a, b = search(x, grid), search(x, grid)
        self.assertEqual(a.selected, b.selected)
        self.assertNotIn("ARI", a.table)
        before = a.table.copy()
        first, second = posthoc(a, y), posthoc(b, np.tile([0, 1, 2], 4))
        self.assertFalse(first.ARI.equals(second.ARI))
        pd.testing.assert_frame_equal(a.table, before)
        self.assertEqual(a.selected, b.selected)
        labels = fit_locked(x, a)["dbscan"].labels_
        self.assertEqual(len(np.unique(labels)), 3)
        np.testing.assert_array_equal(labels, fit_locked(x, b)["dbscan"].labels_)
        a.labels[a.selected["dbscan"]][0] = -1
        with self.assertRaises(RuntimeError):
            fit_locked(x, a)
