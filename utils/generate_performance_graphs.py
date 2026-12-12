
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RESULTS = Path("results")
OUTPUT = RESULTS / "graphs"
OUTPUT.mkdir(parents=True, exist_ok=True)


def read_csv(filename):
    with (RESULTS / filename).open(
        newline="", encoding="utf-8"
    ) as file:
        return list(csv.DictReader(file))


def save_plot(filename):
    plt.tight_layout()
    plt.savefig(OUTPUT / filename, dpi=300, bbox_inches="tight")
    plt.close()
    print("Saved:", OUTPUT / filename)


# 1. Sequential vs MPI vs Multiprocessing (4 processes)
seq = {r["dataset"]: r for r in read_csv(
    "sequential_benchmark_summary.csv"
)}
mpi = read_csv("mpi_benchmark_summary.csv")
mp = read_csv("multiprocessing_benchmark_summary.csv")

datasets = ["Small", "Medium", "Large"]
paradigms = {
    "Sequential": [],
    "MPI (4 processes)": [],
    "Multiprocessing (4 processes)": [],
}

for dataset in datasets:
    paradigms["Sequential"].append(
        float(seq[dataset]["median_seconds"])
    )
    paradigms["MPI (4 processes)"].append(
        float(next(r for r in mpi
                   if r["dataset"] == dataset
                   and int(r["processes"]) == 4)["median_seconds"])
    )
    paradigms["Multiprocessing (4 processes)"].append(
        float(next(r for r in mp
                   if r["dataset"] == dataset
                   and int(r["processes"]) == 4)["median_seconds"])
    )

x = list(range(len(datasets)))
width = 0.25

for i, (name, values) in enumerate(paradigms.items()):
    positions = [v + (i - 1) * width for v in x]
    plt.bar(positions, values, width, label=name)

plt.xticks(x, datasets)
plt.xlabel("Dataset")
plt.ylabel("Median Execution Time (seconds)")
plt.title("Sequential vs Parallel Performance")
plt.legend()
save_plot("01_performance_comparison.png")


# 2–5. Strong scaling speedup and efficiency
strong = read_csv("strong_scaling_comparison.csv")

for paradigm in ["MPI", "Multiprocessing"]:
    for metric, title, ylabel, number in [
        ("median_speedup", "Strong Scaling Speedup",
         "Speedup", "02" if paradigm == "MPI" else "03"),
        ("median_efficiency_percent", "Strong Scaling Efficiency",
         "Efficiency (%)", "04" if paradigm == "MPI" else "05"),
    ]:
        plt.figure()
        for dataset in datasets:
            rows = sorted(
                [r for r in strong
                 if r["paradigm"] == paradigm
                 and r["dataset"] == dataset],
                key=lambda r: int(r["processes"])
            )
            if rows:
                plt.plot(
                    [int(r["processes"]) for r in rows],
                    [float(r[metric]) for r in rows],
                    marker="o", label=dataset
                )

        plt.xlabel("Number of Processes")
        plt.ylabel(ylabel)
        plt.title(f"{paradigm} {title}")
        plt.xticks([1, 2, 3, 4])
        plt.legend()
        save_plot(f"{number}_{paradigm.lower()}_{metric}.png")


# 6. Weak scaling runtime
weak = read_csv("weak_scaling/weak_scaling_summary.csv")

plt.figure()
for paradigm in ["MPI", "Multiprocessing"]:
    rows = sorted(
        [r for r in weak if r["paradigm"] == paradigm],
        key=lambda r: int(r["processes"])
    )
    plt.plot(
        [int(r["total_files"]) for r in rows],
        [float(r["median_seconds"]) for r in rows],
        marker="o", label=paradigm
    )

plt.xlabel("Total Files")
plt.ylabel("Median Execution Time (seconds)")
plt.title("Weak Scaling Runtime Comparison")
plt.legend()
save_plot("06_weak_scaling_runtime.png")


# 7. Weak scaling efficiency
efficiency = read_csv("weak_scaling/weak_scaling_efficiency.csv")

plt.figure()
for paradigm in ["MPI", "Multiprocessing"]:
    rows = sorted(
        [r for r in efficiency if r["paradigm"] == paradigm],
        key=lambda r: int(r["processes"])
    )
    plt.plot(
        [int(r["processes"]) for r in rows],
        [float(r["weak_scaling_efficiency_percent"]) for r in rows],
        marker="o", label=paradigm
    )

plt.xlabel("Number of Processes")
plt.ylabel("Weak Scaling Efficiency (%)")
plt.title("Weak Scaling Efficiency Comparison")
plt.xticks([1, 2, 3, 4])
plt.legend()
save_plot("07_weak_scaling_efficiency.png")

print("\nAll performance graphs generated successfully.")
