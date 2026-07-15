from django import forms

from .models import CloseContact


class CloseContactForm(forms.ModelForm):
    class Meta:
        model = CloseContact
        fields = ("name", "phone", "email", "contact_type", "last_contact_date")
        widgets = {
            "last_contact_date": forms.DateInput(attrs={"type": "date"}),
        }
