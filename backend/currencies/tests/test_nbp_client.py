from datetime import date

import pytest
import responses

from currencies.nbp_client import NBPClient, NBPClientError


@responses.activate
def test_fetch_for_date_returns_parsed_rates(nbp_payload_two_days):
    client = NBPClient(base_url="https://api.nbp.pl/api")
    responses.get(
        "https://api.nbp.pl/api/exchangerates/tables/A/2024-01-02/?format=json",
        json=[nbp_payload_two_days[0]],
        status=200,
    )

    rates = client.fetch_for_date(date(2024, 1, 2))

    assert len(rates) == 2
    usd = next(r for r in rates if r.code == "USD")
    assert usd.rate == pytest.approx(3.9450)
    assert usd.effective_date == date(2024, 1, 2)
    assert usd.table == "A"


@responses.activate
def test_fetch_range_chunks_when_over_93_days(nbp_payload_two_days):
    client = NBPClient(base_url="https://api.nbp.pl/api")
    # NBP allows max 93 days per call; 100 days should produce 2 HTTP calls.
    start = date(2024, 1, 1)
    end = date(2024, 4, 10)

    # 93 days max per chunk → 2024-01-01..2024-04-02 then 2024-04-03..2024-04-10.
    responses.add(
        responses.GET,
        "https://api.nbp.pl/api/exchangerates/tables/A/2024-01-01/2024-04-02/?format=json",
        json=[nbp_payload_two_days[0]],
        status=200,
    )
    responses.add(
        responses.GET,
        "https://api.nbp.pl/api/exchangerates/tables/A/2024-04-03/2024-04-10/?format=json",
        json=[nbp_payload_two_days[1]],
        status=200,
    )

    rates = client.fetch_range(start, end)

    assert len(responses.calls) == 2
    assert len(rates) == 4


@responses.activate
def test_fetch_404_returns_empty_list():
    client = NBPClient(base_url="https://api.nbp.pl/api")
    responses.get(
        "https://api.nbp.pl/api/exchangerates/tables/A/2024-01-01/?format=json",
        status=404,
    )
    assert client.fetch_for_date(date(2024, 1, 1)) == []


@responses.activate
def test_fetch_500_raises_client_error():
    client = NBPClient(base_url="https://api.nbp.pl/api")
    responses.get(
        "https://api.nbp.pl/api/exchangerates/tables/A/2024-01-01/?format=json",
        status=500,
        body="boom",
    )
    with pytest.raises(NBPClientError):
        client.fetch_for_date(date(2024, 1, 1))


def test_fetch_range_validates_order():
    client = NBPClient()
    with pytest.raises(NBPClientError):
        client.fetch_range(date(2024, 2, 1), date(2024, 1, 1))
