import csv
import tkinter as tk
from tkinter import ttk
from pathlib import Path

from PIL import Image, ImageTk
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


class PerformancePage(tk.Frame):
    def __init__(self, parent, dashboard):
        super().__init__(parent, bg=dashboard.colors["bg"])
        self.dashboard = dashboard
        self.images = []
        self.graph_dir = Path(__file__).resolve().parents[1] / "results" / "graphs"
        self.results_dir = Path(__file__).resolve().parents[1] / "results"
        self.chart_widget = None
        self.build_ui()

    def read_csv(self, filename):
        path = self.results_dir / filename
        if not path.exists():
            return []
        with open(path, newline="") as file:
            return list(csv.DictReader(file))

    def build_ui(self):
        c = self.dashboard.colors

        outer = tk.Frame(self, bg=c["bg"])
        outer.pack(fill="both", expand=True, padx=22, pady=(5, 15))

        canvas = tk.Canvas(outer, bg=c["bg"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)

        self.scroll_frame = tk.Frame(canvas, bg=c["bg"])
        self.window_id = canvas.create_window(
            (0, 0), window=self.scroll_frame, anchor="nw"
        )

        self.scroll_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        canvas.bind(
            "<Configure>",
            lambda e: canvas.itemconfigure(self.window_id, width=e.width)
        )
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        canvas.bind_all(
            "<MouseWheel>",
            lambda e: canvas.yview_scroll(int(-e.delta / 120), "units")
        )

        self.build_interactive_section(c)
        self.build_existing_graphs(c)

    def build_interactive_section(self, c):
        card = tk.Frame(
            self.scroll_frame,
            bg=c["card"],
            highlightbackground=c["border"],
            highlightthickness=1
        )
        card.pack(fill="x", padx=8, pady=(10, 15))

        tk.Label(
            card, text="Interactive Performance Analysis",
            bg=c["card"], fg=c["text"],
            font=("Arial", 16, "bold")
        ).pack(anchor="w", padx=18, pady=(16, 4))

        tk.Label(
            card,
            text="Explore benchmark results by dataset, method, process count and metric.",
            bg=c["card"], fg=c["muted"],
            font=("Arial", 9)
        ).pack(anchor="w", padx=18, pady=(0, 14))

        controls = tk.Frame(card, bg=c["card"])
        controls.pack(fill="x", padx=18, pady=(0, 12))

        self.dataset_var = tk.StringVar(value="Large")
        self.method_var = tk.StringVar(value="All")
        self.process_var = tk.StringVar(value="All")
        self.metric_var = tk.StringVar(value="Execution Time")

        filters = [
            ("Dataset", self.dataset_var, ["Small", "Medium", "Large"]),
            ("Method", self.method_var,
             ["All", "Sequential", "MPI", "Multiprocessing"]),
            ("Processes", self.process_var, ["All", "1", "2", "3", "4"]),
            ("Metric", self.metric_var,
             ["Execution Time", "Speedup", "Efficiency"])
        ]

        for index, (label, variable, options) in enumerate(filters):
            section = tk.Frame(controls, bg=c["card"])
            section.grid(row=0, column=index, padx=(0, 12), sticky="w")

            tk.Label(
                section, text=label,
                bg=c["card"], fg=c["muted"],
                font=("Arial", 9, "bold")
            ).pack(anchor="w", pady=(0, 4))

            dropdown = ttk.Combobox(
                section, textvariable=variable,
                values=options, state="readonly", width=16
            )
            dropdown.pack()
            dropdown.bind("<<ComboboxSelected>>", self.update_chart)

        self.chart_status = tk.Label(
            card, text="",
            bg=c["card"], fg=c["muted"],
            font=("Arial", 9)
        )
        self.chart_status.pack(anchor="w", padx=18, pady=(0, 5))

        self.chart_area = tk.Frame(card, bg=c["card"])
        self.chart_area.pack(fill="x", padx=12, pady=(0, 12))

        self.update_chart()

    def get_chart_data(self):
        dataset = self.dataset_var.get()
        method = self.method_var.get()
        processes = self.process_var.get()
        metric = self.metric_var.get()

        labels = []
        values = []
        colors = []

        palette = {
            "Sequential": "#00D6C9",
            "MPI": "#398FA8",
            "Multiprocessing": "#8BD9D7"
        }

        if metric == "Execution Time":
            sequential = self.read_csv("sequential_benchmark_summary.csv")
            mpi = self.read_csv("mpi_benchmark_summary.csv")
            multiprocessing = self.read_csv("multiprocessing_benchmark_summary.csv")

            rows = []

            for row in sequential:
                if row["dataset"] == dataset:
                    rows.append(("Sequential", "1", row["average_seconds"]))

            for row in mpi:
                if row["dataset"] == dataset:
                    rows.append(("MPI", row["processes"], row["average_seconds"]))

            for row in multiprocessing:
                if row["dataset"] == dataset:
                    rows.append(("Multiprocessing", row["processes"], row["average_seconds"]))

            for engine, count, value in rows:
                if method != "All" and method != engine:
                    continue
                if processes != "All" and processes != count:
                    continue

                labels.append(f"{engine}\n{count} process")
                values.append(float(value))
                colors.append(palette[engine])

            ylabel = "Average Execution Time (seconds)"
            title = f"{dataset} Dataset - Execution Time"

        else:
            rows = self.read_csv("strong_scaling_comparison.csv")

            for row in rows:
                if row["dataset"] != dataset:
                    continue

                engine = row["paradigm"]
                count = row["processes"]

                if method != "All" and method != engine:
                    continue
                if method == "Sequential":
                    continue
                if processes != "All" and processes != count:
                    continue

                if metric == "Speedup":
                    value = row["average_speedup"]
                    ylabel = "Average Speedup (x)"
                else:
                    value = row["average_efficiency_percent"]
                    ylabel = "Average Efficiency (%)"

                labels.append(f"{engine}\n{count} processes")
                values.append(float(value))
                colors.append(palette[engine])

            title = f"{dataset} Dataset - {metric}"

        return labels, values, colors, ylabel, title

    def update_chart(self, event=None):
        for widget in self.chart_area.winfo_children():
            widget.destroy()

        labels, values, colors, ylabel, title = self.get_chart_data()

        if not values:
            self.chart_status.config(
                text="No benchmark data available for this filter combination."
            )
            return

        self.chart_status.config(
            text=f"{len(values)} benchmark result(s) displayed."
        )

        c = self.dashboard.colors

        figure = Figure(figsize=(10, 4.5), dpi=100)
        figure.patch.set_facecolor(c["card"])
        axis = figure.add_subplot(111)
        axis.set_facecolor(c["card"])
        figure.subplots_adjust(bottom=0.22, left=0.12, right=0.97, top=0.86)

        bars = axis.bar(labels, values, color=colors, width=0.62)

        axis.set_title(
            title, fontsize=13, fontweight="bold",
            pad=14, color=c["text"]
        )
        axis.set_ylabel(ylabel, color=c["muted"])
        axis.tick_params(axis="x", colors=c["muted"])
        axis.tick_params(axis="y", colors=c["muted"])
        axis.grid(axis="y", linestyle="--", color=c["border"], alpha=0.8)
        axis.set_axisbelow(True)

        for spine in axis.spines.values():
            spine.set_color(c["border"])

        for bar, value in zip(bars, values):
            axis.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height(),
                f"{value:.3f}",
                ha="center", va="bottom", fontsize=8
            )

        figure.tight_layout()

        self.chart_widget = FigureCanvasTkAgg(
            figure, master=self.chart_area
        )
        self.chart_widget.draw()
        self.chart_widget.get_tk_widget().pack(fill="x", expand=True)

    def build_existing_graphs(self, c):
        heading = tk.Label(
            self.scroll_frame,
            text="Complete Benchmark Graphs",
            bg=c["bg"], fg=c["text"],
            font=("Arial", 15, "bold")
        )
        heading.pack(anchor="w", padx=10, pady=(12, 2))

        description = tk.Label(
            self.scroll_frame,
            text="Original benchmark visualizations generated from project experiments.",
            bg=c["bg"], fg=c["muted"],
            font=("Arial", 9)
        )
        description.pack(anchor="w", padx=10, pady=(0, 8))

        graphs = [
            ("01_performance_comparison.png",
             "01. Performance Comparison",
             "Sequential, MPI and Multiprocessing execution time."),
            ("02_mpi_median_speedup.png",
             "02. MPI Median Speedup",
             "MPI speedup across different process counts."),
            ("03_multiprocessing_median_speedup.png",
             "03. Multiprocessing Median Speedup",
             "Multiprocessing speedup across different process counts."),
            ("04_mpi_median_efficiency_percent.png",
             "04. MPI Median Efficiency",
             "MPI parallel efficiency in percentage."),
            ("05_multiprocessing_median_efficiency_percent.png",
             "05. Multiprocessing Median Efficiency",
             "Multiprocessing parallel efficiency in percentage."),
            ("06_weak_scaling_runtime.png",
             "06. Weak Scaling Runtime",
             "Runtime comparison for weak-scaling datasets."),
            ("07_weak_scaling_efficiency.png",
             "07. Weak Scaling Efficiency",
             "Efficiency observed during weak scaling.")
        ]

        for filename, title, description in graphs:
            card = tk.Frame(
                self.scroll_frame, bg=c["card"],
                highlightbackground=c["border"],
                highlightthickness=1
            )
            card.pack(fill="x", padx=8, pady=10)

            tk.Label(
                card, text=title, bg=c["card"], fg=c["text"],
                font=("Arial", 13, "bold")
            ).pack(anchor="w", padx=18, pady=(15, 3))

            tk.Label(
                card, text=description, bg=c["card"], fg=c["muted"],
                font=("Arial", 9)
            ).pack(anchor="w", padx=18, pady=(0, 10))

            image_path = self.graph_dir / filename

            if image_path.exists():
                img = Image.open(image_path).convert("RGB")
                img.thumbnail((1050, 650), Image.Resampling.LANCZOS)

                # Recolor the displayed copy only; original benchmark PNG stays unchanged.
                c = self.dashboard.colors
                pixels = img.load()

                for y in range(img.height):
                    for x in range(img.width):
                        r, g, b = pixels[x, y]
                        brightness = (r + g + b) / 3
                        spread = max(r, g, b) - min(r, g, b)

                        if r > 238 and g > 238 and b > 238:
                            pixels[x, y] = tuple(
                                int(c["card"].lstrip("#")[i:i+2], 16)
                                for i in (0, 2, 4)
                            )
                        elif spread < 14 and brightness < 95:
                            pixels[x, y] = tuple(
                                int(c["text"].lstrip("#")[i:i+2], 16)
                                for i in (0, 2, 4)
                            )
                        elif spread < 18 and 100 < brightness < 225:
                            pixels[x, y] = tuple(
                                int(c["border"].lstrip("#")[i:i+2], 16)
                                for i in (0, 2, 4)
                            )

                photo = ImageTk.PhotoImage(img)
                self.images.append(photo)

                tk.Label(
                    card, image=photo, bg=c["card"]
                ).pack(padx=12, pady=(0, 15))
            else:
                tk.Label(
                    card, text=f"Graph not found: {filename}",
                    bg=c["card"], fg="#D9534F",
                    font=("Arial", 10)
                ).pack(anchor="w", padx=18, pady=15)
