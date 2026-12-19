"""Đối chiếu bản tích hợp với dữ liệu và kết quả TN03–04 tại c27abaa."""

from hashlib import sha256
import json
import unittest

import numpy as np
import pandas as pd

from src import wdbc
from src.data import REAL, ROOT


TN03 = ROOT / "results/03_ablation_study/supplement"
TN04 = ROOT / "results/04_new_dataset/supplement"


def compare_tables(folder, original, current, keys, columns, rows):
    """So theo cấu hình, cho phép khác thứ tự dòng và độ chính xác khi lưu CSV."""
    ref = pd.read_csv(folder / "original" / original).rename(columns={"representative": "method"})
    got = pd.read_csv(folder / current)
    ref = ref.set_index(keys).sort_index()
    got = got.set_index(keys).sort_index()
    if not ref.index.is_unique or not got.index.is_unique:
        raise AssertionError(f"Trùng cấu hình trong {original} hoặc {current}")
    if len(ref) != rows:
        raise AssertionError(f"{original} cần {rows} hàng, nhận {len(ref)}")
    pd.testing.assert_frame_equal(got[columns], ref[columns], check_exact=False,
                                  rtol=1e-10, atol=1e-12)
    return got.reset_index()


class BreastCancerInputTests(unittest.TestCase):
    def test_shape_classes_and_zscore(self):
        original = pd.read_csv(REAL / "BreastCancer.csv")
        x = wdbc.features()
        self.assertEqual(x.shape, (569, 30))
        np.testing.assert_array_equal(x.to_numpy(), original.drop(columns="target").to_numpy())
        # Bản gộp xếp benign trước, tệp nhãn WDBC dùng M=0 và B=1.
        y = original.target.map({"malignant": 0, "benign": 1})
        np.testing.assert_array_equal(y, wdbc.target())
        self.assertEqual(np.bincount(y).tolist(), [212, 357])
        z = wdbc.zscore(x)
        np.testing.assert_allclose(z.mean(axis=0), 0, atol=1e-12)
        np.testing.assert_allclose(z.std(axis=0), 1)

    def test_original_sha256_and_split_inputs(self):
        config = json.loads((TN04 / "original/config.json").read_bytes())
        digest = sha256((REAL / "BreastCancer.csv").read_bytes()).hexdigest()
        self.assertEqual(digest, config["sha256"]["BreastCancer"])
        for name in ("WDBC.csv", "WDBC_labels.csv"):
            self.assertEqual(sha256((REAL / name).read_bytes()).hexdigest(), wdbc.HASHES[name])


class Experiment03Tests(unittest.TestCase):
    def test_ablation_invariants_and_scale_one_behavior(self):
        sweep = compare_tables(
            TN03, "scale_sweep.csv", "scale_sweep.csv", ["dataset", "method", "scale"],
            ["clusters", "spanning_edges", "ARI", "AMI", "ACC", "FMI", "VM", "pairs_merging"], 198,
        )
        at_one = sweep.query("scale == 1.0").pivot(
            index="dataset", columns="method", values="spanning_edges")
        self.assertEqual(len(at_one), 9)
        self.assertTrue((at_one.start == 0).all())
        self.assertTrue((at_one.centroid > 0).all())
        flame = sweep.query("dataset == 'Flame' and scale == 1.5").set_index("method")
        self.assertAlmostEqual(flame.loc["start", "ARI"], 0.869513387546)
        self.assertEqual(flame.loc["centroid", "ARI"], 0)


class Experiment04Tests(unittest.TestCase):
    def test_unsupervised_selection_and_generalization(self):
        metrics = ["ACC", "NMI", "ARI", "AMI", "FMI", "VM"]
        grid = compare_tables(
            TN04, "grid_search.csv", "grid_posthoc.csv",
            ["method", "param_primary", "param_secondary"],
            ["clusters", "silhouette", "noise", "noise_ratio", "coverage", *metrics], 228,
        )
        self.assertTrue((grid.clusters >= 0).all())
        scores = pd.read_csv(TN04 / "scores.csv").set_index("method")
        self.assertGreater(scores.loc["distance", "ARI"], scores.loc["kmeans", "ARI"])
        self.assertEqual(scores.loc["distance", "coverage"], 1)
        self.assertAlmostEqual(scores.loc["density_union", "ARI"],
                               scores.loc["density_min_ball", "ARI"], places=12)
        overlap = pd.read_csv(TN04 / "overlap.csv").set_index("method")
        self.assertLess(overlap.loc["density_union", "max_f"], 0.01)
        split = compare_tables(
            TN04, "generalization.csv", "generalization.csv", ["method", "split"],
            ["radius", "min_pts", "samples", "clusters", *metrics], 4,
        )
        self.assertTrue((split.clusters == 2).all())
        self.assertTrue((split.ARI > 0.55).all())
