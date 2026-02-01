"""
Profile-related views for the Threads app.
Handles user profiles, settings, and follow functionality.
"""
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.models import User
from django.contrib import messages
from django.urls import reverse_lazy
from django.views.generic import DetailView, UpdateView
from django.views.decorators.http import require_POST
from django.http import JsonResponse

from ..models import Thread, Reply, Repost, Like, Notification, Setting
from ..forms import UserSettingsForm, UsernameChangeForm, NotificationSettingsForm


def profile_view(request, username):
    """View for user profile page."""
    profile_user = get_object_or_404(User, username=username)
    
    if request.method == 'POST' and request.user == profile_user:
        bio = request.POST.get('bio', '').strip()
        avatar = request.FILES.get('avatar')
        updated = False
        
        if bio != profile_user.profile.bio:
            profile_user.profile.bio = bio
            updated = True
        if avatar:
            profile_user.profile.avatar = avatar
            updated = True
        if updated:
            profile_user.profile.save()
        
        return redirect('profile', username=profile_user.username)
    
    tab = request.GET.get('tab', 'threads')
    threads = Thread.objects.filter(author=profile_user).order_by('-created_at')
    replies = Reply.objects.filter(author=profile_user).order_by('-created_at')
    reposts = Repost.objects.filter(user=profile_user).order_by('-created_at')
    media_threads = threads.exclude(media='').exclude(media=None)
    thread_count = threads.count()
    
    followers = profile_user.profile.followers.all()
    following_profiles = profile_user.following.all()
    following = [profile.user for profile in following_profiles]
    following_count = profile_user.profile.following_count
    followers_count = followers.count()
    
    is_following = False
    if request.user.is_authenticated and request.user != profile_user:
        is_following = followers.filter(id=request.user.id).exists()
    
    show_follow_button = request.user.is_authenticated and request.user != profile_user
    
    if tab == 'replies':
        active_items = replies
    elif tab == 'reposts':
        active_items = reposts
    elif tab == 'media':
        active_items = media_threads
    else:
        active_items = threads
    
    context = {
        'profile_user': profile_user,
        'threads': threads,
        'replies': replies,
        'reposts': reposts,
        'media_threads': media_threads,
        'thread_count': thread_count,
        'followers': followers,
        'following': following,
        'followers_count': followers_count,
        'following_count': following_count,
        'is_following': is_following,
        'show_follow_button': show_follow_button,
        'title': f"{profile_user.username}'s Profile",
        'tab': tab,
        'active_items': active_items,
    }
    
    return render(request, 'profile.html', context)


class UserProfileView(DetailView):
    """View for user profiles"""
    model = User
    template_name = 'user_profile.html'
    context_object_name = 'profile_user'
    
    def get_object(self):
        return get_object_or_404(User, username=self.kwargs['username'])
    
    def get(self, request, *args, **kwargs):
        self.object = self.get_object()
        context = self.get_context_data(object=self.object)
        context['username_form'] = UsernameChangeForm(instance=self.object)
        return self.render_to_response(context)
    
    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        username_form = UsernameChangeForm(request.POST, instance=self.object)
        profile = self.object.profile
        updated = False
        
        if 'avatar' in request.FILES:
            profile.avatar = request.FILES['avatar']
            updated = True
        if 'bio' in request.POST:
            profile.bio = request.POST['bio']
            updated = True
        
        if 'username' in request.POST and request.POST['username'] != self.object.username:
            if username_form.is_valid():
                username_form.save()
                messages.success(request, 'Username updated!')
                return redirect('profile', username_form.cleaned_data['username'])
            else:
                context = self.get_context_data(object=self.object)
                context['username_form'] = username_form
                return self.render_to_response(context)
        
        if updated:
            profile.save()
            messages.success(request, 'Profile updated!')
            return redirect('profile', username=self.object.username)
        
        context = self.get_context_data(object=self.object)
        context['username_form'] = UsernameChangeForm(instance=self.object)
        return self.render_to_response(context)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.get_object()
        threads = Thread.objects.filter(author=user).order_by('-created_at')
        replies = Reply.objects.filter(author=user).order_by('-created_at')
        reposts = Repost.objects.filter(user=user).order_by('-created_at')
        media_threads = threads.exclude(media='').exclude(media=None)
        
        context['threads'] = threads
        context['replies'] = replies
        context['reposts'] = reposts
        context['media_threads'] = media_threads
        context['replies_count'] = replies.count()
        context['reposts_count'] = reposts.count()
        context['likes_count'] = Like.objects.filter(user=user, thread__isnull=False).count()
        context['media_count'] = media_threads.count()
        context['username_form'] = UsernameChangeForm(instance=user)
        
        return context


class UserSettingsView(LoginRequiredMixin, UpdateView):
    """View for managing user settings"""
    model = Setting
    form_class = UserSettingsForm
    template_name = 'user_settings.html'
    success_url = reverse_lazy('settings')
    
    def get_object(self):
        setting, created = Setting.objects.get_or_create(user=self.request.user)
        return setting
    
    def form_valid(self, form):
        messages.success(self.request, 'Your settings have been updated!')
        return super().form_valid(form)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Settings'
        context['notification_form'] = NotificationSettingsForm()
        return context
    
    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        form = self.get_form()
        
        if form.is_valid():
            self.object = form.save()
            messages.success(request, 'Your settings have been updated!')
            return redirect(self.get_success_url())
        else:
            return self.form_invalid(form)


@require_POST
@login_required
def follow_user(request, username):
    """Follow a user"""
    user_to_follow = get_object_or_404(User, username=username)
    
    if request.user != user_to_follow:
        request.user.profile.followers.add(user_to_follow)
        Notification.objects.create(
            recipient=user_to_follow,
            sender=request.user,
            type='follow'
        )
        messages.success(request, f'You are now following {user_to_follow.username}')
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'status': 'success',
            'is_following': True,
            'message': f'You are now following {user_to_follow.username}'
        })
    
    return redirect(request.META.get('HTTP_REFERER', 'index'))


@require_POST
@login_required
def unfollow_user(request, username):
    """Unfollow a user"""
    user_to_unfollow = get_object_or_404(User, username=username)
    
    if user_to_unfollow != request.user:
        user_to_unfollow.profile.followers.remove(request.user)
        messages.success(request, f'You have unfollowed {user_to_unfollow.username}')
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'status': 'success',
            'is_following': False,
            'message': f'You have unfollowed {user_to_unfollow.username}'
        })
    
    return redirect(request.META.get('HTTP_REFERER', 'index'))
