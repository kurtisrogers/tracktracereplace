import io

import qrcode
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render

from .forms import VenueForm
from .models import Venue, VenueCheckIn


@login_required
def venue_list(request):
    venues = Venue.objects.filter(is_active=True)
    my_check_ins = VenueCheckIn.objects.filter(user=request.user)[:10]
    return render(
        request,
        "venues/venue_list.html",
        {"venues": venues, "my_check_ins": my_check_ins},
    )


@login_required
def register_venue(request):
    if request.method == "POST":
        form = VenueForm(request.POST)
        if form.is_valid():
            venue = form.save(commit=False)
            venue.owner = request.user
            venue.save()
            return redirect("venues:venue_detail", pk=venue.pk)
    else:
        form = VenueForm()
    return render(request, "venues/register_venue.html", {"form": form})


@login_required
def venue_detail(request, pk):
    venue = get_object_or_404(Venue, pk=pk)
    return render(request, "venues/venue_detail.html", {"venue": venue})


@login_required
def check_in(request, qr_code_id):
    venue = get_object_or_404(Venue, qr_code_id=qr_code_id, is_active=True)
    VenueCheckIn.objects.create(venue=venue, user=request.user)
    return redirect("venues:venue_list")


@login_required
def qr_code(request, pk):
    venue = get_object_or_404(Venue, pk=pk, owner=request.user)
    check_in_url = request.build_absolute_uri(f"/venues/check-in/{venue.qr_code_id}/")
    img = qrcode.make(check_in_url)
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return HttpResponse(buffer.getvalue(), content_type="image/png")
