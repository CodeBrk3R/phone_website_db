from flask import Flask, jsonify, abort, request
from database import init_db, get_connection
from load_csv import load_csv_to_table
from flask import render_template


app = Flask(__name__)

# Initialize DB on startup
init_db()

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/ui/live_search")
def ui_live_search():
    return render_template("live_search.html")


@app.route("/ui/check_number")
def ui_check_number():
    return render_template("check_number.html")


@app.route("/ui/upload_csv")
def ui_upload_csv():
    return render_template("upload_csv.html")


@app.route("/ui/downloads")
def ui_downloads():
    return render_template("download.html")


@app.route("/api/<nine_digit>", methods=["GET"])
def check_number(nine_digit):
    # Validate input
    if not (nine_digit.isdigit() and len(nine_digit) == 9):
        abort(400, description="Input must be a 9-digit number")

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT 1 FROM numbers WHERE nine_digit = ?", (nine_digit,))
    row = cur.fetchone()

    conn.close()

    return jsonify({"exists": row is not None})


@app.route("/load_csv", methods=["POST"])
def load_csv():
    """
    Example request:
    curl -X POST -F "file=@data.csv" http://localhost:5000/load_csv
    """
    if "file" not in request.files:
        abort(400, description="CSV file required")

    file = request.files["file"]
    path = "uploaded.csv"
    file.save(path)

    load_csv_to_table(path)

    return jsonify({"status": "CSV loaded successfully"})

from flask import send_file, abort
import os

DB_PATH = "numbers.db"

@app.route("/download_db", methods=["GET"])
def download_db():
    if not os.path.exists(DB_PATH):
        abort(404, description="Database file not found")

    return send_file(
        DB_PATH,
        as_attachment=True,
        download_name="numbers.db",
        mimetype="application/octet-stream"
    )

import os
import csv
import zipfile
from flask import send_file, abort
from database import get_connection

@app.route("/download_db_zip", methods=["GET"])
def download_db_zip():
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    ZIP_PATH = os.path.join(BASE_DIR, "database_export.zip")

    # Remove old ZIP if it exists
    if os.path.exists(ZIP_PATH):
        os.remove(ZIP_PATH)

    conn = get_connection()
    cur = conn.cursor()

    # Get all table names
    cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [row[0] for row in cur.fetchall()]

    if not tables:
        abort(500, description="No tables found in database")

    # Create ZIP file
    with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as zipf:
        for table in tables:
            # Export each table to CSV
            csv_filename = f"{table}.csv"
            csv_path = os.path.join(BASE_DIR, csv_filename)

            cur.execute(f"SELECT * FROM {table}")
            rows = cur.fetchall()

            # Get column names
            col_names = [description[0] for description in cur.description]

            # Write CSV
            with open(csv_path, "w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(col_names)
                writer.writerows(rows)

            # Add CSV to ZIP
            zipf.write(csv_path, arcname=csv_filename)

            # Remove temporary CSV
            os.remove(csv_path)

    conn.close()

    # Verify ZIP exists
    if not os.path.exists(ZIP_PATH):
        abort(500, description="ZIP export failed")

    return send_file(
        ZIP_PATH,
        as_attachment=True,
        download_name="database_export.zip",
        mimetype="application/zip"
    )


@app.route("/download_csv", methods=["GET"])
def download_csv():
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    CSV_PATH = os.path.join(BASE_DIR, "numbers_export.csv")

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT nine_digit FROM numbers")
    rows = cur.fetchall()
    conn.close()

    # Always write the CSV
    with open(CSV_PATH, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["nine_digit"])  # header
        for row in rows:
            writer.writerow(row)

    # Verify file exists
    if not os.path.exists(CSV_PATH):
        abort(500, description="CSV export failed")

    return send_file(
        CSV_PATH,
        as_attachment=True,
        download_name="numbers.csv",
        mimetype="text/csv"
    )


@app.route("/all_numbers", methods=["GET"])
def all_numbers():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT nine_digit FROM numbers")
    rows = cur.fetchall()

    conn.close()

    # Flatten list of tuples → list of strings
    numbers = [r[0] for r in rows]

    return jsonify({"count": len(numbers), "numbers": numbers})

if __name__ == "__main__":
    app.run(debug=True)