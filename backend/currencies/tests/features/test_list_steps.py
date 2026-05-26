from datetime import date
from decimal import Decimal

import pytest
from pytest_bdd import given, when, then, parsers, scenarios

from currencies.models import ExchangeRate


scenarios("list_currencies.feature")


pytestmark = pytest.mark.django_db


@pytest.fixture
def context():
    return {}


@given("the database has rates for USD on 2024-01-02, 2024-01-15 and 2024-02-10")
def seed_db():
    ExchangeRate.objects.create(
        code="USD", name="USD", rate=Decimal("3.90"),
        effective_date=date(2024, 1, 2),
    )
    ExchangeRate.objects.create(
        code="USD", name="USD", rate=Decimal("4.10"),
        effective_date=date(2024, 1, 15),
    )
    ExchangeRate.objects.create(
        code="USD", name="USD", rate=Decimal("4.00"),
        effective_date=date(2024, 2, 10),
    )


@when(parsers.parse("I GET {url}"))
def get_url(api_client, context, url):
    context["response"] = api_client.get(url)


@then(parsers.parse("the response status should be {status:d}"))
def assert_status(context, status):
    assert context["response"].status_code == status


@then(parsers.parse('the response should contain the currency code "{code}"'))
def assert_contains_code(context, code):
    codes = [row["code"] for row in context["response"].json()]
    assert code in codes


@then(parsers.parse("the response should list {count:d} record"))
@then(parsers.parse("the response should list {count:d} records"))
def assert_record_count(context, count):
    assert len(context["response"].json()) == count


@then(parsers.parse("the response should list {count:d} grouped record"))
@then(parsers.parse("the response should list {count:d} grouped records"))
def assert_grouped_count(context, count):
    assert len(context["response"].json()) == count
