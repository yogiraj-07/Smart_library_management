import mysql.connector as mysql_connector
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
import importlib

try:
    mysql = importlib.import_module("mysql.connector")
    Error = getattr(mysql, "Error", Exception)
except ImportError:
    mysql = None
    Error = Exception

# EDIT THESE SETTINGS TO MATCH YOUR MYSQL SERVER
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "9892885747",
    "database": "library_db",
    "port": 3306,
}

FINE_PER_DAY = 10.00


class LibraryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Library Management System")
        self.root.geometry("1120x700")
        self.root.minsize(950, 600)
        self.conn = None
        self.connect_db()

        self.style = ttk.Style()
        try:
            self.style.theme_use("clam")
        except tk.TclError:
            pass

        self.build_ui()
        self.refresh_all()

        self.root.protocol("WM_DELETE_WINDOW", self.close)

    def connect_db(self):
        try:
            self.conn = mysql_connector.connect(**DB_CONFIG)
        except Error as exc:
            messagebox.showerror(
                "Database connection failed",
                "Could not connect to MySQL.\n\n"
                "Check DB_CONFIG in library_app.py (host, username, password, database, port).\n\n"
                f"MySQL says: {exc}"
            )
            self.root.after(100, self.root.destroy)

    def cursor(self):
        if not self.conn or not self.conn.is_connected():
            self.conn = mysql_connector.connect(**DB_CONFIG)
        return self.conn.cursor()

    def build_ui(self):
        header = ttk.Frame(self.root, padding=14)
        header.pack(fill="x")
        ttk.Label(header, text="LIBRARY MANAGEMENT SYSTEM",
                  font=("Segoe UI", 20, "bold")).pack(side="left")
        ttk.Button(header, text="Refresh", command=self.refresh_all).pack(side="right")

        self.tabs = ttk.Notebook(self.root)
        self.tabs.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        self.dashboard_tab = ttk.Frame(self.tabs, padding=12)
        self.books_tab = ttk.Frame(self.tabs, padding=12)
        self.members_tab = ttk.Frame(self.tabs, padding=12)
        self.loans_tab = ttk.Frame(self.tabs, padding=12)
        self.fines_tab = ttk.Frame(self.tabs, padding=12)

        self.tabs.add(self.dashboard_tab, text="Dashboard")
        self.tabs.add(self.books_tab, text="Books")
        self.tabs.add(self.members_tab, text="Members")
        self.tabs.add(self.loans_tab, text="Issue / Return")
        self.tabs.add(self.fines_tab, text="Fines")

        self.build_dashboard()
        self.build_books()
        self.build_members()
        self.build_loans()
        self.build_fines()

    def tree(self, parent, columns, headings, height=14):
        frame = ttk.Frame(parent)
        frame.pack(fill="both", expand=True, pady=8)
        tree = ttk.Treeview(frame, columns=columns, show="headings", height=height)
        ybar = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        xbar = ttk.Scrollbar(frame, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=ybar.set, xscrollcommand=xbar.set)
        tree.grid(row=0, column=0, sticky="nsew")
        ybar.grid(row=0, column=1, sticky="ns")
        xbar.grid(row=1, column=0, sticky="ew")
        frame.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)
        for col, heading in zip(columns, headings):
            tree.heading(col, text=heading)
            tree.column(col, width=130, anchor="center")
        return tree

    def run_query(self, query, params=(), fetch=False):
        cur = self.cursor()
        try:
            cur.execute(query, params)
            result = cur.fetchall() if fetch else cur.rowcount
            if not fetch:
                self.conn.commit()
            return result
        finally:
            cur.close()

    def build_dashboard(self):
        ttk.Label(self.dashboard_tab, text="Library overview",
                  font=("Segoe UI", 16, "bold")).pack(anchor="w")
        self.stats_frame = ttk.Frame(self.dashboard_tab)
        self.stats_frame.pack(fill="x", pady=12)
        self.stat_labels = {}
        for key, title in [("books", "Book titles"), ("copies", "Total copies"),
                           ("available", "Available copies"), ("members", "Members"),
                           ("active", "Active loans"), ("unpaid", "Unpaid fines")]:
            card = ttk.LabelFrame(self.stats_frame, text=title, padding=16)
            card.pack(side="left", fill="both", expand=True, padx=5)
            label = ttk.Label(card, text="—", font=("Segoe UI", 20, "bold"))
            label.pack()
            self.stat_labels[key] = label
        ttk.Label(self.dashboard_tab, text="Currently issued books",
                  font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(18, 0))
        self.active_tree = self.tree(
            self.dashboard_tab,
            ("loan", "book", "member", "issue", "due"),
            ("Loan ID", "Book", "Member", "Issue date", "Due date"), 12
        )

    def build_books(self):
        bar = ttk.Frame(self.books_tab)
        bar.pack(fill="x")
        ttk.Label(bar, text="Search book title:").pack(side="left")
        self.book_search = tk.StringVar()
        entry = ttk.Entry(bar, textvariable=self.book_search, width=32)
        entry.pack(side="left", padx=8)
        entry.bind("<KeyRelease>", lambda _e: self.load_books())
        ttk.Button(bar, text="Search", command=self.load_books).pack(side="left")
        ttk.Button(bar, text="Show all", command=lambda: (self.book_search.set(""), self.load_books())).pack(side="left", padx=6)

        form = ttk.LabelFrame(self.books_tab, text="Add a book", padding=10)
        form.pack(fill="x", pady=10)
        self.book_title = tk.StringVar()
        self.book_isbn = tk.StringVar()
        self.book_author = tk.StringVar()
        self.book_category = tk.StringVar()
        self.book_year = tk.StringVar()
        fields = [("Title", self.book_title), ("ISBN (13 digits)", self.book_isbn),
                  ("Author name", self.book_author), ("Category", self.book_category),
                  ("Publish year", self.book_year)]
        for i, (label, var) in enumerate(fields):
            ttk.Label(form, text=label).grid(row=0, column=i, padx=4, sticky="w")
            ttk.Entry(form, textvariable=var, width=19).grid(row=1, column=i, padx=4, pady=4)
        ttk.Button(form, text="Add book", command=self.add_book).grid(row=1, column=5, padx=8)
        self.books_tree = self.tree(
            self.books_tab, ("id", "title", "author", "category", "year", "total", "available"),
            ("Book ID", "Title", "Author", "Category", "Year", "Copies", "Available")
        )

    def build_members(self):
        form = ttk.LabelFrame(self.members_tab, text="Add a member", padding=10)
        form.pack(fill="x")
        self.member_name = tk.StringVar()
        self.member_email = tk.StringVar()
        self.member_phone = tk.StringVar()
        for i, (label, var) in enumerate([
            ("Full name", self.member_name), ("Email", self.member_email), ("Phone (10 digits)", self.member_phone)
        ]):
            ttk.Label(form, text=label).grid(row=0, column=i, padx=5, sticky="w")
            ttk.Entry(form, textvariable=var, width=28).grid(row=1, column=i, padx=5, pady=5)
        ttk.Button(form, text="Add member", command=self.add_member).grid(row=1, column=3, padx=8)
        self.members_tree = self.tree(
            self.members_tab, ("id", "name", "email", "phone", "joined", "status"),
            ("Member ID", "Name", "Email", "Phone", "Join date", "Status")
        )

    def build_loans(self):
        issue = ttk.LabelFrame(self.loans_tab, text="Issue a book copy", padding=10)
        issue.pack(fill="x")
        self.issue_copy = tk.StringVar()
        self.issue_member = tk.StringVar()
        self.issue_due = tk.StringVar(value=date.today().isoformat())
        for i, (label, var) in enumerate([
            ("Copy ID", self.issue_copy), ("Member ID", self.issue_member), ("Due date (YYYY-MM-DD)", self.issue_due)
        ]):
            ttk.Label(issue, text=label).grid(row=0, column=i, padx=5, sticky="w")
            ttk.Entry(issue, textvariable=var, width=24).grid(row=1, column=i, padx=5, pady=5)
        ttk.Button(issue, text="Issue book", command=self.issue_book).grid(row=1, column=3, padx=8)

        ret = ttk.LabelFrame(self.loans_tab, text="Return a book", padding=10)
        ret.pack(fill="x", pady=10)
        self.return_loan = tk.StringVar()
        ttk.Label(ret, text="Loan ID").pack(side="left")
        ttk.Entry(ret, textvariable=self.return_loan, width=15).pack(side="left", padx=8)
        ttk.Button(ret, text="Record return", command=self.return_book).pack(side="left")
        ttk.Label(ret, text=f"Late fine: ₹{FINE_PER_DAY:.2f} per day",
                  foreground="#555").pack(side="left", padx=18)

        self.loans_tree = self.tree(
            self.loans_tab, ("loan", "copy", "book", "member", "issue", "due", "state"),
            ("Loan ID", "Copy ID", "Book", "Member", "Issue date", "Due date", "Status")
        )

    def build_fines(self):
        bar = ttk.Frame(self.fines_tab)
        bar.pack(fill="x")
        ttk.Button(bar, text="Mark selected fine as paid", command=self.pay_fine).pack(side="left")
        ttk.Label(bar, text="Select a fine row first.").pack(side="left", padx=10)
        self.fines_tree = self.tree(
            self.fines_tab, ("fine", "loan", "member", "book", "amount", "paid"),
            ("Fine ID", "Loan ID", "Member", "Book", "Amount (₹)", "Paid?")
        )

    def add_book(self):
        title, isbn = self.book_title.get().strip(), self.book_isbn.get().strip()
        author, category, year = self.book_author.get().strip(), self.book_category.get().strip(), self.book_year.get().strip()
        if not title or not author or not category:
            messagebox.showwarning("Missing details", "Title, author and category are required.")
            return
        if isbn and (len(isbn) != 13 or not isbn.isdigit()):
            messagebox.showwarning("Invalid ISBN", "ISBN must be exactly 13 digits, or left blank.")
            return
        try:
            if year and not year.isdigit():
                raise ValueError("Publish year must be a number.")
            cur = self.cursor()
            cur.execute("SELECT author_id FROM Authors WHERE name=%s", (author,))
            row = cur.fetchone()
            if row:
                author_id = row[0]
            else:
                cur.execute("INSERT INTO Authors(name) VALUES(%s)", (author,))
                author_id = cur.lastrowid
            cur.execute(
                "INSERT INTO Books(title,isbn,author_id,category,publish_year) VALUES(%s,%s,%s,%s,%s)",
                (title, isbn or None, author_id, category, int(year) if year else None)
            )
            self.conn.commit()
            cur.close()
            for var in (self.book_title, self.book_isbn, self.book_author, self.book_category, self.book_year):
                var.set("")
            self.refresh_all()
            messagebox.showinfo("Success", "Book added successfully.")
        except (Error, ValueError) as exc:
            if self.conn:
                self.conn.rollback()
            messagebox.showerror("Could not add book", str(exc))

    def add_member(self):
        name, email, phone = self.member_name.get().strip(), self.member_email.get().strip(), self.member_phone.get().strip()
        if not name or not email:
            messagebox.showwarning("Missing details", "Name and email are required.")
            return
        if phone and (len(phone) != 10 or not phone.isdigit()):
            messagebox.showwarning("Invalid phone", "Phone must contain exactly 10 digits.")
            return
        try:
            self.run_query(
                "INSERT INTO Members(name,email,phone) VALUES(%s,%s,%s)",
                (name, email, phone or None)
            )
            self.member_name.set(""); self.member_email.set(""); self.member_phone.set("")
            self.refresh_all()
            messagebox.showinfo("Success", "Member added successfully.")
        except Error as exc:
            messagebox.showerror("Could not add member", str(exc))

    def issue_book(self):
        try:
            copy_id = int(self.issue_copy.get())
            member_id = int(self.issue_member.get())
            due = date.fromisoformat(self.issue_due.get().strip())
            today = date.today()
            if due < today:
                raise ValueError("Due date cannot be earlier than today.")
            cur = self.cursor()
            cur.execute("SELECT status FROM Book_Copies WHERE copy_id=%s FOR UPDATE", (copy_id,))
            copy = cur.fetchone()
            if not copy or copy[0] != "Available":
                raise ValueError("That copy does not exist or is not available.")
            cur.execute("SELECT status FROM Members WHERE member_id=%s", (member_id,))
            member = cur.fetchone()
            if not member or member[0] != "Active":
                raise ValueError("Member does not exist or is not Active.")
            cur.execute(
                "INSERT INTO Loans(copy_id,member_id,issue_date,due_date) VALUES(%s,%s,%s,%s)",
                (copy_id, member_id, today, due)
            )
            cur.execute("UPDATE Book_Copies SET status='Issued' WHERE copy_id=%s", (copy_id,))
            self.conn.commit()
            cur.close()
            self.issue_copy.set(""); self.issue_member.set("")
            self.refresh_all()
            messagebox.showinfo("Success", "Book issued successfully.")
        except (Error, ValueError) as exc:
            if self.conn:
                self.conn.rollback()
            messagebox.showerror("Could not issue book", str(exc))

    def return_book(self):
        try:
            loan_id = int(self.return_loan.get())
            cur = self.cursor()
            cur.execute("""
                SELECT l.copy_id, l.due_date, r.return_id
                FROM Loans l LEFT JOIN Returns r ON r.loan_id=l.loan_id
                WHERE l.loan_id=%s FOR UPDATE
            """, (loan_id,))
            row = cur.fetchone()
            if not row:
                raise ValueError("Loan ID not found.")
            copy_id, due_date, return_id = row
            if return_id:
                raise ValueError("This loan has already been returned.")
            today = date.today()
            cur.execute("INSERT INTO Returns(loan_id,return_date) VALUES(%s,%s)", (loan_id, today))
            cur.execute("UPDATE Book_Copies SET status='Available' WHERE copy_id=%s", (copy_id,))
            late_days = max(0, (today - due_date).days)
            if late_days:
                amount = late_days * FINE_PER_DAY
                cur.execute(
                    "INSERT INTO Fines(loan_id,amount,paid) VALUES(%s,%s,'N')",
                    (loan_id, amount)
                )
            self.conn.commit()
            cur.close()
            self.return_loan.set("")
            self.refresh_all()
            msg = "Return recorded."
            if late_days:
                msg += f"\nLate by {late_days} day(s). Fine: ₹{amount:.2f}"
            else:
                msg += "\nNo fine is due."
            messagebox.showinfo("Return successful", msg)
        except (Error, ValueError) as exc:
            if self.conn:
                self.conn.rollback()
            messagebox.showerror("Could not record return", str(exc))

    def pay_fine(self):
        selected = self.fines_tree.selection()
        if not selected:
            messagebox.showwarning("Select a fine", "Select a fine row first.")
            return
        fine_id = self.fines_tree.item(selected[0], "values")[0]
        try:
            self.run_query("UPDATE Fines SET paid='Y' WHERE fine_id=%s", (fine_id,))
            self.refresh_all()
            messagebox.showinfo("Success", f"Fine #{fine_id} marked as paid.")
        except Error as exc:
            messagebox.showerror("Error", str(exc))

    def fill_tree(self, tree, rows):
        tree.delete(*tree.get_children())
        for row in rows:
            tree.insert("", "end", values=row)

    def load_books(self):
        term = f"%{self.book_search.get().strip()}%"
        rows = self.run_query("""
            SELECT b.book_id,b.title,a.name,b.category,b.publish_year,
                   COUNT(c.copy_id),COALESCE(SUM(c.status='Available'),0)
            FROM Books b JOIN Authors a ON a.author_id=b.author_id
            LEFT JOIN Book_Copies c ON c.book_id=b.book_id
            WHERE b.title LIKE %s
            GROUP BY b.book_id,b.title,a.name,b.category,b.publish_year
            ORDER BY b.title
        """, (term,), True)
        self.fill_tree(self.books_tree, rows)

    def refresh_all(self):
        if not self.conn:
            return
        try:
            stats = {
                "books": "SELECT COUNT(*) FROM Books",
                "copies": "SELECT COUNT(*) FROM Book_Copies",
                "available": "SELECT COUNT(*) FROM Book_Copies WHERE status='Available'",
                "members": "SELECT COUNT(*) FROM Members",
                "active": """SELECT COUNT(*) FROM Loans l LEFT JOIN Returns r ON r.loan_id=l.loan_id
                             WHERE r.return_id IS NULL""",
                "unpaid": "SELECT COUNT(*) FROM Fines WHERE paid='N'",
            }
            for key, query in stats.items():
                self.stat_labels[key].config(text=str(self.run_query(query, fetch=True)[0][0]))
            self.load_books()
            self.fill_tree(self.members_tree, self.run_query(
                "SELECT member_id,name,email,phone,join_date,status FROM Members ORDER BY member_id", fetch=True))
            active = self.run_query("""
                SELECT l.loan_id,b.title,m.name,l.issue_date,l.due_date
                FROM Loans l JOIN Book_Copies c ON c.copy_id=l.copy_id
                JOIN Books b ON b.book_id=c.book_id JOIN Members m ON m.member_id=l.member_id
                LEFT JOIN Returns r ON r.loan_id=l.loan_id
                WHERE r.return_id IS NULL ORDER BY l.due_date
            """, fetch=True)
            self.fill_tree(self.active_tree, active)
            loans = self.run_query("""
                SELECT l.loan_id,l.copy_id,b.title,m.name,l.issue_date,l.due_date,
                       CASE WHEN r.return_id IS NULL THEN 'Issued' ELSE 'Returned' END
                FROM Loans l JOIN Book_Copies c ON c.copy_id=l.copy_id
                JOIN Books b ON b.book_id=c.book_id JOIN Members m ON m.member_id=l.member_id
                LEFT JOIN Returns r ON r.loan_id=l.loan_id ORDER BY l.loan_id DESC
            """, fetch=True)
            self.fill_tree(self.loans_tree, loans)
            fines = self.run_query("""
                SELECT f.fine_id,f.loan_id,m.name,b.title,f.amount,f.paid
                FROM Fines f JOIN Loans l ON l.loan_id=f.loan_id
                JOIN Members m ON m.member_id=l.member_id
                JOIN Book_Copies c ON c.copy_id=l.copy_id
                JOIN Books b ON b.book_id=c.book_id ORDER BY f.fine_id DESC
            """, fetch=True)
            self.fill_tree(self.fines_tree, fines)
        except Error as exc:
            messagebox.showerror("Refresh failed", str(exc))

    def close(self):
        if self.conn and self.conn.is_connected():
            self.conn.close()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = LibraryApp(root)
    root.mainloop()
