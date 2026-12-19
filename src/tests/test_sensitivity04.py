"""Hậu nghiệm TN04. Kiểm tra luật chọn trước khi so điểm với nhãn."""
from unittest import TestCase
from unittest.mock import patch

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from src import sensitivity04 as tau, wdbc
from src.experiment04 import OUTPUT


def row(candidate, smallest, covered=80, score=.45, reason="valid"):
    return dict(candidate=candidate, method="dbscan", smallest=smallest,
                n_internal=covered, coverage=covered/100, clusters=2,
                objective=score, reason=reason)


class ThresholdTests(TestCase):
    def test_inclusive_on_covered_not_all_samples(self):
        t = pd.DataFrame([row(0, 3, score=.6), row(1, 4)])
        locks = tau.choose(t)
        self.assertEqual(locks.eligible.tolist(), [2, 2, 1, 0])
        self.assertEqual(locks.candidate.iloc[:3].tolist(), [0, 0, 1])
        self.assertTrue(pd.isna(locks.candidate.iloc[-1]))

    def test_rejected_rows_cannot_reenter(self):
        t = pd.DataFrame([row(1, 0, 0, np.nan, "all_noise"),
                          row(2, 40, reason="single_cluster"),
                          row(3, 12, reason="fragmented"),
                          row(4, 9, 30, reason="low_coverage"),
                          row(5, 12, score=np.nan, reason="undefined")])
        locks = tau.choose(t)
        self.assertTrue(locks.candidate.isna().all())
        self.assertTrue((locks.eligible == 0).all())

    def test_ties_and_external_fields(self):
        t = pd.DataFrame([row(3, 20), row(2, 20, score=.45-1e-14), row(1, 20, 70)])
        a = tau.choose(t)
        self.assertEqual(a.candidate.tolist(), [2]*4)
        b = tau.choose(t.assign(ARI=[1., 0., 1.], truth=[0, 1, 2], selected=[True, False, True]))
        pd.testing.assert_frame_equal(a, b)

    def test_no_relaxation_and_no_label_access(self):
        with patch.object(wdbc, "target", side_effect=AssertionError("đọc nhãn trước khóa")):
            table = tau.read_grid()
            self.assertEqual(len(table), 834)
            self.assertFalse({"ARI", "NMI", "selected", "truth"}.intersection(table))
            locks = tau.choose(table)
            tau.settings(table, locks)
        self.assertEqual(len(locks), 12)
        for _, part in locks.groupby("method"):
            self.assertTrue(part.eligible.is_monotonic_decreasing)
        empty = locks[(locks.method == "dbscan") & (locks.tau == .1)].iloc[0]
        self.assertTrue(pd.isna(empty.candidate))
        self.assertEqual(empty.eligible, 0)

    def test_refit_metrics_and_baseline(self):
        table = tau.read_grid()
        locks = tau.choose(table)
        params = tau.settings(table, locks)
        x = wdbc.zscore(wdbc.features())
        y = wdbc.target()
        with threadpool_limits(limits=1):
            scores = tau.score_locked(x, params, y)
            shuffled = tau.score_locked(x, params, np.random.default_rng(42).permutation(y))
        self.assertEqual(len(scores), 12)
        missing = scores.candidate.isna()
        self.assertTrue(scores.loc[missing, ["ARI", "coverage", "silhouette"]].isna().all().all())
        self.assertTrue(scores.loc[~missing, "matches_grid"].all())
        pd.testing.assert_series_equal(scores.candidate, shuffled.candidate)
        self.assertFalse(scores.ARI.equals(shuffled.ARI))
        base = pd.read_csv(OUTPUT / "scores.csv").set_index("method")
        for s in scores[~missing].itertuples():
            if s.tau == 0:
                for key in ("candidate", "ACC", "ACC_strict", "ARI", "NMI", "silhouette", "coverage"):
                    self.assertAlmostEqual(getattr(s, key), base.loc[s.method, key])
            self.assertGreaterEqual(s.smallest / s.n_internal, s.tau)
        # Bảng hậu nghiệm gốc chỉ làm đối chứng sau khi chọn.
        ref = pd.read_csv(OUTPUT / "posthoc.csv").set_index("candidate")
        for s in scores[~missing].itertuples():
            self.assertAlmostEqual(s.ARI, ref.loc[s.candidate, "ARI"])

    def test_choices_against_independent_csv_filter(self):
        # Tái dựng cả điều kiện gốc từ số đếm, không dùng reason, objective hay select.
        import csv
        import math

        with (OUTPUT / "parameter_search.csv").open(encoding="utf-8", newline="") as stream:
            rows = list(csv.DictReader(stream))
        for item in tau.choose(tau.read_grid()).itertuples():
            ranks = []
            for r in rows:
                if r["method"] != item.method:
                    continue
                n, k = int(r["n_internal"]), int(r["clusters"])
                c = n / (n + int(r["noise"]))
                if not (c >= .5 and 2 <= k < n and k <= math.isqrt(n)):
                    continue
                if int(r["smallest"])/n < item.tau or not r["silhouette"]:
                    continue
                score = c * (float(r["silhouette"])+1)-1
                ranks.append((round(score, 12), c, -int(r["candidate"])))
            self.assertEqual(len(ranks), item.eligible)
            if ranks:
                self.assertEqual(-max(ranks)[2], item.candidate)
            else:
                self.assertTrue(pd.isna(item.candidate))

    def test_boundary_probe_uses_original_eps(self):
        t = tau.read_grid()
        with threadpool_limits(limits=1):
            diagnostics = tau.boundaries(wdbc.zscore(wdbc.features()), t)
        for s in diagnostics.itertuples():
            self.assertEqual(s.eps, t.set_index("candidate").loc[s.candidate, "eps"])
            self.assertEqual(s.pdist, s.eps)
            self.assertLessEqual(s.changed_pairs, 1)
        self.assertEqual(len(diagnostics), 9)
