from rest_framework import serializers, viewsets

from .models import Venue, VenueCheckIn


class VenueSerializer(serializers.ModelSerializer):
    class Meta:
        model = Venue
        fields = "__all__"
        read_only_fields = ("owner", "qr_code_id", "created_at")


class VenueCheckInSerializer(serializers.ModelSerializer):
    class Meta:
        model = VenueCheckIn
        fields = "__all__"
        read_only_fields = ("user", "checked_in_at")


class VenueViewSet(viewsets.ModelViewSet):
    serializer_class = VenueSerializer

    def get_queryset(self):
        return Venue.objects.filter(is_active=True)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class VenueCheckInViewSet(viewsets.ModelViewSet):
    serializer_class = VenueCheckInSerializer

    def get_queryset(self):
        return VenueCheckIn.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
