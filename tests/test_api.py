from fastapi.testclient import TestClient
import pytest

import app.main as main
from app.main import app


client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_payments() -> None:
    main._payments.clear()
    main._seed_payments()


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_dashboard_has_expected_metrics() -> None:
    response = client.get("/dashboard")
    assert response.status_code == 200

    data = response.json()
    assert data["total_payments"] == 4
    assert data["recovered_value"] == 3200.0
    assert data["at_risk_value"] == 11500.0
    assert data["recovered_count"] == 1
    assert len(data["recent_payments"]) == 4


def test_create_and_list_payment() -> None:
    payment = {
        "id": "pay-test-1",
        "customer": "Test Customer",
        "amount": 999.0,
        "currency": "USD",
        "status": "failed",
        "recovery_attempts": 1,
    }

    create_response = client.post("/payments", json=payment)
    assert create_response.status_code == 201
    assert create_response.json()["id"] == "pay-test-1"

    list_response = client.get("/payments", params={"status": "failed"})
    assert list_response.status_code == 200
    assert any(item["id"] == "pay-test-1" for item in list_response.json())


def test_create_duplicate_payment_returns_conflict() -> None:
    payment = {
        "id": "pay-duplicate",
        "customer": "Test Customer",
        "amount": 100.0,
    }
    assert client.post("/payments", json=payment).status_code == 201
    assert client.post("/payments", json=payment).status_code == 409


def test_recovery_prediction_and_retry_recommendation() -> None:
    prediction = client.get("/ai/recovery-prediction/pay-1002")
    assert prediction.status_code == 200
    assert prediction.json()["payment_id"] == "pay-1002"
    assert 0 <= prediction.json()["recovery_probability"] <= 100

    retry = client.get("/ai/retry-recommendation/pay-1002")
    assert retry.status_code == 200
    assert retry.json()["recommended"] is True
    assert retry.json()["channel"] in {"card_network", "customer_outreach"}


def test_reminder_generation() -> None:
    response = client.post(
        "/ai/reminder",
        json={
            "payment_id": "pay-1002",
            "customer": "BrightWorks",
            "amount": 4800,
            "currency": "USD",
            "tone": "friendly",
            "channel": "email",
        },
    )
    assert response.status_code == 200
    assert response.json()["subject"]
    assert "BrightWorks" in response.json()["message"]


def test_revenue_analytics() -> None:
    response = client.get("/analytics/revenue")
    assert response.status_code == 200

    data = response.json()
    assert data["gross_revenue"] == 27200.0
    assert data["recovered_revenue"] == 3200.0
    assert data["at_risk_revenue"] == 11500.0
    assert len(data["daily_revenue"]) == 4
