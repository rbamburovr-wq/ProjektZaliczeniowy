import pytest
from rest_framework.test import APIClient


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def nbp_payload_two_days():
    """Realistic-shaped NBP payload covering two effective dates."""
    return [
        {
            "table": "A",
            "no": "001/A/NBP/2024",
            "effectiveDate": "2024-01-02",
            "rates": [
                {"currency": "dolar amerykański", "code": "USD", "mid": 3.9450},
                {"currency": "euro", "code": "EUR", "mid": 4.3210},
            ],
        },
        {
            "table": "A",
            "no": "002/A/NBP/2024",
            "effectiveDate": "2024-01-03",
            "rates": [
                {"currency": "dolar amerykański", "code": "USD", "mid": 3.9600},
                {"currency": "euro", "code": "EUR", "mid": 4.3300},
            ],
        },
    ]
