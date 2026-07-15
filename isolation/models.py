from decimal import Decimal

from django.conf import settings
from django.db import models
from django.utils import timezone


class IsolationPeriod(models.Model):
    """Self-isolation period tracking."""

    class Reason(models.TextChoices):
        POSITIVE_TEST = "positive_test", "Positive test"
        CLOSE_CONTACT = "close_contact", "Close contact"
        INTERNATIONAL_TRAVEL = "international_travel", "International travel"
        SYMPTOMS = "symptoms", "Symptoms"

    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        COMPLETED = "completed", "Completed"
        BREACHED = "breached", "Breached"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="isolation_periods",
    )
    reason = models.CharField(max_length=30, choices=Reason.choices)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)
    start_date = models.DateField(default=timezone.localdate)
    end_date = models.DateField()
    trace_case = models.ForeignKey(
        "tracing.ContactTraceCase",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="isolation_periods",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-start_date"]

    def __str__(self) -> str:
        return f"{self.user.username}: {self.start_date} – {self.end_date}"

    @property
    def days_remaining(self) -> int:
        remaining = (self.end_date - timezone.localdate()).days
        return max(0, remaining)

    def complete_if_expired(self) -> bool:
        if self.status == self.Status.ACTIVE and timezone.localdate() > self.end_date:
            self.status = self.Status.COMPLETED
            self.save(update_fields=["status"])
            return True
        return False


class IsolationSupportPayment(models.Model):
    """Test and Trace Support Payment (£500) applications."""

    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        SUBMITTED = "submitted", "Submitted"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"
        PAID = "paid", "Paid"

    AMOUNT_GBP = Decimal("500.00")

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="support_payments",
    )
    isolation_period = models.OneToOneField(
        IsolationPeriod,
        on_delete=models.CASCADE,
        related_name="support_payment",
    )
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)
    amount = models.DecimalField(max_digits=8, decimal_places=2, default=AMOUNT_GBP)
    bank_sort_code = models.CharField(max_length=8, blank=True)
    bank_account_last_four = models.CharField(max_length=4, blank=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    paid_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-submitted_at"]

    def __str__(self) -> str:
        return f"Payment for {self.user.username} ({self.get_status_display()})"
