from datetime import date
import database

def add_expense():
    try:
        amount = float(input("Amount: "))
    except ValueError:
        print("Please enter a valid number.")
        return
    category = input("Category (food, travel, etc.): ")
    note = input("Note: ")
    database.add_expense(amount, category, note, str(date.today()))
    print("Expense added!")

def view_expenses():
    rows = database.get_expenses()
    if not rows:
        print("No expenses yet.")
        return
    for r in rows:
        print(f"{r[0]}. {r[1]} | {r[2]} | ₹{r[3]} | {r[4]}")

def show_total():
    print(f"Total spent: ₹{database.get_total()}")

def delete_expense():
    try:
        expense_id = int(input("Enter expense ID to delete: "))
    except ValueError:
        print("Please enter a valid ID.")
        return
    database.delete_expense(expense_id)
    print("Deleted (if the ID existed).")

def main():
    database.create_table()
    while True:
        print("\n1. Add expense\n2. View expenses\n3. Show total\n4. Delete expense\n5. Exit")
        choice = input("Choose: ")
        if choice == "1":
            add_expense()
        elif choice == "2":
            view_expenses()
        elif choice == "3":
            show_total()
        elif choice == "4":
            delete_expense()
        elif choice == "5":
            break
        else:
            print("Invalid choice.")

main()