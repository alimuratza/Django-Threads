from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from allauth.account.models import EmailAddress

class Command(BaseCommand):
    help = 'Fix admin user email verification'

    def handle(self, *args, **options):
        # Get the admin user
        admin_user = User.objects.filter(is_superuser=True).first()
        
        if not admin_user:
            self.stdout.write(self.style.ERROR('No admin user found!'))
            return
            
        if not admin_user.email:
            self.stdout.write(self.style.ERROR(f'Admin user {admin_user.username} has no email set!'))
            return
            
        # Create or update email verification
        email_address, created = EmailAddress.objects.get_or_create(
            user=admin_user,
            email=admin_user.email,
            defaults={'primary': True, 'verified': True}
        )
        
        if created:
            self.stdout.write(self.style.SUCCESS(f'Created email verification record for {admin_user.username}'))
        else:
            email_address.verified = True
            email_address.save()
            self.stdout.write(self.style.SUCCESS(f'Updated email verification record for {admin_user.username}'))
            
        self.stdout.write(f'Email: {admin_user.email}')
        self.stdout.write(f'Verified: {email_address.verified}') 