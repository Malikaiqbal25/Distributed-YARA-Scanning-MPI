import csv
from pathlib import Path

source = Path("results/weak_scaling/weak_scaling_summary.csv")
output = Path("results/weak_scaling/weak_scaling_efficiency.csv")

with source.open(newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

baselines = {
    row["paradigm"]: float(row["median_seconds"])
    for row in rows
    if int(row["processes"]) == 1
}

report = []

for row in rows:
    baseline = baselines[row["paradigm"]]
    current = float(row["median_seconds"])
    efficiency = baseline / current * 100

    report.append({
        "paradigm": row["paradigm"],
        "processes": row["processes"],
        "total_files": row["total_files"],
        "median_seconds": row["median_seconds"],
        "weak_scaling_efficiency_percent": f"{efficiency:.2f}"
    })

with output.open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=report[0].keys())
    writer.writeheader()
    writer.writerows(report)

print("===== WEAK SCALING EFFICIENCY =====")
for row in report:
    print(row)

print("\nSaved:", output)
