import csv
import tkinter as tk
from tkinter import ttk
from pathlib import Path
from datetime import datetime


class ScanHistoryPage(tk.Frame):
    def __init__(self, parent, dashboard):
        super().__init__(parent, bg=dashboard.colors["bg"])
        self.dashboard = dashboard
        self.root_dir = Path(__file__).resolve().parents[1]
        self.scan_dir = self.root_dir / "results" / "gui_scans"
        self.history_file = self.root_dir / "results" / "gui_scan_history.csv"
        self.build_ui()
        self.load_history()

    def build_ui(self):
        c = self.dashboard.colors

        top = tk.Frame(self, bg=c["bg"])
        top.pack(fill="x", padx=25, pady=(8, 15))

        tk.Label(
            top, text="Your GUI scan activity",
            bg=c["bg"], fg=c["muted"], font=("Arial", 10)
        ).pack(side="left")

        tk.Button(
            top, text="↻ Refresh",
            command=self.load_history,
            cursor="hand2", relief="flat",
            bg=c["blue"], fg="white",
            padx=14, pady=7
        ).pack(side="right")

        summary = tk.Frame(self, bg=c["bg"])
        summary.pack(fill="x", padx=20, pady=(0, 12))

        self.total_label = tk.Label(
            summary, text="Total Reports: 0",
            bg=c["card"], fg=c["text"],
            font=("Arial", 11, "bold"),
            padx=18, pady=13
        )
        self.total_label.pack(side="left", padx=6)

        self.recorded_label = tk.Label(
            summary, text="Timed Records: 0",
            bg=c["card"], fg=c["green"],
            font=("Arial", 11, "bold"),
            padx=18, pady=13
        )
        self.recorded_label.pack(side="left", padx=6)

        table_frame = tk.Frame(
            self, bg=c["card"],
            highlightbackground=c["border"],
            highlightthickness=1
        )
        table_frame.pack(fill="both", expand=True, padx=25, pady=8)

        columns = (
            "date", "method", "dataset", "processes",
            "time", "total", "matched", "clean", "errors"
        )

        self.table = ttk.Treeview(
            table_frame, columns=columns,
            show="headings", height=16
        )

        headings = {
            "date": "DATE / TIME",
            "method": "METHOD",
            "dataset": "DATASET",
            "processes": "PROCESSES",
            "time": "TIME (SEC)",
            "total": "TOTAL FILES",
            "matched": "MATCHED",
            "clean": "NO MATCH",
            "errors": "ERRORS"
        }

        widths = {
            "date": 145, "method": 125, "dataset": 120,
            "processes": 85, "time": 100, "total": 90,
            "matched": 85, "clean": 85, "errors": 75
        }

        for col in columns:
            self.table.heading(col, text=headings[col])
            self.table.column(col, width=widths[col], anchor="center")

        y_scroll = ttk.Scrollbar(
            table_frame, orient="vertical",
            command=self.table.yview
        )
        x_scroll = ttk.Scrollbar(
            table_frame, orient="horizontal",
            command=self.table.xview
        )

        self.table.configure(
            yscrollcommand=y_scroll.set,
            xscrollcommand=x_scroll.set
        )

        self.table.grid(row=0, column=0, sticky="nsew")
        y_scroll.grid(row=0, column=1, sticky="ns")
        x_scroll.grid(row=1, column=0, sticky="ew")

        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        self.note = tk.Label(
            self, text="Older reports may not contain timing or process metadata.",
            bg=c["bg"], fg=c["muted"], font=("Arial", 9)
        )
        self.note.pack(anchor="w", padx=28, pady=(5, 10))

    def load_history(self):
        for item in self.table.get_children():
            self.table.delete(item)

        metadata = {}
        if self.history_file.exists():
            with open(self.history_file, newline="", encoding="utf-8") as file:
                for row in csv.DictReader(file):
                    metadata[row["csv_file"]] = row

        reports = sorted(
            self.scan_dir.glob("*.csv"),
            key=lambda p: p.stat().st_mtime,
            reverse=True
        ) if self.scan_dir.exists() else []

        timed_count = 0

        for report in reports:
            info = metadata.get(report.name, {})

            try:
                with open(report, newline="", encoding="utf-8") as file:
                    rows = list(csv.DictReader(file))
            except (OSError, csv.Error):
                continue

            counts = {"MATCH": 0, "NO MATCH": 0, "ERROR": 0}
            for row in rows:
                status = row.get("status", "").strip()
                if status in counts:
                    counts[status] += 1

            method = info.get("method") or report.stem.split("_")[0].title()
            dataset = info.get("dataset") or "Legacy report"
            processes = info.get("processes") or "Not recorded"
            elapsed = info.get("execution_seconds") or "Not recorded"

            if elapsed != "Not recorded":
                timed_count += 1
                elapsed = f"{float(elapsed):.3f}"

            timestamp = info.get("timestamp", "")
            if not timestamp:
                try:
                    timestamp = datetime.fromtimestamp(
                        report.stat().st_mtime
                    ).strftime("%Y-%m-%d %H:%M")
                except OSError:
                    timestamp = "Unknown"

            self.table.insert(
                "", "end",
                values=(
                    timestamp, method, dataset, processes, elapsed,
                    len(rows), counts["MATCH"], counts["NO MATCH"],
                    counts["ERROR"]
                )
            )

        self.total_label.config(text=f"Total Reports: {len(reports)}")
        self.recorded_label.config(text=f"Timed Records: {timed_count}")
