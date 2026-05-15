import csv
from database import get_connection

def load_csv_to_table(csv_path):
    conn = get_connection()
    cur = conn.cursor()

    with open(csv_path, newline="") as f:
        reader = csv.DictReader(f)

        for row in reader:
            nine_digit = row["nine_digit"].strip()

            if nine_digit.isdigit() and len(nine_digit) == 9:
                try:
                    cur.execute(
                        "INSERT OR IGNORE INTO numbers (nine_digit) VALUES (?)",
                        (nine_digit,)
                    )
                except Exception as e:
                    print(f"Error inserting {nine_digit}: {e}")

    conn.commit()
    conn.close()