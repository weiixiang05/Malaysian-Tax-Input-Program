"""
main.py
Main menu and user interaction for the Malaysian Tax Input Program.
Run this file to start the program.
"""

from functions import (
    register_user,
    authenticate_user,
    calculate_income_tax,
    save_tax_records,
    retrieve_tax_records,
    create_test_case_records,
    TAX_COLUMNS,
)


def get_non_negative_number(prompt):
    """Ask for a number and reject text or negative values."""
    while True:
        try:
            value = float(input(prompt))
            if value < 0:
                print("Please enter a value that is not negative.")
            else:
                return value
        except ValueError:
            print("Invalid input. Please enter a number, for example 25000 or 25000.50.")


def display_tax_result(result):
    """Display all calculated monetary results in RM with two decimal places."""
    print("\n========== TAX CALCULATION RESULT ==========")
    print(f"Chargeable Income : RM{result['Chargeable Income']:,.2f}")
    print(f"Tax Before Rebate : RM{result['Tax Before Rebate']:,.2f}")
    print(f"Tax Rebate        : RM{result['Tax Rebate']:,.2f}")
    print(f"Final Tax Payable : RM{result['Final Tax Payable']:,.2f}")
    print("============================================")


def register_menu():
    """Collect information for a new user."""
    print("\n========== USER REGISTRATION ==========")
    user_id = input("Create your User ID: ").strip()
    ic_number = input("Enter your 12-digit IC number: ").strip()

    success, message = register_user(user_id, ic_number)
    print(message)


def login_menu():
    """Log in an existing user."""
    print("\n=============== USER LOGIN ===============")
    user_id = input("User ID: ").strip()
    password = input("Password (last four digits of IC): ").strip()

    if authenticate_user(user_id, password):
        print(f"\nWelcome, {user_id}!")
        return user_id

    print("Login failed. Please check your User ID and password.")
    return None


def calculate_for_user(user_id):
    """Get income and relief, calculate tax, and save the user's record."""
    print("\n========== ENTER TAX INFORMATION ==========")
    annual_income = get_non_negative_number("Enter annual income (RM): ")
    total_relief = get_non_negative_number("Enter total eligible tax relief (RM): ")

    result = calculate_income_tax(annual_income, total_relief)
    display_tax_result(result)

    record = {
        "User ID": user_id,
        "Test Case ID": "",
        "Year of Assessment": "YA 2026",
        "Annual Income": round(annual_income, 2),
        "Total Tax Relief": round(total_relief, 2),
    }
    record.update(result)

    save_tax_records([record])
    print("Your tax record has been saved in tax_records.csv.")


def show_records(user_id):
    """Retrieve and display the current user's records and assignment test cases."""
    records = retrieve_tax_records(user_id)

    if records.empty:
        print("\nNo saved tax records were found.")
        return

    print("\n========== SAVED TAX RECORDS ==========")
    print(records.to_string(index=False))
    print("\nRecords are retrieved from tax_records.csv using pandas.")


def run_assignment_tests():
    """Run T01 to T05, save them, and display the DataFrame."""
    print("\n========== RUNNING FIVE TEST CASES ==========")
    test_records = create_test_case_records()

    # Show the required list-of-dictionaries data structure.
    print("\nStep 1: Python list containing dictionaries")
    for item in test_records:
        print(item)

    # Save the dictionaries as rows in a pandas DataFrame and CSV file.
    saved_records = save_tax_records(test_records)

    print("\nStep 2: Pandas DataFrame")
    print(saved_records[saved_records["User ID"] == "SYSTEM_TEST"].to_string(index=False))

    print("\nStep 3: Retrieve the saved test cases from CSV")
    retrieved = retrieve_tax_records("SYSTEM_TEST")
    retrieved = retrieved[retrieved["User ID"] == "SYSTEM_TEST"]
    print(retrieved.to_string(index=False))
    print("\nAll five test cases have been saved in tax_records.csv.")


def user_menu(user_id):
    """Display the functions available after a successful login."""
    while True:
        print("\n========== MALAYSIAN TAX INPUT PROGRAM ==========")
        print("1. Calculate income tax")
        print("2. View saved tax records")
        print("3. Run the five assignment test cases")
        print("4. Log out")

        choice = input("Choose an option (1-4): ").strip()

        if choice == "1":
            calculate_for_user(user_id)
        elif choice == "2":
            show_records(user_id)
        elif choice == "3":
            run_assignment_tests()
        elif choice == "4":
            print("You have logged out.")
            break
        else:
            print("Invalid choice. Please enter 1, 2, 3 or 4.")


def main():
    """Start the program and control registration, login and exit."""
    while True:
        print("\n========== MALAYSIAN TAX INPUT PROGRAM ==========")
        print("1. Register")
        print("2. Login")
        print("3. Exit")

        choice = input("Choose an option (1-3): ").strip()

        if choice == "1":
            register_menu()
        elif choice == "2":
            user_id = login_menu()
            if user_id is not None:
                user_menu(user_id)
        elif choice == "3":
            print("Thank you for using the Malaysian Tax Input Program.")
            break
        else:
            print("Invalid choice. Please enter 1, 2 or 3.")


if __name__ == "__main__":
    main()
