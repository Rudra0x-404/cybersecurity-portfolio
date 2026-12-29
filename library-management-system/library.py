"""
=================================================================================
Library Management System
Class 12 IP Project  |  Python + MySQL (MariaDB)

A desktop application to manage a school library:
  * Add / view / search / update / delete books
  * Add / view / search / update / delete members
  * Issue books to members and record returns (with fine calculation)
  * View all current issues and overdue books

Database: library_db  (tables: books, members, issues)
Driver:   PyMySQL  (pure-Python MySQL/MariaDB client, PEP 249)
GUI:      Tkinter  (comes bundled with Python)

SETUP INSTRUCTIONS
------------------
1. Start MariaDB/MySQL.
2. Create the database and tables:
      mysql -u libuser -plibpass library_db < library_db.sql
3. Edit DB_CONFIG below if your host/user/password/port differ.
4. Run:
      python library.py
=================================================================================
"""

import os
import tkinter as tk
from tkinter import ttk, messagebox
import pymysql
from pymysql.cursors import DictCursor
from datetime import date, timedelta


# ---------------------------------------------------------------------------
# Database configuration
# ---------------------------------------------------------------------------
# Credentials are read from environment variables so they are NOT hardcoded
# in the source. Set these before running, or edit the defaults below.
# Example (Linux/macOS):
#   export LIB_DB_HOST=127.0.0.1
#   export LIB_DB_PORT=3307
#   export LIB_DB_USER=libuser
#   export LIB_DB_PASS=libpass
#   export LIB_DB_NAME=library_db
DB_CONFIG = {
    "host": os.environ.get("LIB_DB_HOST", "127.0.0.1"),
    "port": int(os.environ.get("LIB_DB_PORT", "3307")),
    "user": os.environ.get("LIB_DB_USER", "libuser"),
    "password": os.environ.get("LIB_DB_PASS", "libpass"),
    "database": os.environ.get("LIB_DB_NAME", "library_db"),
    "charset": "utf8mb4",
    "cursorclass": DictCursor,    # returns rows as dicts (easier to read)
    "autocommit": False,          # we commit manually after writes
}


def get_connection():
    """Return a fresh PyMySQL connection using DB_CONFIG."""
    return pymysql.connect(**DB_CONFIG)


# ===========================================================================
# Data Access Layer  (all database operations live here)
# ===========================================================================

class LibraryDB:
    """Wrapper around PyMySQL for the library domain operations."""

    # ---------------- Books ----------------
    def add_book(self, title, author, isbn, category, price, qty):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO books (title, author, isbn, category, price, qty, status) "
                    "VALUES (%s, %s, %s, %s, %s, %s, 'Available')",
                    (title, author, isbn, category, price, qty),
                )
            conn.commit()
        finally:
            conn.close()

    def get_all_books(self):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM books ORDER BY book_id")
                return cur.fetchall()
        finally:
            conn.close()

    def search_books(self, keyword):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                like = f"%{keyword}%"
                cur.execute(
                    "SELECT * FROM books "
                    "WHERE title LIKE %s OR author LIKE %s OR isbn LIKE %s "
                    "ORDER BY book_id",
                    (like, like, like),
                )
                return cur.fetchall()
        finally:
            conn.close()

    def update_book(self, book_id, title, author, isbn, category, price, qty, status):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE books SET title=%s, author=%s, isbn=%s, category=%s, "
                    "price=%s, qty=%s, status=%s WHERE book_id=%s",
                    (title, author, isbn, category, price, qty, status, book_id),
                )
            conn.commit()
        finally:
            conn.close()

    def delete_book(self, book_id):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM books WHERE book_id=%s", (book_id,))
            conn.commit()
        finally:
            conn.close()

    # ---------------- Members ----------------
    def add_member(self, name, email, phone, join_date):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO members (name, email, phone, join_date, status) "
                    "VALUES (%s, %s, %s, %s, 'Active')",
                    (name, email, phone, join_date),
                )
            conn.commit()
        finally:
            conn.close()

    def get_all_members(self):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM members ORDER BY member_id")
                return cur.fetchall()
        finally:
            conn.close()

    def search_members(self, keyword):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                like = f"%{keyword}%"
                cur.execute(
                    "SELECT * FROM members WHERE name LIKE %s OR email LIKE %s "
                    "ORDER BY member_id",
                    (like, like),
                )
                return cur.fetchall()
        finally:
            conn.close()

    def update_member(self, member_id, name, email, phone, join_date, status):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE members SET name=%s, email=%s, phone=%s, join_date=%s, "
                    "status=%s WHERE member_id=%s",
                    (name, email, phone, join_date, status, member_id),
                )
            conn.commit()
        finally:
            conn.close()

    def delete_member(self, member_id):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM members WHERE member_id=%s", (member_id,))
            conn.commit()
        finally:
            conn.close()

    # ---------------- Issues / Returns ----------------
    def issue_book(self, book_id, member_id, issue_date, due_date):
        """Issue a book: insert into issues, mark book as Issued, reduce qty."""
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO issues (book_id, member_id, issue_date, due_date, return_date, fine) "
                    "VALUES (%s, %s, %s, %s, NULL, 0.00)",
                    (book_id, member_id, issue_date, due_date),
                )
                cur.execute(
                    "UPDATE books SET status='Issued', qty = GREATEST(qty-1, 0) WHERE book_id=%s",
                    (book_id,),
                )
            conn.commit()
        finally:
            conn.close()

    def return_book(self, issue_id, fine=0.00):
        """Mark an issue as returned: set return_date, fine, free up the book."""
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                # Find which book this issue is for
                cur.execute("SELECT book_id FROM issues WHERE issue_id=%s", (issue_id,))
                row = cur.fetchone()
                if not row:
                    conn.close()
                    return False
                book_id = row["book_id"]

                cur.execute(
                    "UPDATE issues SET return_date=%s, fine=%s WHERE issue_id=%s",
                    (date.today(), fine, issue_id),
                )
                cur.execute(
                    "UPDATE books SET status='Available', qty = qty + 1 WHERE book_id=%s",
                    (book_id,),
                )
            conn.commit()
            return True
        finally:
            conn.close()

    def get_all_issues(self):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT i.issue_id, b.title AS book_title, m.name AS member_name, "
                    "i.issue_date, i.due_date, i.return_date, i.fine "
                    "FROM issues i "
                    "JOIN books b ON i.book_id = b.book_id "
                    "JOIN members m ON i.member_id = m.member_id "
                    "ORDER BY i.issue_id DESC"
                )
                return cur.fetchall()
        finally:
            conn.close()

    def get_overdue_books(self):
        """Books whose due_date has passed and are not yet returned."""
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT i.issue_id, b.title AS book_title, m.name AS member_name, "
                    "i.due_date, DATEDIFF(%s, i.due_date) AS days_overdue "
                    "FROM issues i "
                    "JOIN books b ON i.book_id = b.book_id "
                    "JOIN members m ON i.member_id = m.member_id "
                    "WHERE i.return_date IS NULL AND i.due_date < %s "
                    "ORDER BY i.due_date",
                    (date.today(), date.today()),
                )
                return cur.fetchall()
        finally:
            conn.close()

    def is_book_available(self, book_id):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT status, qty FROM books WHERE book_id=%s", (book_id,))
                return cur.fetchone()
        finally:
            conn.close()

    def get_book_title(self, book_id):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT title FROM books WHERE book_id=%s", (book_id,))
                row = cur.fetchone()
                return row["title"] if row else "Unknown"
        finally:
            conn.close()

    def get_member_name(self, member_id):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT name FROM members WHERE member_id=%s", (member_id,))
                row = cur.fetchone()
                return row["name"] if row else "Unknown"
        finally:
            conn.close()


# ===========================================================================
# GUI Application
# ===========================================================================

class LibraryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Library Management System - Class 12 IP Project")
        self.root.geometry("1100x650")

        self.db = LibraryDB()

        self._build_ui()
        self.refresh_books()
        self.refresh_members()
        self.refresh_issues()

    # ------------------------------------------------------------------ UI --
    def _build_ui(self):
        # Notebook (tabs)
        nb = ttk.Notebook(self.root)
        nb.pack(fill="both", expand=True, padx=8, pady=8)

        self.tab_books = ttk.Frame(nb)
        self.tab_members = ttk.Frame(nb)
        self.tab_issues = ttk.Frame(nb)
        self.tab_overdue = ttk.Frame(nb)

        nb.add(self.tab_books, text="📚 Books")
        nb.add(self.tab_members, text="👥 Members")
        nb.add(self.tab_issues, text="🔖 Issues / Returns")
        nb.add(self.tab_overdue, text="⏰ Overdue")

        self._build_books_tab()
        self._build_members_tab()
        self._build_issues_tab()
        self._build_overdue_tab()

    # ---------------------------------------------------------------- Books --
    def _build_books_tab(self):
        frame = self.tab_books

        # --- input form ---
        form = ttk.LabelFrame(frame, text="Add / Update Book")
        form.pack(fill="x", padx=8, pady=6)

        labels = ["Title", "Author", "ISBN", "Category", "Price", "Qty"]
        self.book_entries = {}
        for i, lab in enumerate(labels):
            ttk.Label(form, text=lab + ":").grid(row=i // 3, column=(i % 3) * 2,
                                                 sticky="e", padx=5, pady=4)
            ent = ttk.Entry(form, width=22)
            ent.grid(row=i // 3, column=(i % 3) * 2 + 1, padx=5, pady=4)
            self.book_entries[lab.lower()] = ent

        btn_frame = ttk.Frame(form)
        btn_frame.grid(row=2, column=0, columnspan=6, pady=8)
        ttk.Button(btn_frame, text="Add Book", command=self.add_book).pack(side="left", padx=4)
        ttk.Button(btn_frame, text="Update Selected", command=self.update_book).pack(side="left", padx=4)
        ttk.Button(btn_frame, text="Delete Selected", command=self.delete_book).pack(side="left", padx=4)
        ttk.Button(btn_frame, text="Clear", command=self.clear_book_form).pack(side="left", padx=4)

        # --- search ---
        search_frame = ttk.Frame(frame)
        search_frame.pack(fill="x", padx=8, pady=4)
        ttk.Label(search_frame, text="Search:").pack(side="left")
        self.book_search = ttk.Entry(search_frame, width=30)
        self.book_search.pack(side="left", padx=5)
        ttk.Button(search_frame, text="Search", command=self.search_books).pack(side="left", padx=4)
        ttk.Button(search_frame, text="Show All", command=self.refresh_books).pack(side="left", padx=4)

        # --- table ---
        cols = ("book_id", "title", "author", "isbn", "category", "price", "qty", "status")
        self.book_tree = ttk.Treeview(frame, columns=cols, show="headings", height=12)
        for c in cols:
            self.book_tree.heading(c, text=c.title())
            self.book_tree.column(c, width=120, anchor="center")
        self.book_tree.pack(fill="both", expand=True, padx=8, pady=6)
        self.book_tree.bind("<<TreeviewSelect>>", self.on_book_select)

    # -------------------------------------------------------------- Members --
    def _build_members_tab(self):
        frame = self.tab_members

        form = ttk.LabelFrame(frame, text="Add / Update Member")
        form.pack(fill="x", padx=8, pady=6)

        labels = ["Name", "Email", "Phone", "Join Date (YYYY-MM-DD)"]
        self.member_entries = {}
        for i, lab in enumerate(labels):
            ttk.Label(form, text=lab + ":").grid(row=i // 2, column=(i % 2) * 2,
                                                 sticky="e", padx=5, pady=4)
            ent = ttk.Entry(form, width=30)
            ent.grid(row=i // 2, column=(i % 2) * 2 + 1, padx=5, pady=4)
            self.member_entries[lab.lower().replace(" ", "_")] = ent

        btn_frame = ttk.Frame(form)
        btn_frame.grid(row=2, column=0, columnspan=4, pady=8)
        ttk.Button(btn_frame, text="Add Member", command=self.add_member).pack(side="left", padx=4)
        ttk.Button(btn_frame, text="Update Selected", command=self.update_member).pack(side="left", padx=4)
        ttk.Button(btn_frame, text="Delete Selected", command=self.delete_member).pack(side="left", padx=4)
        ttk.Button(btn_frame, text="Clear", command=self.clear_member_form).pack(side="left", padx=4)

        search_frame = ttk.Frame(frame)
        search_frame.pack(fill="x", padx=8, pady=4)
        ttk.Label(search_frame, text="Search:").pack(side="left")
        self.member_search = ttk.Entry(search_frame, width=30)
        self.member_search.pack(side="left", padx=5)
        ttk.Button(search_frame, text="Search", command=self.search_members).pack(side="left", padx=4)
        ttk.Button(search_frame, text="Show All", command=self.refresh_members).pack(side="left", padx=4)

        cols = ("member_id", "name", "email", "phone", "join_date", "status")
        self.member_tree = ttk.Treeview(frame, columns=cols, show="headings", height=12)
        for c in cols:
            self.member_tree.heading(c, text=c.title().replace("_", " "))
            self.member_tree.column(c, width=150, anchor="center")
        self.member_tree.pack(fill="both", expand=True, padx=8, pady=6)
        self.member_tree.bind("<<TreeviewSelect>>", self.on_member_select)

    # ---------------------------------------------------------- Issues tab ---
    def _build_issues_tab(self):
        frame = self.tab_issues

        form = ttk.LabelFrame(frame, text="Issue a Book")
        form.pack(fill="x", padx=8, pady=6)

        ttk.Label(form, text="Book ID:").grid(row=0, column=0, sticky="e", padx=5, pady=4)
        self.issue_book_id = ttk.Entry(form, width=10)
        self.issue_book_id.grid(row=0, column=1, padx=5, pady=4)
        self.issue_book_title = ttk.Label(form, text="", width=30, foreground="blue")
        self.issue_book_title.grid(row=0, column=2, padx=5, pady=4)

        ttk.Label(form, text="Member ID:").grid(row=1, column=0, sticky="e", padx=5, pady=4)
        self.issue_member_id = ttk.Entry(form, width=10)
        self.issue_member_id.grid(row=1, column=1, padx=5, pady=4)
        self.issue_member_name = ttk.Label(form, text="", width=30, foreground="blue")
        self.issue_member_name.grid(row=1, column=2, padx=5, pady=4)

        ttk.Label(form, text="Due Date (YYYY-MM-DD):").grid(row=2, column=0, sticky="e", padx=5, pady=4)
        default_due = (date.today() + timedelta(days=14)).isoformat()
        self.issue_due_date = ttk.Entry(form, width=15)
        self.issue_due_date.insert(0, default_due)
        self.issue_due_date.grid(row=2, column=1, padx=5, pady=4)

        btn_frame = ttk.Frame(form)
        btn_frame.grid(row=3, column=0, columnspan=4, pady=8)
        ttk.Button(btn_frame, text="Lookup", command=self.lookup_issue_entities).pack(side="left", padx=4)
        ttk.Button(btn_frame, text="Issue Book", command=self.issue_book_action).pack(side="left", padx=4)

        # return section
        ret = ttk.LabelFrame(frame, text="Return a Book")
        ret.pack(fill="x", padx=8, pady=6)
        ttk.Label(ret, text="Issue ID:").pack(side="left", padx=5)
        self.return_issue_id = ttk.Entry(ret, width=10)
        self.return_issue_id.pack(side="left", padx=5)
        ttk.Label(ret, text="Fine (₹):").pack(side="left", padx=5)
        self.return_fine = ttk.Entry(ret, width=8)
        self.return_fine.insert(0, "0")
        self.return_fine.pack(side="left", padx=5)
        ttk.Button(ret, text="Return Book", command=self.return_book_action).pack(side="left", padx=6)
        ttk.Button(ret, text="Refresh", command=self.refresh_issues).pack(side="left", padx=6)

        cols = ("issue_id", "book_title", "member_name", "issue_date", "due_date", "return_date", "fine")
        self.issue_tree = ttk.Treeview(frame, columns=cols, show="headings", height=10)
        for c in cols:
            self.issue_tree.heading(c, text=c.title().replace("_", " "))
            self.issue_tree.column(c, width=140, anchor="center")
        self.issue_tree.pack(fill="both", expand=True, padx=8, pady=6)

    # ----------------------------------------------------------- Overdue tab --
    def _build_overdue_tab(self):
        frame = self.tab_overdue

        info = ttk.Label(frame,
                         text="Books not returned by their due date. "
                              "Fine is ₹5 per overdue day (editable in code).",
                         wraplength=1000, justify="left")
        info.pack(padx=8, pady=6, anchor="w")

        btn_frame = ttk.Frame(frame)
        btn_frame.pack(pady=4)
        ttk.Button(btn_frame, text="Refresh", command=self.refresh_overdue).pack(side="left", padx=4)

        cols = ("issue_id", "book_title", "member_name", "due_date", "days_overdue")
        self.overdue_tree = ttk.Treeview(frame, columns=cols, show="headings", height=12)
        for c in cols:
            self.overdue_tree.heading(c, text=c.title().replace("_", " "))
            self.overdue_tree.column(c, width=180, anchor="center")
        self.overdue_tree.pack(fill="both", expand=True, padx=8, pady=6)

    # ---------------------------------------------------------------- Books --
    def clear_book_form(self):
        for ent in self.book_entries.values():
            ent.delete(0, tk.END)
        self.book_tree.selection_remove(self.book_tree.selection())

    def on_book_select(self, event):
        sel = self.book_tree.selection()
        if not sel:
            return
        vals = self.book_tree.item(sel[0], "values")
        keys = ["title", "author", "isbn", "category", "price", "qty"]
        for key, val in zip(keys, vals[1:7]):
            self.book_entries[key].delete(0, tk.END)
            self.book_entries[key].insert(0, val)

    def _get_book_form_data(self):
        return (
            self.book_entries["title"].get().strip(),
            self.book_entries["author"].get().strip(),
            self.book_entries["isbn"].get().strip(),
            self.book_entries["category"].get().strip(),
            self.book_entries["price"].get().strip(),
            self.book_entries["qty"].get().strip(),
        )

    def add_book(self):
        title, author, isbn, category, price, qty = self._get_book_form_data()
        if not title or not author:
            messagebox.showerror("Error", "Title and Author are required.")
            return
        try:
            price = float(price) if price else 0.0
            qty = int(qty) if qty else 1
        except ValueError:
            messagebox.showerror("Error", "Price must be a number and Qty must be an integer.")
            return
        self.db.add_book(title, author, isbn, category, price, qty)
        messagebox.showinfo("Success", "Book added successfully.")
        self.clear_book_form()
        self.refresh_books()

    def update_book(self):
        sel = self.book_tree.selection()
        if not sel:
            messagebox.showerror("Error", "Select a book from the table first.")
            return
        book_id = self.book_tree.item(sel[0], "values")[0]
        title, author, isbn, category, price, qty = self._get_book_form_data()
        try:
            price = float(price) if price else 0.0
            qty = int(qty) if qty else 1
        except ValueError:
            messagebox.showerror("Error", "Price must be a number and Qty must be an integer.")
            return
        status = "Available" if int(qty) > 0 else "Issued"
        self.db.update_book(book_id, title, author, isbn, category, price, qty, status)
        messagebox.showinfo("Success", "Book updated successfully.")
        self.clear_book_form()
        self.refresh_books()

    def delete_book(self):
        sel = self.book_tree.selection()
        if not sel:
            messagebox.showerror("Error", "Select a book from the table first.")
            return
        book_id = self.book_tree.item(sel[0], "values")[0]
        if messagebox.askyesno("Confirm", "Delete this book?"):
            self.db.delete_book(book_id)
            self.refresh_books()

    def refresh_books(self):
        for row in self.book_tree.get_children():
            self.book_tree.delete(row)
        for b in self.db.get_all_books():
            self.book_tree.insert("", "end", values=(
                b["book_id"], b["title"], b["author"], b["isbn"],
                b["category"], b["price"], b["qty"], b["status"],
            ))

    def search_books(self):
        kw = self.book_search.get().strip()
        if not kw:
            self.refresh_books()
            return
        for row in self.book_tree.get_children():
            self.book_tree.delete(row)
        for b in self.db.search_books(kw):
            self.book_tree.insert("", "end", values=(
                b["book_id"], b["title"], b["author"], b["isbn"],
                b["category"], b["price"], b["qty"], b["status"],
            ))

    # -------------------------------------------------------------- Members --
    def clear_member_form(self):
        for ent in self.member_entries.values():
            ent.delete(0, tk.END)
        self.member_tree.selection_remove(self.member_tree.selection())

    def on_member_select(self, event):
        sel = self.member_tree.selection()
        if not sel:
            return
        vals = self.member_tree.item(sel[0], "values")
        keys = ["name", "email", "phone", "join_date_(yyyy-mm-dd)"]
        for key, val in zip(keys, vals[1:5]):
            self.member_entries[key].delete(0, tk.END)
            self.member_entries[key].insert(0, val)

    def _get_member_form_data(self):
        return (
            self.member_entries["name"].get().strip(),
            self.member_entries["email"].get().strip(),
            self.member_entries["phone"].get().strip(),
            self.member_entries["join_date_(yyyy-mm-dd)"].get().strip(),
        )

    def add_member(self):
        name, email, phone, join_date = self._get_member_form_data()
        if not name:
            messagebox.showerror("Error", "Name is required.")
            return
        self.db.add_member(name, email, phone, join_date)
        messagebox.showinfo("Success", "Member added successfully.")
        self.clear_member_form()
        self.refresh_members()

    def update_member(self):
        sel = self.member_tree.selection()
        if not sel:
            messagebox.showerror("Error", "Select a member from the table first.")
            return
        member_id = self.member_tree.item(sel[0], "values")[0]
        name, email, phone, join_date = self._get_member_form_data()
        status = "Active"
        self.db.update_member(member_id, name, email, phone, join_date, status)
        messagebox.showinfo("Success", "Member updated successfully.")
        self.clear_member_form()
        self.refresh_members()

    def delete_member(self):
        sel = self.member_tree.selection()
        if not sel:
            messagebox.showerror("Error", "Select a member from the table first.")
            return
        member_id = self.member_tree.item(sel[0], "values")[0]
        if messagebox.askyesno("Confirm", "Delete this member?"):
            self.db.delete_member(member_id)
            self.refresh_members()

    def refresh_members(self):
        for row in self.member_tree.get_children():
            self.member_tree.delete(row)
        for m in self.db.get_all_members():
            self.member_tree.insert("", "end", values=(
                m["member_id"], m["name"], m["email"], m["phone"],
                m["join_date"], m["status"],
            ))

    def search_members(self):
        kw = self.member_search.get().strip()
        if not kw:
            self.refresh_members()
            return
        for row in self.member_tree.get_children():
            self.member_tree.delete(row)
        for m in self.db.search_members(kw):
            self.member_tree.insert("", "end", values=(
                m["member_id"], m["name"], m["email"], m["phone"],
                m["join_date"], m["status"],
            ))

    # ------------------------------------------------------------- Issues ----
    def lookup_issue_entities(self):
        # Look up book title
        try:
            bid = int(self.issue_book_id.get().strip())
        except ValueError:
            self.issue_book_title.config(text="Invalid Book ID", foreground="red")
            bid = None
        if bid is not None:
            title = self.db.get_book_title(bid)
            self.issue_book_title.config(text=title, foreground="blue" if title != "Unknown" else "red")

        # Look up member name
        try:
            mid = int(self.issue_member_id.get().strip())
        except ValueError:
            self.issue_member_name.config(text="Invalid Member ID", foreground="red")
            mid = None
        if mid is not None:
            name = self.db.get_member_name(mid)
            self.issue_member_name.config(text=name, foreground="blue" if name != "Unknown" else "red")

    def issue_book_action(self):
        try:
            book_id = int(self.issue_book_id.get().strip())
            member_id = int(self.issue_member_id.get().strip())
        except ValueError:
            messagebox.showerror("Error", "Book ID and Member ID must be numbers.")
            return
        due_date = self.issue_due_date.get().strip()
        try:
            date.fromisoformat(due_date)
        except ValueError:
            messagebox.showerror("Error", "Due date must be YYYY-MM-DD.")
            return

        info = self.db.is_book_available(book_id)
        if not info:
            messagebox.showerror("Error", "Book not found.")
            return
        if info["status"] != "Available" or (info["qty"] or 0) <= 0:
            messagebox.showerror("Error", "Book is not available for issue.")
            return

        issue_date = date.today().isoformat()
        self.db.issue_book(book_id, member_id, issue_date, due_date)
        messagebox.showinfo("Success", "Book issued successfully.")
        self.refresh_issues()
        self.refresh_books()

    def return_book_action(self):
        try:
            issue_id = int(self.return_issue_id.get().strip())
        except ValueError:
            messagebox.showerror("Error", "Issue ID must be a number.")
            return
        try:
            fine = float(self.return_fine.get().strip() or 0)
        except ValueError:
            messagebox.showerror("Error", "Fine must be a number.")
            return
        if not self.db.return_book(issue_id, fine):
            messagebox.showerror("Error", "Issue ID not found.")
            return
        messagebox.showinfo("Success", "Book returned successfully.")
        self.refresh_issues()
        self.refresh_books()

    def refresh_issues(self):
        for row in self.issue_tree.get_children():
            self.issue_tree.delete(row)
        for i in self.db.get_all_issues():
            self.issue_tree.insert("", "end", values=(
                i["issue_id"], i["book_title"], i["member_name"],
                i["issue_date"], i["due_date"],
                i["return_date"] if i["return_date"] else "—",
                f"₹{i['fine']:.2f}",
            ))

    # ------------------------------------------------------------- Overdue ---
    def refresh_overdue(self):
        for row in self.overdue_tree.get_children():
            self.overdue_tree.delete(row)
        for o in self.db.get_overdue_books():
            self.overdue_tree.insert("", "end", values=(
                o["issue_id"], o["book_title"], o["member_name"],
                o["due_date"], o["days_overdue"],
            ))


def main():
    root = tk.Tk()
    app = LibraryApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
