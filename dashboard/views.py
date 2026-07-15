from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.shortcuts import redirect, render

from isolation.models import IsolationPeriod
from notifications.models import ExposureNotification
from testing_app.models import TestBooking, TestResult
from tracing.models import ContactTraceCase


@login_required
def home(request):
    unread = ExposureNotification.objects.filter(user=request.user, is_read=False).count()
    active_isolation = IsolationPeriod.objects.filter(
        user=request.user,
        status=IsolationPeriod.Status.ACTIVE,
    ).first()
    recent_bookings = TestBooking.objects.filter(user=request.user)[:3]
    return render(
        request,
        "dashboard/home.html",
        {
            "unread_notifications": unread,
            "active_isolation": active_isolation,
            "recent_bookings": recent_bookings,
        },
    )


@login_required
def notifications(request):
    items = ExposureNotification.objects.filter(user=request.user)
    if request.method == "POST":
        notification_id = request.POST.get("mark_read")
        if notification_id:
            items.filter(pk=notification_id).update(is_read=True)
            return redirect("dashboard:notifications")
    return render(request, "dashboard/notifications.html", {"notifications": items})


@login_required
def analytics(request):
    if not (hasattr(request.user, "profile") and request.user.profile.is_public_health_official):
        return redirect("dashboard:home")

    stats = {
        "total_tests": TestResult.objects.count(),
        "positive_tests": TestResult.objects.filter(result=TestResult.Result.POSITIVE).count(),
        "open_cases": ContactTraceCase.objects.exclude(
            status=ContactTraceCase.Status.CLOSED
        ).count(),
        "active_isolations": IsolationPeriod.objects.filter(
            status=IsolationPeriod.Status.ACTIVE
        ).count(),
        "tests_by_type": list(
            TestBooking.objects.values("test_type").annotate(count=Count("id")).order_by("-count")
        ),
        "results_breakdown": list(
            TestResult.objects.values("result").annotate(count=Count("id")).order_by("-count")
        ),
    }
    return render(request, "dashboard/analytics.html", {"stats": stats})
