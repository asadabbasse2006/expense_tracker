from datetime import date
import os
import sqlite3
from pathlib import Path

from flask import Flask, g, jsonify, request
from flask_cors import CORS

from backend.services import (
    CATEGORIES,
    filter_by_category,
    filter_by_month,
    get_dashboard_summary,
    search_expenses,
    validate_expense,
)

app = Flask(__name__)
CORS(app)

SEED_EXPENSES = [
    ("Weekly Groceries", 4250.0, "Food", "{month}-03"),
    ("Metro & Ride Share Pass", 1800.0, "Transport", "{month}-06"),
    ("Electricity & Fiber Internet", 6500.0, "Bills", "{month}-10"),
    ("Pharmacy & Checkup", 2150.0, "Healthcare", "{month}-14"),
]


def get_database_path():
    if "DATABASE_PATH" in app.config:
        return app.config["DATABASE_PATH"]
    if os.environ.get("DATABASE_PATH"):
        return os.environ["DATABASE_PATH"]
    if os.environ.get("VERCEL"):
        return "/tmp/expenses.db"
    return str(Path(__file__).resolve().parent / "expenses.db")


def get_db():
    if "db" not in g:
        db_path = get_database_path()
        if db_path != ":memory:":
            Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        g.db = sqlite3.connect(db_path)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = get_db()
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            description TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            expense_date TEXT NOT NULL
        )
        """
    )
    if os.environ.get("VERCEL") and not app.config.get("TESTING"):
        count = db.execute("SELECT COUNT(*) FROM expenses").fetchone()[0]
        if count == 0:
            month_prefix = date.today().isoformat()[:7]
            db.executemany(
                """
                INSERT INTO expenses (description, amount, category, expense_date)
                VALUES (?, ?, ?, ?)
                """,
                [
                    (desc, amt, cat, dt.format(month=month_prefix))
                    for desc, amt, cat, dt in SEED_EXPENSES
                ],
            )
    db.commit()


@app.before_request
def initialize_database():
    init_db()


def serialize(row):
    return dict(row)


@app.get("/api/health")
def health():
    return jsonify({"status": "healthy"})


@app.get("/api/categories")
def categories():
    return jsonify(CATEGORIES)


@app.get("/api/expenses")
def list_expenses():
    db = get_db()
    rows = db.execute(
        "SELECT * FROM expenses ORDER BY expense_date DESC, id DESC"
    ).fetchall()
    expenses = [serialize(row) for row in rows]

    category = request.args.get("category", "All")
    month = request.args.get("month")
    query = request.args.get("q", "")

    try:
        if category != "All":
            expenses = filter_by_category(expenses, category)

        if month:
            parts = month.split("-")
            if len(parts) != 2:
                raise ValueError("Invalid month format.")
            year, month_number = int(parts[0]), int(parts[1])
            expenses = filter_by_month(expenses, year, month_number)

        expenses = search_expenses(expenses, query)
    except (ValueError, TypeError) as error:
        return jsonify({"error": str(error)}), 400

    return jsonify(expenses)


@app.post("/api/expenses")
def create_expense():
    data = request.get_json(silent=True) or {}

    try:
        expense = validate_expense(
            data.get("description"),
            data.get("amount"),
            data.get("category"),
            data.get("expense_date"),
        )
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    db = get_db()
    cursor = db.execute(
        """
        INSERT INTO expenses (description, amount, category, expense_date)
        VALUES (?, ?, ?, ?)
        """,
        (
            expense["description"],
            expense["amount"],
            expense["category"],
            expense["expense_date"],
        ),
    )
    db.commit()

    return jsonify({"id": cursor.lastrowid, **expense}), 201


@app.put("/api/expenses/<int:expense_id>")
def update_expense(expense_id):
    data = request.get_json(silent=True) or {}

    try:
        expense = validate_expense(
            data.get("description"),
            data.get("amount"),
            data.get("category"),
            data.get("expense_date"),
        )
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    db = get_db()
    cursor = db.execute(
        """
        UPDATE expenses
        SET description = ?, amount = ?, category = ?, expense_date = ?
        WHERE id = ?
        """,
        (
            expense["description"],
            expense["amount"],
            expense["category"],
            expense["expense_date"],
            expense_id,
        ),
    )
    db.commit()

    if cursor.rowcount == 0:
        return jsonify({"error": "Expense not found."}), 404

    return jsonify({"id": expense_id, **expense})


@app.delete("/api/expenses/<int:expense_id>")
def delete_expense(expense_id):
    db = get_db()
    cursor = db.execute(
        "DELETE FROM expenses WHERE id = ?",
        (expense_id,),
    )
    db.commit()

    if cursor.rowcount == 0:
        return jsonify({"error": "Expense not found."}), 404

    return jsonify({"message": "Expense deleted successfully."})


@app.get("/api/summary")
def summary():
    try:
        year = int(request.args.get("year"))
        month = int(request.args.get("month"))
    except (TypeError, ValueError):
        return jsonify({"error": "Valid year and month are required."}), 400

    db = get_db()
    rows = db.execute("SELECT * FROM expenses").fetchall()
    expenses = [serialize(row) for row in rows]

    try:
        result = get_dashboard_summary(expenses, year, month)
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    return jsonify(result)


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=False,
    )
