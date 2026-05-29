import json
import datetime
import tkinter as tk
from tkinter import ttk, messagebox
from collections import defaultdict

DATA_FILE = 'expenses.json'

# ----------------- File Handling -----------------
def load_expenses():
    try:
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

def save_expenses(data):
    try:
        with open(DATA_FILE, 'w') as f:
            json.dump(data, f, indent=4)
    except Exception as e:
        messagebox.showerror("Error", f"Could not save data: {e}")

# ----------------- Core Features -----------------
def add_expense():
    try:
        amt = float(amount_var.get())
        cat = category_var.get().capitalize()
        date = date_var.get() or datetime.date.today().isoformat()
        datetime.datetime.strptime(date, "%Y-%m-%d")

        expenses.append({'amount': amt, 'category': cat, 'date': date})
        save_expenses(expenses)
        refresh_table()
        messagebox.showinfo("Success", "Expense added successfully!")
        amount_var.set("")
        category_var.set("")
        date_var.set("")
    except ValueError:
        messagebox.showerror("Input Error", "Please enter valid input.")

def refresh_table(filtered=None):
    for row in table.get_children():
        table.delete(row)
    data = filtered if filtered is not None else expenses
    for i, e in enumerate(data, 1):
        table.insert("", "end", values=(i, e['date'], e['category'], f"${e['amount']:.2f}"))

def show_category_summary():
    summary = defaultdict(float)
    for e in expenses:
        summary[e['category']] += e['amount']
    msg = "\n".join(f"{k}: ${v:.2f}" for k, v in summary.items())
    messagebox.showinfo("Category Summary", msg or "No data available.")

def show_monthly_summary():
    summary = defaultdict(float)
    for e in expenses:
        month = e['date'][:7]
        summary[month] += e['amount']
    msg = "\n".join(f"{m}: ${v:.2f}" for m, v in sorted(summary.items()))
    messagebox.showinfo("Monthly Summary", msg or "No data available.")

def show_total():
    total = sum(e['amount'] for e in expenses)
    messagebox.showinfo("Total Spending", f"Total spent: ${total:.2f}")

def clear_all_expenses():
    confirm = messagebox.askyesno("Delete All", "Are you sure you want to delete all expenses?")
    if confirm:
        global expenses
        expenses = []
        save_expenses(expenses)
        refresh_table()
        messagebox.showinfo("Cleared", "All data deleted successfully.")

def delete_selected():
    selected = table.selection()
    if not selected:
        messagebox.showwarning("Select Record", "Please select a record to delete.")
        return
    index = int(table.item(selected[0])['values'][0]) - 1
    del expenses[index]
    save_expenses(expenses)
    refresh_table()
    messagebox.showinfo("Deleted", "Selected expense deleted.")

def edit_selected():
    selected = table.selection()
    if not selected:
        messagebox.showwarning("Select Record", "Please select a record to edit.")
        return
    index = int(table.item(selected[0])['values'][0]) - 1
    e = expenses[index]
    amount_var.set(e['amount'])
    category_var.set(e['category'])
    date_var.set(e['date'])

    def save_edit():
        try:
            amt = float(amount_var.get())
            cat = category_var.get().capitalize()
            date = date_var.get()
            datetime.datetime.strptime(date, "%Y-%m-%d")
            expenses[index] = {'amount': amt, 'category': cat, 'date': date}
            save_expenses(expenses)
            refresh_table()
            messagebox.showinfo("Updated", "Expense updated successfully!")
            amount_var.set("")
            category_var.set("")
            date_var.set("")
        except ValueError:
            messagebox.showerror("Error", "Invalid input!")

    tk.Button(add_tab, text="Save Edit", command=save_edit, bg="#ffa726", fg="white", font=(font_name, 12)).pack(pady=10)

def search_expenses():
    term = search_var.get().strip().lower()
    if not term:
        refresh_table()
        return
    filtered = [e for e in expenses if term in e['category'].lower() or term in e['date']]
    refresh_table(filtered)

# ----------------- GUI Setup -----------------
expenses = load_expenses()
root = tk.Tk()
root.title("\U0001F4BC Personal Expense Tracker")
root.state('zoomed')

# Theme Colors
primary_bg = "#e3f2fd"
accent = "#1976d2"
btn_color = "#42a5f5"
font_name = "Segoe UI"

# Notebook for tabs
style = ttk.Style()
style.theme_use('clam')
style.configure('TNotebook.Tab', font=(font_name, 14, "bold"), padding=[30, 10])
style.configure('TButton', font=(font_name, 12), padding=10)
style.configure('Treeview.Heading', font=(font_name, 12, 'bold'))

notebook = ttk.Notebook(root)
notebook.pack(expand=1, fill='both')

# Add Expense Tab
add_tab = tk.Frame(notebook, bg=primary_bg)
notebook.add(add_tab, text='\u2795 Add Expense')

# View Summary Tab
view_tab = tk.Frame(notebook, bg=primary_bg)
notebook.add(view_tab, text='\U0001F4CB View Summary')

# -------- Add Expense Content --------
tk.Label(add_tab, text="Add New Expense", font=(font_name, 22, "bold"), bg=primary_bg, fg=accent).pack(pady=40)

form = tk.Frame(add_tab, bg=primary_bg)
form.pack()

amount_var = tk.StringVar()
category_var = tk.StringVar()
date_var = tk.StringVar()
search_var = tk.StringVar()

def make_entry(label, var, row):
    tk.Label(form, text=label, font=(font_name, 14), bg=primary_bg).grid(row=row, column=0, padx=20, pady=15, sticky='e')
    tk.Entry(form, textvariable=var, font=(font_name, 14), width=30).grid(row=row, column=1, padx=10, pady=15)

make_entry("Amount ($):", amount_var, 0)
make_entry("Category:", category_var, 1)
make_entry("Date (YYYY-MM-DD):", date_var, 2)

tk.Button(add_tab, text="\u2795 Add Expense", command=add_expense, bg=btn_color, fg="white", font=(font_name, 14), width=20).pack(pady=30)

# -------- View Summary Content --------
tk.Label(view_tab, text="All Expenses", font=(font_name, 22, "bold"), bg=primary_bg, fg=accent).pack(pady=30)

search_frame = tk.Frame(view_tab, bg=primary_bg)
search_frame.pack()
tk.Entry(search_frame, textvariable=search_var, font=(font_name, 12), width=40).pack(side='left', padx=10)
tk.Button(search_frame, text="Search", command=search_expenses, font=(font_name, 12), bg="#64b5f6", fg="white").pack(side='left')

table_frame = tk.Frame(view_tab)
table_frame.pack(padx=30, fill='both', expand=True)

columns = ("#", "Date", "Category", "Amount")
table = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)
for col in columns:
    table.heading(col, text=col)
    table.column(col, anchor="center", stretch=True)
table.pack(side="left", fill="both", expand=True)

scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=table.yview)
scrollbar.pack(side="right", fill="y")
table.configure(yscrollcommand=scrollbar.set)

refresh_table()

# Buttons under table
btn_frame = tk.Frame(view_tab, bg=primary_bg)
btn_frame.pack(pady=40)

button_style = {
    "font": (font_name, 14, "bold"),
    "width": 25,
    "height": 2,
    "padx": 20,
    "pady": 15,
}

tk.Button(btn_frame, text="\U0001F4CA Category Summary", command=show_category_summary,
          bg="#64b5f6", fg="white", **button_style).grid(row=0, column=0, padx=20, pady=15)
tk.Button(btn_frame, text="\U0001F4C5 Monthly Summary", command=show_monthly_summary,
          bg="#4fc3f7", fg="white", **button_style).grid(row=0, column=1, padx=20, pady=15)
tk.Button(btn_frame, text="\U0001F4B0 Total Spending", command=show_total,
          bg="#29b6f6", fg="white", **button_style).grid(row=0, column=2, padx=20, pady=15)
tk.Button(btn_frame, text="\U0001F5D1\uFE0F Clear All Data", command=clear_all_expenses,
          bg="#ef5350", fg="white", **button_style).grid(row=1, column=0, padx=20, pady=30)
tk.Button(btn_frame, text="✏️ Edit Selected", command=edit_selected,
          bg="#ffa726", fg="white", **button_style).grid(row=1, column=1, padx=20, pady=30)
tk.Button(btn_frame, text="🗑️ Delete Selected", command=delete_selected,
          bg="#ef5350", fg="white", **button_style).grid(row=1, column=2, padx=20, pady=30)

root.mainloop()