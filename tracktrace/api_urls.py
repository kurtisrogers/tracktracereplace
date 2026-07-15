from django.urls import include, path
from rest_framework.routers import DefaultRouter

from testing_app.serializers import TestBookingViewSet, TestResultViewSet
from tracing.serializers import ContactTraceCaseViewSet
from venues.serializers import VenueCheckInViewSet, VenueViewSet

router = DefaultRouter()
router.register("bookings", TestBookingViewSet, basename="api-booking")
router.register("results", TestResultViewSet, basename="api-result")
router.register("trace-cases", ContactTraceCaseViewSet, basename="api-trace-case")
router.register("venues", VenueViewSet, basename="api-venue")
router.register("check-ins", VenueCheckInViewSet, basename="api-check-in")

urlpatterns = [
    path("", include(router.urls)),
]
