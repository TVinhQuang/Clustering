"""Kiểm tra thay đại diện chỉ ở bước ghép Distance."""
import unittest

import numpy as np
from numpy.testing import assert_array_equal, assert_allclose

from src.ablation import merge_all_pairs, representatives


class AblationTests(unittest.TestCase):
    def test_centroids_follow_membership_not_consecutive_rows(self):
        x = np.array([[0., 1], [5, 0], [2, 3], [5, 6], [5, 3]])
        centers = representatives(x, np.array([0, 1, 0, 1, 1]), np.array([0, 1]), "centroid")
        assert_allclose(centers, [[1, 2], [5, 3]])
        starts = representatives(x, np.array([0, 1, 0, 1, 1]), np.array([0, 1]), "start")
        assert_array_equal(starts, [[0, 1], [5, 0]])

    def test_cycle_counts_all_eligible_edges_at_boundary(self):
        points = np.array([[0., 0], [20., 0], [0., 3.], [4., 0]])
        labels, edges = merge_all_pairs(points, 5.0)
        self.assertEqual(edges, {(0, 2), (0, 3), (2, 3)})
        assert_array_equal(labels, [0, 1, 0, 0])

    def test_single_group_is_preserved(self):
        labels, edges = merge_all_pairs(np.array([[1., 0]]), 0)
        self.assertEqual(edges, set())
        assert_array_equal(labels, [0])

    def test_centroid_can_create_edge_outside_start_window(self):
        x = np.array([[0.], [1.], [2.]])
        groups, starts = np.array([0, 0, 1]), np.array([0, 2])
        edges = []
        for kind in ("start", "centroid"):
            _, links = merge_all_pairs(representatives(x, groups, starts, kind), 1.5)
            edges.append(links)
        self.assertEqual(edges, [set(), {(0, 1)}])

    def test_invalid_choice_cannot_silently_fall_back(self):
        with self.assertRaises(ValueError):
            representatives(np.array([[1.]]), np.array([0]), np.array([0]), "unknown")

    def test_both_variants_reassign_using_the_original_starts(self):
        from src.ablation import compare_representatives
        # R = 1, mỗi nhóm ngoài cùng có hai điểm.
        # Điểm 2,2 gần điểm mở 4 hơn 0 nhưng gần trọng tâm 0,5 hơn 4,5.
        x = np.array([[0.], [1.], [2.2], [4.], [5.]])
        result = compare_representatives(x, dict(
            radius=1/1.56, extent="median_norm", pc1_sign="first_nonpositive",
            method="distance", scale=1, min_pts=2, outliers="reassign"))
        for branch in (result.start, result.centroid):
            assert_array_equal(branch.labels, [0, 0, 1, 1, 1])
            self.assertEqual(branch.reassigned, 1)
            self.assertEqual(len(branch.edges), 0)

    def test_all_small_groups_stay_noise(self):
        from src.ablation import compare_representatives
        opts = dict(radius=0.1, method="distance", min_pts=3, outliers="reassign",
                    pc1_sign="first_nonpositive", extent="median_norm", scale=1.5)
        result = compare_representatives([[0], [5]], opts)
        for branch in (result.start, result.centroid):
            self.assertEqual(branch.reassigned, 0)
            assert_array_equal(branch.labels, [-1, -1])
        with self.assertRaises(ValueError):
            compare_representatives([[0], [5]], dict(opts, method="density"))


class Experiment03Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from src.experiment03 import run_experiment
        cls.result = run_experiment()

    def test_controls_reproduce_all_nine_original_runs(self):
        from src.data import ROOT
        import pandas as pd
        old = pd.concat([pd.read_csv(ROOT / "results" / sub / "scores.csv")
                         for sub in ("01_real_datasets", "02_shape_datasets")])
        reference = old.query("method=='distance' and source=='group'").set_index("dataset")
        current = self.result.scores.query("method=='start'").set_index("dataset")
        self.assertEqual(len(current), 9)
        cols = ["clusters", "groups", "ACC", "NMI", "ARI", "AMI", "FMI", "VM"]
        assert_allclose(current.loc[reference.index, cols], reference[cols], atol=1e-10)
        self.assertTrue((self.result.comparison.ARI_vs_original == 1).all())

    def test_all_changed_edges_have_a_valid_threshold_crossing(self):
        edges = self.result.edges
        self.assertGreater(len(edges), 0)
        self.assertTrue((edges.i < edges.j).all())
        self.assertFalse(edges.duplicated(["dataset", "i", "j"]).any())
        self.assertTrue(((edges.start_distance <= edges.limit) !=
                         (edges.centroid_distance <= edges.limit)).all())
        for row in self.result.comparison.itertuples():
            self.assertEqual(row.pairs, row.groups * (row.groups - 1) // 2)
            self.assertEqual(row.edges_start + row.added - row.removed, row.edges_centroid)
            self.assertAlmostEqual(row.delta_ARI, row.ARI_centroid - row.ARI_start)

    def test_flame_bridge_is_tested_with_everything_else_fixed(self):
        r = self.result
        row = r.edges.query("dataset=='Flame' and i==37 and j==43").iloc[0]
        self.assertEqual(row.change, "added")
        self.assertEqual(row.clusters_if_reverted, 2)
        self.assertGreater(row.ARI_if_reverted, 0.5)
        labels = r.assignments.query("dataset=='Flame'")
        self.assertEqual(labels.centroid.nunique(), 1)
        self.assertEqual(labels.start.nunique(), 2)

    def test_tracking_has_deltas_and_no_invented_paper_comparison(self):
        from src import tracking
        r = self.result
        values = tracking.scalar_values(r)
        self.assertAlmostEqual(values["Flame/ablation/delta_ARI"], -0.869513387546)
        self.assertEqual(values["Flame/centroid_group/clusters"], 1)
        self.assertFalse(any("_paper/" in k for k in values))
        self.assertIsNone(tracking.log_results(r, mode="disabled"))

    def test_saved_reports_match_calculations(self):
        import tempfile
        from pathlib import Path
        import pandas as pd
        from src.data import ROOT
        scratch = ROOT / ".tmp"
        scratch.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=scratch) as work:
            self.result.save(work)
            for key in ("scores", "comparison", "edges", "assignments"):
                actual = pd.read_csv(Path(work) / (key + ".csv"))
                pd.testing.assert_frame_equal(actual, getattr(self.result, key),
                                              check_dtype=False, check_exact=False)

    def test_flame_plot_selects_both_individually_decisive_added_edges(self):
        from src.plots03 import flame_edges
        frame = flame_edges(self.result)
        self.assertEqual(set(zip(frame.i, frame.j)), {(34, 37), (37, 43)})
        self.assertTrue((frame.clusters_if_reverted == 2).all())

    def test_palette_distinguishes_surplus_compound_clusters(self):
        from src.plots import palette
        labels = self.result.assignments.query("dataset=='Compound'")
        colors = palette(labels.truth.to_numpy(), labels.centroid.to_numpy())
        self.assertEqual(len(set(colors.values())), 9)
