
# Distributed YARA Scanning Using MPI

## 1. Project Overview

This project implements a distributed file-scanning system using YARA and the Message Passing Interface (MPI).

The system scans files using predefined YARA rules. It first implements a sequential scanning approach and then extends the system using MPI for parallel execution.

The project uses harmless, self-generated synthetic files for testing and benchmarking.

## 2. Technologies Used

- Python 3.10+
- YARA
- yara-python
- Open MPI
- mpi4py
- Tkinter
- Matplotlib

## 3. Project Setup

### Clone the Repository

```bash
git clone https://github.com/Malikaiqbal25/Distributed-YARA-Scanning-MPI.git
cd Distributed-YARA-Scanning-MPI
```

### Install System Dependencies

```bash
sudo apt update
sudo apt install python3 python3-venv python3-dev python3-tk libyara-dev libffi-dev openmpi-bin libopenmpi-dev
```

### Create and Activate Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### Install Python Libraries

```bash
pip install yara-python mpi4py matplotlib
```

## 4. Sequential Implementation

The sequential scanner processes files one by one using the YARA engine.

Run the scanner:

```bash
python -m backend.sequential --dataset dataset/benchmarks/small --output results/sequential_small.csv
```

## 5. Synthetic Dataset Generation

The project generates harmless synthetic datasets in three sizes.

```bash
python utils/dataset_generator.py --count 1000 --output dataset/benchmarks/small

python utils/dataset_generator.py --count 5000 --output dataset/benchmarks/medium

python utils/dataset_generator.py --count 10000 --output dataset/benchmarks/large
```

## 6. Sequential Benchmarking

Run five benchmark repetitions for each dataset:

```bash
python -m utils.run_sequential_benchmarks
```

### Initial Baseline Results

Each dataset was scanned five times on the Ubuntu virtual machine.

| Dataset | Files | Average Time (seconds) |
|---|---:|---:|
| Small | 1,000 | 0.060016 |
| Medium | 5,000 | 0.384639 |
| Large | 10,000 | 0.845527 |

All scans completed with zero errors.

These are initial sequential baseline measurements. MPI performance and speedup will be evaluated after implementing the parallel scanner.

## 7. Refined Parallelization Plan

The planned parallel implementation uses MPI-based data parallelism.

- Rank 0 will coordinate file distribution and result collection.
- The dataset will be divided into batches.
- MPI processes will scan their assigned files independently.
- Each process will use the same YARA rules.
- Results will be gathered by the root process.
- The root process will generate the final CSV report.

The implementation will compare sequential and MPI execution using the same datasets.

## 8. Performance Evaluation

The project will evaluate:

- Total files scanned
- Matched files
- Clean files
- Scanning errors
- Wall-clock execution time
- Speedup
- Parallel efficiency

Speedup:

`Speedup = Sequential Time / MPI Time`

Parallel Efficiency:

`Efficiency = Speedup / Number of Processes`

## 9. Testing and Ethical Considerations

Only harmless synthetic training files are used for testing. The YARA rule detects a predefined test string and does not establish that a file is actual malware.

The project is intended for academic research and performance evaluation.

## 10. Current Development Status

- YARA engine implemented.
- Sequential scanner implemented.
- Synthetic dataset generator implemented.
- Initial sequential benchmarks completed.
- MPI scanner and GUI development are planned next.
