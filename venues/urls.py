from django.urls import path

from . import views

app_name = "venues"

urlpatterns = [
    path("", views.venue_list, name="venue_list"),
    path("register/", views.register_venue, name="register_venue"),
    path("<int:pk>/", views.venue_detail, name="venue_detail"),
    path("check-in/<uuid:qr_code_id>/", views.check_in, name="check_in"),
    path("<int:pk>/qr/", views.qr_code, name="qr_code"),
]
