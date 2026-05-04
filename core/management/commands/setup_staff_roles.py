import os

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand
from django.db import transaction


ROLE_PERMISSIONS = {
    "Owner Admin": ["add", "change", "delete", "view"],
    "Manager": ["add", "change", "view"],
    "Sales Quotes": ["add", "change", "view"],
    "Designer": ["view"],
    "View Only": ["view"],
}

APP_LABELS = ["company", "clients", "documents"]


class Command(BaseCommand):
    help = "Create staff role groups and an optional first staff admin from env vars."

    @transaction.atomic
    def handle(self, *args, **options):
        for role_name, actions in ROLE_PERMISSIONS.items():
            group, _ = Group.objects.get_or_create(name=role_name)
            permissions = Permission.objects.filter(
                content_type__app_label__in=APP_LABELS,
                codename__regex=rf"^({'|'.join(actions)})_",
            )
            group.permissions.set(permissions)
            self.stdout.write(self.style.SUCCESS(f"Role ready: {role_name}"))

        username = os.getenv("DJANGO_ADMIN_USERNAME", "").strip()
        password = os.getenv("DJANGO_ADMIN_PASSWORD", "").strip()
        email = os.getenv("DJANGO_ADMIN_EMAIL", "admin@streetunion.co.za").strip()

        if not username or not password:
            self.stdout.write(
                self.style.WARNING(
                    "No admin created. Set DJANGO_ADMIN_USERNAME and "
                    "DJANGO_ADMIN_PASSWORD on Render to auto-create one."
                )
            )
            return

        User = get_user_model()
        user, created = User.objects.get_or_create(
            username=username,
            defaults={"email": email, "is_staff": True, "is_superuser": True},
        )
        if created:
            user.set_password(password)
            user.save()
            self.stdout.write(self.style.SUCCESS("First staff admin created from env vars."))
        else:
            changed = False
            if not user.is_staff:
                user.is_staff = True
                changed = True
            if not user.is_superuser:
                user.is_superuser = True
                changed = True
            if email and user.email != email:
                user.email = email
                changed = True
            reset_password = os.getenv("DJANGO_ADMIN_RESET_PASSWORD", "False").lower() == "true"
            if reset_password:
                user.set_password(password)
                changed = True
            if changed:
                user.save()
            self.stdout.write(self.style.SUCCESS("First staff admin already exists."))

        owner_group = Group.objects.get(name="Owner Admin")
        user.groups.add(owner_group)
