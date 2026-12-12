import csv
import statistics
import subprocess
from pathlib import Path

from backend.multiprocessing_scanner import scan_directory

process_counts = [1, 2, 3, 4]
repetitions = 5
files_per_process = 1000

out_dir = Path("results/weak_scaling")
out_dir.mkdir(parents=True, exist_ok=True)

summary = []


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return {
            row["file"]: (
                row["status"],
                row["matched_rules"],
                row["error"]
            )
            for row in csv.DictReader(f)
        }


for p in process_counts:
    total = p * files_per_process
    dataset = f"dataset/weak_scaling/p{p}"
    outputs = {}

    print(f"\n===== {p} PROCESSES | {total} FILES =====")

    for paradigm in ["MPI", "Multiprocessing"]:
        times = []

        for run in range(1, repetitions + 1):
            output = out_dir / f"{paradigm.lower()}_p{p}_run{run}.csv"

            if paradigm == "MPI":
                command = [
                    "mpirun", "-np", str(p),
                    "python3", "-m", "backend.mpi_scanner",
                    "--dataset", dataset,
                    "--output", str(output)
                ]
                result = subprocess.run(
                    command, capture_output=True, text=True
                )

                if result.returncode != 0:
                    print(result.stdout)
                    print(result.stderr)
                    raise RuntimeError("MPI benchmark failed")

                lines = [
                    x for x in result.stdout.splitlines()
                    if "MPI Wall-clock Time:" in x
                ]
                if not lines:
                    raise RuntimeError("MPI time not found")

                elapsed = float(lines[0].split(":")[-1].split()[0])

            else:
                report = scan_directory(dataset, p, str(output))
                elapsed = report["execution_time"]

            rows = read_csv(output)
            matched = sum(v[0] == "MATCH" for v in rows.values())
            clean = sum(v[0] == "NO MATCH" for v in rows.values())
            errors = sum(v[0] == "ERROR" for v in rows.values())

            if len(rows) != total or matched != total // 10:
                raise RuntimeError("Incorrect scan results")
            if clean != total - total // 10 or errors != 0:
                raise RuntimeError("Incorrect clean/error count")

            times.append(elapsed)
            outputs[paradigm] = output

            print(
                f"{paradigm} Run {run}: {elapsed:.6f}s "
                f"| MATCH={matched} | CLEAN={clean} | ERRORS={errors}"
            )

        summary.append({
            "paradigm": paradigm,
            "processes": p,
            "files_per_process": files_per_process,
            "total_files": total,
            "runs": repetitions,
            "average_seconds": f"{statistics.mean(times):.6f}",
            "median_seconds": f"{statistics.median(times):.6f}",
            "minimum_seconds": f"{min(times):.6f}",
            "maximum_seconds": f"{max(times):.6f}"
        })

    if read_csv(outputs["MPI"]) != read_csv(outputs["Multiprocessing"]):
        raise RuntimeError(f"Correctness mismatch at {p} processes")

    print(f"CORRECTNESS PASS: {p} processes")


summary_file = out_dir / "weak_scaling_summary.csv"

with summary_file.open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=summary[0].keys())
    writer.writeheader()
    writer.writerows(summary)

print("\n===== WEAK SCALING SUMMARY =====")
for row in summary:
    print(row)

print("\nSaved:", summary_file)
print("All correctness checks PASSED.")
