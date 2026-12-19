"""Tái tạo các hàng LaTeX của báo cáo từ bản kết quả đã nghiệm thu, không fit lại."""
import csv
import json
import math
from pathlib import Path
from statistics import mean, stdev

OUT = Path(__file__).resolve().parent
RESULTS = OUT.parents[1] / "results"
TITLES = {"dbscan": "DBSCAN", "distance": "Distance", "density": "Density"}
METRICS = ("ARI", "AMI", "FMI", "VM")


def rows(path):
    """Đọc bảng CSV giữ nguyên thứ tự hàng của lần chạy gốc."""
    with path.open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def fmt(x, digits=4):
    """Định dạng số với dấu phẩy thập phân để đặt trong ô văn bản."""
    return f"{float(x):.{digits}f}".replace(".", ",")


def bold(value, best):
    """Đánh dấu các giá trị tốt nhất theo điểm chưa làm tròn."""
    return r"\textbf{" + value + "}" if best else value


def write(name, lines):
    """Xuất hàng của môi trường tabular, để tiêu đề và chú thích ở tệp chính."""
    (OUT / (name + "_body.tex")).write_text("\n".join(lines)+"\n", encoding="utf8")


def row(values):
    """Ghép các giá trị thành một hàng LaTeX."""
    return " & ".join(map(str, values)) + r" \\"


def reproduction():
    """Kiểm tra và lập bảng cho 9 bộ, 3 phương pháp và 4 độ đo được công bố."""
    params, ari, full = [], [], []
    for trial in ["01_real_datasets", "02_shape_datasets"]:
        folder = RESULTS / trial
        cfg = json.loads((folder / "config.json").read_bytes())
        raw = rows(folder/"comparison.csv")
        index = {(r["dataset"], r["method"], r["metric"]): r for r in raw}
        assert len(index) == len(raw) == len(cfg["datasets"])*12
        if params:
            for lines in (params, ari, full):
                lines.append(r"\midrule")
        for name, dataset in cfg["datasets"].items():
            settings = cfg["models"][name]
            db = settings["dbscan"]
            pair = [fmt(db["eps"], 3)+" / "+str(db["min_samples"])]
            for key in ["distance", "density"]:
                p = settings[key]
                pair.append(fmt(p["radius"], 3)+" / "+str(p["min_pts"]))
            params.append(row([name, dataset["samples"], *pair]))
            cells = [index[name, key, "ARI"] for key in TITLES]
            best = max(float(cell["measured"]) for cell in cells)
            ari.append(row([name, *[fmt(cell["paper"], 2) for cell in cells]]))
            ari.append(row(["", *[bold(fmt(c["measured"], 5), float(c["measured"]) == best)
                                  for c in cells]]))
            if name not in ("Seeds","Spiral"):
                ari.append(r"\addlinespace[2pt]")
            for k, method in TITLES.items():
                line = [name if k == "dbscan" else "", method]
                for metric in METRICS:
                    d = index[name, k, metric]
                    v, v0, err = map(float, [d["measured"], d["paper"], d["relative_error_pct"]])
                    assert round(v, 2) == v0
                    assert math.isclose(100*abs(v-v0)/abs(v0), err, abs_tol=2e-9)
                    line.extend([fmt(v0, 2), fmt(v, 5), fmt(err, 3)])
                full.append(row(line))
            if name not in ("Seeds", "Spiral"):
                full.append(r"\addlinespace[3pt]")
    write("parameters", params)
    write("reproduction", ari)
    write("comparison", full)


def other():
    """Kiểm tra và xuất bảng thay đại diện cùng kết quả mười lần chia."""
    a = rows(RESULTS/"03_ablation_study/comparison.csv")
    assert len(a) == 9 and sum(int(r["pairs"]) for r in a) == 83020
    lines = [row([r["dataset"], r["added"]+" / "+r["removed"],
                  r["clusters_start"]+r" $\to$ "+r["clusters_centroid"],
                  fmt(r["ARI_start"], 5), fmt(r["ARI_centroid"], 5)]) for r in a]
    lines += [r"\midrule",row(["Trung bình", "", "",
                               *[fmt(mean(float(r[k]) for r in a), 5)
                                 for k in ("ARI_start", "ARI_centroid")]])]
    write("ablation", lines)
    folder = RESULTS / "04_new_dataset" / "stability"
    raw = rows(folder/"detail.csv")
    tests = {(int(r["seed"]), r["method"]):r for r in raw if r["split"] == "test_20pct"}
    assert len(tests) == 20 and all(r["status"] == "ok" for r in raw)
    lines = []
    for seed in range(2026,2036):
        line = [seed]
        for key in ("distance", "density_union"):
            r = tests[seed,key]
            line.extend([fmt(r["radius"], 3), r["min_pts"], r["eligible"],
                         " / ".join(map(str, json.loads(r["cluster_sizes"]))), fmt(r["ARI"], 6)])
        lines.append(row(line))
    write("splits", lines)
    summaries = []
    for metric in ("ACC","NMI","ARI","AMI","FMI","VM"):
        line = [metric]
        for key in ("distance", "density_union"):
            values = [float(r[metric]) for (s,k),r in tests.items() if k == key]
            line.extend([fmt(mean(values)),fmt(stdev(values))])
        summaries.append(row(line))
    write("summary", summaries)


if __name__ == "__main__":
    reproduction()
    other()
