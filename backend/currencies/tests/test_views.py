from datetime import date
from decimal import Decimal
from unittest.mock import patch

import pytest

from currencies.models import ExchangeRate
from currencies.nbp_client import NBPRate


pytestmark = pytest.mark.django_db


def _seed(rates):
    for r in rates:
        ExchangeRate.objects.create(**r)


def test_list_currencies_returns_distinct_codes(api_client):
    _seed([
        {"code": "USD", "name": "USD", "rate": Decimal("3.9"), "effective_date": date(2024, 1, 2)},
        {"code": "USD", "name": "USD", "rate": Decimal("4.0"), "effective_date": date(2024, 1, 3)},
        {"code": "EUR", "name": "EUR", "rate": Decimal("4.3"), "effective_date": date(2024, 1, 2)},
    ])
    resp = api_client.get("/api/currencies/")
    assert resp.status_code == 200
    codes = [row["code"] for row in resp.json()]
    assert codes == ["EUR", "USD"]


def test_rates_for_date(api_client):
    _seed([
        {"code": "USD", "name": "USD", "rate": Decimal("3.9"), "effective_date": date(2024, 1, 2)},
        {"code": "EUR", "name": "EUR", "rate": Decimal("4.3"), "effective_date": date(2024, 1, 2)},
        {"code": "USD", "name": "USD", "rate": Decimal("4.0"), "effective_date": date(2024, 1, 3)},
    ])
    resp = api_client.get("/api/currencies/2024-01-02/")
    assert resp.status_code == 200
    rows = resp.json()
    assert len(rows) == 2
    assert {row["code"] for row in rows} == {"USD", "EUR"}


def test_rates_for_date_invalid_format(api_client):
    resp = api_client.get("/api/currencies/not-a-date/")
    assert resp.status_code == 400


def test_fetch_currencies_persists_results(api_client):
    fake_rates = [
        NBPRate(code="USD", name="USD", rate=3.95, effective_date=date(2024, 1, 2), table="A"),
        NBPRate(code="EUR", name="EUR", rate=4.32, effective_date=date(2024, 1, 2), table="A"),
    ]
    with patch("currencies.views.NBPClient") as mock_cls:
        mock_cls.return_value.fetch_range.return_value = fake_rates
        resp = api_client.post(
            "/api/currencies/fetch/",
            {"start_date": "2024-01-02", "end_date": "2024-01-02"},
            format="json",
        )

    assert resp.status_code == 201
    body = resp.json()
    assert body["fetched"] == 2
    assert body["created"] == 2
    assert ExchangeRate.objects.count() == 2


def test_fetch_currencies_is_idempotent_for_same_day(api_client):
    fake_rates = [
        NBPRate(code="USD", name="USD", rate=3.95, effective_date=date(2024, 1, 2), table="A"),
    ]
    with patch("currencies.views.NBPClient") as mock_cls:
        mock_cls.return_value.fetch_range.return_value = fake_rates
        api_client.post(
            "/api/currencies/fetch/",
            {"start_date": "2024-01-02", "end_date": "2024-01-02"},
            format="json",
        )
        api_client.post(
            "/api/currencies/fetch/",
            {"start_date": "2024-01-02", "end_date": "2024-01-02"},
            format="json",
        )

    assert ExchangeRate.objects.count() == 1


def test_grouped_rates_by_month(api_client):
    _seed([
        {"code": "USD", "name": "USD", "rate": Decimal("3.90"), "effective_date": date(2024, 1, 2)},
        {"code": "USD", "name": "USD", "rate": Decimal("4.10"), "effective_date": date(2024, 1, 15)},
        {"code": "USD", "name": "USD", "rate": Decimal("4.00"), "effective_date": date(2024, 2, 10)},
    ])
    resp = api_client.get("/api/currencies/grouped/?period=month&code=USD")
    assert resp.status_code == 200
    rows = resp.json()
    assert len(rows) == 2
    jan = next(r for r in rows if r["period"] == "2024-01")
    assert Decimal(jan["average_rate"]) == Decimal("4.0000")
    assert jan["samples"] == 2


def test_grouped_rates_by_quarter(api_client):
    _seed([
        {"code": "USD", "name": "USD", "rate": Decimal("3.90"), "effective_date": date(2024, 1, 2)},
        {"code": "USD", "name": "USD", "rate": Decimal("4.10"), "effective_date": date(2024, 3, 31)},
        {"code": "USD", "name": "USD", "rate": Decimal("4.20"), "effective_date": date(2024, 4, 1)},
    ])
    resp = api_client.get("/api/currencies/grouped/?period=quarter&code=USD")
    rows = resp.json()
    periods = sorted(r["period"] for r in rows)
    assert periods == ["2024-Q1", "2024-Q2"]


def test_grouped_rates_rejects_invalid_period(api_client):
    resp = api_client.get("/api/currencies/grouped/?period=decade")
    assert resp.status_code == 400
