import csv
import sys
from pathlib import Path


def load_results(path):
    results = {}

    with open(path, newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            file_name = row["file"]
            results[file_name] = row["status"]

    return results


def compare_files(paths):
    datasets = {
        Path(path).stem: load_results(path)
        for path in paths
    }

    reference_name = list(datasets)[0]
    reference = datasets[reference_name]

    print("\n===== SCANNER CORRECTNESS COMPARISON =====")
    print("Reference:", reference_name)

    all_pass = True

    for name, results in datasets.items():
        if results.keys() != reference.keys():
            print(f"{name}: FAIL - Different file sets")
            all_pass = False
            continue

        mismatches = [
            file for file in reference
            if reference[file] != results[file]
        ]

        if mismatches:
            print(f"{name}: FAIL - {len(mismatches)} mismatches")
            all_pass = False
        else:
            print(f"{name}: PASS - All file statuses match")

    if all_pass:
        print("\nFINAL RESULT: PASS")
        print(f"Files compared: {len(reference)}")
    else:
        print("\nFINAL RESULT: FAIL")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python3 utils/compare_scanner_csv.py CSV1 CSV2 [CSV3]")
        sys.exit(1)

    compare_files(sys.argv[1:])
