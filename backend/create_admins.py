from getpass import getpass
from werkzeug.security import generate_password_hash

from backend.database import (
    get_connection,
    initialize_database
)


def create_admins():

    initialize_database()

    departments = [
        "water",
        "electricity",
        "roads",
        "sanitation"
    ]

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            for department in departments:

                name = department.title() + " Admin"

                email = f"{department}@civicvoice.in"

                print(f"\nCreating {name}")
                print(f"Login email: {email}")

                while True:

                    password = getpass("Enter password: ")
                    confirm = getpass("Confirm password: ")

                    if len(password) < 12:
                        print("Use at least 12 characters.")
                    elif password != confirm:
                        print("Passwords do not match.")
                    else:
                        break

                cursor.execute("""
                    INSERT INTO admins
                    (name, email, password, department)
                    VALUES (%s, %s, %s, %s)
                    ON CONFLICT (email) DO NOTHING
                """, (
                    name,
                    email,
                    generate_password_hash(password),
                    department
                ))

                if cursor.rowcount:
                    print(f"{name} created successfully.")
                else:
                    print(f"{name} already exists.")

        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


if __name__ == "__main__":
    create_admins()