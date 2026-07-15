import uuid

from django.conf import settings
from django.db import models
from django.utils import timezone


class Venue(models.Model):
    """Registered venues for NHS COVID-19 app style check-in."""

    class VenueType(models.TextChoices):
        HOSPITALITY = "hospitality", "Hospitality"
        RETAIL = "retail", "Retail"
        LEISURE = "leisure", "Leisure"
        EDUCATION = "education", "Education"
        WORKPLACE = "workplace", "Workplace"
        OTHER = "other", "Other"

    name = models.CharField(max_length=200)
    venue_type = models.CharField(max_length=20, choices=VenueType.choices)
    address = models.TextField()
    postcode = models.CharField(max_length=10)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="owned_venues",
    )
    qr_code_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class VenueCheckIn(models.Model):
    """User check-in at a venue via QR code."""

    venue = models.ForeignKey(Venue, on_delete=models.CASCADE, related_name="check_ins")
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="venue_check_ins",
    )
    checked_in_at = models.DateTimeField(default=timezone.now)
    checked_out_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-checked_in_at"]
        verbose_name = "venue check-in"

    def __str__(self) -> str:
        return f"{self.user.username} @ {self.venue.name}"
