import csv
from pathlib import Path


RESULTS_DIR = Path("results")

BENCHMARK_FILES = {
    "MPI": RESULTS_DIR / "mpi_benchmark_summary.csv",
    "Multiprocessing": RESULTS_DIR / "multiprocessing_benchmark_summary.csv"
}

OUTPUT_FILE = RESULTS_DIR / "strong_scaling_comparison.csv"


def load_benchmarks(file_path):
    with open(file_path, newline="", encoding="utf-8") as csvfile:
        return list(csv.DictReader(csvfile))


def calculate_scaling(rows, paradigm):
    results = []

    datasets = sorted(set(row["dataset"] for row in rows))

    for dataset in datasets:
        dataset_rows = [
            row for row in rows
            if row["dataset"] == dataset
        ]

        baseline = next(
            row for row in dataset_rows
            if int(row["processes"]) == 1
        )

        baseline_average = float(baseline["average_seconds"])
        baseline_median = float(baseline["median_seconds"])

        for row in sorted(
            dataset_rows,
            key=lambda item: int(item["processes"])
        ):
            processes = int(row["processes"])

            average_time = float(row["average_seconds"])
            median_time = float(row["median_seconds"])

            average_speedup = baseline_average / average_time
            median_speedup = baseline_median / median_time

            average_efficiency = (
                average_speedup / processes
            ) * 100

            median_efficiency = (
                median_speedup / processes
            ) * 100

            results.append({
                "paradigm": paradigm,
                "dataset": dataset,
                "files": row["files"],
                "processes": processes,
                "average_seconds": round(average_time, 6),
                "median_seconds": round(median_time, 6),
                "average_speedup": round(average_speedup, 3),
                "average_efficiency_percent": round(
                    average_efficiency, 2
                ),
                "median_speedup": round(median_speedup, 3),
                "median_efficiency_percent": round(
                    median_efficiency, 2
                )
            })

    return results


def main():
    all_results = []

    for paradigm, file_path in BENCHMARK_FILES.items():
        print(f"\nProcessing {paradigm} benchmarks...")

        rows = load_benchmarks(file_path)
        results = calculate_scaling(rows, paradigm)

        all_results.extend(results)

    fieldnames = [
        "paradigm",
        "dataset",
        "files",
        "processes",
        "average_seconds",
        "median_seconds",
        "average_speedup",
        "average_efficiency_percent",
        "median_speedup",
        "median_efficiency_percent"
    ]

    with open(
        OUTPUT_FILE, "w", newline="", encoding="utf-8"
    ) as csvfile:
        writer = csv.DictWriter(
            csvfile, fieldnames=fieldnames
        )
        writer.writeheader()
        writer.writerows(all_results)

    print("\n===== STRONG SCALING REPORT =====")
    print(f"Total configurations: {len(all_results)}")
    print(f"Report saved to: {OUTPUT_FILE}")

    for row in all_results:
        print(
            f"{row['paradigm']} | "
            f"{row['dataset']} | "
            f"{row['processes']} processes | "
            f"Median speedup: {row['median_speedup']}x | "
            f"Median efficiency: "
            f"{row['median_efficiency_percent']}%"
        )


if __name__ == "__main__":
    main()

