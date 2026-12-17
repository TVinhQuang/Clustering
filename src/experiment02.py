"""Thí nghiệm 02 · Tái hiện một phần Bảng 5 bằng cấu hình đã công bố."""

from .benchmark import Results, run_benchmark
from .config02 import SEED, SETTINGS, parameters
from .data import ROOT
from .reference02 import SNAPSHOT
from .shape import HASHES, features, load_shape

OUTPUT = ROOT / "results" / "02_shape_datasets"


def run_experiment() -> Results:
    """Trả các bảng và nhãn đầu ra cho sáu bộ Shape, chưa ghi tệp."""
    return run_benchmark(
        experiment="experiment-02-shape-datasets", output=OUTPUT,
        settings=SETTINGS, params_for=parameters, loader=load_shape, hashes=HASHES,
        snapshot=SNAPSHOT, paper_path=ROOT / "data" / "table5.csv", seed=SEED,
        preprocessing="CLASSIX raw xy, DBSCAN Z-score ddof=1, original row order",
        transform=features,
    )


if __name__ == "__main__":
    from .tracking import log_results

    tables = run_experiment()
    tables.save(figures=True)
    print(tables.scores.round(6).to_string(index=False))
    print("W&B", log_results(tables) or "disabled")
