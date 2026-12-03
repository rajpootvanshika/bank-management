import hashlib
import json
import random
from pathlib import Path

import streamlit as st


class Bank:
    database = Path("data.json")

    # ---------- storage ----------
    @classmethod
    def load(cls):
        if cls.database.exists():
            try:
                return json.loads(cls.database.read_text())
            except json.JSONDecodeError:
                return []
        return []

    @classmethod
    def save(cls, data):
        cls.database.write_text(json.dumps(data, indent=4))

    # ---------- helpers ----------
    @staticmethod
    def hash_pin(pin: str) -> str:
        return hashlib.sha256(pin.encode()).hexdigest()

    @classmethod
    def generate_account_no(cls, data):
        existing = {acc["account_no"] for acc in data}
        while True:
            number = str(random.randint(10**9, 10**10 - 1))
            if number not in existing:
                return number

    @classmethod
    def authenticate(cls, account_no, pin):
        data = cls.load()
        for acc in data:
            if acc["account_no"] == account_no.strip() and acc["pin"] == cls.hash_pin(pin):
                return data, acc
        return data, None

    # ---------- operations ----------
    @classmethod
    def create_account(cls, name, age, contact, email, pin):
        if not name.strip():
            return False, "Name is required.", None
        if age < 18:
            return False, "You must be at least 18 years old.", None
        if not (contact.isdigit() and len(contact) == 10):
            return False, "Contact must be a 10-digit number.", None
        if "@" not in email or "." not in email:
            return False, "Enter a valid email address.", None
        if not (pin.isdigit() and len(pin) == 4):
            return False, "PIN must be exactly 4 digits.", None

        data = cls.load()
        acc = {
            "name": name.strip(),
            "age": int(age),
            "contact": contact,
            "email": email.strip(),
            "pin": cls.hash_pin(pin),
            "account_no": cls.generate_account_no(data),
            "balance": 0,
        }
        data.append(acc)
        cls.save(data)
        return True, "Bank account created successfully.", acc

    @classmethod
    def update_account(cls, account_no, pin, name, contact, email, new_pin):
        data, acc = cls.authenticate(account_no, pin)
        if acc is None:
            return False, "Invalid account number or PIN."
        if contact and not (contact.isdigit() and len(contact) == 10):
            return False, "Contact must be a 10-digit number."
        if email and ("@" not in email or "." not in email):
            return False, "Enter a valid email address."
        if new_pin and not (new_pin.isdigit() and len(new_pin) == 4):
            return False, "New PIN must be exactly 4 digits."

        if name.strip():
            acc["name"] = name.strip()
        if contact:
            acc["contact"] = contact
        if email.strip():
            acc["email"] = email.strip()
        if new_pin:
            acc["pin"] = cls.hash_pin(new_pin)
        cls.save(data)
        return True, "Account updated successfully."

    @classmethod
    def delete_account(cls, account_no, pin):
        data, acc = cls.authenticate(account_no, pin)
        if acc is None:
            return False, "Invalid account number or PIN."
        data.remove(acc)
        cls.save(data)
        return True, "Account deleted successfully."

    @classmethod
    def transact(cls, account_no, pin, amount, kind):
        data, acc = cls.authenticate(account_no, pin)
        if acc is None:
            return False, "Invalid account number or PIN.", None
        if amount <= 0:
            return False, "Amount must be greater than zero.", None
        if kind == "withdraw":
            if amount > acc["balance"]:
                return False, "Insufficient balance.", None
            acc["balance"] -= amount
        else:
            acc["balance"] += amount
        cls.save(data)
        return True, f"{kind.capitalize()} successful.", acc["balance"]


# ======================= UI =======================
st.set_page_config(page_title="Bank Management", page_icon="🏦")
st.title("🏦 Bank Management System")

menu = st.sidebar.radio(
    "Menu",
    [
        "Create account",
        "Account details",
        "Update account",
        "Deposit / Withdraw",
        "Delete account",
    ],
)


def login_fields(prefix):
    acc_no = st.text_input("Account number", key=f"{prefix}_acc")
    pin = st.text_input("PIN", type="password", max_chars=4, key=f"{prefix}_pin")
    return acc_no, pin


if menu == "Create account":
    st.subheader("Create a new account")
    with st.form("create_form"):
        name = st.text_input("Name")
        age = st.number_input("Age", min_value=1, max_value=120, value=18, step=1)
        contact = st.text_input("Contact (10 digits)", max_chars=10)
        email = st.text_input("Email")
        pin = st.text_input("Set a 4-digit PIN", type="password", max_chars=4)
        submitted = st.form_submit_button("Create account")

    if submitted:
        ok, msg, acc = Bank.create_account(name, int(age), contact, email, pin)
        if ok:
            st.success(msg)
            st.info(f"Your account number is **{acc['account_no']}**. Keep it safe!")
            st.json({k: v for k, v in acc.items() if k != "pin"})
        else:
            st.error(msg)

elif menu == "Account details":
    st.subheader("View account details")
    acc_no, pin = login_fields("details")
    if st.button("Show details"):
        _, acc = Bank.authenticate(acc_no, pin)
        if acc:
            st.success("Account found.")
            st.json({k: v for k, v in acc.items() if k != "pin"})
        else:
            st.error("Invalid account number or PIN.")

elif menu == "Update account":
    st.subheader("Update account details")
    st.caption("Leave a field blank to keep its current value.")
    acc_no, pin = login_fields("update")
    name = st.text_input("New name")
    contact = st.text_input("New contact (10 digits)", max_chars=10)
    email = st.text_input("New email")
    new_pin = st.text_input("New PIN (4 digits)", type="password", max_chars=4)
    if st.button("Update"):
        ok, msg = Bank.update_account(acc_no, pin, name, contact, email, new_pin)
        (st.success if ok else st.error)(msg)

elif menu == "Deposit / Withdraw":
    st.subheader("Deposit or withdraw money")
    acc_no, pin = login_fields("txn")
    kind = st.radio("Action", ["deposit", "withdraw"], horizontal=True)
    amount = st.number_input("Amount", min_value=0, value=0, step=100)
    if st.button("Submit"):
        ok, msg, balance = Bank.transact(acc_no, pin, amount, kind)
        if ok:
            st.success(f"{msg} New balance: ₹{balance}")
        else:
            st.error(msg)

elif menu == "Delete account":
    st.subheader("Delete account")
    acc_no, pin = login_fields("delete")
    confirm = st.checkbox("I understand this cannot be undone")
    if st.button("Delete account", type="primary", disabled=not confirm):
        ok, msg = Bank.delete_account(acc_no, pin)
        (st.success if ok else st.error)(msg)