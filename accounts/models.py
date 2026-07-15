from django.conf import settings
from django.db import models


class UserProfile(models.Model):
    """Extended profile for Test and Trace participants."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    nhs_number = models.CharField(max_length=10, blank=True)
    phone = models.CharField(max_length=20)
    postcode = models.CharField(max_length=10)
    date_of_birth = models.DateField(null=True, blank=True)
    is_tracer = models.BooleanField(default=False)
    is_public_health_official = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["user__last_name", "user__first_name"]

    def __str__(self) -> str:
        return f"{self.user.get_full_name() or self.user.username}"
