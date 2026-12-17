
import pytest

from backend.services import (
    validate_expense,
    calculate_total,
    filter_by_category,
    filter_by_month,
    calculate_category_totals,
    get_monthly_summary,
    search_expenses,
    get_dashboard_summary,
)


SAMPLE_EXPENSES = [
    {
        "description": "Groceries",
        "amount": 1500,
        "category": "Food",
        "expense_date": "2026-12-01",
    },
    {
        "description": "Bus ticket",
        "amount": 200,
        "category": "Transport",
        "expense_date": "2026-12-05",
    },
    {
        "description": "Restaurant",
        "amount": 1000,
        "category": "Food",
        "expense_date": "2026-11-15",
    },
]


def test_validate_expense():
    result = validate_expense(
        "Groceries", 1500, "Food", "2026-12-01"
    )
    assert result["description"] == "Groceries"
    assert result["amount"] == 1500


def test_validate_expense_empty_description():
    with pytest.raises(ValueError):
        validate_expense("", 100, "Food", "2026-12-01")


@pytest.mark.parametrize("amount", [0, -100, "invalid", None, float("nan")])
def test_validate_invalid_amount(amount):
    with pytest.raises(ValueError):
        validate_expense(
            "Groceries", amount, "Food", "2026-12-01"
        )


def test_validate_invalid_category():
    with pytest.raises(ValueError):
        validate_expense(
            "Test", 100, "Invalid", "2026-12-01"
        )


def test_calculate_total():
    assert calculate_total(SAMPLE_EXPENSES) == 2700


def test_calculate_total_empty():
    assert calculate_total([]) == 0


def test_filter_by_category():
    result = filter_by_category(SAMPLE_EXPENSES, "Food")
    assert len(result) == 2


def test_filter_all_categories():
    result = filter_by_category(SAMPLE_EXPENSES, "All")
    assert len(result) == 3


def test_filter_by_month():
    result = filter_by_month(SAMPLE_EXPENSES, 2026, 12)
    assert len(result) == 2


def test_filter_invalid_month():
    with pytest.raises(ValueError):
        filter_by_month(SAMPLE_EXPENSES, 2026, 13)


def test_category_totals():
    result = calculate_category_totals(SAMPLE_EXPENSES)
    assert result["Food"] == 2500
    assert result["Transport"] == 200


def test_monthly_summary():
    result = get_monthly_summary(SAMPLE_EXPENSES, 2026, 12)
    assert result["total"] == 1700
    assert result["count"] == 2


def test_search_expenses():
    result = search_expenses(SAMPLE_EXPENSES, "groc")
    assert len(result) == 1
    assert result[0]["description"] == "Groceries"


def test_search_empty_query():
    assert len(search_expenses(SAMPLE_EXPENSES, "")) == 3


def test_dashboard_summary():
    result = get_dashboard_summary(SAMPLE_EXPENSES, 2026, 12)
    assert result["total_spending"] == 1700
    assert result["transaction_count"] == 2
    assert result["average_transaction"] == 850


def test_dashboard_empty_month():
    result = get_dashboard_summary(SAMPLE_EXPENSES, 2025, 1)
    assert result["total_spending"] == 0
    assert result["average_transaction"] == 0
