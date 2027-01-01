from django.contrib.auth.models import User
from django.core.management import call_command
from django.core.management.base import BaseCommand

from demo.data import PASSWORD, fill


class Command(BaseCommand):
    help = "Makes the database of the example and its accounts."

    def handle(self, *args, **options) -> None:
        call_command("migrate", verbosity=0)
        if not User.objects.exists():
            fill()
        self.stdout.write(f"Accounts: ada, ben and mfa@example.com. Their password: {PASSWORD}")
