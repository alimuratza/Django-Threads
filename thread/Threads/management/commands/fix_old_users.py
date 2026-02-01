from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from allauth.account.models import EmailAddress
from allauth.account.utils import send_email_confirmation

class Command(BaseCommand):
    help = 'Fix old users: create EmailAddress records and send verification emails if needed.'

    def handle(self, *args, **options):
        for user in User.objects.all():
            if user.is_superuser or user.is_staff:
                continue
            email = user.email
            if not email:
                continue
            emailaddress, created = EmailAddress.objects.get_or_create(
                user=user,
                email=email,
                defaults={'primary': True, 'verified': False}
            )
            if not emailaddress.verified:
                user.is_active = False
                user.save()
                emailaddress.send_confirmation()
                self.stdout.write(self.style.SUCCESS(f"Sent verification to {user.username} ({email})"))
            else:
                self.stdout.write(f"Already verified: {user.username} ({email})")
