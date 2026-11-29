import argparse
import csv
import time
from pathlib import Path

from backend.yara_engine import YaraEngine


def scan_directory(dataset_path, output_csv="results/sequential_results.csv"):

    dataset_path = Path(dataset_path)

    if not dataset_path.exists() or not dataset_path.is_dir():
        raise ValueError(f"Dataset directory not found: {dataset_path}")

    files = sorted(
        file for file in dataset_path.rglob("*")
        if file.is_file()
    )

    engine = YaraEngine()
    results = []

    # Measure scanning time only
    start_time = time.perf_counter()

    for file in files:
        results.append(engine.scan_file(file))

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
        description="Sequential YARA directory scanner"
    )

    parser.add_argument("--dataset", required=True)
    parser.add_argument("--output", required=True)

    args = parser.parse_args()

    report = scan_directory(args.dataset, args.output)

    print("\n===== SEQUENTIAL SCANNING REPORT =====")
    print("Dataset:", args.dataset)
    print("Total Files:", report["total_files"])
    print("Matched Files:", report["matched_files"])
    print("Clean Files:", report["clean_files"])
    print("Error Files:", report["error_files"])
    print("Wall-clock Scan Time:", f"{report['execution_time']:.6f}", "seconds")
    print("CSV Report:", report["csv_file"])
