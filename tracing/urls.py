from django.urls import path

from . import views

app_name = "tracing"

urlpatterns = [
    path("my-cases/", views.my_cases, name="my_cases"),
    path("cases/<int:pk>/", views.case_detail, name="case_detail"),
    path("cases/<int:case_pk>/add-contact/", views.add_contact, name="add_contact"),
    path("tracer/", views.tracer_dashboard, name="tracer_dashboard"),
    path("contacts/<int:pk>/notify/", views.notify_contact, name="notify_contact"),
    path("cases/<int:pk>/close/", views.close_case, name="close_case"),
]
