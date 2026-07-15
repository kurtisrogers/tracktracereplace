from django import forms

from .models import TestBooking, TestSite


class TestBookingForm(forms.ModelForm):
    class Meta:
        model = TestBooking
        fields = ("test_site", "test_type", "scheduled_at")
        widgets = {
            "scheduled_at": forms.DateTimeInput(attrs={"type": "datetime-local"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["test_site"].queryset = TestSite.objects.filter(is_active=True)
