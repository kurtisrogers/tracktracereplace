"""Signal handlers for Test and Trace automation."""

from django.db.models.signals import post_save
from django.dispatch import receiver

from testing_app.models import TestResult
from tracing.services import open_trace_case, process_venue_exposures


@receiver(post_save, sender=TestResult)
def handle_positive_test(sender, instance: TestResult, created: bool, **kwargs):
    if created and instance.triggers_tracing:
        case = open_trace_case(instance)
        process_venue_exposures(case)
