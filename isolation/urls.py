from django.urls import path

from . import views

app_name = "isolation"

urlpatterns = [
    path("", views.isolation_status, name="isolation_status"),
    path(
        "support-payment/<int:period_pk>/",
        views.apply_support_payment,
        name="apply_support_payment",
    ),
]
