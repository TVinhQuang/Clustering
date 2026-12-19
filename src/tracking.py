"""Theo dõi thí nghiệm theo yêu cầu, mặc định không dùng mạng."""

import json
import os
from pathlib import Path
from importlib.metadata import version

import pandas as pd

from .outputs import result_dir


def _settings(wandb):
    """Tạo cấu hình SDK tắt mã, nhật ký console và thông tin máy cho mọi run."""
    return wandb.Settings(
        disable_git=True, disable_code=True, save_code=False, console="off",
        x_disable_meta=True, x_disable_stats=True, x_disable_machine_info=True,
        host="classix", program="benchmark", disable_job_creation=True,
    )


def scalar_values(result) -> dict:
    """Trả chỉ số dạng số theo dữ liệu, phương pháp và nguồn để đối chiếu CSV."""
    values = {}
    for row in result.scores.to_dict("records"):
        prefix = f"{row.pop('dataset')}/{row.pop('method')}_{row.pop('source')}"
        values.update({f"{prefix}/{k}": v for k, v in row.items() if pd.notna(v)})
    if result.config["experiment"] == "experiment-04-new-dataset":
        for key in ("diagnostics", "runtime", "search_cost"):
            for row in result.tables[key].to_dict("records"):
                prefix = f"WDBC/{row.pop('method')}_{key}"
                row.pop("dataset", None)
                if "stage" in row:
                    prefix += "/" + row.pop("stage")
                values.update({f"{prefix}/{k}": v for k, v in row.items() if pd.notna(v)})
        return values
    if result.config["experiment"] == "experiment-03-ablation":
        for row in result.comparison.to_dict("records"):
            prefix = f"{row.pop('dataset')}/ablation"
            values.update({f"{prefix}/{k}": v for k, v in row.items() if pd.notna(v)})
        return values
    for table in ("diagnostics", "outliers"):
        for row in getattr(result, table).to_dict("records"):
            prefix = f"{row.pop('dataset')}/{row.pop('method')}_{table}"
            values.update({f"{prefix}/{k}": v for k, v in row.items() if pd.notna(v)})
    for row in result.comparison.itertuples():
        prefix = f"{row.dataset}/{row.method}"
        values[f"{prefix}_error_pct/{row.metric}"] = row.relative_error_pct
        values[f"{prefix}_abs_error/{row.metric}"] = row.abs_error
        values[f"{prefix}_paper/{row.metric}"] = row.paper
    return {key: value for key, value in values.items() if pd.notna(value)}


def log_results(result, mode=None, directory=None):
    """Ghi bảng, chỉ số và các hình đã xuất. Trả ID hoặc None khi tắt.

    Chọn WANDB_MODE, WANDB_ENTITY, WANDB_PROJECT bên ngoài thuật toán.
    Không lưu mã, thông tin máy, đầu ra console hoặc dữ liệu thô.
    """
    if mode is None:
        mode = os.getenv("WANDB_MODE", os.getenv("CLASSIX_WANDB_MODE", "disabled"))
    if mode not in {"disabled", "offline", "online"}:
        raise ValueError("Chọn disabled, offline hoặc online.")
    if mode == "disabled":
        return None
    import wandb

    folder = result_dir(result.output, directory)
    folder.mkdir(parents=True, exist_ok=True)
    group = result.config["experiment"]
    ablation = group == "experiment-03-ablation"
    tables = (("scores", "comparison", "edges", "assignments") if ablation else
              ("scores", "comparison", "diagnostics", "outliers"))
    study = group == "experiment-04-new-dataset"
    if study:
        tables = result.tracked_tables
    figures = result.figure_names if ablation or study else [*result.predictions, "metrics", "relative_error"]
    settings = _settings(wandb)
    config = dict(result.config, wandb_version=version("wandb"),
                  sources={"group": "self-implemented", "author": "author-reference",
                           "sklearn": "baseline"})
    with wandb.init(
        entity=os.getenv("WANDB_ENTITY") or None,
        project=os.getenv("WANDB_PROJECT", "classix-reproduction"),
        name=f"{group}-v2" if group.startswith("experiment-01") else f"{group}-v1",
        group=group, job_type="evaluation" if study else "ablation" if ablation else "reproduction",
        tags=["independent-study", "local-reference"] if study or ablation else None,
        config=config, mode=mode,
        dir=str(folder), settings=settings,
    ) as run:
        values = scalar_values(result)
        for key in tables:
            table = result.tables[key] if study else getattr(result, key)
            clean = table.astype(object).where(table.notna(), None)
            values[f"tables/{key}"] = wandb.Table(columns=list(clean.columns),
                                                  data=clean.values.tolist())
        for stem in figures:
            path = folder / "figures" / f"{stem}.png"
            if path.is_file():
                values[f"figures/{stem}"] = wandb.Image(str(path), caption=stem)
        run.log(values)
        return run.id


def log_supplement(kind, directory, *, mode="disabled"):
    """Đóng gói kết quả đã lưu vào W&B cục bộ, trả ID hoặc None nếu tắt.

    directory chứa CSV và JSON tương ứng. Chỉ nhận danh sách bảng tổng hợp
    đã định nghĩa, không thu nhãn từng mẫu và không kế thừa WANDB_MODE.
    """
    if mode == "disabled":
        return None
    if mode != "offline":
        raise ValueError("Chỉ cho phép disabled hoặc offline cho phân tích bổ sung.")
    spec = {
        "stability": ("config", ("detail", "summary"), "stability"),
        "tau": ("tau_config", ("cluster_size_selection", "cluster_size_metrics",
                               "cluster_size_sensitivity", "dbscan_boundaries"),
                "cluster_size_sensitivity"),
        "runtime03": ("runtime_config", ("runtime_samples", "runtime_summary"), "runtime"),
    }
    if kind not in spec:
        raise ValueError("Chọn stability, tau hoặc runtime03.")
    config_name, tables, image = spec[kind]
    folder = Path(directory).resolve()
    config = json.loads((folder / f"{config_name}.json").read_text(encoding="utf8"))
    if kind == "runtime03":
        config = {k: config[k] for k in ("models", "dependencies", "warmups", "repeats",
                                         "unit", "scope", "excluded", "schedule")}
        config.update(experiment="experiment-03-runtime", parent_run="0qeoj0lg", seed=None)
    frames = {k: pd.read_csv(folder / f"{k}.csv", keep_default_na=False,
                             na_values=[""], float_precision="round_trip") for k in tables}
    import wandb
    name = config["experiment"] + "-" + config.get("source", "local")
    with wandb.init(mode="offline", project="classix-reproduction",
                    entity="fastthe51-c-nh-n", name=name, group=config["experiment"],
                    tags=["supplement", "local-reference"], job_type="analysis",
                    config=config, dir=str(folder), settings=_settings(wandb)) as run:
        values = {"figures/"+image: wandb.Image(str(folder / "figures" / f"{image}.png"))}
        for key, frame in frames.items():
            clean = frame.astype(object).where(frame.notna(), None)
            values["tables/"+key] = wandb.Table(columns=list(clean), data=clean.values.tolist())
        if kind == "stability":
            test = frames["summary"].query("split == 'test_20pct'")
            for row in test.to_dict("records"):
                for stat in ("mean", "std", "median", "min", "max", "valid", "wins", "ties"):
                    if pd.notna(row[stat]):
                        values[f"test/{row['method']}/{row['metric']}/{stat}"] = row[stat]
        run.log(values)
        return run.id


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Đóng gói cục bộ, không đồng bộ.")
    parser.add_argument("kind", choices=("stability", "tau", "runtime03"))
    parser.add_argument("directory", type=Path)
    parser.add_argument("--mode", choices=("disabled", "offline"), default="disabled")
    args = parser.parse_args()
    print(log_supplement(args.kind, args.directory, mode=args.mode) or "disabled")
