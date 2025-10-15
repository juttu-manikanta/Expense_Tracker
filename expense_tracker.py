import sqlite3
import pandas as pd
from datetime import datetime

class ExpenseTracker:
    """
    Manages expenses, including adding, viewing, and summarizing them.
    Interacts with an SQLite database for data persistence.
    """

    def __init__(self, db_name='expenses.db'):
        """
        Initializes the ExpenseTracker and connects to the database.

        Args:
            db_name (str): The name of the SQLite database file.
        """
        try:
            self.conn = sqlite3.connect(db_name)
            self.cursor = self.conn.cursor()
            self._create_table_if_not_exists()
        except sqlite3.Error as e:
            print(f"Database error: {e}")
            exit(1)

    def _create_table_if_not_exists(self):
        """
        Creates the 'expenses' table in the database if it doesn't already exist.
        The table stores individual expense records.
        """
        try:
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS expenses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date TEXT NOT NULL,
                    category TEXT NOT NULL,
                    description TEXT,
                    amount REAL NOT NULL
                )
            ''')
            self.conn.commit()
        except sqlite3.Error as e:
            print(f"Error creating table: {e}")

    def add_expense(self, date, category, description, amount):
        """
        Adds a new expense record to the database.

        Args:
            date (str): The date of the expense (YYYY-MM-DD).
            category (str): The category of the expense (e.g., 'Food', 'Transport').
            description (str): A brief description of the expense.
            amount (float): The cost of the expense.
        
        Returns:
            bool: True if the expense was added successfully, False otherwise.
        """
        try:
            self.cursor.execute('''
                INSERT INTO expenses (date, category, description, amount)
                VALUES (?, ?, ?, ?)
            ''', (date, category, description, amount))
            self.conn.commit()
            print("\n✅ Expense added successfully!")
            return True
        except sqlite3.Error as e:
            print(f"\n❌ Error adding expense: {e}")
            return False

    def view_expenses(self):
        """
        Retrieves all expenses from the database and returns them as a Pandas DataFrame.

        Returns:
            pandas.DataFrame: A DataFrame containing all expense records,
                              or an empty DataFrame if there are no expenses.
        """
        try:
            query = "SELECT date, category, description, amount FROM expenses ORDER BY date DESC"
            df = pd.read_sql_query(query, self.conn)
            return df
        except (sqlite3.Error, pd.io.sql.DatabaseError) as e:
            print(f"\n❌ Error viewing expenses: {e}")
            return pd.DataFrame() # Return empty dataframe on error

    def get_summary(self):
        """
        Generates a summary of expenses, grouped by category.

        Returns:
            pandas.DataFrame: A DataFrame with total amounts for each category,
                              or an empty DataFrame if there are no expenses.
        """
        df = self.view_expenses()
        if not df.empty:
            # Group by category and sum the amounts
            summary = df.groupby('category')['amount'].sum().reset_index()
            summary = summary.sort_values(by='amount', ascending=False)
            summary.columns = ['Category', 'Total Amount']
            return summary
        return pd.DataFrame() # Return empty dataframe if no expenses

    def close(self):
        """
        Closes the database connection.
        """
        if self.conn:
            self.conn.close()
            print("\n👋 Goodbye! Connection closed.")


def get_expense_input():
    """
    Prompts the user for expense details and validates the input.
    """
    while True:
        date_str = input("Enter the date (YYYY-MM-DD): ")
        try:
            datetime.strptime(date_str, '%Y-%m-%d')
            break
        except ValueError:
            print("❌ Invalid date format. Please use YYYY-MM-DD.")

    category = input("Enter the category (e.g., Food, Transport, Rent): ")
    description = input("Enter a short description: ")

    while True:
        try:
            amount = float(input("Enter the amount: "))
            if amount <= 0:
                print("❌ Amount must be a positive number.")
                continue
            break
        except ValueError:
            print("❌ Invalid amount. Please enter a number.")
            
    return date_str, category, description, amount


def main():
    """
    The main function to run the command-line interface for the expense tracker.
    """
    tracker = ExpenseTracker()

    while True:
        print("\n--- Expense Tracker Menu ---")
        print("1. Add a new expense")
        print("2. View all expenses")
        print("3. View expense summary by category")
        print("4. Exit")
        
        choice = input("Enter your choice (1-4): ")

        if choice == '1':
            date, category, description, amount = get_expense_input()
            tracker.add_expense(date, category, description, amount)
        
        elif choice == '2':
            expenses_df = tracker.view_expenses()
            print("\n--- All Expenses ---")
            if expenses_df.empty:
                print("No expenses recorded yet.")
            else:
                print(expenses_df.to_string(index=False))
        
        elif choice == '3':
            summary_df = tracker.get_summary()
            print("\n--- Expense Summary by Category ---")
            if summary_df.empty:
                print("No expenses to summarize.")
            else:
                print(summary_df.to_string(index=False))
        
        elif choice == '4':
            tracker.close()
            break
        
        else:
            print("\n❌ Invalid choice. Please enter a number between 1 and 4.")

if __name__ == "__main__":
    main()
