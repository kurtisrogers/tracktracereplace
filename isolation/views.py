from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import SupportPaymentForm
from .models import IsolationPeriod, IsolationSupportPayment


@login_required
def isolation_status(request):
    periods = IsolationPeriod.objects.filter(user=request.user)
    for period in periods:
        period.complete_if_expired()
    active = periods.filter(status=IsolationPeriod.Status.ACTIVE).first()
    return render(
        request,
        "isolation/isolation_status.html",
        {"periods": periods, "active_period": active},
    )


@login_required
def apply_support_payment(request, period_pk):
    period = get_object_or_404(
        IsolationPeriod,
        pk=period_pk,
        user=request.user,
        status=IsolationPeriod.Status.ACTIVE,
    )
    payment, _ = IsolationSupportPayment.objects.get_or_create(
        user=request.user,
        isolation_period=period,
    )
    if request.method == "POST":
        form = SupportPaymentForm(request.POST, instance=payment)
        if form.is_valid():
            payment = form.save(commit=False)
            payment.status = IsolationSupportPayment.Status.SUBMITTED
            payment.submitted_at = timezone.now()
            payment.save()
            return redirect("isolation:isolation_status")
    else:
        form = SupportPaymentForm(instance=payment)
    return render(
        request,
        "isolation/apply_support_payment.html",
        {"form": form, "period": period, "payment": payment},
    )
