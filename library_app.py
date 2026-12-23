import os
import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector
from mysql.connector import Error

DB_CONFIG = {
    "host": os.getenv("LIBRARY_DB_HOST", "localhost"),
    "user": os.getenv("LIBRARY_DB_USER", "root"),
    "password": os.getenv("LIBRARY_DB_PASSWORD"),
    "database": os.getenv("LIBRARY_DB_NAME", "library_db"),
    "port": int(os.getenv("LIBRARY_DB_PORT", "3306"))
}

POWER_BI_FILE = r"C:\Users\teamx\OneDrive\Documents\Library_Analytics.pbix"


class LibraryAnalyticsApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Library Data Analytics System")
        self.root.geometry("1350x850")
        self.root.minsize(1100, 700)

        self.colors = {
            "bg": "#F3F6FC",
            "sidebar": "#172554",
            "primary": "#2563EB",
            "card": "#FFFFFF",
            "text": "#172033",
            "muted": "#64748B",
            "green": "#16A34A",
            "orange": "#EA580C"
        }

        self.root.configure(bg=self.colors["bg"])

        self.setup_style()
        self.create_layout()
        self.refresh_all()

        self.root.after(1200, self.open_power_bi)

    def connect(self):
        if not DB_CONFIG["password"]:
            raise Exception(
                "Database password not configured. Set LIBRARY_DB_PASSWORD in PowerShell."
            )

        return mysql.connector.connect(**DB_CONFIG)

    def query(self, sql, params=None):
        connection = self.connect()
        cursor = connection.cursor()

        try:
            cursor.execute(sql, params or ())
            return cursor.fetchall()
        finally:
            cursor.close()
            connection.close()

    def open_power_bi(self):
        if not os.path.isfile(POWER_BI_FILE):
            messagebox.showerror(
                "Power BI Error",
                f"Power BI file not found:\n{POWER_BI_FILE}"
            )
            return

        try:
            os.startfile(POWER_BI_FILE)
        except Exception as error:
            messagebox.showerror(
                "Power BI Error",
                str(error)
            )

    def setup_style(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Treeview",
            background="white",
            foreground=self.colors["text"],
            rowheight=30,
            fieldbackground="white",
            font=("Segoe UI", 10)
        )

        style.configure(
            "Treeview.Heading",
            background="#E2E8F0",
            foreground=self.colors["text"],
            font=("Segoe UI", 10, "bold"),
            padding=8
        )

        style.map(
            "Treeview",
            background=[("selected", "#BFDBFE")],
            foreground=[("selected", "#172554")]
        )

        style.configure(
            "TNotebook",
            background=self.colors["bg"],
            borderwidth=0
        )

        style.configure(
            "TNotebook.Tab",
            padding=[18, 10],
            font=("Segoe UI", 10, "bold")
        )

    def create_layout(self):
        header = tk.Frame(
            self.root,
            bg=self.colors["sidebar"],
            height=85
        )
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="LIBRARY DATA ANALYTICS",
            bg=self.colors["sidebar"],
            fg="white",
            font=("Segoe UI", 21, "bold")
        ).pack(side="left", padx=30, pady=20)

        tk.Button(
            header,
            text="OPEN POWER BI",
            command=self.open_power_bi,
            bg="#7C3AED",
            fg="white",
            activebackground="#6D28D9",
            activeforeground="white",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            padx=18,
            pady=10,
            cursor="hand2"
        ).pack(side="right", padx=10, pady=20)

        tk.Button(
            header,
            text="REFRESH DATA",
            command=self.refresh_all,
            bg=self.colors["primary"],
            fg="white",
            activebackground="#1D4ED8",
            activeforeground="white",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            padx=18,
            pady=10,
            cursor="hand2"
        ).pack(side="right", padx=10, pady=20)

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=20
        )

        self.dashboard_tab = tk.Frame(
            self.notebook, bg=self.colors["bg"]
        )
        self.explorer_tab = tk.Frame(
            self.notebook, bg=self.colors["bg"]
        )
        self.creator_tab = tk.Frame(
            self.notebook, bg=self.colors["bg"]
        )
        self.material_tab = tk.Frame(
            self.notebook, bg=self.colors["bg"]
        )
        self.trends_tab = tk.Frame(
            self.notebook, bg=self.colors["bg"]
        )
        self.publisher_tab = tk.Frame(
            self.notebook, bg=self.colors["bg"]
        )

        self.notebook.add(self.dashboard_tab, text="Dashboard")
        self.notebook.add(self.explorer_tab, text="Dataset Explorer")
        self.notebook.add(self.creator_tab, text="Creators")
        self.notebook.add(self.material_tab, text="Materials")
        self.notebook.add(self.trends_tab, text="Checkout Trends")
        self.notebook.add(self.publisher_tab, text="Publishers")

        self.build_dashboard()
        self.build_explorer()
        self.build_creator()
        self.build_material()
        self.build_trends()
        self.build_publisher()

    def heading(self, parent, title, subtitle):
        tk.Label(
            parent,
            text=title,
            bg=self.colors["bg"],
            fg=self.colors["text"],
            font=("Segoe UI", 20, "bold")
        ).pack(anchor="w", padx=20, pady=(20, 4))

        tk.Label(
            parent,
            text=subtitle,
            bg=self.colors["bg"],
            fg=self.colors["muted"],
            font=("Segoe UI", 10)
        ).pack(anchor="w", padx=20, pady=(0, 15))

    def create_tree(self, parent, columns, headings):
        container = tk.Frame(parent, bg="white")
        container.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=10
        )

        tree = ttk.Treeview(
            container,
            columns=columns,
            show="headings"
        )

        for column, heading in zip(columns, headings):
            tree.heading(column, text=heading)
            tree.column(column, width=160, anchor="center")

        scrollbar_y = ttk.Scrollbar(
            container,
            orient="vertical",
            command=tree.yview
        )

        scrollbar_x = ttk.Scrollbar(
            container,
            orient="horizontal",
            command=tree.xview
        )

        tree.configure(
            yscrollcommand=scrollbar_y.set,
            xscrollcommand=scrollbar_x.set
        )

        tree.grid(row=0, column=0, sticky="nsew")
        scrollbar_y.grid(row=0, column=1, sticky="ns")
        scrollbar_x.grid(row=1, column=0, sticky="ew")

        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        return tree

    def fill_tree(self, tree, rows):
        tree.delete(*tree.get_children())

        for row in rows:
            values = [
                "" if value is None else str(value)
                for value in row
            ]
            tree.insert("", "end", values=values)

    def metric_card(self, parent, title, value, color):
        card = tk.Frame(
            parent,
            bg=self.colors["card"],
            highlightbackground="#E2E8F0",
            highlightthickness=1
        )

        tk.Label(
            card,
            text=title,
            bg="white",
            fg=self.colors["muted"],
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w", padx=18, pady=(16, 5))

        label = tk.Label(
            card,
            text=value,
            bg="white",
            fg=color,
            font=("Segoe UI", 23, "bold")
        )

        label.pack(anchor="w", padx=18, pady=(0, 16))

        return card, label

    def build_dashboard(self):
        self.heading(
            self.dashboard_tab,
            "Dashboard Overview",
            "Summary of the imported public library checkout dataset"
        )

        cards = tk.Frame(
            self.dashboard_tab,
            bg=self.colors["bg"]
        )
        cards.pack(fill="x", padx=20)

        definitions = [
            ("Dataset Records", "0", self.colors["primary"]),
            ("Total Checkouts", "0", self.colors["green"]),
            ("Unique Titles", "0", self.colors["orange"]),
            ("Unique Creators", "0", "#7C3AED")
        ]

        self.dashboard_metrics = {}

        for index, (title, value, color) in enumerate(definitions):
            card, label = self.metric_card(
                cards, title, value, color
            )

            card.grid(
                row=0,
                column=index,
                sticky="nsew",
                padx=7,
                pady=10
            )

            cards.grid_columnconfigure(index, weight=1)
            self.dashboard_metrics[title] = label

        tk.Label(
            self.dashboard_tab,
            text="Top 10 Most Checked-Out Titles",
            bg=self.colors["bg"],
            fg=self.colors["text"],
            font=("Segoe UI", 15, "bold")
        ).pack(anchor="w", padx=25, pady=(25, 5))

        self.dashboard_tree = self.create_tree(
            self.dashboard_tab,
            ("title", "creator", "material", "checkouts"),
            ("Title", "Creator", "Material Type", "Checkouts")
        )

        self.dashboard_status = tk.Label(
            self.dashboard_tab,
            text="",
            bg=self.colors["bg"],
            fg=self.colors["muted"],
            font=("Segoe UI", 9)
        )

        self.dashboard_status.pack(
            anchor="w",
            padx=25,
            pady=8
        )

    def build_explorer(self):
        self.heading(
            self.explorer_tab,
            "Dataset Explorer",
            "Search and explore imported checkout records"
        )

        search_frame = tk.Frame(
            self.explorer_tab,
            bg=self.colors["bg"]
        )
        search_frame.pack(
            fill="x",
            padx=20,
            pady=10
        )

        self.search_entry = tk.Entry(
            search_frame,
            font=("Segoe UI", 11),
            relief="solid",
            bd=1
        )

        self.search_entry.pack(
            side="left",
            fill="x",
            expand=True,
            ipady=9
        )

        self.search_entry.bind(
            "<Return>",
            lambda event: self.search_dataset()
        )

        tk.Button(
            search_frame,
            text="SEARCH",
            command=self.search_dataset,
            bg=self.colors["primary"],
            fg="white",
            relief="flat",
            padx=20,
            pady=10
        ).pack(side="left", padx=10)

        tk.Button(
            search_frame,
            text="CLEAR",
            command=self.clear_search,
            bg="#64748B",
            fg="white",
            relief="flat",
            padx=20,
            pady=10
        ).pack(side="left")

        self.explorer_tree = self.create_tree(
            self.explorer_tab,
            (
                "title", "creator", "material",
                "year", "month", "checkouts", "publisher"
            ),
            (
                "Title", "Creator", "Material",
                "Year", "Month", "Checkouts", "Publisher"
            )
        )

    def build_creator(self):
        self.heading(
            self.creator_tab,
            "Creator Analytics",
            "Creators ranked by recorded checkout activity"
        )

        self.creator_tree = self.create_tree(
            self.creator_tab,
            ("creator", "titles", "checkouts"),
            ("Creator", "Unique Titles", "Total Checkouts")
        )

    def build_material(self):
        self.heading(
            self.material_tab,
            "Material Analytics",
            "Distribution of checkout activity by material type"
        )

        self.material_tree = self.create_tree(
            self.material_tab,
            ("material", "records", "checkouts"),
            ("Material Type", "Dataset Records", "Total Checkouts")
        )

    def build_trends(self):
        self.heading(
            self.trends_tab,
            "Checkout Trends",
            "Historical checkout activity by year and month"
        )

        tk.Label(
            self.trends_tab,
            text="Year-wise Checkout Activity",
            bg=self.colors["bg"],
            fg=self.colors["text"],
            font=("Segoe UI", 14, "bold")
        ).pack(anchor="w", padx=25, pady=(5, 0))

        self.year_tree = self.create_tree(
            self.trends_tab,
            ("year", "records", "checkouts"),
            ("Year", "Records", "Total Checkouts")
        )

        tk.Label(
            self.trends_tab,
            text="Month-wise Checkout Activity",
            bg=self.colors["bg"],
            fg=self.colors["text"],
            font=("Segoe UI", 14, "bold")
        ).pack(anchor="w", padx=25, pady=(10, 0))

        self.month_tree = self.create_tree(
            self.trends_tab,
            ("month", "records", "checkouts"),
            ("Month", "Records", "Total Checkouts")
        )

    def build_publisher(self):
        self.heading(
            self.publisher_tab,
            "Publisher Analytics",
            "Publishers ranked by checkout activity"
        )

        self.publisher_tree = self.create_tree(
            self.publisher_tab,
            ("publisher", "titles", "checkouts"),
            ("Publisher", "Unique Titles", "Total Checkouts")
        )

    def refresh_all(self):
        try:
            self.load_dashboard()
            self.load_explorer()
            self.load_creators()
            self.load_materials()
            self.load_trends()
            self.load_publishers()

            self.dashboard_status.config(
                text="Data successfully loaded from MySQL."
            )

        except Error as error:
            messagebox.showerror(
                "Database Error",
                str(error)
            )

        except Exception as error:
            messagebox.showerror(
                "Application Error",
                str(error)
            )

    def load_dashboard(self):
        rows = self.query("""
            SELECT
                COUNT(*),
                COALESCE(SUM(checkouts), 0),
                COUNT(DISTINCT title),
                COUNT(DISTINCT NULLIF(TRIM(creator), ''))
            FROM library_checkouts
        """)

        values = rows[0]

        titles = [
            "Dataset Records",
            "Total Checkouts",
            "Unique Titles",
            "Unique Creators"
        ]

        for title, value in zip(titles, values):
            self.dashboard_metrics[title].config(
                text=f"{int(value):,}"
            )

        top_titles = self.query("""
            SELECT
                title,
                COALESCE(creator, ''),
                COALESCE(materialtype, ''),
                SUM(checkouts)
            FROM library_checkouts
            GROUP BY title, creator, materialtype
            ORDER BY SUM(checkouts) DESC
            LIMIT 10
        """)

        self.fill_tree(self.dashboard_tree, top_titles)

    def load_explorer(self):
        rows = self.query("""
            SELECT
                title,
                creator,
                materialtype,
                checkoutyear,
                checkoutmonth,
                checkouts,
                publisher
            FROM library_checkouts
            ORDER BY checkoutyear DESC, checkoutmonth DESC
            LIMIT 500
        """)

        self.fill_tree(self.explorer_tree, rows)

    def search_dataset(self):
        keyword = self.search_entry.get().strip()

        if not keyword:
            self.load_explorer()
            return

        try:
            pattern = f"%{keyword}%"

            rows = self.query("""
                SELECT
                    title,
                    creator,
                    materialtype,
                    checkoutyear,
                    checkoutmonth,
                    checkouts,
                    publisher
                FROM library_checkouts
                WHERE title LIKE %s
                   OR creator LIKE %s
                   OR publisher LIKE %s
                   OR materialtype LIKE %s
                   OR isbn LIKE %s
                ORDER BY checkouts DESC
                LIMIT 500
            """, (pattern, pattern, pattern, pattern, pattern))

            self.fill_tree(self.explorer_tree, rows)

        except Error as error:
            messagebox.showerror(
                "Search Error",
                str(error)
            )

    def clear_search(self):
        self.search_entry.delete(0, tk.END)
        self.load_explorer()

    def load_creators(self):
        rows = self.query("""
            SELECT
                creator,
                COUNT(DISTINCT title),
                SUM(checkouts)
            FROM library_checkouts
            WHERE creator IS NOT NULL
              AND TRIM(creator) <> ''
            GROUP BY creator
            ORDER BY SUM(checkouts) DESC
            LIMIT 100
        """)

        self.fill_tree(self.creator_tree, rows)

    def load_materials(self):
        rows = self.query("""
            SELECT
                materialtype,
                COUNT(*),
                SUM(checkouts)
            FROM library_checkouts
            WHERE materialtype IS NOT NULL
              AND TRIM(materialtype) <> ''
            GROUP BY materialtype
            ORDER BY SUM(checkouts) DESC
        """)

        self.fill_tree(self.material_tree, rows)

    def load_trends(self):
        years = self.query("""
            SELECT
                checkoutyear,
                COUNT(*),
                SUM(checkouts)
            FROM library_checkouts
            WHERE checkoutyear IS NOT NULL
            GROUP BY checkoutyear
            ORDER BY checkoutyear
        """)

        months = self.query("""
            SELECT
                checkoutmonth,
                COUNT(*),
                SUM(checkouts)
            FROM library_checkouts
            WHERE checkoutmonth IS NOT NULL
            GROUP BY checkoutmonth
            ORDER BY checkoutmonth
        """)

        self.fill_tree(self.year_tree, years)
        self.fill_tree(self.month_tree, months)

    def load_publishers(self):
        rows = self.query("""
            SELECT
                publisher,
                COUNT(DISTINCT title),
                SUM(checkouts)
            FROM library_checkouts
            WHERE publisher IS NOT NULL
              AND TRIM(publisher) <> ''
            GROUP BY publisher
            ORDER BY SUM(checkouts) DESC
            LIMIT 100
        """)

        self.fill_tree(self.publisher_tree, rows)


if __name__ == "__main__":
    root = tk.Tk()
    app = LibraryAnalyticsApp(root)
    root.mainloop()
