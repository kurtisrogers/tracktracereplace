from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from tracing.services import generate_reference

from .forms import TestBookingForm
from .models import TestBooking, TestResult


@login_required
def book_test(request):
    if request.method == "POST":
        form = TestBookingForm(request.POST)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.user = request.user
            booking.booking_reference = generate_reference("TB")
            while TestBooking.objects.filter(booking_reference=booking.booking_reference).exists():
                booking.booking_reference = generate_reference("TB")
            booking.save()
            return redirect("testing:booking_detail", pk=booking.pk)
    else:
        form = TestBookingForm()
    return render(request, "testing/book_test.html", {"form": form})


@login_required
def booking_list(request):
    bookings = TestBooking.objects.filter(user=request.user)
    return render(request, "testing/booking_list.html", {"bookings": bookings})


@login_required
def booking_detail(request, pk):
    booking = get_object_or_404(TestBooking, pk=pk, user=request.user)
    return render(request, "testing/booking_detail.html", {"booking": booking})


@login_required
def report_result(request, pk):
    booking = get_object_or_404(TestBooking, pk=pk, user=request.user)
    if request.method == "POST":
        result_value = request.POST.get("result")
        if result_value in TestResult.Result.values:
            TestResult.objects.create(
                booking=booking,
                user=request.user,
                result=result_value,
                reported_at=timezone.now(),
            )
            booking.status = TestBooking.Status.ATTENDED
            booking.save(update_fields=["status"])
            return redirect("testing:result_list")
    return render(request, "testing/report_result.html", {"booking": booking})


@login_required
def result_list(request):
    results = TestResult.objects.filter(user=request.user)
    return render(request, "testing/result_list.html", {"results": results})
