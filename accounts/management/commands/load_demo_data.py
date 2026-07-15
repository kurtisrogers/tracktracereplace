"""Management command to load fixtures with usable passwords."""

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import BaseCommand

User = get_user_model()

DEMO_PASSWORD = "testtrace123"


class Command(BaseCommand):
    help = "Load initial fixtures and set demo user passwords"

    def handle(self, *args, **options):
        call_command("loaddata", "initial_data")
        for user in User.objects.all():
            user.set_password(DEMO_PASSWORD)
            user.save()
        self.stdout.write(self.style.SUCCESS(f"Loaded fixtures. Demo password: {DEMO_PASSWORD}"))
