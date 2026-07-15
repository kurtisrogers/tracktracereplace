"""Business logic for UK Test and Trace workflows."""

import random
import string
from datetime import timedelta

from django.conf import settings
from django.contrib.auth import get_user_model
from django.utils import timezone

from isolation.models import IsolationPeriod
from notifications.models import ExposureNotification
from tracing.models import CloseContact, ContactTraceCase

User = get_user_model()


def generate_reference(prefix: str, length: int = 8) -> str:
    suffix = "".join(random.choices(string.ascii_uppercase + string.digits, k=length))
    return f"{prefix}{suffix}"


def open_trace_case(test_result) -> ContactTraceCase:
    """Open a contact tracing case for a positive test result."""
    case_reference = generate_reference("TT")
    while ContactTraceCase.objects.filter(case_reference=case_reference).exists():
        case_reference = generate_reference("TT")

    case = ContactTraceCase.objects.create(
        index_case=test_result.user,
        test_result=test_result,
        case_reference=case_reference,
        status=ContactTraceCase.Status.OPEN,
    )

    start_isolation_for_positive(test_result.user, case)
    notify_user(
        test_result.user,
        ExposureNotification.NotificationType.POSITIVE_RESULT,
        "Positive test result",
        "You must self-isolate immediately. Contact tracing has been initiated.",
        trace_case=case,
    )
    return case


def start_isolation_for_positive(user, trace_case: ContactTraceCase) -> IsolationPeriod:
    end_date = timezone.localdate() + timedelta(days=settings.ISOLATION_DAYS_POSITIVE)
    return IsolationPeriod.objects.create(
        user=user,
        reason=IsolationPeriod.Reason.POSITIVE_TEST,
        start_date=timezone.localdate(),
        end_date=end_date,
        trace_case=trace_case,
    )


def start_isolation_for_contact(
    user, trace_case: ContactTraceCase | None = None
) -> IsolationPeriod:
    end_date = timezone.localdate() + timedelta(days=settings.ISOLATION_DAYS_CONTACT)
    return IsolationPeriod.objects.create(
        user=user,
        reason=IsolationPeriod.Reason.CLOSE_CONTACT,
        start_date=timezone.localdate(),
        end_date=end_date,
        trace_case=trace_case,
    )


def notify_close_contact(close_contact: CloseContact) -> ExposureNotification:
    """Notify a close contact and start isolation if they have an account."""
    close_contact.mark_notified()

    if close_contact.contact_user:
        start_isolation_for_contact(close_contact.contact_user, close_contact.trace_case)
        isolate_until = timezone.localdate() + timedelta(days=settings.ISOLATION_DAYS_CONTACT)
        return notify_user(
            close_contact.contact_user,
            ExposureNotification.NotificationType.CLOSE_CONTACT,
            "Close contact alert",
            (
                "You have been identified as a close contact of someone who tested "
                f"positive for COVID-19. You must self-isolate until {isolate_until:%d %B %Y}."
            ),
            trace_case=close_contact.trace_case,
        )

    return ExposureNotification.objects.create(
        user=close_contact.trace_case.index_case,
        notification_type=ExposureNotification.NotificationType.CLOSE_CONTACT,
        title="Contact notification sent",
        message=f"Notification sent to {close_contact.name} (no app account).",
        trace_case=close_contact.trace_case,
    )


def notify_venue_exposure(check_in, trace_case: ContactTraceCase) -> ExposureNotification:
    return notify_user(
        check_in.user,
        ExposureNotification.NotificationType.VENUE_EXPOSURE,
        "Venue exposure alert",
        (
            f"You visited {check_in.venue.name} around the same time as someone "
            "who later tested positive. Please book a test and consider self-isolating."
        ),
        trace_case=trace_case,
        venue_check_in=check_in,
    )


def notify_user(
    user,
    notification_type: str,
    title: str,
    message: str,
    trace_case: ContactTraceCase | None = None,
    venue_check_in=None,
) -> ExposureNotification:
    return ExposureNotification.objects.create(
        user=user,
        notification_type=notification_type,
        title=title,
        message=message,
        trace_case=trace_case,
        venue_check_in=venue_check_in,
    )


def process_venue_exposures(trace_case: ContactTraceCase) -> list[ExposureNotification]:
    """Notify venue check-ins overlapping the infectious period."""
    from venues.models import VenueCheckIn

    index_date = trace_case.test_result.reported_at.date()
    window_start = index_date - timedelta(days=settings.CONTACT_WINDOW_DAYS)
    window_end = index_date + timedelta(days=settings.CONTACT_WINDOW_DAYS)

    overlapping = VenueCheckIn.objects.filter(
        checked_in_at__date__gte=window_start,
        checked_in_at__date__lte=window_end,
    ).exclude(user=trace_case.index_case)

    notifications = []
    for check_in in overlapping:
        notification = notify_venue_exposure(check_in, trace_case)
        if check_in.user:
            start_isolation_for_contact(check_in.user, trace_case)
        notifications.append(notification)
    return notifications
