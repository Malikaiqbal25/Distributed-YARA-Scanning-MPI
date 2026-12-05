
# Distributed YARA Scanning Using MPI

## 1. Project Overview

This project implements a distributed file-scanning system using YARA and the Message Passing Interface (MPI).

The main objective is to compare a sequential YARA scanner with a parallel scanner that distributes file-scanning tasks across multiple MPI processes.

The project evaluates execution time, speedup, and parallel efficiency across different dataset sizes.

The system uses harmless, self-generated synthetic files for testing and performance evaluation.

## 2. Technologies Used

- Python 3.10+
- YARA
- yara-python
- Open MPI
- mpi4py
- Tkinter (planned GUI)
- Matplotlib (planned performance visualization)

## 3. Project Structure

```text
Distributed-YARA-Scanning-MPI/
├── backend/
│   ├── sequential.py
│   ├── mpi_scanner.py
│   ├── yara_engine.py
│   └── performance.py
├── gui/
│   └── dashboard.py
├── rules/
│   └── rules.yar
├── utils/
│   ├── dataset_generator.py
│   ├── run_sequential_benchmarks.py
│   ├── run_mpi_benchmarks.py
│   └── generate_performance_report.py
├── dataset/
│   ├── benchmarks/
│   ├── clean/
│   └── matched/
├── results/
├── docs/
│   └── PARALLELIZATION_PLAN.md
├── reports/
├── compare_results.py
├── main.py
├── README.md
└── .gitignore
```

## 4. Project Setup

### Clone the Repository

```bash
git clone https://github.com/Malikaiqbal25/Distributed-YARA-Scanning-MPI.git
cd Distributed-YARA-Scanning-MPI
```

### Install System Dependencies

```bash
sudo apt update

sudo apt install python3 python3-venv python3-dev python3-tk \
libyara-dev libffi-dev openmpi-bin libopenmpi-dev
```

### Create and Activate Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### Install Python Dependencies

```bash
pip install yara-python mpi4py matplotlib
```

## 5. YARA Detection Rule

The project uses a custom YARA rule named `Suspicious_Test_Pattern`.

It detects a harmless synthetic text marker:

`SUSPICIOUS_TEST_PATTERN`

A MATCH indicates that the synthetic marker was found. It does not indicate detection of a real malware sample.

## 6. Synthetic Dataset Generation

Three synthetic datasets are used:

| Dataset | Total Files | Matched Files | Clean Files |
|---|---:|---:|---:|
| Small | 1,000 | 100 | 900 |
| Medium | 5,000 | 500 | 4,500 |
| Large | 10,000 | 1,000 | 9,000 |

Generate datasets using:

```bash
python utils/dataset_generator.py --count 1000 --output dataset/benchmarks/small

python utils/dataset_generator.py --count 5000 --output dataset/benchmarks/medium

python utils/dataset_generator.py --count 10000 --output dataset/benchmarks/large
```

Every tenth generated file contains the synthetic detection marker. The remaining files are clean test files.

## 7. Sequential Implementation

The sequential scanner processes files one by one using the YARA engine.

It records:
- Total files scanned
- Matched files
- Clean files
- Scanning errors
- Execution time

Run the sequential scanner:

```bash
python -m backend.sequential --dataset dataset/benchmarks/small --output results/sequential_results.csv
```

### Sequential Benchmarking

Five benchmark repetitions are performed for each dataset.

Run:

```bash
PYTHONPATH=. python utils/run_sequential_benchmarks.py
```

### Sequential Benchmark Results

The following values represent average execution time across five runs.

| Dataset | Files | Average Sequential Time |
|---|---:|---:|
| Small | 1,000 | 0.036113 seconds |
| Medium | 5,000 | 0.157810 seconds |
| Large | 10,000 | 0.309732 seconds |

## 8. MPI Implementation

The parallel scanner uses MPI to distribute file-scanning tasks across multiple processes.

### Parallelization Strategy

The project follows a master-worker approach:

1. Rank 0 collects the dataset files.
2. File paths are distributed among MPI processes.
3. Each process receives its assigned files using MPI Scatter.
4. Each process initializes its own YARA engine.
5. Processes scan their assigned files independently.
6. MPI Gather collects scanning results at Rank 0.
7. Rank 0 combines results and generates a CSV report.

MPI operations used:
- MPI Scatter: distributes file paths.
- MPI Gather: collects scanning results.
- MPI Broadcast: shares dataset errors.
- MPI Barrier: synchronizes processes before timing.

### Run the MPI Scanner

Example using two processes:

```bash
mpirun -np 2 python -m backend.mpi_scanner --dataset dataset/benchmarks/small --output results/mpi_small.csv
```

Change the dataset path for medium and large datasets.

### MPI Benchmarking

Five repetitions are performed for each dataset using one and two MPI processes.

Run:

```bash
python utils/run_mpi_benchmarks.py
```

### MPI Benchmark Results

Average execution time across five runs:

| Dataset | Files | Processes | Average MPI Time |
|---|---:|---:|---:|
| Small | 1,000 | 1 | 0.034018 s |
| Small | 1,000 | 2 | 0.020316 s |
| Medium | 5,000 | 1 | 0.171507 s |
| Medium | 5,000 | 2 | 0.084667 s |
| Large | 10,000 | 1 | 0.332152 s |
| Large | 10,000 | 2 | 0.190921 s |

The benchmark summary is saved in:

`results/mpi_benchmark_summary.csv`

## 9. Performance Evaluation

Performance is evaluated by comparing sequential execution time with MPI execution time.

### Speedup

Speedup measures how much faster the MPI implementation is compared with the sequential implementation.

`Speedup = Sequential Time / MPI Time`

### Parallel Efficiency

Parallel efficiency measures how effectively MPI processes are utilized.

`Efficiency = (Speedup / Number of Processes) × 100`

### Performance Comparison

| Dataset | Processes | Sequential Time | MPI Time | Speedup | Efficiency |
|---|---:|---:|---:|---:|---:|
| Small | 1 | 0.036113 s | 0.034018 s | 1.062x | 106.16% |
| Small | 2 | 0.036113 s | 0.020316 s | 1.778x | 88.88% |
| Medium | 1 | 0.157810 s | 0.171507 s | 0.920x | 92.01% |
| Medium | 2 | 0.157810 s | 0.084667 s | 1.864x | 93.19% |
| Large | 1 | 0.309732 s | 0.332152 s | 0.933x | 93.25% |
| Large | 2 | 0.309732 s | 0.190921 s | 1.622x | 81.12% |

The combined performance report is saved in:

`results/performance_comparison.csv`

### Performance Analysis: Observed vs Ideal Behaviour

The benchmark results show that:

- The two-process MPI implementation achieved better average execution time than the sequential baseline on all three datasets.
- The highest measured speedup was 1.864x on the medium dataset.
- The large dataset achieved a speedup of 1.622x.
- The small dataset achieved a speedup of 1.778x.
- The measured speedups are below the ideal 2x speedup expected from two processes.
- MPI communication, synchronization, result gathering, and process-management overhead contribute to the difference from ideal performance.
- The one-process MPI implementation does not provide consistent improvement over the sequential baseline.

An efficiency above 100% for the small one-process result reflects measurement variation and differences in timing boundaries; it should not be interpreted as parallel scaling.

### Measurement Note

Sequential timing measures the scanning loop, whereas MPI timing includes the distributed scanning loop and result gathering.

Dataset discovery, YARA engine initialization, and CSV writing are excluded from the timed intervals.

Therefore, these results are preliminary and should be interpreted with this timing distinction in mind.

## 10. Correctness Verification

The MPI scanner was checked against the sequential baseline using a file-by-file comparison script.

The comparison checks:
- Whether both implementations scanned the same file paths.
- Whether each file received the same MATCH or NO MATCH status.
- The total number of mismatches.

### Correctness Results

| Dataset | Files | MPI Processes | Matching Results | Mismatches | Status |
|---|---:|---:|---:|---:|---|
| Small | 1,000 | 1 | 1,000 | 0 | PASS |
| Small | 1,000 | 2 | 1,000 | 0 | PASS |
| Medium | 5,000 | 1 | 5,000 | 0 | PASS |
| Medium | 5,000 | 2 | 5,000 | 0 | PASS |
| Large | 10,000 | 1 | 10,000 | 0 | PASS |
| Large | 10,000 | 2 | 10,000 | 0 | PASS |

**Total file-result comparisons: 32,000**

**Total mismatches: 0**

All six comparisons passed successfully.

The correctness summary is saved in:

`results/correctness_summary.csv`

The comparison script is:

`compare_results.py`

Example:

```bash
python compare_results.py results/sequential_small.csv results/mpi_small_2p.csv
```

## 11. Testing and Ethical Considerations

The project uses harmless, self-generated synthetic files for testing.

No real malware samples are required for the current implementation.

The YARA rule detects a synthetic test string and is not intended to identify actual malware.

The project is developed for academic research, parallel computing education, and performance evaluation.

## 12. Current Development Status

- YARA engine implemented.
- Sequential scanner implemented.
- Synthetic dataset generator implemented.
- Five-run sequential benchmarks completed.
- MPI scanner implemented.
- MPI file distribution and result collection implemented.
- Five-run MPI benchmarks completed using one and two processes.
- Sequential and MPI correctness comparisons completed.
- 32,000 file-result comparisons verified with zero mismatches.
- Speedup and efficiency calculated.
- Performance and correctness CSV reports generated.
- Tkinter GUI development pending.
- Further performance evaluation and optimization pending.

## 13. Future Work

Future development will focus on:

- Developing a Tkinter-based graphical user interface.
- Integrating sequential and MPI scanning into one application.
- Adding performance comparison charts.
- Testing additional MPI process counts on suitable hardware.
- Evaluating scalability on larger datasets.
- Improving workload distribution and performance.

## 14. Repository

GitHub Repository:

https://github.com/Malikaiqbal25/Distributed-YARA-Scanning-MPI

---

**Project:** Distributed YARA Scanning Using MPI  
**Course:** CS-426 Parallel and Distributed Computing  
**Semester:** Fall 2026

