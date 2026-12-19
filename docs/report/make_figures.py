"""Vẽ lại các hình vector trong báo cáo từ dữ liệu và bảng của nhóm."""
from pathlib import Path

import numpy as np
import pandas as pd
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from scipy.optimize import linear_sum_assignment
from sklearn.metrics import adjusted_rand_score
from sklearn.metrics.cluster import contingency_matrix

from src.experiment02 import run_experiment

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = Path(__file__).resolve().parent / "figures"
INK, DARK, GRID = "#192d40", "#42576a", "#ccd7de"
BLUE, RED = "#006c78", "#b7410e"
COLORS = [BLUE, RED, "#7151ad", "#1471be", "#a76502", "#a03367",
          "#407425", "#273267", "#cd767c", "#907146", "#565b72"]


def page(name, width, height):
    """Mở một trang PDF đúng kích thước in, dùng phông có đủ dấu tiếng Việt."""
    for folder, fonts in [
        (Path("C:/Windows/Fonts"), ["arial.ttf", "arialbd.ttf"]),
        (Path("/usr/share/fonts/truetype/dejavu"), ["DejaVuSans.ttf", "DejaVuSans-Bold.ttf"]),
    ]:
        if all((folder / f).is_file() for f in fonts):
            for key, f in zip(("Regular", "Bold"), fonts):
                pdfmetrics.registerFont(TTFont(key, str(folder / f)))
            break
    else:
        raise FileNotFoundError("Cần Arial hoặc DejaVu Sans.")
    OUTPUT.mkdir(exist_ok=True)
    c = Canvas(str(OUTPUT / (name + ".pdf")), pagesize=(width, height), invariant=1)
    c.setAuthor("CLASSIX")
    c.setTitle(name)
    return c


def label(c, x, y, s, size=8, bold=False, color=INK, align="center"):
    """Đặt nhãn với điểm neo trên đường cơ sở của chữ."""
    c.setFont("Bold" if bold else "Regular", size)
    c.setFillColor(HexColor(color))
    {"left": c.drawString, "center": c.drawCentredString, "right": c.drawRightString}[align](x, y, s)


def line(c, x, y, u, v, color=GRID, width=.4):
    """Vẽ đoạn thẳng giữa hai điểm tính bằng đơn vị pt."""
    c.setLineWidth(width)
    c.setStrokeColor(HexColor(color))
    c.line(x, y, u, v)


def number(x, k):
    """Định dạng thập phân theo quy ước dùng trong báo cáo."""
    return f"{x:.{k}f}".replace(".", ",")


def shape():
    """Tính lại nhãn TN02 và kiểm tra ARI trước khi vẽ sáu hàng dữ liệu."""
    tables = run_experiment()
    src = ROOT / "results/02_shape_datasets/scores.csv"
    saved = pd.read_csv(src).query("source != 'author'").set_index(["dataset", "method"])
    c = page("shape", 510, 561)
    for j, title in enumerate(["Nhãn thật", "DBSCAN", "Distance", "Density"]):
        label(c, 126 + 109*j, 549, title, 9, True)
    for i, (name, p) in enumerate(tables.predictions.items()):
        y = 500 - 89*i
        X, truth = p["X"], p["truth"]
        line(c, 0, y+43, 510, y+43)
        label(c, 1, y+5, name, 8.4, True, align="left")
        label(c, 1, y-7, f"{len(X)} mẫu", 7.6, color=DARK, align="left")
        label(c, 1, y-18, f"{len(np.unique(truth))} lớp", 7.6, color=DARK, align="left")
        # Một đơn vị x và một đơn vị y chiếm cùng độ dài, kể cả trên Spiral.
        uv = (X-(X.max(0)+X.min(0))/2)*min([94, 69]/np.ptp(X, axis=0))
        _, real = np.unique(truth, return_inverse=True)
        for j, key in enumerate(["truth", "dbscan", "distance", "density"]):
            z = np.asarray(p[key])
            valid = z != -1
            names, ids = np.unique(z[valid], return_inverse=True)
            cross = contingency_matrix(real[valid], ids)
            a, b = linear_sum_assignment(cross, maximize=True)
            unique = np.unique(real[valid])
            palette = {names[k]: COLORS[unique[t]] for t, k in zip(a, b)}
            extra = iter(COLORS[len(set(real)):])
            for item in names:
                if item not in palette:
                    palette[item] = next(extra)
            left = 126 + 109*j
            for (xx, yy), t in zip(uv, z):
                x0, y0 = left+xx, y+3+yy
                if t == -1:
                    for sign in [-1, 1]:
                        line(c, x0-.85, y0-sign*.85, x0+.85, y0+sign*.85, INK, .47)
                else:
                    c.setFillColor(HexColor(palette[t]))
                    c.circle(x0, y0, .76 if len(X)>500 else .94, stroke=0, fill=1)
            if j:
                ari = adjusted_rand_score(truth, z)
                assert abs(ari-saved.loc[(name, key), "ARI"]) < 1e-10
                label(c, left, y-41, f"ARI {number(ari, 3)}", 7.3, color=DARK)
    line(c, 0, 12, 510, 12)
    label(c, 1, 2, "×  Mẫu nhiễu", 7.5, True, align="left")
    label(c, 509, 2, "Trong từng hàng, dùng cùng tọa độ và cùng tỷ lệ hai trục.", 7.5, color=DARK, align="right")
    c.save()


def sweep():
    """Biểu diễn ARI theo hệ số ghép, giữ nguyên toàn bộ 198 cấu hình."""
    df = pd.read_csv(ROOT / "results/03_ablation_study/supplement/scale_sweep.csv")
    assert len(df) == 198 and df.ARI_all_pairs.eq(1).all()
    c = page("scale", 510, 287)
    for i, (name, group) in enumerate(df.groupby("dataset", sort=False)):
        left, bottom = 23+170*(i % 3), 194-85*(i//3)
        label(c, left, bottom+63, name, 8.5, True, align="left")
        for v in [0, .5, 1]:
            y = bottom+v*56
            line(c, left, y, left+139, y)
            label(c, left-4, y-2.5, number(v, 1), 7, color=DARK, align="right")
        for v in [1, 1.5, 2]:
            x = left+139*(v-1)
            if v == 1.5:
                c.setDash(2, 2)
                line(c, x, bottom, x, bottom+56, DARK, .7)
                c.setDash()
            label(c, x, bottom-10, number(v, 1), 7, color=DARK)
        for method, col in [("start", BLUE), ("centroid", RED)]:
            points = group[group.method == method].sort_values("scale")
            coords = [(left+139*(r.scale-1), bottom+56*r.ARI) for r in points.itertuples()]
            for (x, y), (u, v) in zip(coords, coords[1:]):
                line(c, x, y, u, v, col, .85)
            for x, y in coords:
                c.setFillColor(HexColor(col))
                if method == "start":
                    c.circle(x, y, 1.8, stroke=0, fill=1)
                else:
                    c.rect(x-1.55, y-1.55, 3.1, 3.1, stroke=0, fill=1)
    label(c, 2, 276, "ARI theo hệ số ghép", 9.2, True, align="left")
    label(c, 507, 276, "Nét đứt đánh dấu ngưỡng gốc 1,5", 8, color=DARK, align="right")
    c.setFillColor(HexColor(BLUE))
    c.circle(182, 4.5, 2.2, stroke=0, fill=1)
    label(c, 189, 2, "Điểm mở", 8, True, BLUE, "left")
    c.setFillColor(HexColor(RED))
    c.rect(266, 2.6, 4, 4, stroke=0, fill=1)
    label(c, 276, 2, "Trọng tâm", 8, True, RED, "left")
    c.save()


def selection():
    """Ghép ARI đã chấm sau khi khóa với J theo mã cấu hình, không chọn lại."""
    folder = ROOT / "results/04_new_dataset"
    grid = pd.read_csv(folder/"parameter_search.csv")
    scores = pd.read_csv(folder/"posthoc.csv")
    df = grid.merge(scores, on=["method", "candidate"], validate="one_to_one")
    assert len(df) == 834
    c = page("objective", 510, 150)
    for i, (method, name) in enumerate([("dbscan","DBSCAN"), ("distance","Distance"), ("density","Density")]):
        group = df[(df.method == method) & (df.reason == "valid")]
        left = 25+170*i
        label(c, left, 136, name, 9, True, align="left")
        label(c, left+136, 136, f"{len(group)} cấu hình", 7.7, color=DARK, align="right")
        for v in [0, .2, .4, .6, .8]:
            y = 30+115*v
            line(c, left, y, left+136, y)
            label(c, left-3, y-2, number(v,1), 7.2, color=DARK, align="right")
        for v in [-.6, -.3, 0, .3, .6]:
            x = left+(v+.6)*136/1.35
            label(c,x,14,number(v,1),7.2,color=DARK)
        line(c, left, 24, left, 122, DARK)
        for r in group.sort_values("selected").itertuples():
            assert -.6 <= r.objective <= .75 and -.05 <= r.ARI <= .8
            x, y = left+(r.objective+.6)*136/1.35, 30+115*r.ARI
            c.setFillColor(HexColor(RED if r.selected else BLUE))
            if r.selected:
                c.setLineWidth(.85)
                c.setStrokeColor(HexColor("#ffffff"))
                c.rect(x-3.5, y-3.5, 7, 7, stroke=1, fill=1)
            else:
                c.circle(x, y, 1.8, stroke=0, fill=1)
    label(c, 3, 1, "Trục ngang  J     /     Trục dọc  ARI sau khi khóa", 7.7, color=DARK, align="left")
    label(c, 508, 1, "Ô vuông cam  ·  lựa chọn theo J", 7.7, True, RED, "right")
    c.save()


if __name__ == "__main__":
    shape()
    sweep()
    selection()
