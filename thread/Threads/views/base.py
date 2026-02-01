"""
Base views and utility functions for the Threads app.
"""
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.models import User
from django.utils import timezone

from ..models import Thread, Like, Hashtag, Notification
from ..forms import ThreadForm


def index(request):
    """Home page view showing either login prompt or thread feed."""
    if request.user.is_authenticated:
        # Get IDs of users the current user follows
        following_profiles = request.user.following.all()
        following_ids = [profile.user.id for profile in following_profiles]
        following_ids.append(request.user.id)
        
        # Only show threads from followed users and self
        threads = Thread.objects.filter(author__id__in=following_ids).order_by('-created_at')

        # Add like status for each thread
        for thread in threads:
            thread.is_liked = Like.objects.filter(user=request.user, thread=thread).exists()
            thread.like_count = Like.objects.filter(thread=thread).count()

        # Trending topics: top hashtags by usage_count
        trending_hashtags = Hashtag.objects.order_by('-usage_count')[:8]

        # Suggestions: users not followed by the current user, excluding self
        suggested_users = User.objects.exclude(id__in=following_ids).exclude(id=request.user.id)[:8]

        # Unread notifications count for navbar
        notifications_unread_count = Notification.objects.filter(
            recipient=request.user, is_read=False
        ).count()

        # Recent activity: likes, comments, reposts by friends (last 24h)
        from datetime import timedelta
        now = timezone.now()
        one_day_ago = now - timedelta(days=1)
        recent_activities = Notification.objects.filter(
            sender__id__in=following_ids,
            created_at__gte=one_day_ago,
            type__in=['like', 'reply', 'repost']
        ).order_by('-created_at')[:20]

        form = ThreadForm()
        
        context = {
            'threads': threads,
            'trending_hashtags': trending_hashtags,
            'suggested_users': suggested_users,
            'title': 'Home Feed',
            'notifications_unread_count': notifications_unread_count,
            'recent_activities': recent_activities,
            'form': form,
        }
        return render(request, 'thread_list.html', context)
    else:
        # Provide latest threads and trending hashtags for welcome page
        latest_threads = Thread.objects.order_by('-created_at')[:5]
        trending_hashtags = Hashtag.objects.order_by('-usage_count')[:8]
        context = {
            'latest_threads': latest_threads,
            'trending_hashtags': trending_hashtags,
        }
        return render(request, 'welcome.html', context)


def handler404(request, exception):
    """Custom 404 error handler"""
    return render(request, 'error_404.html', status=404)


def handler500(request):
    """Custom 500 error handler"""
    return render(request, 'error_500.html', status=500)
