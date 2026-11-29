
# Refined Parallelization and Mapping Plan

## 1. Parallelization Strategy

The project will use data parallelism through MPI (Message Passing Interface).

The dataset contains multiple independent files. Since each file can be scanned separately, files can be distributed among multiple MPI processes.

## 2. Process Decomposition

The workload will be divided into smaller batches of files.

- Each MPI process will receive a portion of the dataset.
- Every process will independently scan its assigned files.
- All processes will use the same YARA rules.
- Scanning tasks can run concurrently.

## 3. Process Mapping

The MPI implementation will initially use a master-worker approach.

### Master Process (Rank 0)

- Collects the dataset file paths.
- Distributes file batches among MPI processes.
- Receives scanning results.
- Combines results into a final report.

### Worker Processes

- Receive their assigned file batches.
- Scan files using the YARA engine.
- Return results to the master process.

## 4. MPI Communication

The implementation will use MPI communication operations:

- Scatter: Distribute file batches.
- Gather: Collect scanning results.
- Barrier: Synchronize processes before timing.
- Broadcast: Share common configuration information if required.

## 5. Dataset Sizes

The following dataset sizes will be used for performance evaluation:

| Dataset | Number of Files |
|---|---:|
| Small | 1,000 |
| Medium | 5,000 |
| Large | 10,000 |

All datasets are generated locally using harmless synthetic files.

## 6. Performance Measurement

Sequential and MPI implementations will be evaluated using the same datasets and YARA rules.

The evaluation will include:

- Execution time
- Number of scanned files
- Number of matches
- Number of clean files
- Scanning errors
- Speedup
- Parallel efficiency

Speedup = Sequential Execution Time / MPI Execution Time

Efficiency = Speedup / Number of MPI Processes

Each configuration will be tested multiple times to reduce the effect of timing variation.

## 7. Initial Sequential Baseline

Five sequential benchmark runs were performed for each dataset on the Ubuntu virtual machine.

| Dataset | Files | Average Time (seconds) |
|---|---:|---:|
| Small | 1,000 | 0.060016 |
| Medium | 5,000 | 0.384639 |
| Large | 10,000 | 0.845527 |

No scanning errors were reported.

MPI performance results will be added after implementation and testing.

## 8. Hardware and Execution Environment

Initial development and testing are being performed inside an Ubuntu virtual machine.

The first MPI experiments will run multiple processes on the same virtual machine. This is single-node MPI execution, not multi-node distributed execution.

## 9. Fair Comparison Methodology

- Both implementations will use identical datasets.
- Both implementations will use the same YARA rules.
- The number of scanned files and results will be verified.
- MPI communication and distribution overhead will be considered.
- Execution times will be measured consistently.
- No speedup claims will be made until actual MPI results are available.

## 10. Limitations

The initial implementation is limited to a single Ubuntu virtual machine. Performance may vary depending on available CPU resources, memory, and MPI process count.

Future testing may extend the implementation to multiple machines.
