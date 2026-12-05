import csv
import sys


def load_results(file_path):
    with open(file_path, newline="", encoding="utf-8") as csvfile:
        return {
            row["file"]: row["status"]
            for row in csv.DictReader(csvfile)
        }


if len(sys.argv) != 3:
    print("Usage: python compare_results.py sequential.csv mpi.csv")
    sys.exit(1)

sequential = load_results(sys.argv[1])
mpi = load_results(sys.argv[2])

if sequential.keys() != mpi.keys():
    print("FAIL: File lists do not match.")
    print("Sequential files:", len(sequential))
    print("MPI files:", len(mpi))
    sys.exit(1)

mismatches = [
    file_path
    for file_path in sequential
    if sequential[file_path] != mpi[file_path]
]

print("\n===== CORRECTNESS COMPARISON =====")
print("Total Files Compared:", len(sequential))
print("Matching Results:", len(sequential) - len(mismatches))
print("Mismatches:", len(mismatches))

if mismatches:
    print("Status: FAIL")
    print("Examples:", mismatches[:5])
else:
    print("Status: PASS - All file results match.")
