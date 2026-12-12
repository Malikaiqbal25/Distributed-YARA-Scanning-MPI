import tkinter as tk
import threading
import subprocess
import csv
import time
import sys
from datetime import datetime
from tkinter import ttk, filedialog, messagebox
from pathlib import Path


class ScannerPage(tk.Frame):

    def __init__(self, parent, dashboard):
        super().__init__(parent, bg=dashboard.colors["bg"])
        self.dashboard = dashboard
        self.dataset_path = tk.StringVar()
        self.method = tk.StringVar(value="Sequential")
        self.processes = tk.IntVar(value=4)
        self.project_root = Path(__file__).resolve().parents[1]
        self.dataset_category = tk.StringVar(value="Benchmark")
        self.dataset_choice = tk.StringVar(value="Small")
        self.build_ui()

    def build_ui(self):
        c = self.dashboard.colors

        tk.Label(
            self, text="Configure File Scan",
            bg=c["bg"], fg=c["text"],
            font=("Arial", 20, "bold")
        ).pack(anchor="w", padx=30, pady=(15, 5))

        tk.Label(
            self, text="Select a dataset and scanning engine.",
            bg=c["bg"], fg=c["muted"],
            font=("Arial", 10)
        ).pack(anchor="w", padx=30, pady=(0, 25))

        panel = tk.Frame(
            self, bg=c["card"],
            highlightbackground=c["border"],
            highlightthickness=1
        )
        panel.pack(fill="x", padx=30, pady=10)

        tk.Label(
            panel, text="DATASET CATEGORY",
            bg=c["card"], fg=c["text"],
            font=("Arial", 10, "bold")
        ).pack(anchor="w", padx=20, pady=(20, 8))

        self.category_box = ttk.Combobox(
            panel, textvariable=self.dataset_category,
            values=["Benchmark", "Matched Files", "Clean Files",
                    "Weak Scaling", "Generated Test", "Custom Folder"],
            state="readonly", width=28
        )
        self.category_box.pack(anchor="w", padx=20, pady=(0, 12))
        self.category_box.bind("<<ComboboxSelected>>", self.update_dataset_options)

        tk.Label(
            panel, text="SELECT DATASET",
            bg=c["card"], fg=c["text"],
            font=("Arial", 10, "bold")
        ).pack(anchor="w", padx=20, pady=(5, 8))

        dataset_row = tk.Frame(panel, bg=c["card"])
        dataset_row.pack(fill="x", padx=20)

        self.dataset_box = ttk.Combobox(
            dataset_row, textvariable=self.dataset_choice,
            state="readonly", width=25
        )
        self.dataset_box.pack(side="left")
        self.dataset_box.bind("<<ComboboxSelected>>", self.select_dataset)

        tk.Button(
            dataset_row, text="Browse Custom Folder",
            command=self.browse_folder, cursor="hand2"
        ).pack(side="left", padx=12)

        tk.Label(
            panel, textvariable=self.dataset_path,
            bg=c["card"], fg=c["muted"],
            font=("Arial", 8), wraplength=850
        ).pack(anchor="w", padx=20, pady=(10, 15))

        tk.Label(
            panel, text="SCANNING METHOD",
            bg=c["card"], fg=c["text"],
            font=("Arial", 10, "bold")
        ).pack(anchor="w", padx=20, pady=(15, 8))

        method_row = tk.Frame(panel, bg=c["card"])
        method_row.pack(fill="x", padx=20, pady=(0, 15))

        self.method_box = ttk.Combobox(
            method_row, textvariable=self.method,
            values=["Sequential", "MPI", "Multiprocessing"],
            state="readonly", width=25
        )
        self.method_box.pack(side="left")
        self.method_box.bind(
            "<<ComboboxSelected>>",
            lambda event: self.update_process_state()
        )

        process_row = tk.Frame(panel, bg=c["card"])
        process_row.pack(fill="x", padx=20, pady=(10, 15))

        tk.Label(
            process_row, text="Processes:",
            bg=c["card"], fg=c["text"],
            font=("Arial", 10)
        ).pack(side="left")

        self.process_box = ttk.Combobox(
            process_row, textvariable=self.processes,
            values=[1, 2, 3, 4],
            width=7, state="readonly"
        )
        self.process_box.pack(side="left", padx=12)

        self.start_button = tk.Button(
            self, text="▶   START SCAN",
            command=self.start_scan,
            bg=c["green"], fg="white",
            activebackground=c["green"],
            activeforeground="white",
            font=("Arial", 11, "bold"),
            relief="flat", padx=25, pady=13,
            cursor="hand2"
        )
        self.start_button.pack(anchor="w", padx=30, pady=25)

        self.status_label = tk.Label(
            self, text="Ready — select a dataset to begin.",
            bg=c["bg"], fg=c["muted"],
            font=("Arial", 10)
        )
        self.status_label.pack(anchor="w", padx=30)

        self.progress = ttk.Progressbar(
            self, mode="indeterminate", length=500
        )
        self.progress.pack(anchor="w", padx=30, pady=12)

    def update_dataset_options(self, event=None):
        options = {
            "Benchmark": ["Small", "Medium", "Large"],
            "Matched Files": ["Matched"],
            "Clean Files": ["Clean"],
            "Weak Scaling": ["P1", "P2", "P3", "P4"],
            "Generated Test": ["Generated Test"],
            "Custom Folder": ["Browse for folder"]
        }
        choices = options[self.dataset_category.get()]
        self.dataset_box["values"] = choices
        self.dataset_choice.set(choices[0])
        self.select_dataset()

    def select_dataset(self, event=None):
        paths = {
            ("Benchmark", "Small"): "dataset/benchmarks/small",
            ("Benchmark", "Medium"): "dataset/benchmarks/medium",
            ("Benchmark", "Large"): "dataset/benchmarks/large",
            ("Matched Files", "Matched"): "dataset/matched",
            ("Clean Files", "Clean"): "dataset/clean",
            ("Weak Scaling", "P1"): "dataset/weak_scaling/p1",
            ("Weak Scaling", "P2"): "dataset/weak_scaling/p2",
            ("Weak Scaling", "P3"): "dataset/weak_scaling/p3",
            ("Weak Scaling", "P4"): "dataset/weak_scaling/p4",
            ("Generated Test", "Generated Test"): "dataset/generated_test"
        }
        relative = paths.get((
            self.dataset_category.get(), self.dataset_choice.get()
        ))
        if relative:
            self.dataset_path.set(str(self.project_root / relative))
        elif self.dataset_category.get() == "Custom Folder":
            self.dataset_path.set("")

    def browse_folder(self):
        folder = filedialog.askdirectory(
            initialdir=str(Path.cwd() / "dataset")
        )
        if folder:
            self.dataset_category.set("Custom Folder")
            self.dataset_box["values"] = ["Browse for folder"]
            self.dataset_choice.set("Browse for folder")
            self.dataset_path.set(folder)

    def update_process_state(self):
        if self.method.get() == "Sequential":
            self.process_box.configure(state="disabled")
        else:
            self.process_box.configure(state="readonly")

    def start_scan(self):
        dataset = Path(self.dataset_path.get()).expanduser()

        if not dataset.is_dir():
            messagebox.showerror("Invalid Dataset", "Please select a valid dataset folder.")
            return

        file_count = sum(1 for f in dataset.rglob("*") if f.is_file())
        if file_count == 0:
            messagebox.showerror("Empty Dataset", "The selected folder contains no files.")
            return

        method = self.method.get()
        processes = int(self.processes.get())

        project_root = Path(__file__).resolve().parents[1]
        output_dir = project_root / "results" / "gui_scans"
        output_dir.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_csv = output_dir / f"{method.lower()}_{timestamp}.csv"

        if method == "Sequential":
            command = [
                sys.executable, "-m", "backend.sequential",
                "--dataset", str(dataset),
                "--output", str(output_csv)
            ]
        elif method == "Multiprocessing":
            command = [
                sys.executable, "-m", "backend.multiprocessing_scanner",
                "--dataset", str(dataset),
                "--processes", str(processes),
                "--output", str(output_csv)
            ]
        else:
            command = [
                "mpirun", "-np", str(processes),
                sys.executable, "-m", "backend.mpi_scanner",
                "--dataset", str(dataset),
                "--output", str(output_csv)
            ]

        self.start_button.configure(state="disabled")
        self.status_label.configure(text=f"Running {method} scanner...")
        self.progress.start(12)

        threading.Thread(
            target=self.run_scan,
            args=(command, output_csv, method, dataset.name, processes),
            daemon=True
        ).start()

    def run_scan(self, command, output_csv, method, dataset_name, processes):
        project_root = Path(__file__).resolve().parents[1]

        try:
            scan_start = time.perf_counter()
            completed = subprocess.run(
                command,
                cwd=project_root,
                capture_output=True,
                text=True,
                timeout=3600
            )

            execution_seconds = time.perf_counter() - scan_start

            if completed.returncode != 0:
                details = completed.stderr.strip() or completed.stdout.strip()
                raise RuntimeError(details or f"{method} scanner exited with an error.")

            if not output_csv.exists():
                raise RuntimeError("Scanner finished but did not create its CSV report.")

            counts = {
                "total_files": 0,
                "matched_files": 0,
                "clean_files": 0,
                "error_files": 0
            }

            with output_csv.open(newline="", encoding="utf-8") as file:
                for row in csv.DictReader(file):
                    counts["total_files"] += 1
                    if row["status"] == "MATCH":
                        counts["matched_files"] += 1
                    elif row["status"] == "NO MATCH":
                        counts["clean_files"] += 1
                    elif row["status"] == "ERROR":
                        counts["error_files"] += 1

            counts["csv_file"] = str(output_csv)
            counts["method"] = method
            counts["dataset"] = dataset_name
            counts["processes"] = processes if method != "Sequential" else 1
            counts["timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            counts["execution_seconds"] = f"{execution_seconds:.3f}"

            history_path = project_root / "results" / "gui_scan_history.csv"
            history_path.parent.mkdir(parents=True, exist_ok=True)
            history_fields = [
                "timestamp", "method", "dataset", "processes",
                "execution_seconds", "total_files", "matched_files",
                "clean_files", "error_files", "csv_file"
            ]
            history_record = {
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "method": method,
                "dataset": dataset_name,
                "processes": processes if method != "Sequential" else 1,
                "execution_seconds": f"{execution_seconds:.6f}",
                "total_files": counts["total_files"],
                "matched_files": counts["matched_files"],
                "clean_files": counts["clean_files"],
                "error_files": counts["error_files"],
                "csv_file": output_csv.name
            }

            write_header = not history_path.exists()
            with history_path.open("a", newline="", encoding="utf-8") as history:
                writer = csv.DictWriter(history, fieldnames=history_fields)
                if write_header:
                    writer.writeheader()
                writer.writerow(history_record)

            self.after(0, lambda: self.scan_finished(counts))

        except Exception as error:
            self.after(0, lambda msg=str(error): self.scan_failed(msg))

    def scan_finished(self, summary):
        self.progress.stop()
        self.start_button.configure(state="normal")

        self.dashboard.set_scan_results(summary)

        self.status_label.configure(
            text=(
                f"Completed: {summary['total_files']} files | "
                f"MATCH: {summary['matched_files']} | "
                f"NO MATCH: {summary['clean_files']} | "
                f"ERROR: {summary['error_files']}"
            )
        )

        messagebox.showinfo(
            "Scan Completed",
            f"Scanner: {summary['method']}\n"
            f"Total files: {summary['total_files']}\n"
            f"MATCH: {summary['matched_files']}\n"
            f"NO MATCH: {summary['clean_files']}\n"
            f"ERROR: {summary['error_files']}\n"
            f"Execution time: {summary.get('execution_seconds', 'Recorded in history')}\n\n"
            f"CSV report:\n{summary['csv_file']}"
        )

    def scan_failed(self, error):
        self.progress.stop()
        self.start_button.configure(state="normal")
        self.status_label.configure(text="Scan failed. See error message.")
        messagebox.showerror("Scan Failed", error)
