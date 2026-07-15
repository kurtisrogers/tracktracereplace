from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("dashboard.urls")),
    path("accounts/", include("accounts.urls")),
    path("testing/", include("testing_app.urls")),
    path("tracing/", include("tracing.urls")),
    path("venues/", include("venues.urls")),
    path("isolation/", include("isolation.urls")),
    path("api/", include("tracktrace.api_urls")),
]
