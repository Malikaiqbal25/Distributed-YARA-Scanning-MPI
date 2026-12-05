import csv
from pathlib import Path

sequential_file = Path("results/sequential_benchmark_summary.csv")
mpi_file = Path("results/mpi_benchmark_summary.csv")

# Read sequential benchmark results
with sequential_file.open(newline="", encoding="utf-8") as file:
    sequential_data = {
        row["dataset"]: {
            "average": float(row["average_seconds"]),
            "median": float(row["median_seconds"]),
        }
        for row in csv.DictReader(file)
    }

# Read MPI benchmark results
with mpi_file.open(newline="", encoding="utf-8") as file:
    mpi_data = list(csv.DictReader(file))

report = []

for row in mpi_data:
    dataset = row["dataset"]
    processes = int(row["processes"])

    sequential_avg = sequential_data[dataset]["average"]
    sequential_median = sequential_data[dataset]["median"]

    mpi_avg = float(row["average_seconds"])
    mpi_median = float(row["median_seconds"])

    speedup_avg = sequential_avg / mpi_avg
    efficiency_avg = (speedup_avg / processes) * 100

    speedup_median = sequential_median / mpi_median
    efficiency_median = (speedup_median / processes) * 100

    report.append({
        "dataset": dataset,
        "files": row["files"],
        "processes": processes,
        "sequential_average_seconds": f"{sequential_avg:.6f}",
        "mpi_average_seconds": f"{mpi_avg:.6f}",
        "average_speedup": f"{speedup_avg:.3f}",
        "average_efficiency_percent": f"{efficiency_avg:.2f}",
        "sequential_median_seconds": f"{sequential_median:.6f}",
        "mpi_median_seconds": f"{mpi_median:.6f}",
        "median_speedup": f"{speedup_median:.3f}",
        "median_efficiency_percent": f"{efficiency_median:.2f}",
    })

output = Path("results/performance_comparison.csv")

with output.open("w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(
        file,
        fieldnames=report[0].keys()
    )
    writer.writeheader()
    writer.writerows(report)

print("\n===== PERFORMANCE COMPARISON =====")

for row in report:
    print(
        row["dataset"],
        "| Processes:", row["processes"],
        "| Average Speedup:", row["average_speedup"],
        "| Median Speedup:", row["median_speedup"],
        "| Median Efficiency:", row["median_efficiency_percent"] + "%"
    )

print("\nReport saved to:", output)

