
import csv
import statistics
from pathlib import Path

from backend.multiprocessing_scanner import scan_directory

datasets = {
    "Small": ("dataset/benchmarks/small", 1000),
    "Medium": ("dataset/benchmarks/medium", 5000),
    "Large": ("dataset/benchmarks/large", 10000),
}

process_counts = [1, 2,3,4]
repetitions = 5
summary = []

for name, (dataset_path, expected_files) in datasets.items():

    for processes in process_counts:

        times = []
        final_report = None

        print(
            f"\n===== {name.upper()} DATASET | "
            f"{processes} PROCESSES ====="
        )

        for run in range(1, repetitions + 1):

            output_csv = (
                f"results/multiprocessing_{name.lower()}_"
                f"{processes}p_run{run}.csv"
            )

            report = scan_directory(
                dataset_path,
                processes,
                output_csv
            )

            final_report = report
            times.append(report["execution_time"])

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
            "processes": processes,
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


output = Path("results/multiprocessing_benchmark_summary.csv")
output.parent.mkdir(parents=True, exist_ok=True)

with output.open("w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(
        file,
        fieldnames=summary[0].keys()
    )
    writer.writeheader()
    writer.writerows(summary)

print("\n===== FINAL MULTIPROCESSING SUMMARY =====")

for result in summary:
    print(
        result["dataset"],
        "| Files:", result["files"],
        "| Processes:", result["processes"],
        "| Average:", result["average_seconds"], "seconds"
    )

print("\nSummary saved to:", output)

