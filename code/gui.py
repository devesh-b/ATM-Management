"""Account, withdrawal and deposit screens, shown after face recognition.

Rewritten from the listing of gui.py in the project report.
"""
import os
import tkinter as tk
from tkinter import messagebox

import mysql.connector

FONT = ("Helvetica", 14)
COLUMNS = {"Checkings": "amt_checkings", "Savings": "amt_savings"}
WITHDRAW_LIMIT = 10000
DEPOSIT_LIMIT = 50000
DELAY_MS = 2000  # stands in for dispensing and validating cash


def connect():
    return mysql.connector.connect(host="localhost", user="root",
                                   password=os.environ["ATM_DB_PASSWORD"],
                                   database="ATM")


def read_account(name):
    """Return (acct_no, savings, checkings) for a user, or None."""
    db = connect()
    cursor = db.cursor()
    cursor.execute("SELECT acct_no, amt_savings, amt_checkings "
                   "FROM cust_details WHERE name = %s", (name,))
    row = cursor.fetchone()
    cursor.close()
    db.close()
    return row


def write_balance(name, account, balance):
    db = connect()
    cursor = db.cursor()
    # The column name comes from the fixed table above, never from user input
    cursor.execute("UPDATE cust_details SET {} = %s WHERE name = %s"
                   .format(COLUMNS[account]), (balance, name))
    db.commit()
    cursor.close()
    db.close()


def new_balance(action, balance, text):
    """Check the amount typed in and return (amount, new balance)."""
    try:
        amount = int(text)
    except ValueError:
        raise ValueError("Please enter a whole number.")
    if action == "Withdraw":
        if amount <= 0 or amount % 10 or amount > WITHDRAW_LIMIT:
            raise ValueError("Enter a multiple of 10, up to Rs.{}.".format(WITHDRAW_LIMIT))
        if amount > balance:
            raise ValueError("Withdrawal amount exceeds the amount in the account.")
        return amount, balance - amount
    if amount <= 0 or amount > DEPOSIT_LIMIT:
        raise ValueError("Enter an amount up to Rs.{}.".format(DEPOSIT_LIMIT))
    return amount, balance + amount


class AccountWindow(tk.Toplevel):
    def __init__(self, name):
        tk.Toplevel.__init__(self)
        self.name = name
        self.title("PESU BANK ATM SYSTEM")
        self.geometry("450x300")
        self.choose_account()

    def clear(self):
        for widget in self.winfo_children():
            widget.destroy()

    def label(self, text):
        widget = tk.Label(self, text=text, font=FONT, wraplength=420)
        widget.pack(pady=6)
        return widget

    def button(self, text, command):
        widget = tk.Button(self, text=text, font=FONT, command=command)
        widget.pack(pady=4)
        return widget

    def choose_account(self):
        self.clear()
        self.label("Hello " + self.name)
        self.label("Choose an account:")
        for account in COLUMNS:
            self.button(account + " Acc", lambda a=account: self.menu(a))
        self.button("Exit", self.destroy)

    def menu(self, account):
        self.clear()
        acct_no, savings, checkings = read_account(self.name)
        balance = savings if account == "Savings" else checkings
        self.label("Customer ID: {}".format(acct_no))
        self.label("{} balance: Rs.{:.2f}".format(account, balance))
        self.button("Withdraw", lambda: self.form("Withdraw", account))
        self.button("Deposit", lambda: self.form("Deposit", account))
        self.button("Back", self.choose_account)

    def form(self, action, account):
        self.clear()
        self.label("Amount to {} ({} account):".format(action.lower(), account))
        entry = tk.Entry(self, font=FONT)
        entry.pack(pady=6)
        status = None

        def submit():
            _, savings, checkings = read_account(self.name)
            balance = savings if account == "Savings" else checkings
            try:
                amount, updated = new_balance(action, balance, entry.get())
            except ValueError as error:
                status.config(text=str(error))
                return
            if not messagebox.askyesno("Proceed to " + action.lower(), "Are you sure?",
                                       parent=self):
                return
            submit_button.config(state="disabled")
            back_button.config(state="disabled")
            status.config(text="Please wait...")
            self.after(DELAY_MS, finish, amount, updated)

        def finish(amount, updated):
            write_balance(self.name, account, updated)
            if action == "Withdraw":
                status.config(text="Please collect Rs.{} from the slot.".format(amount))
            else:
                status.config(text="Rs.{} has been deposited.".format(amount))
            back_button.config(state="normal")

        submit_button = self.button("Submit", submit)
        back_button = self.button("Go back", lambda: self.menu(account))
        status = self.label("")


def sub_app(name):
    if name is None:
        messagebox.showerror("Login failed", "Face not recognised.")
        return
    AccountWindow(name)
