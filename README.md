# Distributed YARA Scanning Using MPI

## 1. Project Overview

This project implements and evaluates parallel file scanning using YARA and parallel computing techniques.

The main objective is to compare a sequential YARA scanner with two parallel implementations:

- MPI-based distributed scanning
- Python Multiprocessing-based parallel scanning

The project evaluates execution time, speedup, parallel efficiency, scalability, and correctness across different synthetic dataset sizes.

All experiments use harmless, self-generated synthetic files. No real malware samples are required.

## 2. Technologies Used

- Python 3.10+
- YARA
- yara-python
- Open MPI
- mpi4py
- Python Multiprocessing
- Tkinter (graphical user interface)
- Matplotlib (performance visualization)

## 3. Project Structure

```text
Distributed-YARA-Scanning-MPI/
├── backend/
│   ├── sequential.py
│   ├── mpi_scanner.py
│   ├── multiprocessing_scanner.py
│   ├── yara_engine.py
│   └── performance.py
├── gui/
│   ├── dashboard.py
│   ├── scanner_page.py
│   ├── results_page.py
│   ├── performance_page.py
│   └── history_page.py
├── rules/
│   └── rules.yar
├── utils/
│   ├── dataset_generator.py
│   ├── generate_test_dataset.py
│   ├── compare_scanner_csv.py
│   ├── run_sequential_benchmarks.py
│   ├── run_mpi_benchmarks.py
│   ├── run_multiprocessing_benchmarks.py
│   ├── generate_performance_report.py
│   ├── generate_performance_graphs.py
│   ├── generate_strong_scaling_report.py
│   ├── run_weak_scaling_benchmarks.py
│   └── generate_weak_scaling_report.py
├── dataset/
│   ├── benchmarks/
│   ├── clean/
│   ├── matched/
│   ├── generated_test/
│   └── weak_scaling/
│       ├── p1/
│       ├── p2/
│       ├── p3/
│       └── p4/
├── results/
│   ├── sequential_benchmark_summary.csv
│   ├── mpi_benchmark_summary.csv
│   ├── multiprocessing_benchmark_summary.csv
│   ├── performance_comparison.csv
│   ├── strong_scaling_comparison.csv
│   ├── graphs/
│   │   ├── 01_performance_comparison.png
│   │   ├── 02_mpi_median_speedup.png
│   │   ├── 03_multiprocessing_median_speedup.png
│   │   ├── 04_mpi_median_efficiency_percent.png
│   │   ├── 05_multiprocessing_median_efficiency_percent.png
│   │   ├── 06_weak_scaling_runtime.png
│   │   └── 07_weak_scaling_efficiency.png
│   └── weak_scaling/
│       ├── weak_scaling_summary.csv
│       ├── weak_scaling_efficiency.csv
│       └── individual run CSV files (40 runs)
├── docs/
│   └── PARALLELIZATION_PLAN.md
├── reports/
├── compare_results.py
├── main.py
├── requirements.txt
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
pip install -r requirements.txt
```

## 5. YARA Detection Rule

The project uses a custom YARA rule named `Suspicious_Test_Pattern`.

It detects a harmless synthetic text marker:

`SUSPICIOUS_TEST_PATTERN`

A MATCH indicates that the synthetic marker was found. It does not indicate detection of an actual malware sample.

## 6. Synthetic Dataset Generation

Three synthetic datasets are used for the main strong-scaling experiments.

| Dataset | Total Files | Matched Files | Clean Files |
|---|---:|---:|---:|
| Small | 1,000 | 100 | 900 |
| Medium | 5,000 | 500 | 4,500 |
| Large | 10,000 | 1,000 | 9,000 |

Generate the datasets using:

```bash
python3 -m utils.dataset_generator --count 1000 --output dataset/benchmarks/small

python3 -m utils.dataset_generator --count 5000 --output dataset/benchmarks/medium

python3 -m utils.dataset_generator --count 10000 --output dataset/benchmarks/large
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
python3 -m backend.sequential --dataset dataset/benchmarks/small --output results/sequential_results.csv
```

### Sequential Benchmarking

Five benchmark repetitions are performed for each dataset.

Run:

```bash
python3 -m utils.run_sequential_benchmarks
```

### Sequential Benchmark Results

Latest benchmark results from the four-vCPU Ubuntu VM:

| Dataset | Files | Average Time (s) | Median Time (s) |
|---|---:|---:|---:|
| Small | 1,000 | 0.073898 | 0.075265 |
| Medium | 5,000 | 0.277324 | 0.278389 |
| Large | 10,000 | 0.604525 | 0.556745 |

## 8. MPI Implementation

The MPI scanner distributes file-scanning tasks across multiple processes.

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

Example using four processes:

```bash
mpirun -np 4 python3 -m backend.mpi_scanner --dataset dataset/benchmarks/small --output results/mpi_small.csv
```

### MPI Benchmarking

Five repetitions are performed for every combination of dataset size and process count.

Process counts tested:

- 1 process
- 2 processes
- 3 processes
- 4 processes

Run:

```bash
python3 -m utils.run_mpi_benchmarks
```

### MPI Benchmark Results

Average and median execution times across five runs:

| Dataset | Processes | Average Time (s) | Median Time (s) |
|---|---:|---:|---:|
| Small | 1 | 0.134589 | 0.070883 |
| Small | 2 | 0.042940 | 0.037415 |
| Small | 3 | 0.024218 | 0.023168 |
| Small | 4 | 0.023395 | 0.021492 |
| Medium | 1 | 0.721577 | 0.390819 |
| Medium | 2 | 0.234771 | 0.218936 |
| Medium | 3 | 0.177453 | 0.190018 |
| Medium | 4 | 0.152623 | 0.140334 |
| Large | 1 | 1.556469 | 0.799881 |
| Large | 2 | 0.441259 | 0.382019 |
| Large | 3 | 0.395178 | 0.381358 |
| Large | 4 | 0.277581 | 0.274826 |

The benchmark summary is saved in:

`results/mpi_benchmark_summary.csv`

## 9. Python Multiprocessing Implementation

The second parallel implementation uses Python's Multiprocessing module.

It distributes file-scanning tasks among multiple worker processes using a process pool.

### Parallelization Strategy

1. The main process discovers the dataset files.
2. A multiprocessing pool is created with the selected number of workers.
3. Each worker initializes its own YARA engine.
4. Files are distributed among workers using the pool.
5. Each worker independently scans its assigned files.
6. Results are collected by the main process.
7. The final results are written to a CSV report.

### Run the Multiprocessing Scanner

Example using four processes:

```bash
python3 -m backend.multiprocessing_scanner --dataset dataset/benchmarks/small --processes 4 --output results/multiprocessing_small.csv
```

### Multiprocessing Benchmarking

Five repetitions are performed for every combination of dataset size and process count.

Process counts tested:

- 1 process
- 2 processes
- 3 processes
- 4 processes

Run:

```bash
python3 -m utils.run_multiprocessing_benchmarks
```

### Multiprocessing Benchmark Results

Average and median execution times across five runs:

| Dataset | Processes | Average Time (s) | Median Time (s) |
|---|---:|---:|---:|
| Small | 1 | 0.097416 | 0.094172 |
| Small | 2 | 0.077799 | 0.077510 |
| Small | 3 | 0.073936 | 0.073236 |
| Small | 4 | 0.070201 | 0.071953 |
| Medium | 1 | 0.438989 | 0.444862 |
| Medium | 2 | 0.267034 | 0.253444 |
| Medium | 3 | 0.240745 | 0.261201 |
| Medium | 4 | 0.174977 | 0.174040 |
| Large | 1 | 0.745455 | 0.711631 |
| Large | 2 | 0.446033 | 0.436146 |
| Large | 3 | 0.363057 | 0.361142 |
| Large | 4 | 0.326870 | 0.330406 |

The benchmark summary is saved in:

`results/multiprocessing_benchmark_summary.csv`

## 10. Performance Evaluation

Performance evaluation includes execution time, speedup, parallel efficiency, and strong scaling.

### Speedup

Speedup measures how much faster a parallel configuration performs compared with its one-process baseline.

`Speedup = T1 / Tp`

Where:

- T1 = execution time using one process in the same parallel paradigm.
- Tp = execution time using p processes.

### Parallel Efficiency

Parallel efficiency measures how effectively the available processes are utilized.

`Efficiency = (Speedup / Number of Processes) × 100`

### Strong Scaling

Strong scaling evaluates how execution time changes when the number of processes increases while the total workload remains fixed.

The experiments use three fixed datasets:

- Small: 1,000 files
- Medium: 5,000 files
- Large: 10,000 files

Each dataset is tested using 1, 2, 3, and 4 processes.

### MPI Strong Scaling Results

Median speedup relative to the one-process MPI baseline:

| Dataset | 1 Process | 2 Processes | 3 Processes | 4 Processes |
|---|---:|---:|---:|---:|
| Small | 1.000× | 1.895× | 3.060× | 3.298× |
| Medium | 1.000× | 1.785× | 2.057× | 2.785× |
| Large | 1.000× | 2.094× | 2.097× | 2.910× |

### Multiprocessing Strong Scaling Results

Median speedup relative to the one-process Multiprocessing baseline:

| Dataset | 1 Process | 2 Processes | 3 Processes | 4 Processes |
|---|---:|---:|---:|---:|
| Small | 1.000× | 1.215× | 1.286× | 1.309× |
| Medium | 1.000× | 1.755× | 1.703× | 2.556× |
| Large | 1.000× | 1.632× | 1.971× | 2.154× |

### Strong Scaling Analysis

The measured results show:

- MPI achieved its highest median speedup of 3.298× on the Small dataset with four processes.
- MPI achieved 2.785× on Medium and 2.910× on Large with four processes.
- Multiprocessing achieved its highest median speedup of 2.556× on Medium with four processes.
- Multiprocessing showed limited improvement on the Small dataset because process-pool overhead has a greater impact on smaller workloads.
- Larger workloads generally provide more opportunity for parallel execution to offset process-management overhead.

The strong scaling report is generated using:

```bash
python3 -m utils.generate_strong_scaling_report
```

The combined results are saved in:

`results/strong_scaling_comparison.csv`
│   ├── graphs/
│   │   ├── 01_performance_comparison.png
│   │   ├── 02_mpi_median_speedup.png
│   │   ├── 03_multiprocessing_median_speedup.png
│   │   ├── 04_mpi_median_efficiency_percent.png
│   │   ├── 05_multiprocessing_median_efficiency_percent.png
│   │   ├── 06_weak_scaling_runtime.png
│   │   └── 07_weak_scaling_efficiency.png

### Weak Scaling

Weak scaling evaluates performance when workload increases proportionally with the number of processes. These experiments used 1,000 files per process, with 1, 2, 3, and 4 processes. Each configuration was executed five times for both MPI and Python Multiprocessing, resulting in 40 benchmark runs.

| Processes | Total Files | Matched | Clean |
|---:|---:|---:|---:|
| 1 | 1,000 | 100 | 900 |
| 2 | 2,000 | 200 | 1,800 |
| 3 | 3,000 | 300 | 2,700 |
| 4 | 4,000 | 400 | 3,600 |

### Weak Scaling Results

Median execution time in seconds:

| Processes | Total Files | MPI (s) | Multiprocessing (s) |
|---:|---:|---:|---:|
| 1 | 1,000 | 0.088547 | 0.092898 |
| 2 | 2,000 | 0.079669 | 0.101715 |
| 3 | 3,000 | 0.089812 | 0.125644 |
| 4 | 4,000 | 0.134241 | 0.206516 |

### Weak Scaling Efficiency

Weak scaling efficiency is calculated using the one-process execution time as the baseline:

`Weak Scaling Efficiency = (T1 / Tp) × 100`

| Processes | MPI Efficiency | Multiprocessing Efficiency |
|---:|---:|---:|
| 1 | 100.00% | 100.00% |
| 2 | 111.14% | 91.33% |
| 3 | 98.59% | 73.94% |
| 4 | 65.96% | 44.98% |

### Weak Scaling Analysis

MPI maintained relatively stable execution times up to three processes, while its execution time increased at four processes. Multiprocessing showed a gradual increase in execution time as workload and process count increased.

At four processes, MPI achieved 65.96% weak scaling efficiency, compared with 44.98% for Multiprocessing.

The MPI efficiency value of 111.14% at two processes is above 100%. This can occur due to measurement variation and should not be interpreted as proof of genuine superlinear scaling.

All experiments were conducted on a single Ubuntu virtual machine allocated four vCPUs. Therefore, these results evaluate workload scaling on one machine and do not demonstrate execution across multiple nodes.

The weak scaling benchmark and report can be reproduced using:

```bash
python3 -m utils.run_weak_scaling_benchmarks
python3 -m utils.generate_weak_scaling_report
```

Generated reports and individual benchmark CSV files are stored in `results/weak_scaling/`.

### Performance Graphs

The following graphs visualize the measured performance, strong scaling, and weak scaling results.

#### Sequential vs Parallel Performance
![Sequential vs Parallel Performance](results/graphs/01_performance_comparison.png)

#### MPI Strong Scaling Speedup
![MPI Median Speedup](results/graphs/02_mpi_median_speedup.png)

#### Multiprocessing Strong Scaling Speedup
![Multiprocessing Median Speedup](results/graphs/03_multiprocessing_median_speedup.png)

#### MPI Parallel Efficiency
![MPI Median Efficiency](results/graphs/04_mpi_median_efficiency_percent.png)

#### Multiprocessing Parallel Efficiency
![Multiprocessing Median Efficiency](results/graphs/05_multiprocessing_median_efficiency_percent.png)

#### Weak Scaling Runtime
![Weak Scaling Runtime](results/graphs/06_weak_scaling_runtime.png)

#### Weak Scaling Efficiency
![Weak Scaling Efficiency](results/graphs/07_weak_scaling_efficiency.png)

All graphs can be regenerated using:

```bash
python3 -m utils.generate_performance_graphs
```

### Measurement Considerations

The timing boundaries differ between implementations:

- Sequential timing measures the scanning loop.
- MPI timing includes distributed scanning and result gathering.
- Multiprocessing timing includes process-pool creation, worker initialization, scanning, and pool shutdown.

Therefore, within-paradigm speedup is used for strong scaling analysis. Direct comparisons between paradigms should be interpreted cautiously because their measured execution intervals are not identical.

Median values are emphasized in the analysis because some benchmark repetitions contain unusually high execution times.

## 11. Correctness Verification

Both parallel implementations are compared against the sequential scanner using the file-by-file comparison script.

The comparison checks:

- Whether both implementations scanned the same file paths.
- Whether each file received the same MATCH or NO MATCH status.
- The total number of mismatches.

### MPI Correctness Results

All three datasets were verified using 1, 2, 3, and 4 MPI processes.

| Dataset | Files | Processes Tested | Matching Results | Mismatches |
|---|---:|---|---:|---:|
| Small | 1,000 | 1, 2, 3, 4 | 1,000 per configuration | 0 |
| Medium | 5,000 | 1, 2, 3, 4 | 5,000 per configuration | 0 |
| Large | 10,000 | 1, 2, 3, 4 | 10,000 per configuration | 0 |

Total MPI file-result comparisons: 64,000.

### Multiprocessing Correctness Results

All three datasets were verified using 1, 2, 3, and 4 worker processes.

| Dataset | Files | Processes Tested | Matching Results | Mismatches |
|---|---:|---|---:|---:|
| Small | 1,000 | 1, 2, 3, 4 | 1,000 per configuration | 0 |
| Medium | 5,000 | 1, 2, 3, 4 | 5,000 per configuration | 0 |
| Large | 10,000 | 1, 2, 3, 4 | 10,000 per configuration | 0 |

Total Multiprocessing file-result comparisons: 64,000.

**Combined verification: 128,000 file-result comparisons with zero mismatches.**

The comparison script is:

`compare_results.py`

Example:

```bash
python3 compare_results.py results/sequential_small.csv results/multiprocessing_small_4p_run5.csv
```

## 12. Graphical User Interface

The Tkinter GUI provides five pages:

- Dashboard
- Scanner
- Scan Results
- Performance Analysis
- Scan History

Launch the application from the project root using `python3 main.py`.

## 13. Experimental Environment

The experiments were conducted in an Ubuntu virtual machine.

| Component | Configuration |
|---|---|
| Operating System | Ubuntu Linux |
| Python | Python 3.10 |
| Allocated CPU Cores | 4 vCPUs |
| MPI Framework | Open MPI |
| MPI Python Library | mpi4py |
| Parallel Implementations | MPI and Multiprocessing |
| Benchmark Repetitions | 5 per configuration |

## 14. Testing and Ethical Considerations

The project uses harmless, self-generated synthetic files for testing.

No real malware samples are required for the current implementation.

The YARA rule detects a synthetic test string and is not intended to identify actual malware.

The project is developed for academic research, parallel computing education, and performance evaluation.

## 15. Current Development Status

- YARA engine implemented.
- Sequential scanner implemented.
- Synthetic dataset generator implemented.
- Five-run sequential benchmarks completed.
- MPI scanner implemented.
- MPI file distribution and result collection implemented.
- Five-run MPI benchmarks completed using 1–4 processes.
- Python Multiprocessing scanner implemented.
- Five-run Multiprocessing benchmarks completed using 1–4 processes.
- MPI and Multiprocessing correctness verification completed.
- 128,000 combined file-result comparisons verified with zero mismatches.
- Speedup and parallel efficiency calculated.
- Strong scaling analysis completed.
- Benchmark summary and performance comparison CSV reports generated.
- Weak scaling experiments completed for MPI and Multiprocessing using 1–4 processes and five repetitions per configuration.
- Seven performance graphs generated for performance comparison, speedup, efficiency, and weak scaling.
- Tkinter graphical user interface implemented.
- Dashboard, Scanner, Scan Results, Performance Analysis, and Scan History pages implemented.
- GUI scanner comparison utility and generated test dataset added.
- Professional project report pending.

## 16. Future Work

Future development will focus on:

- Evaluating scalability on larger workloads and across multiple nodes.
- Preparing the complete professional project report.
- Adding detailed trade-off analysis between MPI and Multiprocessing.
- Completing the computational parallelism mapping table.
- Further improving workload distribution and performance.

## 17. Repository

GitHub Repository:

https://github.com/Malikaiqbal25/Distributed-YARA-Scanning-MPI

---

**Project:** Distributed YARA Scanning Using MPI  
**Course:** CS-426 Parallel and Distributed Computing  
**Semester:** Fall 2026

