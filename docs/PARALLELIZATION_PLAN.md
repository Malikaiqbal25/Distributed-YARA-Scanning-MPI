
# Refined Parallelization and Mapping Plan

## 1. Parallelization Strategy

The project uses data parallelism through MPI (Message Passing Interface).

The dataset contains multiple independent files. Since each file can be scanned separately, file paths are distributed among multiple MPI processes.

Each process independently scans its assigned files using the same YARA detection rules.

## 2. Process Decomposition

The workload is divided among MPI processes.

- Each MPI process receives a portion of the dataset.
- Every process independently scans its assigned files.
- All processes use the same YARA rules.
- File-scanning tasks execute concurrently.
- Results are collected and combined by the master process.

## 3. Process Mapping

The implementation follows a master-worker approach.

### Master Process (Rank 0)

- Collects dataset file paths.
- Distributes file paths among MPI processes.
- Coordinates the scanning operation.
- Receives scanning results.
- Combines results into a final report.

### Worker Processes

- Receive assigned file paths.
- Initialize the YARA engine.
- Scan assigned files independently.
- Return scanning results to the master process.

## 4. MPI Communication

The implementation uses the following MPI operations:

- **Scatter:** Distributes file paths among MPI processes.
- **Gather:** Collects scanning results from all processes.
- **Broadcast:** Shares dataset errors with all processes.
- **Barrier:** Synchronizes processes before performance timing.

## 5. Dataset Sizes

Three harmless synthetic datasets are used for performance evaluation.

| Dataset | Number of Files | Matched Files | Clean Files |
|---|---:|---:|---:|
| Small | 1,000 | 100 | 900 |
| Medium | 5,000 | 500 | 4,500 |
| Large | 10,000 | 1,000 | 9,000 |

Every tenth generated file contains the synthetic YARA detection marker.

No real malware samples are required.

## 6. Performance Measurement

Sequential and MPI implementations are evaluated using the same datasets and YARA rules.

The evaluation includes:

- Execution time
- Number of scanned files
- Number of matched files
- Number of clean files
- Scanning errors
- Speedup
- Parallel efficiency

Speedup:

Speedup = Sequential Execution Time / MPI Execution Time

Parallel Efficiency:

Efficiency = (Speedup / Number of MPI Processes) × 100

Five benchmark repetitions are performed for each dataset and process configuration. Average execution times are used for the performance comparison.

## 7. Sequential Baseline Results

Five sequential benchmark runs were performed for each dataset.

| Dataset | Files | Average Sequential Time |
|---|---:|---:|
| Small | 1,000 | 0.036113 seconds |
| Medium | 5,000 | 0.157810 seconds |
| Large | 10,000 | 0.309732 seconds |

No scanning errors were reported.

## 8. MPI Implementation and Benchmark Results

The MPI scanner was implemented using a master-worker architecture.

Experiments were performed using one and two MPI processes on the same Ubuntu virtual machine.

| Dataset | Files | Processes | Average MPI Time |
|---|---:|---:|---:|
| Small | 1,000 | 1 | 0.034018 seconds |
| Small | 1,000 | 2 | 0.020316 seconds |
| Medium | 5,000 | 1 | 0.171507 seconds |
| Medium | 5,000 | 2 | 0.084667 seconds |
| Large | 10,000 | 1 | 0.332152 seconds |
| Large | 10,000 | 2 | 0.190921 seconds |

All benchmark configurations completed successfully.

## 9. Performance Comparison and Analysis

### Calculated Performance Results

| Dataset | Processes | Speedup | Efficiency |
|---|---:|---:|---:|
| Small | 1 | 1.062x | 106.16% |
| Small | 2 | 1.778x | 88.88% |
| Medium | 1 | 0.920x | 92.01% |
| Medium | 2 | 1.864x | 93.19% |
| Large | 1 | 0.933x | 93.25% |
| Large | 2 | 1.622x | 81.12% |

### Observed vs Ideal Behaviour

The two-process MPI implementation achieved better average execution times than the sequential baseline across all three datasets.

The highest measured speedup was 1.864x on the medium dataset.

An ideal two-process implementation would achieve a speedup of 2x with 100% parallel efficiency.

The measured results are below ideal performance because of:

- MPI communication overhead.
- Process coordination and synchronization.
- Gathering results at the master process.
- Process-management overhead.
- Workload distribution and system-level variation.

The one-process MPI implementation does not consistently outperform the sequential implementation.

The efficiency value above 100% for the small one-process experiment reflects measurement variation and differences in timing boundaries. It does not indicate parallel scaling.

### Measurement Methodology Note

The sequential timer measures the scanning loop, whereas the MPI timer includes the distributed scanning loop and result gathering.

Dataset discovery, YARA engine initialization, and CSV writing are excluded from the timed intervals.

This timing distinction is a limitation of the preliminary comparison and should be considered when interpreting the results.

## 10. Correctness Verification

The MPI results were compared file by file against the sequential baseline.

The comparison script verifies that:

- Both implementations process the same file paths.
- Each file receives the same MATCH or NO MATCH status.
- No mismatches occur between sequential and MPI results.

### Correctness Results

| Dataset | Files | Processes | Matching Results | Mismatches | Status |
|---|---:|---:|---:|---:|---|
| Small | 1,000 | 1 | 1,000 | 0 | PASS |
| Small | 1,000 | 2 | 1,000 | 0 | PASS |
| Medium | 5,000 | 1 | 5,000 | 0 | PASS |
| Medium | 5,000 | 2 | 5,000 | 0 | PASS |
| Large | 10,000 | 1 | 10,000 | 0 | PASS |
| Large | 10,000 | 2 | 10,000 | 0 | PASS |

Total file-result comparisons: 32,000

Total mismatches: 0

All six correctness comparisons passed successfully.

The summary is stored in:

`results/correctness_summary.csv`

## 11. Hardware and Execution Environment

Development and testing were performed inside an Ubuntu virtual machine.

- Operating system: Ubuntu 22.04
- Python version: Python 3.10.12
- MPI implementation: Open MPI
- Available virtual CPUs: 2
- MPI process configurations tested: 1 and 2
- Execution environment: Single-node MPI

These experiments use multiple MPI processes on one virtual machine. They do not represent multi-node cluster execution.

## 12. Limitations

- Testing is limited to one Ubuntu virtual machine.
- Only one and two MPI processes were evaluated.
- Performance may vary with CPU resources, memory, and system load.
- Synthetic datasets are used instead of real malware samples.
- Sequential and MPI timing boundaries are not completely identical.
- GUI integration and performance visualization remain pending.

## 13. Future Work

Future development will focus on:

- Developing a Tkinter-based graphical user interface.
- Integrating sequential and MPI scanning into one application.
- Adding performance comparison charts.
- Evaluating larger datasets.
- Testing additional process counts on suitable hardware.
- Improving workload distribution.
- Exploring multi-node MPI execution.

---

**Project:** Distributed YARA Scanning Using MPI  
**Course:** CS-426 Parallel and Distributed Computing  
**Semester:** Fall 2026

