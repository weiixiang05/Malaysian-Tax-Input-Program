"""
functions.py
Functions for the Malaysian Tax Input Program (YA 2026).

This file contains user validation, registration, authentication,
income tax calculation, and CSV record management functions.
"""

import os
import pandas as pd

USERS_FILE = "users.csv"
TAX_RECORDS_FILE = "tax_records.csv"

USER_COLUMNS = ["User ID", "IC Number"]
TAX_COLUMNS = [
    "User ID",
    "Test Case ID",
    "Year of Assessment",
    "Annual Income",
    "Total Tax Relief",
    "Chargeable Income",
    "Tax Before Rebate",
    "Tax Rebate",
    "Final Tax Payable",
]


def load_users(file_path=USERS_FILE):
    """Load registered users. Create an empty CSV file if it does not exist."""
    if not os.path.exists(file_path):
        pd.DataFrame(columns=USER_COLUMNS).to_csv(file_path, index=False)
    try:
        return pd.read_csv(file_path, dtype=str).fillna("")
    except (pd.errors.EmptyDataError, OSError):
        return pd.DataFrame(columns=USER_COLUMNS)


def register_user(user_id, ic_number, file_path=USERS_FILE):
    """Register a new user after validating the User ID and 12-digit IC number."""
    user_id = str(user_id).strip()
    ic_number = str(ic_number).strip()

    if not user_id:
        return False, "User ID cannot be empty."
    if not (ic_number.isdigit() and len(ic_number) == 12):
        return False, "IC number must contain exactly 12 digits."

    users = load_users(file_path)
    if user_id in users["User ID"].values:
        return False, "This User ID is already registered."

    if ic_number in users["IC Number"].values:
        return False, "This IC number is already registered."

    new_user = pd.DataFrame([{"User ID": user_id, "IC Number": ic_number}])
    users = pd.concat([users, new_user], ignore_index=True)
    users.to_csv(file_path, index=False)
    return True, "Registration successful. You can now log in."


def authenticate_user(user_id, password, file_path=USERS_FILE):
    """Authenticate a user with their User ID and the last four IC digits."""
    users = load_users(file_path)
    user_id = str(user_id).strip()
    password = str(password).strip()

    matching_users = users[users["User ID"] == user_id]
    if matching_users.empty:
        return False

    stored_ic = str(matching_users.iloc[0]["IC Number"]).strip()
    return len(stored_ic) == 12 and password == stored_ic[-4:]


def calculate_income_tax(annual_income, total_tax_relief):
    """
    Calculate YA 2026 resident individual income tax.

    Each progressive rate is applied only to the income within that band.
    The RM400 rebate is available when chargeable income is RM35,000 or less.
    An unused rebate is not refundable.
    """
    annual_income = float(annual_income)
    total_tax_relief = float(total_tax_relief)

    if annual_income < 0 or total_tax_relief < 0:
        raise ValueError("Income and tax relief cannot be negative.")

    chargeable_income = max(0.0, annual_income - total_tax_relief)

    # (Upper limit of band, tax rate). The first band is tax-free.
    tax_bands = [
        (5000, 0.00),
        (20000, 0.01),
        (35000, 0.03),
        (50000, 0.06),
        (70000, 0.11),
        (100000, 0.19),
        (400000, 0.25),
        (600000, 0.26),
        (2000000, 0.28),
        (float("inf"), 0.30),
    ]

    tax_before_rebate = 0.0
    lower_limit = 0.0

    for upper_limit, rate in tax_bands:
        if chargeable_income > lower_limit:
            taxable_amount = min(chargeable_income, upper_limit) - lower_limit
            tax_before_rebate += taxable_amount * rate
        if chargeable_income <= upper_limit:
            break
        lower_limit = upper_limit

    tax_rebate = 0.0
    if chargeable_income <= 35000:
        # Only the amount of rebate that can actually reduce tax is deducted.
        tax_rebate = min(400.0, tax_before_rebate)

    final_tax_payable = max(0.0, tax_before_rebate - tax_rebate)

    return {
        "Chargeable Income": round(chargeable_income, 2),
        "Tax Before Rebate": round(tax_before_rebate, 2),
        "Tax Rebate": round(tax_rebate, 2),
        "Final Tax Payable": round(final_tax_payable, 2),
    }


def save_tax_records(records, file_path=TAX_RECORDS_FILE):
    """
    Save a list of dictionaries to CSV using pandas.
    Existing records are preserved. Test cases are updated by Test Case ID
    so running the test menu repeatedly will not create duplicate test rows.
    """
    if isinstance(records, dict):
        records = [records]

    new_df = pd.DataFrame(records, columns=TAX_COLUMNS)

    if os.path.exists(file_path):
        try:
            old_df = pd.read_csv(file_path)
        except (pd.errors.EmptyDataError, OSError):
            old_df = pd.DataFrame(columns=TAX_COLUMNS)
    else:
        old_df = pd.DataFrame(columns=TAX_COLUMNS)

    for column in TAX_COLUMNS:
        if column not in old_df.columns:
            old_df[column] = ""

    # Replace an existing test case with the same test ID, but keep user records.
    for _, new_row in new_df.iterrows():
        test_id = str(new_row["Test Case ID"])
        if test_id and test_id.lower() != "nan":
            old_df = old_df[
                ~(
                    (old_df["User ID"].astype(str) == str(new_row["User ID"]))
                    & (old_df["Test Case ID"].astype(str) == test_id)
                )
            ]

    combined = pd.concat([old_df[TAX_COLUMNS], new_df], ignore_index=True)
    combined.to_csv(file_path, index=False)
    return combined


def retrieve_tax_records(user_id=None, file_path=TAX_RECORDS_FILE):
    """Retrieve tax records as a pandas DataFrame."""
    if not os.path.exists(file_path):
        pd.DataFrame(columns=TAX_COLUMNS).to_csv(file_path, index=False)

    try:
        records = pd.read_csv(file_path)
    except (pd.errors.EmptyDataError, OSError):
        records = pd.DataFrame(columns=TAX_COLUMNS)

    for column in TAX_COLUMNS:
        if column not in records.columns:
            records[column] = ""

    if user_id is not None:
        records = records[
            (records["User ID"].astype(str) == str(user_id))
            | (records["User ID"].astype(str) == "SYSTEM_TEST")
        ]

    return records[TAX_COLUMNS]


def create_test_case_records():
    """Calculate the five assignment test cases and return list of dictionaries."""
    test_inputs = [
        ("T01", 9000, 9000),
        ("T02", 40000, 9000),
        ("T03", 65000, 14000),
        ("T04", 120000, 18000),
        ("T05", 83000, 12000),
    ]

    test_records = []
    for test_id, annual_income, relief in test_inputs:
        result = calculate_income_tax(annual_income, relief)
        record = {
            "User ID": "SYSTEM_TEST",
            "Test Case ID": test_id,
            "Year of Assessment": "YA 2026",
            "Annual Income": round(float(annual_income), 2),
            "Total Tax Relief": round(float(relief), 2),
        }
        record.update(result)
        test_records.append(record)

    return test_records
