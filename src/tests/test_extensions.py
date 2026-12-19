"""Kiểm tra khớp giao thức nhóm và tính độc lập với kết quả đã khóa."""
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from src import extension03, extension04, wdbc
from src.experiment03 import OUTPUT as REF03
from src.experiment04 import OUTPUT as REF04


class SweepTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with threadpool_limits(limits=1):
            cls.result = extension03.run()

    def test_same_fixed_graph_and_scores(self):
        t = self.result.tables["scale_sweep"]
        self.assertEqual(len(t), 198)
        self.assertEqual(len(t.drop_duplicates(["dataset", "method", "scale"])), 198)
        fixed = t[t.scale == 1.5]
        keys = ["dataset", "method"]
        ref = pd.read_csv(REF03 / "scores.csv").set_index(keys).sort_index()
        got = fixed.set_index(keys).sort_index()
        for key in ("groups", "clusters", "edges", "ARI", "AMI", "ACC", "FMI", "VM", "NMI"):
            np.testing.assert_allclose(got[key], ref[key], atol=1e-12)

    def test_invariant_and_edge_identity(self):
        t = self.result.tables["scale_sweep"]
        self.assertTrue((t.query("scale == 1 and method == 'start'").edges == 0).all())
        self.assertTrue((t.groupby("dataset")["groups"].nunique() == 1).all())
        self.assertTrue((t.spanning_edges <= t.edges).all())
        self.assertTrue((t.ARI_all_pairs == 1).all())
        self.assertEqual(len(self.result.tables["outlier_policy"]), 18)
        self.assertEqual(len(self.result.tables["representatives"]), 9)


class TransferTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.frame = wdbc.features()
        cls.x = wdbc.zscore(cls.frame)
        with threadpool_limits(limits=1):
            with patch.object(wdbc, "target", side_effect=AssertionError("y chưa được mở")):
                cls.plan = extension04.plan(cls.x)
            cls.result = extension04.finish(cls.frame, cls.x, cls.plan, wdbc.target())

    def test_selection_is_internal_only(self):
        t = self.plan.grid
        self.assertEqual(len(t), 228)
        self.assertFalse({"ARI", "AMI", "ACC", "NMI", "VM", "FMI"} & set(t))
        self.assertEqual(self.plan.selected, extension04.choose(t.assign(ARI=-t.silhouette)))
        self.assertFalse(any("oracle" in s for s in self.plan.selected))
        self.assertEqual(self.plan.selected["dbscan"][1], "relaxed")

    def test_no_valid_configuration_is_explicit(self):
        t = self.plan.grid.copy()
        t["clusters"] = 1
        self.assertTrue(all(c is None and rule == "unavailable"
                            for c, rule in extension04.choose(t).values()))

    def test_holdout_scaling_and_membership(self):
        train, test = extension04.split(wdbc.target())
        self.assertEqual((len(train), len(test)), (455, 114))
        self.assertFalse(set(train) & set(test))
        x = self.frame.to_numpy().copy()
        a, b = extension04.scale_split(x, train, test)
        x[test] *= 100
        changed, _ = extension04.scale_split(x, train, test)
        np.testing.assert_array_equal(a, changed)
        np.testing.assert_allclose(a.mean(0), 0, atol=1e-12)
        np.testing.assert_allclose(b, (self.frame.to_numpy()[test]-self.frame.to_numpy()[train].mean(0))
                                   / self.frame.to_numpy()[train].std(0))
        self.assertEqual(len(self.result.tables["generalization"]), 4)

    def test_separate_main_oracle_and_ablation(self):
        t = self.result.tables
        self.assertEqual(len(t["oracle"]), 4)
        self.assertEqual(len(t["scores"]), 6)
        self.assertEqual(len(t["grid_posthoc"]), 228)
        self.assertEqual(len(t["overlap"]), 2)
        self.assertEqual(len(pd.read_csv(REF04 / "scores.csv")), 3)
        self.assertNotIn("oracle", set(t["scores"].selection))
        for s in t["oracle"].itertuples():
            g = t["grid_posthoc"].query("method == @s.method and clusters >= 2")
            self.assertAlmostEqual(s.ARI, g.ARI.max())

    def test_predict_does_not_see_test_labels(self):
        train, test = extension04.split(wdbc.target())
        with threadpool_limits(limits=1):
            a = extension04.holdout(self.frame.to_numpy(), train, test)
        for name in ("distance", "density_union"):
            self.assertEqual(len(a[name][1]), len(train))
            self.assertEqual(len(a[name][2]), len(test))
