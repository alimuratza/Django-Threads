from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, PasswordChangeForm, PasswordResetForm
from .models import Thread, Reply, Repost, Notification, Hashtag, Setting, Profile
from django.contrib.auth.tokens import default_token_generator
from django.template.loader import render_to_string
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
from django.core.mail import send_mail
from django.conf import settings

class ThreadForm(forms.ModelForm):
    hashtags = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'placeholder': 'Add hashtags (e.g. #coding #ai)',
            'class': 'form-control thread-input border-0 rounded-pill px-4 py-3 mb-2',
            'autocomplete': 'off',
        })
    )

    class Meta:
        model = Thread
        fields = ['content', 'media']  # Do NOT include media_files here
        widgets = {
            'content': forms.Textarea(attrs={
                'class': 'form-control thread-input border-0 rounded-4 px-4 py-3',
                'placeholder': "What's happening? ✍️",
                'rows': 3,
                'style': 'font-size:1.2rem; min-height:70px; resize:none;',
            }),
            'media': forms.ClearableFileInput(attrs={
                'class': 'form-control thread-input border-0 rounded-4 px-4 py-3',
                'accept': 'image/*,video/*',
            })
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Do not force d-none or display:none here, let the template/JS handle hiding

class ThreadInteractionForm(forms.Form):
    """
    A comprehensive form that handles all possible interactions with a thread:
    liking, commenting, reposting, and sharing.
    """
    INTERACTION_CHOICES = [
        ('like', 'Like'),
        ('comment', 'Comment'),
        ('repost', 'Repost'),
        ('share', 'Share')
    ]
    
    interaction_type = forms.ChoiceField(
        choices=INTERACTION_CHOICES,
        widget=forms.RadioSelect(attrs={
            'class': 'form-check-input interaction-type-radio',
            'id': 'id_interaction_type'
        })
    )
    
    # Fields for commenting
    comment_content = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control comment-field',
            'placeholder': 'Write your comment...',
            'rows': 2,
            'id': 'id_comment_content'
        })
    )
    
    # Fields for reposting
    repost_comment = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control repost-field',
            'placeholder': 'Add a comment to your repost...',
            'rows': 2,
            'id': 'id_repost_comment'
        })
    )
    
    # Fields for sharing
    share_platforms = forms.MultipleChoiceField(
        required=False,
        choices=[
            ('twitter', 'Twitter'),
            ('facebook', 'Facebook'),
            ('linkedin', 'LinkedIn'),
            ('email', 'Email'),
            ('whatsapp', 'WhatsApp')
        ],
        widget=forms.CheckboxSelectMultiple(attrs={
            'class': 'form-check-input share-platform-checkbox',
            'id': 'id_share_platforms'
        })
    )
    
    share_message = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control share-field',
            'placeholder': 'Add a message when sharing...',
            'rows': 2,
            'id': 'id_share_message'
        })
    )
    
    thread_id = forms.IntegerField(
        widget=forms.HiddenInput(attrs={
            'id': 'id_thread_id'
        })
    )
    
    def clean(self):
        cleaned_data = super().clean()
        interaction_type = cleaned_data.get('interaction_type')
        
        # Validate fields based on interaction type
        if interaction_type == 'comment' and not cleaned_data.get('comment_content'):
            self.add_error('comment_content', 'Comment content is required when commenting.')
            
        if interaction_type == 'repost' and not cleaned_data.get('repost_comment'):
            # Repost comment is optional, so no validation needed
            pass
            
        if interaction_type == 'share' and not cleaned_data.get('share_platforms'):
            self.add_error('share_platforms', 'At least one platform must be selected for sharing.')
            
        return cleaned_data
    
    class Media:
        js = ('js/thread_interaction.js',)
        css = {
            'all': ('css/thread_interaction.css',)
        }

class ReplyForm(forms.ModelForm):
    class Meta:
        model = Reply
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={
                'class': 'form-control thread-input border-0 rounded-4 px-4 py-3',
                'placeholder': 'Write your reply... 💬',
                'rows': 2,
                'style': 'font-size:1.1rem; min-height:50px; resize:none;',
            })
        }

class RepostForm(forms.ModelForm):
    class Meta:
        model = Repost
        fields = ['comment']
        widgets = {
            'comment': forms.Textarea(attrs={
                'class': 'form-control thread-input border-0 rounded-4 px-4 py-3',
                'placeholder': 'Add a comment to your repost... 🔁',
                'rows': 2,
                'style': 'min-height:50px; resize:none;',
                'readonly': False,
                'disabled': False,
                'autocomplete': 'off',
            })
        }

class UserSettingsForm(forms.ModelForm):
    class Meta:
        model = Setting
        fields = [
            'email_notifications',
            'password_reset_enabled',
            'passkey_enabled',
            'two_factor_auth',
            'private_account',
            'show_activity',
            'notify_likes',
            'notify_replies',
            'notify_follows',
        ]
        widgets = {
            'email_notifications': forms.CheckboxInput(attrs={
                'class': 'form-check-input thread-input',
                'id': 'id_email_notifications',
                'style': 'accent-color:#007bff; width:1.5em; height:1.5em;'
            }),
            'password_reset_enabled': forms.CheckboxInput(attrs={
                'class': 'form-check-input thread-input',
                'id': 'id_password_reset_enabled',
                'style': 'accent-color:#007bff; width:1.5em; height:1.5em;'
            }),
            'passkey_enabled': forms.CheckboxInput(attrs={
                'class': 'form-check-input thread-input',
                'id': 'id_passkey_enabled',
                'style': 'accent-color:#007bff; width:1.5em; height:1.5em;'
            }),
            'two_factor_auth': forms.CheckboxInput(attrs={
                'class': 'form-check-input thread-input',
                'id': 'id_two_factor_auth',
                'style': 'accent-color:#007bff; width:1.5em; height:1.5em;'
            }),
            'private_account': forms.CheckboxInput(attrs={
                'class': 'form-check-input thread-input',
                'id': 'id_private_account',
                'style': 'accent-color:#007bff; width:1.5em; height:1.5em;'
            }),
            'show_activity': forms.CheckboxInput(attrs={
                'class': 'form-check-input thread-input',
                'id': 'id_show_activity',
                'style': 'accent-color:#007bff; width:1.5em; height:1.5em;'
            }),
            'notify_likes': forms.CheckboxInput(attrs={
                'class': 'form-check-input thread-input',
                'id': 'id_notify_likes',
                'style': 'accent-color:#007bff; width:1.5em; height:1.5em;'
            }),
            'notify_replies': forms.CheckboxInput(attrs={
                'class': 'form-check-input thread-input',
                'id': 'id_notify_replies',
                'style': 'accent-color:#007bff; width:1.5em; height:1.5em;'
            }),
            'notify_follows': forms.CheckboxInput(attrs={
                'class': 'form-check-input thread-input',
                'id': 'id_notify_follows',
                'style': 'accent-color:#007bff; width:1.5em; height:1.5em;'
            }),
        }

class SearchForm(forms.Form):
    query = forms.CharField(
        max_length=255,
        widget=forms.TextInput(attrs={
            'class': 'form-control thread-input border-0 rounded-pill px-4 py-3',
            'placeholder': 'Search Threads, Users, or Hashtags 🔍',
            'autocomplete': 'off',
        })
    )
    
    SEARCH_TYPES = [
        ('all', 'All'),
        ('threads', 'Threads'),
        ('users', 'Users'),
        ('hashtags', 'Hashtags')
    ]
    
    search_type = forms.ChoiceField(
        choices=SEARCH_TYPES,
        required=False,
        initial='all',
        widget=forms.Select(attrs={
            'class': 'form-select thread-input border-0 rounded-pill px-4 py-3',
        })
    )

class HashtagForm(forms.ModelForm):
    class Meta:
        model = Hashtag
        fields = ['tag']
        widgets = {
            'tag': forms.TextInput(attrs={
                'class': 'form-control thread-input border-0 rounded-pill px-4 py-3',
                'placeholder': 'Enter hashtag (e.g. #coding)',
                'autocomplete': 'off',
            })
        }

class UserProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name']
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control thread-input border-0 rounded-pill px-4 py-3 mb-2',
                'placeholder': 'Username',
                'autocomplete': 'username',
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control thread-input border-0 rounded-pill px-4 py-3 mb-2',
                'placeholder': 'Email',
                'autocomplete': 'email',
            }),
            'first_name': forms.TextInput(attrs={
                'class': 'form-control thread-input border-0 rounded-pill px-4 py-3 mb-2',
                'placeholder': 'First name',
                'autocomplete': 'given-name',
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'form-control thread-input border-0 rounded-pill px-4 py-3 mb-2',
                'placeholder': 'Last name',
                'autocomplete': 'family-name',
            })
        }

class ProfileForm(forms.ModelForm):
    birth_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-control thread-input border-0 rounded-pill px-4 py-3 mb-2',
            'type': 'date',
        }),
        input_formats=['%Y-%m-%d', '%m/%d/%Y', '%d/%m/%Y']
    )

    class Meta:
        model = Profile
        fields = ['bio', 'location', 'website', 'birth_date', 'avatar']
        widgets = {
            'bio': forms.Textarea(attrs={
                'class': 'form-control thread-input border-0 rounded-4 px-4 py-3 mb-2',
                'placeholder': 'Bio',
                'rows': 3,
                'style': 'min-height:60px; resize:none;'
            }),
            'location': forms.TextInput(attrs={
                'class': 'form-control thread-input border-0 rounded-pill px-4 py-3 mb-2',
                'placeholder': 'Location',
            }),
            'website': forms.URLInput(attrs={
                'class': 'form-control thread-input border-0 rounded-pill px-4 py-3 mb-2',
                'placeholder': 'Website',
            }),
            'avatar': forms.ClearableFileInput(attrs={
                'class': 'form-control thread-input border-0 rounded-4 px-4 py-3',
                'accept': 'image/*',
            })
        }
        
    def clean_avatar(self):
        avatar = self.cleaned_data.get('avatar')
        if avatar:
            # Validate file size (limit to 5MB)
            if avatar.size > 5 * 1024 * 1024:
                raise forms.ValidationError("Image file too large ( > 5MB )")
                
            # Validate file type
            file_type = avatar.content_type.split('/')[0]
            if file_type != 'image':
                raise forms.ValidationError("File type not supported. Please upload an image.")
        return avatar

class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={
        'class': 'form-control thread-input border-0 rounded-pill px-4 py-3 mb-2',
        'placeholder': 'Email',
        'autocomplete': 'email',
    }))
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'password1', 'password2']
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control thread-input border-0 rounded-pill px-4 py-3 mb-2',
                'placeholder': 'Username',
                'autocomplete': 'username',
            }),
            'first_name': forms.TextInput(attrs={
                'class': 'form-control thread-input border-0 rounded-pill px-4 py-3 mb-2',
                'placeholder': 'First name',
                'autocomplete': 'given-name',
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'form-control thread-input border-0 rounded-pill px-4 py-3 mb-2',
                'placeholder': 'Last name',
                'autocomplete': 'family-name',
            })
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({
            'class': 'form-control thread-input border-0 rounded-pill px-4 py-3 mb-2',
            'placeholder': 'Create a password',
            'autocomplete': 'new-password',
        })
        self.fields['password2'].widget.attrs.update({
            'class': 'form-control thread-input border-0 rounded-pill px-4 py-3 mb-2',
            'placeholder': 'Confirm password',
            'autocomplete': 'new-password',
        })

class CustomPasswordChangeForm(PasswordChangeForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['old_password'].widget.attrs.update({
            'class': 'form-control thread-input border-0 rounded-pill px-4 py-3 mb-2',
            'placeholder': 'Current password',
            'autocomplete': 'current-password',
        })
        self.fields['new_password1'].widget.attrs.update({
            'class': 'form-control thread-input border-0 rounded-pill px-4 py-3 mb-2',
            'placeholder': 'New password',
            'autocomplete': 'new-password',
        })
        self.fields['new_password2'].widget.attrs.update({
            'class': 'form-control thread-input border-0 rounded-pill px-4 py-3 mb-2',
            'placeholder': 'Confirm new password',
            'autocomplete': 'new-password',
        })

class CustomPasswordResetForm(PasswordResetForm):
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control thread-input border-0 rounded-pill px-4 py-3 mb-2',
            'placeholder': 'Enter your email address',
            'autocomplete': 'email',
        })
    )

class MediaUploadForm(forms.Form):
    file = forms.FileField(
        widget=forms.ClearableFileInput(attrs={
            'class': 'form-control thread-input border-0 rounded-4 px-4 py-3',
            'accept': 'image/*,video/*',
        })
    )
    media_type = forms.ChoiceField(
        choices=[('image', 'Image'), ('video', 'Video')],
        widget=forms.Select(attrs={
            'class': 'form-control thread-input border-0 rounded-pill px-4 py-3',
        })
    )
    description = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control thread-input border-0 rounded-4 px-4 py-3',
            'placeholder': 'Add a description to your media',
            'rows': 2,
            'style': 'min-height:50px; resize:none;'
        })
    )

class NotificationSettingsForm(forms.Form):
    notification_types = forms.MultipleChoiceField(
        choices=[
            ('like', 'Likes'),
            ('reply', 'Replies'),
            ('follow', 'New Followers'),
            ('mention', 'Mentions'),
            ('repost', 'Reposts')
        ],
        widget=forms.CheckboxSelectMultiple(attrs={
            'class': 'form-check-input thread-input',
            'style': 'accent-color:#007bff; width:1.5em; height:1.5em;'
        }),
        required=False
    )
    email_frequency = forms.ChoiceField(
        choices=[
            ('never', 'Never'),
            ('daily', 'Daily Digest'),
            ('weekly', 'Weekly Digest'),
            ('immediately', 'Send Immediately')
        ],
        widget=forms.Select(attrs={
            'class': 'form-select thread-input border-0 rounded-pill px-4 py-3',
        }),
        initial='daily'
    )

class ContactForm(forms.Form):
    name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control thread-input border-0 rounded-pill px-4 py-3',
            'placeholder': 'Your name',
            'autocomplete': 'name',
        })
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control thread-input border-0 rounded-pill px-4 py-3',
            'placeholder': 'Your email',
            'autocomplete': 'email',
        })
    )
    subject = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={
            'class': 'form-control thread-input border-0 rounded-pill px-4 py-3',
            'placeholder': 'Subject',
            'autocomplete': 'off',
        })
    )
    message = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control thread-input border-0 rounded-4 px-4 py-3',
            'placeholder': 'Your message',
            'rows': 5,
            'style': 'min-height:80px; resize:none;'
        })
    )

class ThreadFilterForm(forms.Form):
    SORT_CHOICES = [
        ('recent', 'Most Recent'),
        ('popular', 'Most Popular'),
        ('comments', 'Most Comments'),
        ('likes', 'Most Likes')
    ]
    
    sort_by = forms.ChoiceField(
        choices=SORT_CHOICES,
        required=False,
        initial='recent',
        widget=forms.Select(attrs={
            'class': 'form-select thread-input border-0 rounded-pill px-4 py-3',
        })
    )
    
    date_range = forms.ChoiceField(
        choices=[
            ('all', 'All Time'),
            ('today', 'Today'),
            ('week', 'This Week'),
            ('month', 'This Month'),
            ('year', 'This Year')
        ],
        required=False,
        initial='all',
        widget=forms.Select(attrs={
            'class': 'form-select thread-input border-0 rounded-pill px-4 py-3',
        })
    )
    
    hashtag = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control thread-input border-0 rounded-pill px-4 py-3',
            'placeholder': 'Filter by hashtag',
            'autocomplete': 'off',
        })
    )

class ReportForm(forms.Form):
    REPORT_REASONS = [
        ('spam', 'Spam'),
        ('harassment', 'Harassment'),
        ('violence', 'Violence'),
        ('misinformation', 'Misinformation'),
        ('hate_speech', 'Hate Speech'),
        ('other', 'Other')
    ]
    
    reason = forms.ChoiceField(
        choices=REPORT_REASONS,
        widget=forms.RadioSelect(attrs={
            'class': 'form-check-input',
            'id': 'id_report_reason'
        })
    )
    
    details = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'placeholder': 'Please provide additional details',
            'rows': 3,
            'id': 'id_report_details'
        })
    )

class UsernameChangeForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['username']
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'New username',
                'autocomplete': 'off',
                'minlength': 3,
                'maxlength': 150
            })
        }

    def clean_username(self):
        username = self.cleaned_data['username']
        if User.objects.filter(username__iexact=username).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError('This username is already taken.')
        if len(username) < 3:
            raise forms.ValidationError('Username must be at least 3 characters long.')
        return username

class UsernamePasswordResetForm(forms.Form):
    username = forms.CharField(label="Username", max_length=150)

    def get_users(self, username):
        try:
            user = User.objects.get(username=username)
            if user.email:
                return [user]
        except User.DoesNotExist:
            return []
        return []

    def save(self, domain_override=None,
             subject_template_name='registration/password_reset_subject.txt',
             email_template_name='registration/password_reset_email.html',
             use_https=False, token_generator=None,
             from_email=None, request=None, html_email_template_name=None,
             extra_email_context=None):
        username = self.cleaned_data["username"]
        for user in self.get_users(username):
            if not token_generator:
                token_generator = default_token_generator
            context = {
                'email': user.email,
                'domain': domain_override or request.get_host(),
                'site_name': 'Your Site Name',
                'uid': urlsafe_base64_encode(force_bytes(user.pk)),
                'user': user,
                'token': token_generator.make_token(user),
                'protocol': 'https' if use_https else 'http',
                **(extra_email_context or {}),
            }
            subject = render_to_string(subject_template_name, context)
            subject = ''.join(subject.splitlines())
            body = render_to_string(email_template_name, context)
            send_mail(subject, body, from_email or settings.DEFAULT_FROM_EMAIL, [user.email])