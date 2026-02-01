"""
Social interaction views for the Threads app.
Handles notifications, hashtags, search, and explore functionality.
"""
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.models import User
from django.contrib import messages
from django.views.generic import ListView
from django.views.decorators.http import require_POST
from django.http import JsonResponse
from django.db.models import Q, Count

from ..models import Thread, Notification, Hashtag


class NotificationsListView(LoginRequiredMixin, ListView):
    """View for listing user notifications"""
    model = Notification
    template_name = 'notifications.html'
    context_object_name = 'notifications'
    paginate_by = 20
    
    def get_queryset(self):
        return Notification.objects.filter(recipient=self.request.user).order_by('-created_at')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Notifications'
        context['unread_count'] = Notification.objects.filter(
            recipient=self.request.user, 
            is_read=False
        ).count()
        return context


@require_POST
@login_required
def mark_notification_read(request, pk):
    """Mark a single notification as read"""
    notification = get_object_or_404(Notification, pk=pk, recipient=request.user)
    notification.is_read = True
    notification.save()
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'status': 'success'})
    
    return redirect('notifications')


@require_POST
@login_required
def mark_all_read(request):
    """Mark all notifications as read"""
    Notification.objects.filter(recipient=request.user, is_read=False).update(is_read=True)
    messages.success(request, 'All notifications marked as read')
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'status': 'success'})
    
    return redirect('notifications')


class HashtagThreadListView(ListView):
    """View for listing threads with a specific hashtag"""
    model = Thread
    template_name = 'hashtag_threads.html'
    context_object_name = 'threads'
    paginate_by = 20
    
    def get_queryset(self):
        hashtag_name = self.kwargs.get('hashtag')
        self.hashtag = get_object_or_404(Hashtag, name__iexact=hashtag_name)
        return Thread.objects.filter(hashtags=self.hashtag).order_by('-created_at')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['hashtag'] = self.hashtag
        context['title'] = f'#{self.hashtag.name}'
        
        if self.request.user.is_authenticated:
            context['is_following'] = self.request.user.profile.followed_hashtags.filter(
                id=self.hashtag.id
            ).exists()
        else:
            context['is_following'] = False
        
        return context


@require_POST
@login_required
def follow_hashtag(request, hashtag):
    """Follow a hashtag"""
    hashtag_obj = get_object_or_404(Hashtag, name__iexact=hashtag)
    request.user.profile.followed_hashtags.add(hashtag_obj)
    messages.success(request, f'You are now following #{hashtag_obj.name}')
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'status': 'success',
            'is_following': True,
            'message': f'You are now following #{hashtag_obj.name}'
        })
    
    return redirect('hashtag-threads', hashtag=hashtag_obj.name)


@require_POST
@login_required
def unfollow_hashtag(request, hashtag):
    """Unfollow a hashtag"""
    hashtag_obj = get_object_or_404(Hashtag, name__iexact=hashtag)
    request.user.profile.followed_hashtags.remove(hashtag_obj)
    messages.success(request, f'You have unfollowed #{hashtag_obj.name}')
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'status': 'success',
            'is_following': False,
            'message': f'You have unfollowed #{hashtag_obj.name}'
        })
    
    return redirect('hashtag-threads', hashtag=hashtag_obj.name)


def search_view(request):
    """Search for threads, users, and hashtags"""
    query = request.GET.get('q', '').strip()
    search_type = request.GET.get('type', 'all')
    
    threads = Thread.objects.none()
    users = User.objects.none()
    hashtags = Hashtag.objects.none()
    
    if query:
        if search_type in ['all', 'threads']:
            threads = Thread.objects.filter(
                Q(content__icontains=query) | Q(author__username__icontains=query)
            ).order_by('-created_at')[:20]
        
        if search_type in ['all', 'users']:
            users = User.objects.filter(
                Q(username__icontains=query) | 
                Q(first_name__icontains=query) | 
                Q(last_name__icontains=query)
            )[:20]
        
        if search_type in ['all', 'hashtags']:
            hashtags = Hashtag.objects.filter(name__icontains=query).annotate(
                thread_count=Count('threads')
            ).order_by('-thread_count')[:20]
    
    context = {
        'query': query,
        'search_type': search_type,
        'threads': threads,
        'users': users,
        'hashtags': hashtags,
        'title': f'Search: {query}' if query else 'Search',
    }
    
    return render(request, 'search_results.html', context)


class ExploreView(ListView):
    """Explore view for discovering content"""
    model = Thread
    template_name = 'explore.html'
    context_object_name = 'threads'
    paginate_by = 20
    
    def get_queryset(self):
        # Get trending threads (most liked in the last week)
        return Thread.objects.annotate(
            like_count=Count('likes')
        ).order_by('-like_count', '-created_at')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Explore'
        
        # Get trending hashtags
        context['trending_hashtags'] = Hashtag.objects.annotate(
            thread_count=Count('threads')
        ).order_by('-thread_count')[:10]
        
        # Get suggested users (users with most followers)
        context['suggested_users'] = User.objects.annotate(
            follower_count=Count('profile__followers')
        ).order_by('-follower_count')[:5]
        
        return context
