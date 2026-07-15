from django.conf import settings
from django.db import models
from django.utils import timezone


class ExposureNotification(models.Model):
    """Ping-style exposure alerts sent to users."""

    class NotificationType(models.TextChoices):
        CLOSE_CONTACT = "close_contact", "Close contact"
        VENUE_EXPOSURE = "venue_exposure", "Venue exposure"
        POSITIVE_RESULT = "positive_result", "Positive result reminder"
        ISOLATION_REMINDER = "isolation_reminder", "Isolation reminder"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="exposure_notifications",
    )
    notification_type = models.CharField(max_length=30, choices=NotificationType.choices)
    title = models.CharField(max_length=200)
    message = models.TextField()
    trace_case = models.ForeignKey(
        "tracing.ContactTraceCase",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="notifications",
    )
    venue_check_in = models.ForeignKey(
        "venues.VenueCheckIn",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="notifications",
    )
    is_read = models.BooleanField(default=False)
    sent_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-sent_at"]

    def __str__(self) -> str:
        return f"{self.title} → {self.user.username}"

    def mark_read(self) -> None:
        self.is_read = True
        self.save(update_fields=["is_read"])
