from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from tracing.services import notify_close_contact

from .forms import CloseContactForm
from .models import CloseContact, ContactTraceCase


def is_tracer(user):
    return user.is_authenticated and hasattr(user, "profile") and user.profile.is_tracer


@login_required
def my_cases(request):
    cases = ContactTraceCase.objects.filter(index_case=request.user)
    exposures = request.user.contact_exposures.all()
    return render(
        request,
        "tracing/my_cases.html",
        {"cases": cases, "exposures": exposures},
    )


@login_required
def case_detail(request, pk):
    case = get_object_or_404(ContactTraceCase, pk=pk, index_case=request.user)
    contacts = case.close_contacts.all()
    return render(request, "tracing/case_detail.html", {"case": case, "contacts": contacts})


@login_required
def add_contact(request, case_pk):
    case = get_object_or_404(ContactTraceCase, pk=case_pk, index_case=request.user)
    if request.method == "POST":
        form = CloseContactForm(request.POST)
        if form.is_valid():
            contact = form.save(commit=False)
            contact.trace_case = case
            contact.save()
            case.status = ContactTraceCase.Status.IN_PROGRESS
            case.save(update_fields=["status"])
            return redirect("tracing:case_detail", pk=case.pk)
    else:
        form = CloseContactForm()
    return render(request, "tracing/add_contact.html", {"form": form, "case": case})


@login_required
@user_passes_test(is_tracer)
def tracer_dashboard(request):
    cases = ContactTraceCase.objects.exclude(status=ContactTraceCase.Status.CLOSED)
    return render(request, "tracing/tracer_dashboard.html", {"cases": cases})


@login_required
@user_passes_test(is_tracer)
def notify_contact(request, pk):
    contact = get_object_or_404(CloseContact, pk=pk)
    notify_close_contact(contact)
    case = contact.trace_case
    pending = case.close_contacts.filter(status=CloseContact.Status.PENDING).exists()
    if not pending:
        case.status = ContactTraceCase.Status.CONTACTS_NOTIFIED
        case.save(update_fields=["status"])
    return redirect("tracing:tracer_dashboard")


@login_required
@user_passes_test(is_tracer)
def close_case(request, pk):
    case = get_object_or_404(ContactTraceCase, pk=pk)
    case.status = ContactTraceCase.Status.CLOSED
    case.closed_at = timezone.now()
    case.save(update_fields=["status", "closed_at"])
    return redirect("tracing:tracer_dashboard")
