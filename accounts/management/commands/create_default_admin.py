from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

User = get_user_model()

ADMIN_EMAIL = "admin@techquadra.com"
ADMIN_PASSWORD = "admin123"
ADMIN_NAME = "Admin"


class Command(BaseCommand):
    help = "Create a default superuser admin if one does not exist"

    def handle(self, *args, **kwargs):
        if User.objects.filter(email=ADMIN_EMAIL).exists():
            self.stdout.write(self.style.WARNING(f"Admin '{ADMIN_EMAIL}' already exists."))
            return

        User.objects.create_superuser(
            email=ADMIN_EMAIL,
            password=ADMIN_PASSWORD,
            name=ADMIN_NAME,
            mobile="",
        )
        self.stdout.write(self.style.SUCCESS(
            f"Default admin created — Email: {ADMIN_EMAIL} | Password: {ADMIN_PASSWORD}"
        ))
