import csv
import time
from pathlib import Path
from backend.yara_engine import YaraEngine


def scan_directory(dataset_path, output_csv="results/sequential_results.csv"):

    dataset_path = Path(dataset_path)
    engine = YaraEngine()

    files = [
        file for file in dataset_path.rglob("*")
        if file.is_file()
    ]

    results = []

    start_time = time.perf_counter()

    for file in files:
        result = engine.scan_file(file)
        results.append(result)

    end_time = time.perf_counter()

    execution_time = end_time - start_time

    output_path = Path(output_csv)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", newline="") as csvfile:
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
        "matched_files": sum(
            1 for result in results if result["status"] == "MATCH"
        ),
        "execution_time": execution_time,
        "results": results,
        "csv_file": str(output_path)
    }


if __name__ == "__main__":
    report = scan_directory("dataset")

    print("\n===== SEQUENTIAL SCANNING REPORT =====")
    print("Total Files:", report["total_files"])
    print("Matched Files:", report["matched_files"])
    print("Execution Time:", round(report["execution_time"], 6), "seconds")
    print("CSV Report:", report["csv_file"])
