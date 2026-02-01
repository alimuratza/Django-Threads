from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone
import random

class Thread(models.Model):
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    media = models.FileField(upload_to='threads/media/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_featured = models.BooleanField(default=False)

class Reply(models.Model):
    thread = models.ForeignKey(Thread, on_delete=models.CASCADE, related_name='replies')
    parent = models.ForeignKey('self', null=True, blank=True, on_delete=models.CASCADE, related_name='children')
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

class Like(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    thread = models.ForeignKey(Thread, on_delete=models.CASCADE, null=True, blank=True)
    reply = models.ForeignKey('Reply', on_delete=models.CASCADE, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['user', 'thread'], name='unique_user_thread_like'),
            models.UniqueConstraint(fields=['user', 'reply'], name='unique_user_reply_like'),
        ]

class Repost(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    thread = models.ForeignKey(Thread, on_delete=models.CASCADE)
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

class Notification(models.Model):
    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_notifications')
    type = models.CharField(max_length=20)  # like, reply, follow, mention
    thread = models.ForeignKey(Thread, on_delete=models.CASCADE, null=True, blank=True)
    reply = models.ForeignKey('Reply', on_delete=models.CASCADE, null=True, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def get_notification_text(self):
        if self.type == 'like':
            return 'liked your thread.'
        elif self.type == 'reply':
            return 'replied to your thread.'
        elif self.type == 'follow':
            return 'started following you.'
        elif self.type == 'mention':
            return 'mentioned you in a thread.'
        elif self.type == 'repost':
            return 'reposted your thread.'
        elif self.type == 'view':
            return 'viewed your thread.'
        else:
            return 'sent you a notification.'

class Hashtag(models.Model):
    tag = models.CharField(max_length=50, unique=True)
    usage_count = models.IntegerField(default=0)
    followers = models.ManyToManyField(User, related_name='followed_hashtags', blank=True)

    def __str__(self):
        return self.tag

    def follower_count(self):
        return self.followers.count()

class ThreadHashtag(models.Model):
    thread = models.ForeignKey(Thread, on_delete=models.CASCADE)
    hashtag = models.ForeignKey(Hashtag, on_delete=models.CASCADE)

class SearchLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    query = models.CharField(max_length=255)
    searched_at = models.DateTimeField(auto_now_add=True)

class SuggestedUser(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='suggested_to')
    suggested = models.ForeignKey(User, on_delete=models.CASCADE, related_name='suggested_user')
    reason = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

class AdminAction(models.Model):
    admin = models.ForeignKey(User, on_delete=models.CASCADE)
    action_type = models.CharField(max_length=50)  # e.g., block user, feature thread
    target_user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name='admin_target_user')
    target_thread = models.ForeignKey(Thread, on_delete=models.CASCADE, null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

class MediaStorage(models.Model):
    uploader = models.ForeignKey(User, on_delete=models.CASCADE)
    file = models.FileField(upload_to='uploads/')
    media_type = models.CharField(max_length=20)  # image/video
    size = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

class Session(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    token = models.CharField(max_length=255, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()

class Trend(models.Model):
    hashtag = models.ForeignKey(Hashtag, on_delete=models.CASCADE)
    score = models.FloatField()
    recorded_at = models.DateTimeField(auto_now_add=True)

class APIRateLimit(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    request_count = models.IntegerField()
    window_start = models.DateTimeField()
    
class Setting(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='settings')
    email_notifications = models.BooleanField(default=True)
    password_reset_enabled = models.BooleanField(default=True)
    passkey_enabled = models.BooleanField(default=False)
    two_factor_auth = models.BooleanField(default=False)
    # Add privacy fields
    private_account = models.BooleanField(default=False)
    show_activity = models.BooleanField(default=True)
    # Add notification type fields if needed, e.g.:
    notify_likes = models.BooleanField(default=True)
    notify_replies = models.BooleanField(default=True)
    notify_follows = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username}'s Settings"

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    bio = models.TextField(max_length=500, blank=True)
    location = models.CharField(max_length=100, blank=True)
    website = models.URLField(blank=True)
    birth_date = models.DateField(null=True, blank=True)
    avatar = models.ImageField(upload_to='profile_images/', default='profile_images/default.png')
    followers = models.ManyToManyField(User, related_name='following', blank=True)
    joined_date = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.username}'s Profile"
    
    @property
    def follower_count(self):
        return self.followers.count()
    
    @property
    def following_count(self):
        return self.user.following.count()

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """Create a Profile instance when a new User is created"""
    if created:
        Profile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    """Save the Profile instance whenever the User is saved"""
    instance.profile.save()

class TwoFactorCode(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    is_used = models.BooleanField(default=False)

    @staticmethod
    def generate_code():
        return f"{random.randint(100000, 999999)}"

    def is_expired(self):
        return timezone.now() > self.expires_at

class ThreadMedia(models.Model):
    thread = models.ForeignKey(Thread, on_delete=models.CASCADE, related_name='media_files')
    file = models.FileField(upload_to='threads/media/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Media for Thread {self.thread.id}: {self.file.name}"
