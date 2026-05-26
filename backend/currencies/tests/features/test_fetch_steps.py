from datetime import date
from unittest.mock import patch

import pytest
from pytest_bdd import given, when, then, parsers, scenarios

from currencies.models import ExchangeRate
from currencies.nbp_client import NBPRate


scenarios("fetch_currencies.feature")


pytestmark = pytest.mark.django_db


@pytest.fixture
def context():
    return {}


@given(parsers.parse("the NBP API will return USD and EUR rates for {day}"))
def stub_nbp(context, day):
    context["fake_rates"] = [
        NBPRate(code="USD", name="dolar amerykański",
                rate=3.95, effective_date=date.fromisoformat(day), table="A"),
        NBPRate(code="EUR", name="euro",
                rate=4.32, effective_date=date.fromisoformat(day), table="A"),
    ]


@when(parsers.parse("I POST to /api/currencies/fetch/ for {start} to {end}"))
def post_fetch(api_client, context, start, end):
    with patch("currencies.views.NBPClient") as mock_cls:
        mock_cls.return_value.fetch_range.return_value = context["fake_rates"]
        context["response"] = api_client.post(
            "/api/currencies/fetch/",
            {"start_date": start, "end_date": end},
            format="json",
        )


@then(parsers.parse("the response status should be {status:d}"))
def assert_status(context, status):
    assert context["response"].status_code == status


@then(parsers.parse("the database should contain {count:d} exchange rate records"))
def assert_db_count(count):
    assert ExchangeRate.objects.count() == count


@then(parsers.parse('one of them should have code "{code}"'))
def assert_has_code(code):
    assert ExchangeRate.objects.filter(code=code).exists()
