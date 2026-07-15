from rest_framework import serializers, viewsets

from .models import TestBooking, TestResult


class TestBookingSerializer(serializers.ModelSerializer):
    class Meta:
        model = TestBooking
        fields = "__all__"
        read_only_fields = ("user", "booking_reference", "created_at")


class TestResultSerializer(serializers.ModelSerializer):
    class Meta:
        model = TestResult
        fields = "__all__"
        read_only_fields = ("user", "triggers_tracing", "reported_at")


class TestBookingViewSet(viewsets.ModelViewSet):
    serializer_class = TestBookingSerializer

    def get_queryset(self):
        return TestBooking.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        from tracing.services import generate_reference

        ref = generate_reference("TB")
        while TestBooking.objects.filter(booking_reference=ref).exists():
            ref = generate_reference("TB")
        serializer.save(user=self.request.user, booking_reference=ref)


class TestResultViewSet(viewsets.ModelViewSet):
    serializer_class = TestResultSerializer

    def get_queryset(self):
        return TestResult.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
