"""Thí nghiệm 01 · Tái hiện một phần Bảng 2 bằng cấu hình đã công bố."""

from .benchmark import Results, run_benchmark
from .config01 import SEED, SETTINGS, parameters
from .data import ROOT, HASHES, load_real
from .reference01 import SNAPSHOT

OUTPUT = ROOT / "results" / "01_real_datasets"


def run_experiment() -> Results:
    """Trả các bảng và nhãn đầu ra cho Iris, Wine, Seeds, chưa ghi tệp."""
    return run_benchmark(
        experiment="experiment-01-real-datasets", output=OUTPUT,
        settings=SETTINGS, params_for=parameters, loader=load_real, hashes=HASHES,
        snapshot=SNAPSHOT, paper_path=ROOT / "data" / "table2.csv", seed=SEED,
        preprocessing="Z-score, ddof=0, original row order, no ID",
        transform=lambda X, method: X,
    )


if __name__ == "__main__":
    from .tracking import log_results

    tables = run_experiment()
    tables.save(figures=True)
    print(tables.scores.round(6).to_string(index=False))
    print("W&B", log_results(tables) or "disabled")
