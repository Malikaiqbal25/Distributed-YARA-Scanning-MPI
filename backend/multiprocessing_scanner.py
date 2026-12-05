
import argparse
import csv
import multiprocessing
import time
from pathlib import Path

from backend.yara_engine import YaraEngine


# Each worker maintains its own YARA engine.
_worker_engine = None


def initialize_worker():
    global _worker_engine
    _worker_engine = YaraEngine()


def scan_file_worker(file_path):
    return _worker_engine.scan_file(file_path)


def scan_directory(
    dataset_path,
    processes=2,
    output_csv="results/multiprocessing_results.csv"
):
    dataset_path = Path(dataset_path)

    if not dataset_path.exists() or not dataset_path.is_dir():
        raise ValueError(f"Dataset directory not found: {dataset_path}")

    if processes < 1:
        raise ValueError("Number of processes must be at least 1.")

    files = sorted(
        file for file in dataset_path.rglob("*")
        if file.is_file()
    )

    if not files:
        raise ValueError("Dataset contains no files.")

    # Measure worker startup and parallel scanning together.
    start_time = time.perf_counter()

    with multiprocessing.Pool(
        processes=processes,
        initializer=initialize_worker
    ) as pool:
        results = pool.map(scan_file_worker, files)

    execution_time = time.perf_counter() - start_time

    output_path = Path(output_csv)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", newline="", encoding="utf-8") as csvfile:
        writer = csv.DictWriter(
            csvfile,
            fieldnames=["file", "status", "matched_rules", "error"]
        )
        writer.writeheader()

        for result in results:
            row = result.copy()
            row["matched_rules"] = ", ".join(row["matched_rules"])
            writer.writerow(row)

    return {
        "total_files": len(files),
        "matched_files": sum(r["status"] == "MATCH" for r in results),
        "clean_files": sum(r["status"] == "NO MATCH" for r in results),
        "error_files": sum(r["status"] == "ERROR" for r in results),
        "execution_time": execution_time,
        "csv_file": str(output_path)
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Multiprocessing YARA directory scanner"
    )

    parser.add_argument("--dataset", required=True)
    parser.add_argument("--processes", type=int, default=2)
    parser.add_argument("--output", required=True)

    args = parser.parse_args()

    report = scan_directory(
        args.dataset,
        args.processes,
        args.output
    )

    print("\n===== MULTIPROCESSING SCANNING REPORT =====")
    print("Dataset:", args.dataset)
    print("Processes:", args.processes)
    print("Total Files:", report["total_files"])
    print("Matched Files:", report["matched_files"])
    print("Clean Files:", report["clean_files"])
    print("Error Files:", report["error_files"])
    print("Execution Time:", f"{report['execution_time']:.6f}", "seconds")
    print("CSV Report:", report["csv_file"])

