from datetime import date
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import math


CATEGORIES = [
    "Food",
    "Transport",
    "Shopping",
    "Bills",
    "Entertainment",
    "Healthcare",
    "Other",
]

MAX_DESCRIPTION_LENGTH = 120
MAX_AMOUNT = Decimal("100000000")


def _ensure_expense_list(expenses):
    if not isinstance(expenses, list):
        raise ValueError("Expenses must be provided as a list.")


def _extract_valid_amount(expense):
    if not isinstance(expense, dict) or "amount" not in expense:
        raise ValueError("Each expense must contain an 'amount' key.")
    amount = expense["amount"]
    if isinstance(amount, bool) or not isinstance(amount, (int, float, Decimal)):
        raise ValueError("Expense amount must be numeric.")
    numeric = float(amount)
    if not math.isfinite(numeric) or numeric < 0:
        raise ValueError("Expense amount must be finite and non-negative.")
    return numeric


def validate_expense(description, amount, category, expense_date):
    if not isinstance(description, str) or not description.strip():
        raise ValueError("Description is required.")

    cleaned_description = description.strip()
    if len(cleaned_description) > MAX_DESCRIPTION_LENGTH:
        raise ValueError(
            f"Description must not exceed {MAX_DESCRIPTION_LENGTH} characters."
        )

    if isinstance(amount, bool) or amount is None:
        raise ValueError("Amount must be a valid number.")

    try:
        value = Decimal(str(amount))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError("Amount must be a valid number.")

    if not value.is_finite() or value <= 0:
        raise ValueError("Amount must be greater than zero.")

    if value > MAX_AMOUNT:
        raise ValueError("Amount exceeds the allowed limit.")

    rounded_value = value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    if rounded_value <= 0:
        raise ValueError("Amount must be at least 0.01.")

    if category not in CATEGORIES:
        raise ValueError("Invalid expense category.")

    if not isinstance(expense_date, str):
        raise ValueError("Invalid date.")

    try:
        parsed_date = date.fromisoformat(expense_date)
    except (ValueError, TypeError):
        raise ValueError("Invalid date.")

    return {
        "description": cleaned_description,
        "amount": float(rounded_value),
        "category": category,
        "expense_date": parsed_date.isoformat(),
    }


def calculate_total(expenses):
    _ensure_expense_list(expenses)
    return round(
        sum(_extract_valid_amount(expense) for expense in expenses),
        2,
    )


def filter_by_category(expenses, category):
    _ensure_expense_list(expenses)
    if category == "All" or category is None:
        return list(expenses)

    if category not in CATEGORIES:
        raise ValueError("Invalid expense category.")

    return [
        expense for expense in expenses
        if isinstance(expense, dict) and expense.get("category") == category
    ]


def filter_by_month(expenses, year, month):
    _ensure_expense_list(expenses)

    if isinstance(year, bool) or not isinstance(year, int) or year < 1:
        raise ValueError("Invalid year.")

    if isinstance(month, bool) or not isinstance(month, int) or not 1 <= month <= 12:
        raise ValueError("Month must be between 1 and 12.")

    prefix = f"{year:04d}-{month:02d}"

    def _matches_month(expense):
        if not isinstance(expense, dict):
            raise ValueError("Each expense must be a dictionary.")
        exp_date = expense.get("expense_date")
        if not isinstance(exp_date, str):
            raise ValueError("Each expense must have a valid 'expense_date'.")
        return exp_date.startswith(prefix)

    return [expense for expense in expenses if _matches_month(expense)]


def calculate_category_totals(expenses):
    _ensure_expense_list(expenses)
    totals = {}

    for expense in expenses:
        amount = _extract_valid_amount(expense)
        category = expense.get("category")
        if not category or not isinstance(category, str):
            raise ValueError("Each expense must contain a valid 'category'.")
        totals[category] = totals.get(category, 0.0) + amount

    return {
        category: round(amount, 2)
        for category, amount in totals.items()
    }


def get_monthly_summary(expenses, year, month):
    monthly = filter_by_month(expenses, year, month)

    return {
        "total": calculate_total(monthly),
        "count": len(monthly),
        "categories": calculate_category_totals(monthly),
    }


def search_expenses(expenses, query):
    _ensure_expense_list(expenses)
    if query is None:
        return list(expenses)
    if not isinstance(query, str):
        raise ValueError("Search query must be a string.")

    normalized = query.strip().casefold()
    if not normalized:
        return list(expenses)

    def _matches_query(expense):
        if not isinstance(expense, dict):
            raise ValueError("Each expense must be a dictionary.")
        desc = str(expense.get("description", "")).casefold()
        cat = str(expense.get("category", "")).casefold()
        return normalized in desc or normalized in cat

    return [expense for expense in expenses if _matches_query(expense)]


def get_dashboard_summary(expenses, year, month):
    summary = get_monthly_summary(expenses, year, month)
    total = summary["total"]
    count = summary["count"]
    categories = summary["categories"]

    top_category = (
        max(categories, key=categories.get)
        if categories else None
    )

    return {
        "total_spending": total,
        "transaction_count": count,
        "category_breakdown": categories,
        "average_transaction": round(total / count, 2) if count else 0.0,
        "top_category": top_category,
    }
