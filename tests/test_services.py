import json
from pathlib import Path

import pytest

from backend.services import (
    calculate_category_totals,
    calculate_total,
    filter_by_category,
    filter_by_month,
    get_dashboard_summary,
    get_monthly_summary,
    search_expenses,
    validate_expense,
)

SAMPLE_EXPENSES = [
    {
        "description": "Groceries",
        "amount": 1500.0,
        "category": "Food",
        "expense_date": "2026-12-01",
    },
    {
        "description": "Bus ticket",
        "amount": 200.0,
        "category": "Transport",
        "expense_date": "2026-12-05",
    },
    {
        "description": "Restaurant",
        "amount": 1000.0,
        "category": "Food",
        "expense_date": "2026-11-15",
    },
    {
        "description": "Electricity Bill",
        "amount": 3300.5,
        "category": "Bills",
        "expense_date": "2026-12-12",
    },
]

SINGLE_EXPENSE = [SAMPLE_EXPENSES[0]]
EMPTY_EXPENSES = []


def test_validate_expense_normal_and_rounding():
    result = validate_expense("  Groceries  ", "1500.456", "Food", "2026-12-01")
    assert result["description"] == "Groceries"
    assert result["amount"] == 1500.46
    assert result["category"] == "Food"
    assert result["expense_date"] == "2026-12-01"


def test_validate_expense_edge_max_length_and_min_amount():
    title_120 = "A" * 120
    result = validate_expense(title_120, 0.01, "Other", "2026-01-31")
    assert len(result["description"]) == 120
    assert result["amount"] == 0.01


@pytest.mark.parametrize("bad_desc", ["", "   ", None, 123, "A" * 121])
def test_validate_expense_invalid_description(bad_desc):
    with pytest.raises(ValueError):
        validate_expense(bad_desc, 100, "Food", "2026-12-01")


@pytest.mark.parametrize(
    "amount",
    [0, -100, "invalid", None, True, False, float("nan"), float("inf"), 100000001],
)
def test_validate_invalid_amount(amount):
    with pytest.raises(ValueError):
        validate_expense("Groceries", amount, "Food", "2026-12-01")


def test_validate_invalid_category_and_date():
    with pytest.raises(ValueError):
        validate_expense("Test", 100, "Invalid", "2026-12-01")
    with pytest.raises(ValueError):
        validate_expense("Test", 100, "Food", "12/01/2026")
    with pytest.raises(ValueError):
        validate_expense("Test", 100, "Food", None)


def test_validate_with_json_fixtures():
    fixture_path = Path(__file__).resolve().parent / "test_data.json"
    records = json.loads(fixture_path.read_text(encoding="utf-8"))
    for item in records:
        if item["expected_valid"]:
            validated = validate_expense(
                item["description"],
                item["amount"],
                item["category"],
                item["expense_date"],
            )
            assert validated["category"] == item["category"]
        else:
            with pytest.raises(ValueError):
                validate_expense(
                    item["description"],
                    item["amount"],
                    item["category"],
                    item["expense_date"],
                )


def test_calculate_total_normal_and_edge():
    assert calculate_total(SAMPLE_EXPENSES) == 6000.5
    assert calculate_total(SINGLE_EXPENSE) == 1500.0
    assert calculate_total(EMPTY_EXPENSES) == 0.0


@pytest.mark.parametrize(
    "invalid_input",
    [None, "not-a-list", [{}], [{"amount": -5}], [{"amount": True}]],
)
def test_calculate_total_invalid(invalid_input):
    with pytest.raises(ValueError):
        calculate_total(invalid_input)


def test_filter_by_category_normal_and_edge():
    result = filter_by_category(SAMPLE_EXPENSES, "Food")
    assert len(result) == 2
    assert len(filter_by_category(SAMPLE_EXPENSES, "All")) == 4
    assert filter_by_category(EMPTY_EXPENSES, "Food") == []


def test_filter_by_category_invalid():
    with pytest.raises(ValueError):
        filter_by_category(SAMPLE_EXPENSES, "Travel")
    with pytest.raises(ValueError):
        filter_by_category(None, "Food")


def test_filter_by_month_normal_and_edge():
    dec_items = filter_by_month(SAMPLE_EXPENSES, 2026, 12)
    assert len(dec_items) == 3
    assert filter_by_month(SAMPLE_EXPENSES, 2026, 1) == []


@pytest.mark.parametrize(
    "year,month",
    [(2026, 0), (2026, 13), (0, 12), (-2026, 5), (True, 12), (2026, False), ("2026", 12)],
)
def test_filter_by_month_invalid_params(year, month):
    with pytest.raises(ValueError):
        filter_by_month(SAMPLE_EXPENSES, year, month)


def test_filter_by_month_invalid_records():
    with pytest.raises(ValueError):
        filter_by_month("invalid", 2026, 12)
    with pytest.raises(ValueError):
        filter_by_month([{"description": "Missing date", "amount": 10}], 2026, 12)


def test_category_totals_normal_and_empty():
    result = calculate_category_totals(SAMPLE_EXPENSES)
    assert result == {"Food": 2500.0, "Transport": 200.0, "Bills": 3300.5}
    assert calculate_category_totals(EMPTY_EXPENSES) == {}


def test_category_totals_invalid():
    with pytest.raises(ValueError):
        calculate_category_totals(None)
    with pytest.raises(ValueError):
        calculate_category_totals([{"amount": 50}])


def test_monthly_summary():
    result = get_monthly_summary(SAMPLE_EXPENSES, 2026, 12)
    assert result["total"] == 5000.5
    assert result["count"] == 3
    assert result["categories"]["Bills"] == 3300.5


def test_search_expenses_normal_and_edge():
    result = search_expenses(SAMPLE_EXPENSES, "  groc ")
    assert len(result) == 1
    assert result[0]["description"] == "Groceries"
    assert len(search_expenses(SAMPLE_EXPENSES, "BILLS")) == 1
    assert len(search_expenses(SAMPLE_EXPENSES, "")) == 4
    assert len(search_expenses(SAMPLE_EXPENSES, None)) == 4


def test_search_expenses_invalid():
    with pytest.raises(ValueError):
        search_expenses(None, "food")
    with pytest.raises(ValueError):
        search_expenses(SAMPLE_EXPENSES, 123)


def test_dashboard_summary():
    result = get_dashboard_summary(SAMPLE_EXPENSES, 2026, 12)
    assert result["total_spending"] == 5000.5
    assert result["transaction_count"] == 3
    assert result["average_transaction"] == 1666.83
    assert result["top_category"] == "Bills"


def test_dashboard_empty_month():
    result = get_dashboard_summary(SAMPLE_EXPENSES, 2025, 1)
    assert result["total_spending"] == 0.0
    assert result["transaction_count"] == 0
    assert result["average_transaction"] == 0.0
    assert result["top_category"] is None
