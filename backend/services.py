
from datetime import date
from decimal import Decimal, InvalidOperation


CATEGORIES = [
    "Food",
    "Transport",
    "Shopping",
    "Bills",
    "Entertainment",
    "Healthcare",
    "Other",
]


def validate_expense(description, amount, category, expense_date):
    if not isinstance(description, str) or not description.strip():
        raise ValueError("Description is required.")

    try:
        value = Decimal(str(amount))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError("Amount must be a valid number.")

    if not value.is_finite() or value <= 0:
        raise ValueError("Amount must be greater than zero.")

    if value > Decimal("100000000"):
        raise ValueError("Amount exceeds the allowed limit.")

    if category not in CATEGORIES:
        raise ValueError("Invalid expense category.")

    try:
        parsed_date = date.fromisoformat(expense_date)
    except (ValueError, TypeError):
        raise ValueError("Invalid date.")

    return {
        "description": description.strip(),
        "amount": float(value),
        "category": category,
        "expense_date": parsed_date.isoformat(),
    }


def calculate_total(expenses):
    return round(
        sum(float(expense["amount"]) for expense in expenses),
        2,
    )


def filter_by_category(expenses, category):
    if category == "All":
        return expenses

    return [
        expense for expense in expenses
        if expense["category"] == category
    ]


def filter_by_month(expenses, year, month):
    if not 1 <= month <= 12:
        raise ValueError("Month must be between 1 and 12.")

    if year < 1:
        raise ValueError("Invalid year.")

    prefix = f"{year:04d}-{month:02d}"

    return [
        expense for expense in expenses
        if expense["expense_date"].startswith(prefix)
    ]


def calculate_category_totals(expenses):
    totals = {}

    for expense in expenses:
        category = expense["category"]
        totals[category] = (
            totals.get(category, 0) + float(expense["amount"])
        )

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
    query = query.strip().casefold()

    if not query:
        return expenses

    return [
        expense for expense in expenses
        if query in expense["description"].casefold()
        or query in expense["category"].casefold()
    ]


# Refactored function:
# Combines monthly filtering and summary calculation
# into a readable and reusable operation.
def get_dashboard_summary(expenses, year, month):
    summary = get_monthly_summary(expenses, year, month)

    return {
        "total_spending": summary["total"],
        "transaction_count": summary["count"],
        "category_breakdown": summary["categories"],
        "average_transaction": (
            round(summary["total"] / summary["count"], 2)
            if summary["count"] else 0
        ),
    }
