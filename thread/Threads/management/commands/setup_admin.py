from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from allauth.account.models import EmailAddress

class Command(BaseCommand):
    help = 'Set up admin user with email and verification'

    def add_arguments(self, parser):
        parser.add_argument('--email', type=str, help='Email address for admin user')

    def handle(self, *args, **options):
        # Get the admin user
        admin_user = User.objects.filter(is_superuser=True).first()
        
        if not admin_user:
            self.stdout.write(self.style.ERROR('No admin user found!'))
            return
            
        # Get email from arguments or use default
        email = options.get('email') or f'{admin_user.username}@example.com'
        
        # Update admin user's email
        admin_user.email = email
        admin_user.save()
        self.stdout.write(self.style.SUCCESS(f'Set email for {admin_user.username} to {email}'))
        
        # Create email verification record
        email_address, created = EmailAddress.objects.get_or_create(
            user=admin_user,
            email=email,
            defaults={'primary': True, 'verified': True}
        )
        
        if created:
            self.stdout.write(self.style.SUCCESS(f'Created email verification record'))
        else:
            email_address.verified = True
            email_address.save()
            self.stdout.write(self.style.SUCCESS(f'Updated email verification record'))
            
        self.stdout.write(self.style.SUCCESS('\nAdmin user is now properly configured:'))
        self.stdout.write(f'Username: {admin_user.username}')
        self.stdout.write(f'Email: {admin_user.email}')
        self.stdout.write(f'is_superuser: {admin_user.is_superuser}')
        self.stdout.write(f'is_staff: {admin_user.is_staff}')
        self.stdout.write(f'is_active: {admin_user.is_active}')
        self.stdout.write(f'Email verified: {email_address.verified}') 