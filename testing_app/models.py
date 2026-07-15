from django.conf import settings
from django.db import models
from django.utils import timezone


class TestSite(models.Model):
    """Physical or mobile testing locations."""

    class SiteType(models.TextChoices):
        DRIVE_THROUGH = "drive_through", "Drive-through"
        WALK_IN = "walk_in", "Walk-in"
        MOBILE = "mobile", "Mobile unit"
        HOME_KIT = "home_kit", "Home test kit"

    name = models.CharField(max_length=200)
    site_type = models.CharField(max_length=20, choices=SiteType.choices)
    address = models.TextField()
    postcode = models.CharField(max_length=10)
    capacity_per_day = models.PositiveIntegerField(default=500)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class TestBooking(models.Model):
    """Booked COVID-19 tests."""

    class TestType(models.TextChoices):
        PCR = "pcr", "PCR"
        LFT = "lft", "Lateral Flow"
        HOME_PCR = "home_pcr", "Home PCR kit"

    class Status(models.TextChoices):
        BOOKED = "booked", "Booked"
        ATTENDED = "attended", "Attended"
        CANCELLED = "cancelled", "Cancelled"
        NO_SHOW = "no_show", "No show"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="test_bookings",
    )
    test_site = models.ForeignKey(
        TestSite,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="bookings",
    )
    test_type = models.CharField(max_length=20, choices=TestType.choices)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.BOOKED)
    booking_reference = models.CharField(max_length=12, unique=True)
    scheduled_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-scheduled_at"]

    def __str__(self) -> str:
        return f"{self.booking_reference} ({self.get_test_type_display()})"


class TestResult(models.Model):
    """Laboratory or self-reported test outcomes."""

    class Result(models.TextChoices):
        POSITIVE = "positive", "Positive"
        NEGATIVE = "negative", "Negative"
        VOID = "void", "Void"
        INCONCLUSIVE = "inconclusive", "Inconclusive"

    booking = models.OneToOneField(
        TestBooking,
        on_delete=models.CASCADE,
        related_name="result",
        null=True,
        blank=True,
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="test_results",
    )
    result = models.CharField(max_length=20, choices=Result.choices)
    reported_at = models.DateTimeField(default=timezone.now)
    lab_reference = models.CharField(max_length=20, blank=True)
    triggers_tracing = models.BooleanField(default=False)

    class Meta:
        ordering = ["-reported_at"]

    def __str__(self) -> str:
        return f"{self.user.username}: {self.get_result_display()}"

    def save(self, *args, **kwargs):
        self.triggers_tracing = self.result == self.Result.POSITIVE
        super().save(*args, **kwargs)
