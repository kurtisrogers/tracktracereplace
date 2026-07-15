from django.conf import settings
from django.db import models
from django.utils import timezone


class ContactTraceCase(models.Model):
    """Case opened when a positive test triggers contact tracing."""

    class Status(models.TextChoices):
        OPEN = "open", "Open"
        IN_PROGRESS = "in_progress", "In progress"
        CONTACTS_NOTIFIED = "contacts_notified", "Contacts notified"
        CLOSED = "closed", "Closed"

    index_case = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="trace_cases_as_index",
    )
    test_result = models.OneToOneField(
        "testing_app.TestResult",
        on_delete=models.CASCADE,
        related_name="trace_case",
    )
    assigned_tracer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_cases",
    )
    status = models.CharField(max_length=30, choices=Status.choices, default=Status.OPEN)
    case_reference = models.CharField(max_length=12, unique=True)
    symptom_onset_date = models.DateField(null=True, blank=True)
    opened_at = models.DateTimeField(auto_now_add=True)
    closed_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-opened_at"]

    def __str__(self) -> str:
        return self.case_reference


class CloseContact(models.Model):
    """Individuals identified as close contacts of an index case."""

    class ContactType(models.TextChoices):
        HOUSEHOLD = "household", "Household"
        WORKPLACE = "workplace", "Workplace"
        SOCIAL = "social", "Social"
        OTHER = "other", "Other"

    class Status(models.TextChoices):
        PENDING = "pending", "Pending notification"
        NOTIFIED = "notified", "Notified"
        ISOLATING = "isolating", "Isolating"
        COMPLETED = "completed", "Completed isolation"

    trace_case = models.ForeignKey(
        ContactTraceCase,
        on_delete=models.CASCADE,
        related_name="close_contacts",
    )
    contact_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="contact_exposures",
    )
    name = models.CharField(max_length=200)
    phone = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    contact_type = models.CharField(max_length=20, choices=ContactType.choices)
    last_contact_date = models.DateField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    notified_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-last_contact_date"]

    def __str__(self) -> str:
        return f"{self.name} ({self.trace_case.case_reference})"

    def mark_notified(self) -> None:
        self.status = self.Status.NOTIFIED
        self.notified_at = timezone.now()
        self.save(update_fields=["status", "notified_at"])
