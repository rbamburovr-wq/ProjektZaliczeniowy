from django.urls import path

from . import views


urlpatterns = [
    path("currencies/", views.list_currencies, name="list-currencies"),
    path("currencies/fetch/", views.fetch_currencies, name="fetch-currencies"),
    path("currencies/grouped/", views.grouped_rates, name="grouped-rates"),
    path("currencies/<str:target_date>/", views.rates_for_date, name="rates-for-date"),
]
