import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
import csv
import shutil


class ResultsPage(tk.Frame):
    def __init__(self, parent, dashboard):
        super().__init__(parent, bg=dashboard.colors["bg"])
        self.dashboard = dashboard
        self.root = Path(__file__).resolve().parents[1]
        self.report_dir = self.root / "results" / "gui_scans"
        self.current_file = None
        self.rows = []
        self.build_ui()
        self.load_reports()

    def build_ui(self):
        c = self.dashboard.colors

        top = tk.Frame(self, bg=c["bg"])
        top.pack(fill="x", padx=30, pady=10)

        tk.Label(
            top, text="SELECT SCAN REPORT",
            bg=c["bg"], fg=c["text"],
            font=("Arial", 10, "bold")
        ).pack(anchor="w", pady=(5, 8))

        row = tk.Frame(top, bg=c["bg"])
        row.pack(fill="x")

        self.report_box = ttk.Combobox(
            row, state="readonly", width=55
        )
        self.report_box.pack(side="left")
        self.report_box.bind(
            "<<ComboboxSelected>>", self.load_selected_report
        )

        tk.Button(
            row, text="Refresh",
            command=self.load_reports
        ).pack(side="left", padx=8)

        tk.Button(
            row, text="Export CSV",
            command=self.export_csv
        ).pack(side="left", padx=5)

        self.summary = tk.Frame(self, bg=c["bg"])
        self.summary.pack(fill="x", padx=25, pady=15)

        self.summary_labels = {}
        for key, title in [
            ("total", "TOTAL FILES"),
            ("match", "MATCHED"),
            ("clean", "NO MATCH"),
            ("error", "ERRORS")
        ]:
            card = tk.Frame(
                self.summary, bg=c["card"],
                highlightbackground=c["border"],
                highlightthickness=1
            )
            card.pack(side="left", fill="both", expand=True, padx=6)

            value = tk.Label(
                card, text="—", bg=c["card"],
                fg=c["blue"], font=("Arial", 21, "bold")
            )
            value.pack(pady=(12, 3))

            tk.Label(
                card, text=title, bg=c["card"],
                fg=c["muted"], font=("Arial", 9, "bold")
            ).pack(pady=(0, 12))

            self.summary_labels[key] = value

        c_frame = tk.Frame(self, bg=c["bg"])
        c_frame.pack(fill="both", expand=True, padx=30, pady=10)

        filter_row = tk.Frame(c_frame, bg=c["bg"])
        filter_row.pack(fill="x", pady=(0, 10))

        tk.Label(
            filter_row, text="FILTER STATUS:",
            bg=c["bg"], fg=c["text"],
            font=("Arial", 10, "bold")
        ).pack(side="left", padx=(0, 10))

        self.status_filter = tk.StringVar(value="All Files")
        self.filter_box = ttk.Combobox(
            filter_row,
            textvariable=self.status_filter,
            values=["All Files", "MATCH only", "NO MATCH only", "ERROR only"],
            state="readonly",
            width=18
        )
        self.filter_box.pack(side="left")
        self.filter_box.bind(
            "<<ComboboxSelected>>",
            lambda event: self.show_results()
        )

        tk.Label(
            c_frame, text="FILE SCAN DETAILS",
            bg=c["bg"], fg=c["text"],
            font=("Arial", 12, "bold")
        ).pack(anchor="w", pady=(0, 10))

        table_frame = tk.Frame(c_frame, bg=c["card"])
        table_frame.pack(fill="both", expand=True)

        columns = ("file", "status", "rules", "error")
        self.table = ttk.Treeview(
            table_frame, columns=columns,
            show="headings", height=16
        )

        headings = {
            "file": ("FILE PATH", 420),
            "status": ("STATUS", 110),
            "rules": ("MATCHED RULES", 180),
            "error": ("ERROR", 200)
        }

        for col, (heading, width) in headings.items():
            self.table.heading(col, text=heading)
            self.table.column(col, width=width, minwidth=80)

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

        self.info = tk.Label(
            self, text="Select a report to view its results.",
            bg=c["bg"], fg=c["muted"],
            font=("Arial", 9)
        )
        self.info.pack(anchor="w", padx=30, pady=8)

    def load_reports(self):
        self.report_dir.mkdir(parents=True, exist_ok=True)
        files = sorted(
            self.report_dir.glob("*.csv"),
            key=lambda f: f.stat().st_mtime,
            reverse=True
        )

        names = [f.name for f in files]
        self.report_box["values"] = names

        if names:
            self.report_box.current(0)
            self.load_selected_report()
        else:
            self.clear_results()
            self.info.config(text="No scan reports found yet.")

    def load_selected_report(self, event=None):
        name = self.report_box.get()
        if not name:
            return

        path = self.report_dir / name
        if not path.is_file():
            return

        try:
            with path.open("r", newline="", encoding="utf-8") as f:
                self.rows = list(csv.DictReader(f))

            self.current_file = path
            self.show_results()
        except Exception as e:
            messagebox.showerror("CSV Error", str(e))

    def show_results(self):
        counts = {"total": len(self.rows), "match": 0,
                  "clean": 0, "error": 0}

        for row in self.rows:
            status = row.get("status", "").strip().upper()
            if status == "MATCH":
                counts["match"] += 1
            elif status == "NO MATCH":
                counts["clean"] += 1
            elif status == "ERROR":
                counts["error"] += 1

        for key, value in counts.items():
            self.summary_labels[key].config(text=str(value))

        self.table.delete(*self.table.get_children())

        selected = self.status_filter.get() if hasattr(self, "status_filter") else "All Files"

        if selected == "MATCH only":
            filtered = [r for r in self.rows if r.get("status", "").strip().upper() == "MATCH"]
        elif selected == "NO MATCH only":
            filtered = [r for r in self.rows if r.get("status", "").strip().upper() == "NO MATCH"]
        elif selected == "ERROR only":
            filtered = [r for r in self.rows if r.get("status", "").strip().upper() == "ERROR"]
        else:
            filtered = self.rows

        for row in filtered[:500]:
            self.table.insert("", "end", values=(
                row.get("file", ""),
                row.get("status", ""),
                row.get("matched_rules", ""),
                row.get("error", "")
            ))

        shown = min(len(filtered), 500)
        self.info.config(
            text=f"Report: {self.current_file.name} | "
                 f"Showing {shown} of {len(filtered)} filtered records "
                 f"(total report: {len(self.rows)}). "
                 f"Export CSV saves the complete report."
        )

    def clear_results(self):
        self.rows = []
        self.current_file = None
        for label in self.summary_labels.values():
            label.config(text="—")
        self.table.delete(*self.table.get_children())

    def export_csv(self):
        if not self.current_file:
            messagebox.showinfo("Export", "No report selected.")
            return

        destination = filedialog.asksaveasfilename(
            defaultextension=".csv",
            initialfile=self.current_file.name,
            filetypes=[("CSV files", "*.csv")]
        )

        if destination:
            shutil.copy2(self.current_file, destination)
            messagebox.showinfo(
                "Export Complete",
                f"Report exported successfully:\n{destination}"
            )
