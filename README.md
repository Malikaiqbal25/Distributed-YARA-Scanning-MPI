# Distributed YARA Scanning Using MPI

## 1. Project Overview

This project implements a distributed file-scanning system using YARA and the Message Passing Interface (MPI).

The main objective is to compare the performance of a sequential YARA scanner with a parallel scanner that distributes file-scanning tasks across multiple MPI processes.

The project evaluates how parallel processing affects scanning time as the dataset size increases.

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
│
├── backend/
│   ├── sequential.py
│   ├── mpi_scanner.py
│   ├── yara_engine.py
│   └── performance.py
│
├── gui/
│   └── dashboard.py
│
├── rules/
│   └── rules.yar
│
├── utils/
│   ├── dataset_generator.py
│   ├── run_sequential_benchmarks.py
│   └── run_mpi_benchmarks.py
│
├── dataset/
│   ├── benchmarks/
│   ├── clean/
│   └── matched/
│
├── results/
│
├── docs/
│   └── PARALLELIZATION_PLAN.md
│
├── reports/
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

The rule is intended only to test the scanning functionality. A MATCH indicates that the synthetic marker was found; it does not indicate that a real malware sample was detected.

## 6. Synthetic Dataset Generation

The project uses automatically generated synthetic datasets with three different sizes.

- Small dataset: 1,000 files
- Medium dataset: 5,000 files
- Large dataset: 10,000 files

Generate the datasets using:

```bash
python utils/dataset_generator.py --count 1000 --output dataset/benchmarks/small

python utils/dataset_generator.py --count 5000 --output dataset/benchmarks/medium

python utils/dataset_generator.py --count 10000 --output dataset/benchmarks/large
```

Every tenth generated file contains the synthetic detection marker. The remaining files are clean test files.

Expected distribution:

| Dataset | Total Files | Matched Files | Clean Files |
|---|---:|---:|---:|
| Small | 1,000 | 100 | 900 |
| Medium | 5,000 | 500 | 4,500 |
| Large | 10,000 | 1,000 | 9,000 |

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
python -m utils.run_sequential_benchmarks
```

### Sequential Baseline Results

The following values represent the average execution time across five runs.

| Dataset | Files | Average Sequential Time |
|---|---:|---:|
| Small | 1,000 | 0.060016 seconds |
| Medium | 5,000 | 0.384639 seconds |
| Large | 10,000 | 0.845527 seconds |

## 8. MPI Implementation

The parallel scanner uses MPI to distribute file-scanning tasks across multiple processes.

### Parallelization Strategy

The project follows a master-worker approach:

1. Rank 0 collects the dataset files.
2. The files are divided into chunks among MPI processes.
3. Each process receives its assigned files using MPI Scatter.
4. Each process initializes its own YARA engine.
5. All processes scan their assigned files independently.
6. MPI Gather collects the scanning results at Rank 0.
7. Rank 0 combines the results and generates a CSV report.

The implementation uses:

- MPI Scatter for distributing file paths.
- MPI Gather for collecting scan results.
- MPI Broadcast for sharing dataset errors.
- MPI Barrier for synchronizing processes before timing.

### Run the MPI Scanner

Example using two processes:

```bash
mpirun -np 2 python -m backend.mpi_scanner --dataset dataset/benchmarks/small --output results/mpi_small.csv
```

For the medium dataset:

```bash
mpirun -np 2 python -m backend.mpi_scanner --dataset dataset/benchmarks/medium --output results/mpi_medium.csv
```

For the large dataset:

```bash
mpirun -np 2 python -m backend.mpi_scanner --dataset dataset/benchmarks/large --output results/mpi_large.csv
```

### MPI Benchmarking

The MPI benchmark script executes five repetitions for each dataset using two MPI processes.

Run:

```bash
python -m utils.run_mpi_benchmarks
```

### MPI Benchmark Results

The following values represent the average execution time across five runs.

| Dataset | Files | MPI Processes | Average MPI Time |
|---|---:|---:|---:|
| Small | 1,000 | 2 | 0.096079 seconds |
| Medium | 5,000 | 2 | 0.318931 seconds |
| Large | 10,000 | 2 | 0.679489 seconds |

The benchmark summary is saved in:

`results/mpi_benchmark_summary.csv`

## 9. Performance Evaluation

The project compares sequential and MPI execution times to evaluate the performance of parallel processing.

### Sequential vs MPI Comparison

| Dataset | Files | Sequential Time | MPI Time |
|---|---:|---:|---:|
| Small | 1,000 | 0.060016 s | 0.096079 s |
| Medium | 5,000 | 0.384639 s | 0.318931 s |
| Large | 10,000 | 0.845527 s | 0.679489 s |

### Speedup

Speedup measures how much faster the parallel implementation is compared with the sequential implementation.

`Speedup = Sequential Time / MPI Time`

### Parallel Efficiency

Parallel efficiency measures how effectively the available MPI processes are being utilized.

`Efficiency = Speedup / Number of Processes`

### Calculated Results

| Dataset | Speedup | Efficiency |
|---|---:|---:|
| Small | 0.625x | 31.2% |
| Medium | 1.206x | 60.3% |
| Large | 1.244x | 62.2% |

### Performance Analysis

The initial benchmark results show that:

- The sequential scanner performs better on the small dataset.
- The MPI scanner performs better on the medium dataset.
- The MPI scanner achieves its highest measured speedup on the large dataset.
- Parallel processing overhead affects smaller workloads.
- Larger datasets provide more opportunities for distributing scanning tasks across processes.

These results indicate that MPI can improve scanning performance as the workload increases.

**Measurement note:** The sequential timer measures the scanning loop. The MPI timer measures the distributed scanning loop and result gathering. Dataset discovery, YARA engine initialization, and CSV writing are excluded from these timed intervals. The results are preliminary and should be interpreted with this timing distinction in mind.

## 10. Testing and Ethical Considerations

The project uses harmless, self-generated synthetic files for testing.

No real malware samples are required for the current implementation.

The YARA rule detects a synthetic test string and is not intended to identify actual malware.

The project is developed for academic research, parallel computing education, and performance evaluation.

## 11. Current Development Status

- YARA engine implemented.
- Sequential scanner implemented.
- Synthetic dataset generator implemented.
- Five-run sequential benchmarks completed.
- MPI scanner implemented.
- MPI file distribution and result collection implemented.
- Five-run MPI benchmarks completed using two processes.
- Initial sequential and MPI performance comparison completed.
- Performance results documented.
- Tkinter GUI development pending.
- Further performance evaluation and optimization pending.

## 12. Future Work

Future development will focus on:

- Developing a Tkinter-based graphical user interface.
- Integrating sequential and MPI scanning into one application.
- Adding performance comparison charts.
- Testing additional MPI process counts.
- Evaluating scalability on larger datasets.
- Improving workload distribution and performance.

## 13. Repository

GitHub Repository:

https://github.com/Malikaiqbal25/Distributed-YARA-Scanning-MPI

---

**Project:** Distributed YARA Scanning Using MPI  
**Course:** CS-426 Parallel and Distributed Computing  
**Semester:** Fall 2026
