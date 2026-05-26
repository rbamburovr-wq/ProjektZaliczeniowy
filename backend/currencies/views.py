from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

from django.db.models import Avg, Max, Min, Count
from django.db.models.functions import TruncDay, TruncMonth, TruncQuarter, TruncYear
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import ExchangeRate
from .nbp_client import NBPClient, NBPClientError
from .serializers import (
    CurrencySerializer,
    ExchangeRateSerializer,
    FetchRequestSerializer,
    GroupedRateSerializer,
)


PERIOD_TRUNCATORS = {
    "year": TruncYear,
    "quarter": TruncQuarter,
    "month": TruncMonth,
    "day": TruncDay,
}


@api_view(["GET"])
def list_currencies(request):
    """GET /api/currencies/ — distinct list of currencies stored locally."""
    qs = (
        ExchangeRate.objects.values("code", "name")
        .distinct()
        .order_by("code")
    )
    serializer = CurrencySerializer(list(qs), many=True)
    return Response(serializer.data)


@api_view(["GET"])
def rates_for_date(request, target_date: str):
    """GET /api/currencies/<date>/ — all stored rates for one date."""
    try:
        parsed = date.fromisoformat(target_date)
    except ValueError:
        return Response(
            {"detail": "Invalid date format. Expected YYYY-MM-DD."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    qs = ExchangeRate.objects.filter(effective_date=parsed).order_by("code")
    return Response(ExchangeRateSerializer(qs, many=True).data)


@api_view(["POST"])
def fetch_currencies(request):
    """POST /api/currencies/fetch/ — fetch from NBP and persist locally."""
    serializer = FetchRequestSerializer(data=request.data or {})
    serializer.is_valid(raise_exception=True)
    start = serializer.validated_data.get("start_date")
    end = serializer.validated_data.get("end_date") or date.today()
    if not start:
        start = end - timedelta(days=30)

    client = NBPClient()
    try:
        rates = client.fetch_range(start, end)
    except NBPClientError as exc:
        return Response(
            {"detail": str(exc)},
            status=status.HTTP_502_BAD_GATEWAY,
        )

    created = 0
    for r in rates:
        _, was_created = ExchangeRate.objects.update_or_create(
            code=r.code,
            effective_date=r.effective_date,
            table=r.table,
            defaults={"name": r.name, "rate": Decimal(str(r.rate))},
        )
        if was_created:
            created += 1

    return Response(
        {
            "fetched": len(rates),
            "created": created,
            "updated": len(rates) - created,
            "start_date": start.isoformat(),
            "end_date": end.isoformat(),
        },
        status=status.HTTP_201_CREATED,
    )


@api_view(["GET"])
def grouped_rates(request):
    """GET /api/currencies/grouped/?period=year|quarter|month|day&code=USD."""
    period = (request.query_params.get("period") or "month").lower()
    if period not in PERIOD_TRUNCATORS:
        return Response(
            {"detail": f"period must be one of {sorted(PERIOD_TRUNCATORS)}."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    truncator = PERIOD_TRUNCATORS[period]
    qs = ExchangeRate.objects.all()

    code = request.query_params.get("code")
    if code:
        qs = qs.filter(code=code.upper())

    aggregated = (
        qs.annotate(bucket=truncator("effective_date"))
        .values("bucket", "code", "name")
        .annotate(
            average_rate=Avg("rate"),
            min_rate=Min("rate"),
            max_rate=Max("rate"),
            samples=Count("id"),
        )
        .order_by("bucket", "code")
    )

    rows = [
        {
            "code": row["code"],
            "name": row["name"],
            "period": _format_period(row["bucket"], period),
            "average_rate": row["average_rate"],
            "min_rate": row["min_rate"],
            "max_rate": row["max_rate"],
            "samples": row["samples"],
        }
        for row in aggregated
    ]
    return Response(GroupedRateSerializer(rows, many=True).data)


def _format_period(bucket, period: str) -> str:
    if bucket is None:
        return ""
    if period == "year":
        return f"{bucket.year}"
    if period == "quarter":
        quarter = (bucket.month - 1) // 3 + 1
        return f"{bucket.year}-Q{quarter}"
    if period == "month":
        return f"{bucket.year}-{bucket.month:02d}"
    return bucket.isoformat()
