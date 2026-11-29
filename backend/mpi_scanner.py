
import argparse
import csv
from pathlib import Path

from mpi4py import MPI
from backend.yara_engine import YaraEngine


def scan_with_mpi(dataset_path, output_csv):
    comm = MPI.COMM_WORLD

    rank = comm.Get_rank()
    size = comm.Get_size()

    files = None
    error_message = None

    # Rank 0 collects all dataset files
    if rank == 0:
        dataset = Path(dataset_path)

        if not dataset.exists() or not dataset.is_dir():
            error_message = f"Dataset directory not found: {dataset}"

        else:
            files = sorted(
                str(file)
                for file in dataset.rglob("*")
                if file.is_file()
            )

    # Share any dataset error with all processes
    error_message = comm.bcast(error_message, root=0)

    if error_message:
        if rank == 0:
            print("ERROR:", error_message)
        return

    # Divide files among MPI processes
    chunks = None

    if rank == 0:
        chunks = [
            files[i::size]
            for i in range(size)
        ]

    # Each process receives its assigned files
    local_files = comm.scatter(chunks, root=0)

    # Each process initializes its own YARA engine
    engine = YaraEngine()

    # Synchronize processes before timing
    comm.Barrier()

    if rank == 0:
        start_time = MPI.Wtime()

    # Each process scans its assigned files
    local_results = [
        engine.scan_file(file_path)
        for file_path in local_files
    ]

    # Collect results from all processes
    all_results = comm.gather(local_results, root=0)

    if rank == 0:
        execution_time = MPI.Wtime() - start_time

        results = [
            result
            for process_results in all_results
            for result in process_results
        ]

        output_path = Path(output_csv)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with output_path.open(
            "w",
            newline="",
            encoding="utf-8"
        ) as csvfile:

            writer = csv.DictWriter(
                csvfile,
                fieldnames=[
                    "file",
                    "status",
                    "matched_rules",
                    "error"
                ]
            )

            writer.writeheader()

            for result in results:
                row = result.copy()
                row["matched_rules"] = ", ".join(
                    row["matched_rules"]
                )
                writer.writerow(row)

        print("\n===== MPI SCANNING REPORT =====")
        print("Dataset:", dataset_path)
        print("MPI Processes:", size)
        print("Total Files:", len(results))
        print(
            "Matched Files:",
            sum(r["status"] == "MATCH" for r in results)
        )
        print(
            "Clean Files:",
            sum(r["status"] == "NO MATCH" for r in results)
        )
        print(
            "Error Files:",
            sum(r["status"] == "ERROR" for r in results)
        )
        print(
            "MPI Wall-clock Time:",
            f"{execution_time:.6f}",
            "seconds"
        )
        print("CSV Report:", output_path)
        return execution_time

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Distributed YARA scanner using MPI"
    )

    parser.add_argument("--dataset", required=True)
    parser.add_argument("--output", required=True)

    args = parser.parse_args()

    scan_with_mpi(args.dataset, args.output)
