"""
Authentication views for the Threads app.
Handles login, logout, registration, 2FA, and account switching.
"""
import datetime
from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import login as auth_login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.urls import reverse
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings

from ..models import TwoFactorCode
from ..forms import CustomUserCreationForm


def _update_previous_accounts_session(request, user):
    """Update request.session['previous_accounts'] with the current user."""
    try:
        if not request.session.session_key:
            request.session.create()
        
        previous_accounts = request.session.get('previous_accounts', [])
        
        avatar_url = None
        if hasattr(user, 'profile') and user.profile.avatar:
            avatar_url = user.profile.avatar.url if hasattr(user.profile.avatar, 'url') else str(user.profile.avatar)
        
        account_info = {
            'username': user.username,
            'avatar_url': avatar_url or '/media/profile_images/default.png',
            'email': user.email,
            'last_login': timezone.now().isoformat()
        }
        
        previous_accounts = [acc for acc in previous_accounts if acc['username'] != user.username]
        previous_accounts.insert(0, account_info)
        previous_accounts = previous_accounts[:5]
        
        request.session['previous_accounts'] = previous_accounts
        request.session.modified = True
        request.session.save()
        
        return True
    except Exception as e:
        print(f"Error updating previous accounts: {str(e)}")
        return False


def login_view(request):
    """Handle user login with 2FA."""
    from allauth.account.models import EmailAddress
    
    initial = {}
    if request.method == 'GET' and request.GET.get('username'):
        initial['username'] = request.GET.get('username')
    
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            email_verified = EmailAddress.objects.filter(
                user=user, email=user.email, verified=True
            ).exists()
            
            if not email_verified:
                messages.error(request, 'You must verify your email before logging in.')
            else:
                current_session = dict(request.session)
                previous_accounts = current_session.get('previous_accounts', [])
                
                # Generate 2FA code
                code = TwoFactorCode.generate_code()
                expires = timezone.now() + datetime.timedelta(minutes=5)
                TwoFactorCode.objects.create(user=user, code=code, expires_at=expires)
                
                send_mail(
                    'Your 2FA Code',
                    f'Your code is: {code}',
                    settings.DEFAULT_FROM_EMAIL,
                    [user.email],
                    fail_silently=True,
                )
                
                request.session['2fa_user_id'] = user.id
                request.session['previous_accounts'] = previous_accounts
                request.session.modified = True
                request.session.save()
                
                return redirect('verify_2fa')
        else:
            error = "Invalid username or password."
            return render(request, 'login.html', {'form': form, 'error': error})
    else:
        form = AuthenticationForm(request, initial=initial)
    
    username_prefill = (
        form.data.get('username')
        or form.initial.get('username')
        or request.GET.get('username')
        or ''
    )
    
    previous_accounts = request.session.get('previous_accounts', [])
    
    return render(request, 'login.html', {
        'form': form,
        'title': 'Login',
        'username_prefill': username_prefill,
        'previous_accounts': previous_accounts
    })


def logout_view(request):
    """Handle user logout and update previous accounts."""
    if request.user.is_authenticated:
        current_session = dict(request.session)
        previous_accounts = current_session.get('previous_accounts', [])
        
        _update_previous_accounts_session(request, request.user)
        
        logout(request)
        
        request.session['previous_accounts'] = previous_accounts
        request.session.modified = True
        request.session.save()
        
        messages.success(request, 'You have been logged out successfully.')
    
    return redirect('login')


def register(request):
    """Handle user registration."""
    from allauth.account.models import EmailAddress
    
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_active = True
            user.save()
            email = form.cleaned_data.get('email')
            EmailAddress.objects.create(user=user, email=email, primary=True, verified=True)
            messages.success(request, 'Your account has been created! You can now log in.')
            return redirect('login')
    else:
        form = CustomUserCreationForm()
    
    return render(request, 'register.html', {'form': form, 'title': 'Register'})


def verify_2fa(request):
    """Handle 2FA verification."""
    user_id = request.session.get('2fa_user_id')
    if not user_id:
        return redirect('login')
    
    user = User.objects.get(id=user_id)
    latest_code = TwoFactorCode.objects.filter(
        user=user, is_used=False
    ).order_by('-created_at').first()
    
    error = None
    resent = False
    
    if request.method == 'POST':
        if 'resend' in request.POST:
            code = TwoFactorCode.generate_code()
            expires = timezone.now() + datetime.timedelta(minutes=5)
            TwoFactorCode.objects.create(user=user, code=code, expires_at=expires)
            send_mail(
                'Your 2FA Code (Resent)',
                f'Your new code is: {code}',
                settings.DEFAULT_FROM_EMAIL,
                [user.email],
                fail_silently=True,
            )
            resent = True
            latest_code = TwoFactorCode.objects.filter(
                user=user, is_used=False
            ).order_by('-created_at').first()
        else:
            code = request.POST.get('code')
            if latest_code and not latest_code.is_expired() and code == latest_code.code:
                latest_code.is_used = True
                latest_code.save()
                auth_login(request, user, backend='django.contrib.auth.backends.ModelBackend')
                
                if '2fa_user_id' in request.session:
                    del request.session['2fa_user_id']
                
                is_account_switch = request.session.get('switch_account', False)
                if is_account_switch:
                    if 'switch_account' in request.session:
                        del request.session['switch_account']
                    messages.success(request, f'Successfully switched to {user.username}')
                    url = reverse('login_success')
                    return redirect(f'{url}?redirect=profile&username={user.username}')
                else:
                    return redirect('login_success')
            else:
                error = 'Invalid or expired code.'
    
    return render(request, 'verify_2fa.html', {'error': error, 'user': user, 'resent': resent})


def login_success_view(request):
    """Show welcome animation after successful login."""
    if not request.user.is_authenticated:
        return redirect('login')
    
    redirect_url = request.GET.get('redirect', 'index')
    
    return render(request, 'login_success.html', {
        'redirect_url': redirect_url,
        'user': request.user
    })


def switch_account(request):
    """Handle account switching."""
    username = request.GET.get('username')
    
    if username:
        if request.user.is_authenticated and request.user.username == username:
            return redirect('profile', username=username)
        
        try:
            user_to_switch = User.objects.get(username=username)
            current_previous_accounts = request.session.get('previous_accounts', [])
            
            if request.user.is_authenticated:
                _update_previous_accounts_session(request, request.user)
                updated_previous_accounts = request.session.get('previous_accounts', current_previous_accounts)
                temp_previous_accounts = updated_previous_accounts.copy()
                logout(request)
                request.session['previous_accounts'] = temp_previous_accounts
                request.session.modified = True
                request.session.save()
            
            code = TwoFactorCode.generate_code()
            expires = timezone.now() + datetime.timedelta(minutes=5)
            TwoFactorCode.objects.create(user=user_to_switch, code=code, expires_at=expires)
            
            send_mail(
                f'2FA Code for {user_to_switch.username}',
                f'Your 2FA code for account switching is: {code}',
                settings.DEFAULT_FROM_EMAIL,
                [user_to_switch.email],
                fail_silently=True,
            )
            
            request.session['2fa_user_id'] = user_to_switch.id
            request.session['switch_account'] = True
            request.session.modified = True
            
            messages.info(request, f'Please enter the 2FA code sent to {user_to_switch.email}')
            return redirect('verify_2fa')
            
        except User.DoesNotExist:
            messages.error(request, f'User {username} not found')
            return redirect('switch_account')
    
    previous_accounts = request.session.get('previous_accounts', [])
    
    return render(request, 'switch_account.html', {
        'title': 'Switch Account',
        'previous_accounts': previous_accounts
    })


def logout_and_save_account(request):
    """Save current user to previous_accounts, then log out."""
    try:
        if request.user.is_authenticated:
            _update_previous_accounts_session(request, request.user)
            previous_accounts = request.session.get('previous_accounts', [])
            temp_previous_accounts = previous_accounts.copy()
            
            logout(request)
            
            if not request.session.session_key:
                request.session.create()
            
            request.session['previous_accounts'] = temp_previous_accounts
            request.session.modified = True
            request.session.save()
            
            messages.success(request, 'Account saved. You can now log in with another account.')
    except Exception as e:
        print(f"Error in logout_and_save_account: {str(e)}")
        messages.error(request, 'There was an error saving your account information.')
    
    return redirect('login')
