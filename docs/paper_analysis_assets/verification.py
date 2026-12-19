"""Tính lại các ví dụ trong Phần A từ dữ liệu và mã nguồn của nhóm.

Chạy từ thư mục gốc sau khi cài các gói trong requirements.txt bằng lệnh
    python -B -m docs.paper_analysis_assets.verification

Số hình và bảng theo bản CLASSIX_Paper_Analysis.pdf. Chương trình chỉ in kết quả
để tiện đối chiếu, không ghi đè các bảng trong thư mục results.
"""

from pathlib import Path

import numpy as np
import pandas as pd
from scipy.integrate import quad
from scipy.special import betainc, gammainc, ndtr
from sklearn.metrics import adjusted_rand_score as ari

from src.aggregation import aggregate
from src.classix import CLASSIX
from src.config01 import parameters as real_parameters
from src.config02 import SETTINGS, parameters
from src.config03 import DATASETS, load_ablation_case
from src.data import load_real
from src.ablation import merge_all_pairs
from src.merging import group_centroids, intersection_fraction
from src.preprocessing import prepare_data
from src.shape import features, load_shape


def check_iris():
    x, _ = load_real("Iris")
    fit = CLASSIX(**real_parameters("Iris", "density")).fit(x)
    path = fit.group_path(0, 1)
    assert path == [0, 3, 1]
    assert fit.start_indices_[path].tolist() == [22, 47, 13]
    assert fit.group_sizes_[path].tolist() == [3, 12, 5]
    assert not fit.group_path(2, 4) and (2, 4) in fit.reassignment_edges_
    assert fit.labels_[fit.start_indices_[2]] == fit.labels_[fit.start_indices_[4]]
    print("Iris · Nhóm 0 nối với nhóm 1 theo đường", path)
    print("Nhóm 2 và 4 chỉ có cùng nhãn sau khi gán lại.")


def check_flame():
    print("\nHai đoạn thẳng · Tỷ lệ phần giao theo (A12) và theo bản arXiv v2")
    print(intersection_fraction(1, 1, 1), betainc(1.5, 0.5, 0.75))
    x, y = load_shape("Flame")
    opts = parameters("Flame", "density")
    m = CLASSIX(**opts).fit(x)
    u = CLASSIX(**dict(opts, density_rule="union")).fit(x)
    np.testing.assert_array_equal(m.group_labels_, u.group_labels_)
    centers = x[m.start_indices_[[4, 9]]]
    a, b = [set(np.flatnonzero(np.linalg.norm(x-z, axis=1) <= m.radius_).tolist())
            for z in centers]
    assert a == {201, 202} and b == {202, 203, 210, 211, 212}
    dist = np.linalg.norm(centers[0]-centers[1])
    f = intersection_fraction(dist, m.radius_, x.shape[1])
    low, high = f * min(len(a), len(b)), f * (len(a)+len(b))/2
    assert low <= len(a & b) < high
    assert (4, 9) in m.merge_edges_ and u.merged_labels_[4] != u.merged_labels_[9]
    print("\nHình 3 · Các điểm quanh hai tâm trên Flame")
    print("Nhóm 4", sorted(a), "  Nhóm 9", sorted(b))
    print(f"R = {m.radius_:.6f}, D = {dist:.6f}, f = {f:.6f}")
    print(f"Có {len(a & b)} điểm chung. Ngưỡng min_ball là {low:.4f}, ngưỡng union là {high:.4f}.")
    for fitted in (m, u):
        print(f"{fitted.density_rule} cho {fitted.n_clusters_} cụm, ARI = {ari(y, fitted.labels_):.6f}")


def check_gaussian():
    print("\nBảng 3 · Trong số các điểm qua bước lọc, bao nhiêu điểm nằm trong quả cầu?")
    c, s = 0.6, 0.3
    for radius in (0.5, 1.0):
        p1 = ndtr(c+radius) - ndtr(c-radius)
        row = []
        for d in (2, 5, 10):
            def integrand(t):
                q = max(0.0, radius**2 - (t-c)**2) / (2 * s**2)
                return np.exp(-t*t/2) * gammainc((d-1)/2, q) / np.sqrt(2*np.pi)
            p2 = quad(integrand, c-radius, c+radius)[0]
            row.append(round(float(100 * p2/p1), 2))
        print(f"R = {radius:.1f}  " + "   ".join(f"{d} chiều {value:.2f}%" for d, value in zip((2, 5, 10), row)))


def check_filter():
    print("\nBảng 6 · Số lần tính khoảng cách khi gom điểm")
    print(f"{'Dữ liệu':<15}{'Duyệt hết':>11}{'Dừng sớm':>12}{'Mức giảm':>12}")
    for name in DATASETS:
        x, _, opts, _ = load_ablation_case(name)
        data = prepare_data(x, extent=opts["extent"], pc1_sign=opts["pc1_sign"])
        radius = opts["radius"] * data.mext
        fast = aggregate(data, radius)
        # Giữ nguyên thứ tự và bán kính. Chỉ bỏ điều kiện dừng sớm.
        labels = np.full(len(x), -1)
        pairs, group = 0, 0
        for i, point in enumerate(data.points):
            if labels[i] != -1:
                continue
            labels[i] = group
            remaining = np.flatnonzero(labels == -1)
            pairs += len(remaining)
            dist = np.linalg.norm(data.points[remaining] - point, axis=1)
            labels[remaining[dist <= radius]] = group
            group += 1
        np.testing.assert_array_equal(labels, fast.labels)
        sizes = np.bincount(labels)
        previous = np.cumsum(sizes) - sizes
        assert int(np.sum(len(x) - 1 - previous)) == pairs
        print(f"{name:<15}{pairs:>11}{fast.distance_count:>12}{1 - fast.distance_count / pairs:>12.2%}")


def check_sign():
    # Đặt C ở hàng đầu để hai cách chọn dấu cho hai chiều duyệt khác nhau.
    x = [[2.0], [1.0], [0.0]]
    a, b = [CLASSIX(radius=1, method="distance", scale=1.5, min_pts=1, pc1_sign=sign)
            .fit_predict(x) for sign in ("largest_loading", "first_nonpositive")]
    assert ari(a, b) == -0.5
    print("\nHình 4 · Đọc nhãn theo thứ tự C, B, A")
    print("Xét A trước", a, "  Xét C trước", b, "  ARI giữa hai cách chia", ari(a, b))


def check_shape():
    print("\nBảng 8 · ARI trên dữ liệu Shape")
    print(f"{'Dữ liệu':<14}{'Gốc/min_ball':>14}{'Gốc/union':>12}{'Z/min_ball':>13}{'Z/union':>11}")
    for name in SETTINGS:
        x, y = load_shape(name)
        z = features(x, "dbscan")  # Chuẩn hóa cột với độ lệch chuẩn mẫu.
        opts = parameters(name, "density")
        row = []
        for xi in (x, z):
            for rule in ("min_ball", "union"):
                model = CLASSIX(**dict(opts, density_rule=rule))
                row.append(round(ari(y, model.fit_predict(xi)), 4))
        print(f"{name:<14}{row[0]:>14.4f}{row[1]:>12.4f}{row[2]:>13.4f}{row[3]:>11.4f}")


def check_edges():
    print("\nTN03 · Khi dùng trọng tâm thay điểm khởi đầu, những cạnh nào thay đổi?")
    for name in ("Flame", "Spiral"):
        x, _, opts, _ = load_ablation_case(name)
        start = CLASSIX(**opts).fit(x)
        centroid = CLASSIX(**dict(opts, representative="centroid")).fit(x)
        np.testing.assert_array_equal(start.group_labels_, centroid.group_labels_)
        data = prepare_data(x, extent=opts["extent"], pc1_sign=opts["pc1_sign"])
        groups = aggregate(data, start.radius_)
        centers = data.points[groups.starts]
        means = group_centroids(data.points, groups.labels, len(centers))
        limit = opts["scale"] * start.radius_
        _, old = merge_all_pairs(centers, limit)
        _, new = merge_all_pairs(means, limit)
        added = new - old
        removed = old - new
        before, after = start.merged_labels_, centroid.merged_labels_
        across_before = sum(before[i] != before[j] for i, j in added)
        across_after = sum(after[i] != after[j] for i, j in removed)
        print(name, len(old), "→", len(new), "cạnh")
        print(f"  Có {int(across_before)}/{len(added)} cạnh mới nối các thành phần từng tách rời.")
        print(f"  Trong {len(removed)} cạnh bị mất, {int(across_after)} cạnh có hai đầu nay thuộc hai thành phần khác nhau.")
        if name == "Flame":
            assert (across_before, len(added)) == (4, 21)
        else:
            assert (across_after, len(removed)) == (3, 3)


def check_compound():
    x, y = load_shape("Compound")
    opts = parameters("Compound", "density")
    m = CLASSIX(**opts).fit(x)
    keep = CLASSIX(**dict(opts, outliers="noise")).fit(x)
    np.testing.assert_array_equal(m.group_labels_, keep.group_labels_)
    np.testing.assert_array_equal(m.merged_labels_, keep.merged_labels_)
    before = m.merged_labels_[m.group_labels_]
    first, second = y == 1, y == 2
    # Đếm trên cả bộ dữ liệu để biết mỗi điểm lớp 1 có đứng riêng hay đã ghép với lớp khác.
    assert first.sum() == 50 and second.sum() == 92
    assert np.all(np.bincount(before)[before[first]] == 1)
    assert np.all(keep.labels_[first] == -1)
    target = np.unique(m.labels_[second])
    assert len(target) == 1 and target[0] >= 0
    assert np.sum(m.labels_[first] == target[0]) == 47
    print("\nBảng 9 · Hai lớp đầu trên Compound có bị trộn từ bước ghép không?")
    print(f"Trước khi lọc, {first.sum()} điểm lớp 1 nằm trong {len(set(before[first]))} thành phần riêng.")
    print(f"Sau khi gán lại, {np.sum(m.labels_[first] == target[0])} điểm lớp 1 ở cùng cụm với {second.sum()} điểm lớp 2.")
    for fitted in (keep, m):
        policy = "Giữ nhãn nhiễu" if fitted.outliers == "noise" else "Gán lại"
        print(f"{policy}, ARI = {ari(y, fitted.labels_):.6f}")
        print(pd.crosstab(y, fitted.labels_, rownames=["lớp"], colnames=["nhãn"]))


def check_saved_tables():
    folders = (Path("results/01_real_datasets"), Path("results/02_shape_datasets"))
    comparisons = pd.concat([pd.read_csv(folder/"comparison.csv") for folder in folders])
    diagnostics = pd.concat([pd.read_csv(folder/"diagnostics.csv") for folder in folders])
    assert len(comparisons) == 108 and comparisons["same_at_2dp"].all()
    np.testing.assert_array_equal(comparisons.measured.round(2), comparisons.paper)
    assert len(diagnostics) == 18 and (diagnostics.ARI_vs_author == 1).all()
    print(f"\nTN01 và TN02 · Cả {len(comparisons)} giá trị đều khớp khi làm tròn đến hai chữ số thập phân.")
    print(f"Cả {len(diagnostics)} cấu hình CLASSIX đều cho cùng cách chia cụm với bản tham khảo.")


if __name__ == "__main__":
    check_iris()
    check_flame()
    check_gaussian()
    check_filter()
    check_sign()
    check_shape()
    check_edges()
    check_compound()
    check_saved_tables()
