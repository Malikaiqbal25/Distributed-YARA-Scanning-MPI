import csv
import statistics
from pathlib import Path

from backend.sequential import scan_directory

datasets = {
    "Small": ("dataset/benchmarks/small", 1000),
    "Medium": ("dataset/benchmarks/medium", 5000),
    "Large": ("dataset/benchmarks/large", 10000),
}

repetitions = 5
summary = []

for name, (dataset_path, expected_files) in datasets.items():

    times = []
    final_report = None

    print(f"\n===== {name.upper()} DATASET =====")

    for run in range(1, repetitions + 1):

        report = scan_directory(
            dataset_path,
            f"results/sequential_{name.lower()}.csv"
        )

        times.append(report["execution_time"])
        final_report = report

        print(
            f"Run {run}: "
            f"{report['execution_time']:.6f} seconds"
        )

    if final_report["total_files"] != expected_files:
        raise RuntimeError(f"{name}: Incorrect file count")

    if final_report["error_files"] != 0:
        raise RuntimeError(f"{name}: Scan errors detected")

    average = statistics.mean(times)
    median = statistics.median(times)

    summary.append({
        "dataset": name,
        "files": final_report["total_files"],
        "matched": final_report["matched_files"],
        "clean": final_report["clean_files"],
        "errors": final_report["error_files"],
        "runs": repetitions,
        "average_seconds": f"{average:.6f}",
        "median_seconds": f"{median:.6f}",
        "minimum_seconds": f"{min(times):.6f}",
        "maximum_seconds": f"{max(times):.6f}",
    })

    print("Average:", f"{average:.6f}", "seconds")
    print("Median:", f"{median:.6f}", "seconds")

output = Path("results/sequential_benchmark_summary.csv")
output.parent.mkdir(parents=True, exist_ok=True)

with output.open("w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=summary[0].keys())
    writer.writeheader()
    writer.writerows(summary)

print("\n===== FINAL BENCHMARK SUMMARY =====")

for result in summary:
    print(
        result["dataset"],
        "| Files:", result["files"],
        "| Average:", result["average_seconds"], "seconds"
    )

print("\nSummary saved to:", output)
