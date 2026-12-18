"""Theo dõi thí nghiệm theo yêu cầu, mặc định không dùng mạng."""

import os
from pathlib import Path
from importlib.metadata import version

import pandas as pd


def scalar_values(result) -> dict:
    """Trả chỉ số dạng số theo dữ liệu, phương pháp và nguồn để đối chiếu CSV."""
    values = {}
    exp = result.config.get("experiment", "")
    if exp.startswith("experiment-03"):
        for row in result.scores.to_dict("records"):
            prefix = f"{row.pop('dataset')}/{row.pop('representative')}"
            values.update({f"{prefix}/{k}": v for k, v in row.items() if isinstance(v, (int, float)) and pd.notna(v)})
        for row in result.comparison.to_dict("records"):
            prefix = f"{row.pop('dataset')}/ablation"
            values.update({f"{prefix}/{k}": v for k, v in row.items() if isinstance(v, (int, float)) and pd.notna(v)})
        return values
    if exp.startswith("experiment-04"):
        for row in result.scores.to_dict("records"):
            prefix = f"{row.pop('method')}/{row.pop('selection')}"
            values.update({f"{prefix}/{k}": v for k, v in row.items() if isinstance(v, (int, float)) and pd.notna(v)})
        for row in result.generalization.to_dict("records"):
            prefix = f"generalization/{row.pop('method')}_{row.pop('split')}"
            values.update({f"{prefix}/{k}": v for k, v in row.items() if isinstance(v, (int, float)) and pd.notna(v)})
        return values
    for row in result.scores.to_dict("records"):
        prefix = f"{row.pop('dataset')}/{row.pop('method')}_{row.pop('source')}"
        values.update({f"{prefix}/{k}": v for k, v in row.items() if pd.notna(v)})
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

    folder = Path(directory or result.output).resolve()
    folder.mkdir(parents=True, exist_ok=True)
    group = result.config["experiment"]
    settings = wandb.Settings(
        disable_git=True, disable_code=True, save_code=False, console="off",
        x_disable_meta=True, x_disable_stats=True, x_disable_machine_info=True,
        host="classix", program="benchmark", disable_job_creation=True,
    )
    config = dict(result.config, wandb_version=version("wandb"),
                  sources={"group": "self-implemented", "author": "author-reference",
                           "sklearn": "baseline"})
    with wandb.init(
        entity=os.getenv("WANDB_ENTITY") or None,
        project=os.getenv("WANDB_PROJECT", "classix-reproduction"),
        name=f"{group}-v2" if group.startswith("experiment-01") else f"{group}-v1",
        group=group, job_type="reproduction", config=config, mode=mode,
        dir=str(folder), settings=settings,
    ) as run:
        values = scalar_values(result)
        table_keys = [
            key for key in ("scores", "comparison", "diagnostics", "outliers",
                            "scale_sweep", "grid_search", "generalization")
            if hasattr(result, key) and isinstance(getattr(result, key), pd.DataFrame)
        ]
        for key in table_keys:
            table = getattr(result, key)
            clean = table.astype(object).where(table.notna(), None)
            values[f"tables/{key}"] = wandb.Table(columns=list(clean.columns),
                                                  data=clean.values.tolist())
        fig_dir = folder / "figures"
        if fig_dir.is_dir():
            for path in sorted(fig_dir.glob("*.png")):
                values[f"figures/{path.stem}"] = wandb.Image(str(path), caption=path.stem)
        run.log(values)
        return run.id
