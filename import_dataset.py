
import csv
import mysql.connector

# Use the same MySQL credentials as library_app.py
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "9892885747",
    "database": "library_db"
}

CSV_FILE = "library_dataset.csv"

try:
    # Connect to MySQL
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()

    # Create the dataset table if it doesn't exist
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS library_checkouts (
            id INT AUTO_INCREMENT PRIMARY KEY,
            title TEXT,
            creator TEXT,
            materialtype VARCHAR(100),
            usageclass VARCHAR(100),
            checkouttype VARCHAR(100),
            checkoutyear INT,
            checkoutmonth INT,
            checkouts INT,
            isbn VARCHAR(50),
            subjects TEXT,
            publisher VARCHAR(500),
            publicationyear VARCHAR(30)
        )
    """)

    # Add any columns missing from an older version of this table
    cursor.execute("SHOW COLUMNS FROM library_checkouts")
    existing_columns = {row[0] for row in cursor.fetchall()}

    extra_columns = {
        "checkouttype": "VARCHAR(100)",
        "isbn": "VARCHAR(50)",
        "subjects": "TEXT",
        "publicationyear": "VARCHAR(30)"
    }

    for column, datatype in extra_columns.items():
        if column not in existing_columns:
            cursor.execute(
                f"ALTER TABLE library_checkouts "
                f"ADD COLUMN {column} {datatype}"
            )

    # Clear only the dataset table before importing again
    cursor.execute("TRUNCATE TABLE library_checkouts")

    # Read CSV and prepare records
    records = []

    with open(CSV_FILE, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            records.append((
                row["title"] or None,
                row["creator"] or None,
                row["materialtype"] or None,
                row["usageclass"] or None,
                row["checkouttype"] or None,
                int(row["checkoutyear"]) if row["checkoutyear"] else None,
                int(row["checkoutmonth"]) if row["checkoutmonth"] else None,
                int(row["checkouts"]) if row["checkouts"] else 0,
                row["isbn"] or None,
                row["subjects"] or None,
                row["publisher"] or None,
                row["publicationyear"] or None
            ))

    # Insert all records
    sql = """
        INSERT INTO library_checkouts (
            title, creator, materialtype, usageclass,
            checkouttype, checkoutyear, checkoutmonth,
            checkouts, isbn, subjects, publisher, publicationyear
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """

    cursor.executemany(sql, records)
    conn.commit()

    print("DATASET IMPORT SUCCESSFUL!")
    print("Records imported:", cursor.rowcount)

    cursor.execute("SELECT COUNT(*) FROM library_checkouts")
    print("Total records in MySQL:", cursor.fetchone()[0])

except Exception as e:
    print("IMPORT ERROR:", e)

finally:
    if "cursor" in locals():
        cursor.close()
    if "conn" in locals() and conn.is_connected():
        conn.close()
