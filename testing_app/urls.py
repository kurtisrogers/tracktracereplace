from django.urls import path

from . import views

app_name = "testing"

urlpatterns = [
    path("book/", views.book_test, name="book_test"),
    path("bookings/", views.booking_list, name="booking_list"),
    path("bookings/<int:pk>/", views.booking_detail, name="booking_detail"),
    path("bookings/<int:pk>/result/", views.report_result, name="report_result"),
    path("results/", views.result_list, name="result_list"),
]
