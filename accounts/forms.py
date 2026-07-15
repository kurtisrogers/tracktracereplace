from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import UserProfile


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    phone = forms.CharField(max_length=20)
    postcode = forms.CharField(max_length=10)
    nhs_number = forms.CharField(max_length=10, required=False)

    class Meta:
        model = User
        fields = ("username", "email", "first_name", "last_name", "password1", "password2")

    def save(self, commit=True):
        user = super().save(commit=commit)
        if commit:
            UserProfile.objects.create(
                user=user,
                phone=self.cleaned_data["phone"],
                postcode=self.cleaned_data["postcode"],
                nhs_number=self.cleaned_data.get("nhs_number", ""),
            )
        return user
