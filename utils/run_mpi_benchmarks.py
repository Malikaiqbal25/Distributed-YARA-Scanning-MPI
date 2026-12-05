
import csv
import statistics
import subprocess
from pathlib import Path

datasets = {
    "Small": ("dataset/benchmarks/small", 1000),
    "Medium": ("dataset/benchmarks/medium", 5000),
    "Large": ("dataset/benchmarks/large", 10000),
}

process_counts = [1,2,3,4]
repetitions = 5
summary = []

for name, (dataset_path, expected_files) in datasets.items():

    for processes in process_counts:

        times = []

        print(f"\n===== {name.upper()} DATASET | {processes} PROCESSES =====")

        for run in range(1, repetitions + 1):

            output_csv = (
                f"results/mpi_{name.lower()}_{processes}p_run{run}.csv"            )

            command = [
                "mpirun",
                "-np", str(processes),
                "python3",
                "-m", "backend.mpi_scanner",
                "--dataset", dataset_path,
                "--output", output_csv
            ]

            result = subprocess.run(
                command,
                capture_output=True,
                text=True
            )

            if result.returncode != 0:
                print(result.stdout)
                print(result.stderr)
                raise RuntimeError(
                    f"MPI benchmark failed: {name}, run {run}"
                )

            # Extract execution time from MPI output
            time_line = [
                line for line in result.stdout.splitlines()
                if "MPI Wall-clock Time:" in line
            ]

            if not time_line:
                raise RuntimeError("MPI execution time not found")

            execution_time = float(
                time_line[0].split(":")[-1].strip().split()[0]
            )

            times.append(execution_time)

            print(
                f"Run {run}: {execution_time:.6f} seconds"
            )

        average = statistics.mean(times)
        median = statistics.median(times)

        summary.append({
            "dataset": name,
            "files": expected_files,
            "processes": processes,
            "runs": repetitions,
            "average_seconds": f"{average:.6f}",
            "median_seconds": f"{median:.6f}",
            "minimum_seconds": f"{min(times):.6f}",
            "maximum_seconds": f"{max(times):.6f}",
        })

        print("Average:", f"{average:.6f}", "seconds")
        print("Median:", f"{median:.6f}", "seconds")


output = Path("results/mpi_benchmark_summary.csv")
output.parent.mkdir(parents=True, exist_ok=True)

with output.open("w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(
        file,
        fieldnames=summary[0].keys()
    )
    writer.writeheader()
    writer.writerows(summary)

print("\n===== FINAL MPI BENCHMARK SUMMARY =====")

for result in summary:
    print(
        result["dataset"],
        "| Files:", result["files"],
        "| Processes:", result["processes"],
        "| Average:", result["average_seconds"], "seconds"
    )

print("\nSummary saved to:", output)
