from django import forms

from .models import IsolationSupportPayment


class SupportPaymentForm(forms.ModelForm):
    class Meta:
        model = IsolationSupportPayment
        fields = ("bank_sort_code", "bank_account_last_four")
