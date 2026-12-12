import tkinter as tk
import csv
from pathlib import Path
from tkinter import ttk

from gui.scanner_page import ScannerPage
from gui.results_page import ResultsPage
from gui.performance_page import PerformancePage
from gui.history_page import ScanHistoryPage


class YaraDashboard(tk.Tk):

    def __init__(self):
        super().__init__()

        self.title("YARAFlow | Distributed YARA Scanning System")
        self.geometry("1200x760")
        self.minsize(1000, 680)

        self.current_page = "Dashboard"
        self.latest_scan = None
        self.load_latest_scan()

        self.themes = {
            "neon": {
                "bg": "#071C26",
                "sidebar": "#0A2633",
                "card": "#103442",
                "card2": "#164352",
                "text": "#E0F7F5",
                "muted": "#91B9BC",
                "blue": "#20B8C5",
                "cyan": "#00D6C9",
                "green": "#42E6B0",
                "orange": "#FFB86B",
                "purple": "#65C9D0",
                "pink": "#FF75A8",
                "border": "#245563",
                "active": "#15505A"
            },
            "midnight": {
                "bg": "#091E28",
                "sidebar": "#0D2B36",
                "card": "#143A46",
                "card2": "#194956",
                "text": "#E6F8F6",
                "muted": "#A0C5C7",
                "blue": "#35C4CE",
                "cyan": "#55E5D8",
                "green": "#5AE6B5",
                "orange": "#FFC17B",
                "purple": "#8BD9D7",
                "pink": "#FF8BB7",
                "border": "#32616B",
                "active": "#1A5961"
            }
        }

        self.dark_mode = False
        self.colors = self.themes["neon"]
        self.build_interface()

    def build_interface(self):
        for widget in self.winfo_children():
            widget.destroy()

        c = self.colors
        self.configure(bg=c["bg"])

        # Apply the same dark teal styling to all ttk widgets.
        style = ttk.Style(self)
        style.theme_use("clam")

        style.configure(
            "Treeview",
            background=c["card"],
            foreground=c["text"],
            fieldbackground=c["card"],
            bordercolor=c["border"],
            rowheight=29,
            font=("Arial", 9)
        )
        style.map(
            "Treeview",
            background=[("selected", c["active"])],
            foreground=[("selected", c["cyan"])]
        )
        style.configure(
            "Treeview.Heading",
            background=c["card2"],
            foreground=c["cyan"],
            bordercolor=c["border"],
            relief="flat",
            font=("Arial", 9, "bold")
        )
        style.map(
            "Treeview.Heading",
            background=[("active", c["active"])],
            foreground=[("active", c["text"])]
        )
        style.configure(
            "TCombobox",
            fieldbackground=c["card2"],
            background=c["card2"],
            foreground=c["text"],
            arrowcolor=c["cyan"],
            bordercolor=c["border"],
            lightcolor=c["border"],
            darkcolor=c["border"],
            padding=6
        )
        style.map(
            "TCombobox",
            fieldbackground=[("readonly", c["card2"])],
            foreground=[("readonly", c["text"])],
            selectbackground=[("readonly", c["active"])],
            selectforeground=[("readonly", c["text"])]
        )
        style.configure(
            "TScrollbar",
            background=c["card2"],
            troughcolor=c["bg"],
            bordercolor=c["bg"],
            arrowcolor=c["cyan"]
        )
        style.configure(
            "TProgressbar",
            background=c["cyan"],
            troughcolor=c["card2"],
            bordercolor=c["border"],
            lightcolor=c["cyan"],
            darkcolor=c["cyan"]
        )

        self.option_add("*TCombobox*Listbox.background", c["card2"])
        self.option_add("*TCombobox*Listbox.foreground", c["text"])
        self.option_add("*TCombobox*Listbox.selectBackground", c["active"])
        self.option_add("*TCombobox*Listbox.selectForeground", c["cyan"])

        self.sidebar = tk.Frame(
            self, bg=c["sidebar"], width=225
        )
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        tk.Label(
            self.sidebar,
            text="YARAFLOW",
            bg=c["sidebar"],
            fg=c["cyan"],
            font=("Arial", 19, "bold")
        ).pack(anchor="w", padx=22, pady=(30, 5))

        tk.Label(
            self.sidebar,
            text="INTELLIGENT SCANNING",
            bg=c["sidebar"],
            fg=c["muted"],
            font=("Arial", 8, "bold")
        ).pack(anchor="w", padx=23, pady=(0, 28))

        tk.Frame(
            self.sidebar, bg=c["border"], height=1
        ).pack(fill="x", padx=18, pady=(0, 18))

        tk.Label(
            self.sidebar,
            text="WORKSPACE",
            bg=c["sidebar"],
            fg=c["muted"],
            font=("Arial", 8, "bold")
        ).pack(anchor="w", padx=23, pady=(0, 10))

        self.nav_buttons = {}

        pages = [
            ("Dashboard", "⌂"),
            ("Scanner", "⌕"),
            ("Scan Results", "▤"),
            ("Performance Analysis", "▥"),
            ("Scan History", "◷")
        ]

        for page, symbol in pages:
            btn = tk.Button(
                self.sidebar,
                text=f"   {symbol}    {page}",
                command=lambda p=page: self.show_page(p),
                anchor="w",
                relief="flat",
                bd=0,
                padx=12,
                pady=13,
                font=("Arial", 10, "bold" if page == self.current_page else "normal"),
                cursor="hand2",
                bg=c["active"] if page == self.current_page else c["sidebar"],
                fg=c["cyan"] if page == self.current_page else c["muted"],
                activebackground=c["active"],
                activeforeground=c["cyan"]
            )
            btn.pack(fill="x", padx=12, pady=3)
            self.nav_buttons[page] = btn

        tk.Frame(
            self.sidebar, bg=c["border"], height=1
        ).pack(side="bottom", fill="x", padx=18, pady=(10, 12))

        tk.Button(
            self.sidebar,
            text="  ◈  Switch Neon Theme",
            command=self.toggle_theme,
            bg=c["card2"],
            fg=c["cyan"],
            activebackground=c["active"],
            activeforeground=c["text"],
            relief="flat",
            bd=0,
            cursor="hand2",
            pady=11,
            font=("Arial", 9, "bold")
        ).pack(side="bottom", fill="x", padx=12, pady=(0, 18))

        self.content = tk.Frame(self, bg=c["bg"])
        self.content.pack(side="left", fill="both", expand=True)

        self.show_page(self.current_page)

    def show_page(self, page):
        self.current_page = page
        c = self.colors

        for widget in self.content.winfo_children():
            widget.destroy()

        for name, btn in self.nav_buttons.items():
            selected = name == page
            btn.configure(
                bg=c["active"] if selected else c["sidebar"],
                fg=c["cyan"] if selected else c["muted"],
                font=("Arial", 10, "bold" if selected else "normal")
            )

        if page == "Dashboard":
            self.load_latest_scan()
            self.dashboard_content()
        else:
            header = tk.Frame(self.content, bg=c["bg"])
            header.pack(fill="x", padx=32, pady=(28, 16))

            tk.Label(
                header,
                text=page,
                bg=c["bg"],
                fg=c["text"],
                font=("Arial", 23, "bold")
            ).pack(anchor="w")

            tk.Frame(
                header, bg=c["cyan"], height=3, width=65
            ).pack(anchor="w", pady=(8, 0))

            if page == "Scanner":
                self.scanner_page = ScannerPage(self.content, self)
                self.scanner_page.pack(fill="both", expand=True)
            elif page == "Scan Results":
                self.results_page = ResultsPage(self.content, self)
                self.results_page.pack(fill="both", expand=True)
            elif page == "Performance Analysis":
                self.performance_page = PerformancePage(self.content, self)
                self.performance_page.pack(fill="both", expand=True)
            elif page == "Scan History":
                self.history_page = ScanHistoryPage(self.content, self)
                self.history_page.pack(fill="both", expand=True)

    def dashboard_content(self):
        c = self.colors
        scan = self.latest_scan or {}

        # Main project title banner
        hero = tk.Frame(
            self.content,
            bg=c["card2"],
            highlightbackground=c["cyan"],
            highlightthickness=1
        )
        hero.pack(fill="x", padx=28, pady=(24, 12))

        accent = tk.Frame(hero, bg=c["cyan"], width=5)
        accent.pack(side="left", fill="y")

        hero_text = tk.Frame(hero, bg=c["card2"])
        hero_text.pack(side="left", fill="both", expand=True, padx=20, pady=15)

        tk.Label(
            hero_text,
            text="YARAFLOW  /  PARALLEL SCANNING PLATFORM",
            bg=c["card2"],
            fg=c["cyan"],
            font=("Arial", 8, "bold")
        ).pack(anchor="w")

        tk.Label(
            hero_text,
            text="Distributed YARA Scanning System",
            bg=c["card2"],
            fg=c["text"],
            font=("Arial", 19, "bold")
        ).pack(anchor="w", pady=(7, 3))

        tk.Label(
            hero_text,
            text="Intelligent file analysis powered by parallel processing",
            bg=c["card2"],
            fg=c["muted"],
            font=("Arial", 9)
        ).pack(anchor="w")

        tk.Label(
            hero,
            text="⬡",
            bg=c["card2"],
            fg=c["cyan"],
            font=("Arial", 42, "bold")
        ).pack(side="right", padx=25)

        # Dashboard heading below the project title
        heading = tk.Frame(self.content, bg=c["bg"])
        heading.pack(fill="x", padx=32, pady=(8, 12))

        tk.Label(
            heading,
            text="Dashboard",
            bg=c["bg"],
            fg=c["text"],
            font=("Arial", 22, "bold")
        ).pack(side="left")

        tk.Label(
            heading,
            text="LATEST SCAN OVERVIEW",
            bg=c["bg"],
            fg=c["muted"],
            font=("Arial", 8, "bold")
        ).pack(side="right", pady=10)

        # Statistics cards
        stats = tk.Frame(self.content, bg=c["bg"])
        stats.pack(fill="x", padx=22, pady=(0, 12))

        cards = [
            (str(scan.get("total_files", "—")), "FILES SCANNED", c["cyan"]),
            (str(scan.get("matched_files", "—")), "MATCHED FILES", c["pink"]),
            (str(scan.get("clean_files", "—")), "NO MATCH FILES", c["green"]),
            (str(scan.get("error_files", "—")), "SCAN ERRORS", c["orange"])
        ]

        for value, label, color in cards:
            card = tk.Frame(
                stats,
                bg=c["card"],
                highlightbackground=c["border"],
                highlightthickness=1,
                cursor="hand2"
            )
            card.pack(side="left", fill="both", expand=True, padx=7, ipady=8)

            tk.Frame(card, bg=color, height=3).pack(fill="x")

            tk.Label(
                card,
                text=value,
                bg=c["card"],
                fg=color,
                font=("Arial", 24, "bold")
            ).pack(anchor="w", padx=13, pady=(10, 2))

            tk.Label(
                card,
                text=label,
                bg=c["card"],
                fg=c["muted"],
                font=("Arial", 8, "bold")
            ).pack(anchor="w", padx=13, pady=(0, 10))

            self.make_clickable(card, lambda: self.show_page("Scan Results"), c)

        # Lower information panels
        section = tk.Frame(self.content, bg=c["bg"])
        section.pack(fill="both", expand=True, padx=29, pady=(5, 10))

        left = tk.Frame(
            section,
            bg=c["card"],
            highlightbackground=c["border"],
            highlightthickness=1
        )
        left.pack(side="left", fill="both", expand=True, padx=(0, 9))

        tk.Label(
            left,
            text="SCANNING ENGINES",
            bg=c["card"],
            fg=c["cyan"],
            font=("Arial", 11, "bold")
        ).pack(anchor="w", padx=17, pady=(15, 10))

        engines = [
            ("01", "Sequential Scanner", c["cyan"]),
            ("02", "MPI Distributed Scanner", c["green"]),
            ("03", "Multiprocessing Scanner", c["purple"])
        ]

        for number, name, color in engines:
            row = tk.Frame(left, bg=c["card"])
            row.pack(fill="x", padx=16, pady=9)

            tk.Label(
                row,
                text=number,
                bg=c["card2"],
                fg=color,
                font=("Arial", 9, "bold"),
                padx=8,
                pady=5
            ).pack(side="left")

            tk.Label(
                row,
                text=name,
                bg=c["card"],
                fg=c["text"],
                font=("Arial", 9)
            ).pack(side="left", padx=10)

            tk.Label(
                row,
                text="READY",
                bg=c["card"],
                fg=c["green"],
                font=("Arial", 7, "bold")
            ).pack(side="right")

        right = tk.Frame(
            section,
            bg=c["card"],
            highlightbackground=c["border"],
            highlightthickness=1
        )
        right.pack(side="left", fill="both", expand=True, padx=(9, 0))

        tk.Label(
            right,
            text="LATEST SCAN DETAILS",
            bg=c["card"],
            fg=c["cyan"],
            font=("Arial", 11, "bold")
        ).pack(anchor="w", padx=17, pady=(15, 9))

        if not scan:
            details = [
                "No scan recorded yet.",
                "Start a scan to display its details here."
            ]
        else:
            details = [
                f"Dataset: {scan.get('dataset', 'Not recorded')}",
                f"Method: {scan.get('method', 'Not recorded')}",
                f"Processes: {scan.get('processes', 'Not recorded')}",
                f"Execution time: {scan.get('execution_seconds', 'Not recorded')} sec",
                f"Date: {scan.get('timestamp', 'Not recorded')}"
            ]

        for detail in details:
            tk.Label(
                right,
                text="›  " + detail,
                bg=c["card"],
                fg=c["muted"],
                font=("Arial", 9),
                wraplength=390,
                justify="left"
            ).pack(anchor="w", padx=17, pady=5)

        # Quick action buttons
        actions = tk.Frame(self.content, bg=c["bg"])
        actions.pack(fill="x", padx=29, pady=(0, 17))

        self.action_button(
            actions, "＋  START NEW SCAN",
            c["cyan"], c["bg"],
            lambda: self.show_page("Scanner")
        )

        self.action_button(
            actions, "▤  VIEW RESULTS",
            c["purple"], c["bg"],
            lambda: self.show_page("Scan Results")
        )

        self.action_button(
            actions, "◷  SCAN HISTORY",
            c["green"], c["bg"],
            lambda: self.show_page("Scan History")
        )

    def make_clickable(self, widget, command, colors):
        def enter(_event):
            widget.configure(
                highlightbackground=colors["cyan"],
                highlightthickness=2
            )

        def leave(_event):
            widget.configure(
                highlightbackground=colors["border"],
                highlightthickness=1
            )

        widget.bind("<Button-1>", lambda _event: command())
        widget.bind("<Enter>", enter)
        widget.bind("<Leave>", leave)

        for child in widget.winfo_children():
            child.bind("<Button-1>", lambda _event: command())
            child.bind("<Enter>", enter)
            child.bind("<Leave>", leave)

    def action_button(self, parent, text, color, bg, command):
        button = tk.Button(
            parent,
            text=text,
            command=command,
            bg=bg,
            fg=color,
            activebackground=color,
            activeforeground="#080F20",
            relief="flat",
            bd=0,
            highlightbackground=color,
            highlightthickness=1,
            cursor="hand2",
            font=("Arial", 8, "bold"),
            padx=13,
            pady=9
        )
        button.pack(side="left", padx=(0, 10))

        button.bind(
            "<Enter>",
            lambda _event: button.configure(bg=color, fg="#080F20")
        )
        button.bind(
            "<Leave>",
            lambda _event: button.configure(bg=bg, fg=color)
        )

    def load_latest_scan(self):
        history_file = (
            Path(__file__).resolve().parents[1]
            / "results" / "gui_scan_history.csv"
        )

        if not history_file.exists():
            self.latest_scan = None
            return

        try:
            with history_file.open(
                newline="", encoding="utf-8"
            ) as file:
                records = list(csv.DictReader(file))

            if records:
                latest = records[-1]
                self.latest_scan = {
                    "timestamp": latest.get("timestamp", "Not recorded"),
                    "method": latest.get("method", "Not recorded"),
                    "dataset": latest.get("dataset", "Not recorded"),
                    "processes": latest.get("processes", "Not recorded"),
                    "execution_seconds": latest.get("execution_seconds", "Not recorded"),
                    "total_files": latest.get("total_files", 0),
                    "matched_files": latest.get("matched_files", 0),
                    "clean_files": latest.get("clean_files", 0),
                    "error_files": latest.get("error_files", 0)
                }
            else:
                self.latest_scan = None

        except (OSError, csv.Error):
            self.latest_scan = None

    def set_scan_results(self, summary):
        self.latest_scan = {
            "timestamp": summary.get("timestamp", "Just completed"),
            "method": summary.get("method", "Not recorded"),
            "dataset": summary.get("dataset", "Not recorded"),
            "processes": summary.get("processes", "Not recorded"),
            "execution_seconds": summary.get("execution_seconds", "Not recorded"),
            "total_files": summary.get("total_files", 0),
            "matched_files": summary.get("matched_files", 0),
            "clean_files": summary.get("clean_files", 0),
            "error_files": summary.get("error_files", 0)
        }

        if self.current_page == "Dashboard":
            self.show_page("Dashboard")

    def toggle_theme(self):
        self.dark_mode = not self.dark_mode
        self.colors = self.themes[
            "midnight" if self.dark_mode else "neon"
        ]
        self.build_interface()


def create_app():
    app = YaraDashboard()
    app.mainloop()
