from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from allauth.account.models import EmailAddress

class Command(BaseCommand):
    help = 'Fix admin user access issues by ensuring proper flags and email verification'

    def handle(self, *args, **options):
        # Get all superusers
        superusers = User.objects.filter(is_superuser=True)
        
        if not superusers.exists():
            self.stdout.write(self.style.ERROR('No superusers found in the system!'))
            return

        for user in superusers:
            self.stdout.write(f"\nChecking admin user: {user.username}")
            
            # Check and fix is_staff flag
            if not user.is_staff:
                user.is_staff = True
                self.stdout.write(self.style.WARNING(f"Fixed: Added is_staff=True for {user.username}"))
            
            # Check and fix is_active flag
            if not user.is_active:
                user.is_active = True
                self.stdout.write(self.style.WARNING(f"Fixed: Set is_active=True for {user.username}"))
            
            # Check email verification
            email_address = EmailAddress.objects.filter(user=user, primary=True).first()
            if email_address and not email_address.verified:
                email_address.verified = True
                email_address.save()
                self.stdout.write(self.style.WARNING(f"Fixed: Marked email as verified for {user.username}"))
            
            # Save any changes
            user.save()
            
            self.stdout.write(self.style.SUCCESS(f"Admin user {user.username} is now properly configured:"))
            self.stdout.write(f"- is_superuser: {user.is_superuser}")
            self.stdout.write(f"- is_staff: {user.is_staff}")
            self.stdout.write(f"- is_active: {user.is_active}")
            self.stdout.write(f"- Email verified: {email_address.verified if email_address else 'No email found'}") 