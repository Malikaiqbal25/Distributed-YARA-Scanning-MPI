import csv
from pathlib import Path

sequential_file = Path("results/sequential_benchmark_summary.csv")
mpi_file = Path("results/mpi_benchmark_summary.csv")

# Read sequential benchmark results
with sequential_file.open(newline="", encoding="utf-8") as file:
    sequential_data = {
        row["dataset"]: float(row["average_seconds"])
        for row in csv.DictReader(file)
    }

# Read MPI benchmark results
with mpi_file.open(newline="", encoding="utf-8") as file:
    mpi_data = list(csv.DictReader(file))

report = []

for row in mpi_data:
    dataset = row["dataset"]
    processes = int(row["processes"])

    sequential_time = sequential_data[dataset]
    mpi_time = float(row["average_seconds"])

    speedup = sequential_time / mpi_time
    efficiency = (speedup / processes) * 100

    report.append({
        "dataset": dataset,
        "files": row["files"],
        "processes": processes,
        "sequential_seconds": f"{sequential_time:.6f}",
        "mpi_seconds": f"{mpi_time:.6f}",
        "speedup": f"{speedup:.3f}",
        "efficiency_percent": f"{efficiency:.2f}",
    })

# Save combined report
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
        "| Sequential:", row["sequential_seconds"],
        "| MPI:", row["mpi_seconds"],
        "| Speedup:", row["speedup"],
        "| Efficiency:", row["efficiency_percent"] + "%"
    )

print("\nReport saved to:", output)

