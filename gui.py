import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, datetime
from tkcalendar import DateEntry
import database


def refresh(rows=None):
    """Reload the table. Shows all expenses, or only the rows passed in."""
    for item in tree.get_children():
        tree.delete(item)
    try:
        if rows is None:
            rows = database.get_expenses()
        for row in rows:
            tree.insert("", tk.END, values=row)
        total = sum(float(r[3]) for r in rows)
        total_var.set(f"Total spent: ₹{total:.2f}")
    except Exception as e:
        messagebox.showerror("Database error", str(e))


def search_by_date():
    start = from_entry.get().strip()
    end = to_entry.get().strip()

    if not start and not end:
        messagebox.showwarning("Missing date", "Enter a date (YYYY-MM-DD).")
        return
    # One date filled = search that single day
    if not start:
        start = end
    if not end:
        end = start

    try:
        d1 = datetime.strptime(start, "%Y-%m-%d").date()
        d2 = datetime.strptime(end, "%Y-%m-%d").date()
    except ValueError:
        messagebox.showwarning("Invalid date", "Use the format YYYY-MM-DD, e.g. 2026-12-04.")
        return
    if d1 > d2:
        messagebox.showwarning("Invalid range", "'From' date must be before 'To' date.")
        return

    try:
        rows = database.get_expenses_by_date(str(d1), str(d2))
    except Exception as e:
        messagebox.showerror("Database error", str(e))
        return

    refresh(rows)
    if not rows:
        messagebox.showinfo("No results", "No expenses found for that date.")


def show_all():
    from_entry.delete(0, tk.END)
    to_entry.delete(0, tk.END)
    refresh()


def add_expense():
    try:
        amount = float(amount_entry.get())
    except ValueError:
        messagebox.showwarning("Invalid input", "Please enter a valid amount.")
        return

    category = category_entry.get().strip()
    note = note_entry.get().strip()
    if not category:
        messagebox.showwarning("Missing data", "Please enter a category.")
        return

    try:
        database.add_expense(amount, category, note, str(date.today()))
    except Exception as e:
        messagebox.showerror("Database error", str(e))
        return

    amount_entry.delete(0, tk.END)
    category_entry.delete(0, tk.END)
    note_entry.delete(0, tk.END)
    refresh()


def delete_expense():
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("No selection", "Select an expense to delete.")
        return

    expense_id = tree.item(selected[0])["values"][0]
    if messagebox.askyesno("Confirm", f"Delete expense #{expense_id}?"):
        try:
            database.delete_expense(expense_id)
        except Exception as e:
            messagebox.showerror("Database error", str(e))
            return
        refresh()


# ---------- Window ----------
database.create_table()

root = tk.Tk()
root.title("Expense Tracker")
root.geometry("700x580")

# ---------- Form ----------
form = ttk.LabelFrame(root, text="Add Expense", padding=10)
form.pack(fill="x", padx=10, pady=10)

ttk.Label(form, text="Amount").grid(row=0, column=0, padx=5, pady=5, sticky="w")
amount_entry = ttk.Entry(form, width=15)
amount_entry.grid(row=0, column=1, padx=5, pady=5)

ttk.Label(form, text="Category").grid(row=0, column=2, padx=5, pady=5, sticky="w")
category_entry = ttk.Entry(form, width=15)
category_entry.grid(row=0, column=3, padx=5, pady=5)

ttk.Label(form, text="Note").grid(row=1, column=0, padx=5, pady=5, sticky="w")
note_entry = ttk.Entry(form, width=40)
note_entry.grid(row=1, column=1, columnspan=3, padx=5, pady=5, sticky="w")

ttk.Button(form, text="Add Expense", command=add_expense).grid(
    row=2, column=0, columnspan=4, pady=8
)

# ---------- Date search ----------
search = ttk.LabelFrame(root, text="Search by Date (YYYY-MM-DD)", padding=10)
search.pack(fill="x", padx=10, pady=(0, 10))

def open_calendar(event):
    """Open the calendar when the text part of the box is clicked."""
    widget = event.widget
    if event.x < widget.winfo_width() - 25:  # the arrow button opens it by itself
        widget.drop_down()


ttk.Label(search, text="From").grid(row=0, column=0, padx=5)
from_entry = DateEntry(search, width=12, date_pattern="yyyy-mm-dd")
from_entry.grid(row=0, column=1, padx=5)
from_entry.delete(0, tk.END)  # start empty
from_entry.bind("<Button-1>", open_calendar)

ttk.Label(search, text="To").grid(row=0, column=2, padx=5)
to_entry = DateEntry(search, width=12, date_pattern="yyyy-mm-dd")
to_entry.grid(row=0, column=3, padx=5)
to_entry.delete(0, tk.END)  # start empty
to_entry.bind("<Button-1>", open_calendar)

ttk.Button(search, text="Search", command=search_by_date).grid(row=0, column=4, padx=5)
ttk.Button(search, text="Show All", command=show_all).grid(row=0, column=5, padx=5)

# ---------- Table ----------
columns = ("ID", "Date", "Category", "Amount", "Note")
tree = ttk.Treeview(root, columns=columns, show="headings", height=12)
widths = {"ID": 50, "Date": 100, "Category": 120, "Amount": 90, "Note": 280}
for col in columns:
    tree.heading(col, text=col)
    tree.column(col, width=widths[col], anchor="w")
tree.pack(fill="both", expand=True, padx=10)

# ---------- Bottom bar ----------
bottom = ttk.Frame(root)
bottom.pack(fill="x", padx=10, pady=10)

total_var = tk.StringVar(value="Total spent: ₹0")
ttk.Label(bottom, textvariable=total_var, font=("Arial", 12, "bold")).pack(side="left")

ttk.Button(bottom, text="Delete Selected", command=delete_expense).pack(side="right")
ttk.Button(bottom, text="Refresh", command=refresh).pack(side="right", padx=5)

refresh()
root.mainloop()