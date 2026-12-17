import pytest

from backend.app import app


@pytest.fixture()
def client(tmp_path):
    db_file = tmp_path / "test_expenses.db"
    app.config.update(
        TESTING=True,
        DATABASE_PATH=str(db_file),
    )
    with app.test_client() as test_client:
        yield test_client


def test_health_and_categories(client):
    health_res = client.get("/api/health")
    assert health_res.status_code == 200
    assert health_res.get_json() == {"status": "healthy"}

    cat_res = client.get("/api/categories")
    assert cat_res.status_code == 200
    assert "Food" in cat_res.get_json()
    assert len(cat_res.get_json()) == 7


def test_create_and_list_expenses(client):
    payload = {
        "description": "University Cafeteria Lunch",
        "amount": 450.5,
        "category": "Food",
        "expense_date": "2026-12-17",
    }
    post_res = client.post("/api/expenses", json=payload)
    assert post_res.status_code == 201
    created = post_res.get_json()
    assert created["id"] == 1
    assert created["amount"] == 450.5

    list_res = client.get("/api/expenses?category=Food&month=2026-12&q=cafeteria")
    assert list_res.status_code == 200
    items = list_res.get_json()
    assert len(items) == 1
    assert items[0]["description"] == "University Cafeteria Lunch"


def test_create_expense_validation_error(client):
    bad_res = client.post(
        "/api/expenses",
        json={
            "description": "",
            "amount": -20,
            "category": "Food",
            "expense_date": "2026-12-17",
        },
    )
    assert bad_res.status_code == 400
    assert "error" in bad_res.get_json()


def test_update_and_delete_expense(client):
    create_res = client.post(
        "/api/expenses",
        json={
            "description": "City Bus",
            "amount": 120,
            "category": "Transport",
            "expense_date": "2026-12-10",
        },
    )
    expense_id = create_res.get_json()["id"]

    put_res = client.put(
        f"/api/expenses/{expense_id}",
        json={
            "description": "Metro Card Recharge",
            "amount": 500,
            "category": "Transport",
            "expense_date": "2026-12-10",
        },
    )
    assert put_res.status_code == 200
    assert put_res.get_json()["amount"] == 500.0

    missing_put = client.put(
        "/api/expenses/999",
        json={
            "description": "Ghost",
            "amount": 100,
            "category": "Other",
            "expense_date": "2026-12-10",
        },
    )
    assert missing_put.status_code == 404

    del_res = client.delete(f"/api/expenses/{expense_id}")
    assert del_res.status_code == 200
    assert client.delete(f"/api/expenses/{expense_id}").status_code == 404


def test_summary_and_filter_errors(client):
    client.post(
        "/api/expenses",
        json={
            "description": "Internet Package",
            "amount": 2500,
            "category": "Bills",
            "expense_date": "2026-12-05",
        },
    )
    sum_res = client.get("/api/summary?year=2026&month=12")
    assert sum_res.status_code == 200
    summary = sum_res.get_json()
    assert summary["total_spending"] == 2500.0
    assert summary["transaction_count"] == 1
    assert summary["top_category"] == "Bills"

    assert client.get("/api/summary?year=abc&month=12").status_code == 400
    assert client.get("/api/summary?year=2026&month=15").status_code == 400
    assert client.get("/api/expenses?month=invalid").status_code == 400
    assert client.get("/api/expenses?category=NonExistent").status_code == 400
