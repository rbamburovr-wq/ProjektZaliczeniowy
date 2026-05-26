from datetime import date
from decimal import Decimal

import pytest

from currencies.models import ExchangeRate


@pytest.mark.django_db
def test_exchange_rate_unique_per_code_date_table():
    ExchangeRate.objects.create(
        code="USD", name="dolar amerykański",
        rate=Decimal("4.0000"), effective_date=date(2024, 1, 2),
    )
    with pytest.raises(Exception):
        ExchangeRate.objects.create(
            code="USD", name="dolar amerykański",
            rate=Decimal("4.0500"), effective_date=date(2024, 1, 2),
        )


@pytest.mark.django_db
def test_exchange_rate_ordering_recent_first():
    ExchangeRate.objects.create(
        code="USD", name="USD", rate=Decimal("3.9"),
        effective_date=date(2024, 1, 2),
    )
    ExchangeRate.objects.create(
        code="USD", name="USD", rate=Decimal("4.1"),
        effective_date=date(2024, 1, 5),
    )
    rows = list(ExchangeRate.objects.all())
    assert rows[0].effective_date == date(2024, 1, 5)
    assert rows[1].effective_date == date(2024, 1, 2)
