"""
API Views for the Threads app.
ViewSets and API views using Django REST Framework.
"""
from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404
from django.db.models import Count

from ..models import Thread, Reply, Like, Repost, Notification, Hashtag, Profile
from ..serializers import (
    ThreadSerializer, ThreadDetailSerializer, ThreadCreateSerializer,
    ReplySerializer, ReplyCreateSerializer, UserSerializer, 
    NotificationSerializer, HashtagSerializer
)


class IsAuthorOrReadOnly(permissions.BasePermission):
    """
    Custom permission to only allow authors to edit their own content.
    """
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.author == request.user


class ThreadViewSet(viewsets.ModelViewSet):
    """
    API ViewSet for Thread model.
    
    list: Get all threads
    create: Create a new thread
    retrieve: Get a specific thread
    update: Update a thread (author only)
    destroy: Delete a thread (author only)
    """
    queryset = Thread.objects.all().order_by('-created_at')
    permission_classes = [IsAuthenticatedOrReadOnly, IsAuthorOrReadOnly]
    
    def get_serializer_class(self):
        if self.action == 'create':
            return ThreadCreateSerializer
        if self.action == 'retrieve':
            return ThreadDetailSerializer
        return ThreadSerializer
    
    def perform_create(self, serializer):
        serializer.save(author=self.request.user)
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def like(self, request, pk=None):
        """Like or unlike a thread"""
        thread = self.get_object()
        like, created = Like.objects.get_or_create(user=request.user, thread=thread)
        
        if not created:
            like.delete()
            return Response({
                'status': 'unliked',
                'likes_count': Like.objects.filter(thread=thread).count()
            })
        
        # Create notification
        if thread.author != request.user:
            Notification.objects.create(
                recipient=thread.author,
                sender=request.user,
                type='like',
                thread=thread
            )
        
        return Response({
            'status': 'liked',
            'likes_count': Like.objects.filter(thread=thread).count()
        })
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def repost(self, request, pk=None):
        """Repost or unrepost a thread"""
        thread = self.get_object()
        repost, created = Repost.objects.get_or_create(user=request.user, thread=thread)
        
        if not created:
            repost.delete()
            return Response({
                'status': 'unreposted',
                'reposts_count': Repost.objects.filter(thread=thread).count()
            })
        
        # Create notification
        if thread.author != request.user:
            Notification.objects.create(
                recipient=thread.author,
                sender=request.user,
                type='repost',
                thread=thread
            )
        
        return Response({
            'status': 'reposted',
            'reposts_count': Repost.objects.filter(thread=thread).count()
        })
    
    @action(detail=False, methods=['get'])
    def feed(self, request):
        """Get personalized feed for authenticated user"""
        if not request.user.is_authenticated:
            return Response(
                {'error': 'Authentication required'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        # Get threads from followed users
        following_profiles = request.user.following.all()
        following_users = [profile.user for profile in following_profiles]
        following_users.append(request.user)  # Include own threads
        
        threads = Thread.objects.filter(
            author__in=following_users
        ).order_by('-created_at')
        
        page = self.paginate_queryset(threads)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(threads, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def trending(self, request):
        """Get trending threads"""
        threads = Thread.objects.annotate(
            like_count=Count('likes')
        ).order_by('-like_count', '-created_at')[:20]
        
        serializer = self.get_serializer(threads, many=True)
        return Response(serializer.data)


class ReplyViewSet(viewsets.ModelViewSet):
    """
    API ViewSet for Reply model.
    """
    queryset = Reply.objects.all().order_by('-created_at')
    permission_classes = [IsAuthenticatedOrReadOnly, IsAuthorOrReadOnly]
    
    def get_serializer_class(self):
        if self.action == 'create':
            return ReplyCreateSerializer
        return ReplySerializer
    
    def perform_create(self, serializer):
        reply = serializer.save(author=self.request.user)
        
        # Create notification
        if reply.thread.author != self.request.user:
            Notification.objects.create(
                recipient=reply.thread.author,
                sender=self.request.user,
                type='reply',
                thread=reply.thread
            )
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def like(self, request, pk=None):
        """Like or unlike a reply"""
        reply = self.get_object()
        like, created = Like.objects.get_or_create(user=request.user, reply=reply)
        
        if not created:
            like.delete()
            return Response({'status': 'unliked'})
        
        return Response({'status': 'liked'})


class UserViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API ViewSet for User model (read-only).
    """
    queryset = User.objects.all()
    serializer_class = UserSerializer
    lookup_field = 'username'
    
    @action(detail=True, methods=['get'])
    def threads(self, request, username=None):
        """Get threads by a specific user"""
        user = self.get_object()
        threads = Thread.objects.filter(author=user).order_by('-created_at')
        
        page = self.paginate_queryset(threads)
        if page is not None:
            serializer = ThreadSerializer(page, many=True, context={'request': request})
            return self.get_paginated_response(serializer.data)
        
        serializer = ThreadSerializer(threads, many=True, context={'request': request})
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def follow(self, request, username=None):
        """Follow a user"""
        user_to_follow = self.get_object()
        
        if request.user == user_to_follow:
            return Response(
                {'error': 'Cannot follow yourself'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        user_to_follow.profile.followers.add(request.user)
        
        Notification.objects.create(
            recipient=user_to_follow,
            sender=request.user,
            type='follow'
        )
        
        return Response({
            'status': 'following',
            'followers_count': user_to_follow.profile.followers.count()
        })
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def unfollow(self, request, username=None):
        """Unfollow a user"""
        user_to_unfollow = self.get_object()
        
        if request.user == user_to_unfollow:
            return Response(
                {'error': 'Cannot unfollow yourself'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        user_to_unfollow.profile.followers.remove(request.user)
        
        return Response({
            'status': 'unfollowed',
            'followers_count': user_to_unfollow.profile.followers.count()
        })
    
    @action(detail=True, methods=['get'])
    def followers(self, request, username=None):
        """Get followers of a user"""
        user = self.get_object()
        followers = user.profile.followers.all()
        serializer = UserSerializer(followers, many=True, context={'request': request})
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def following(self, request, username=None):
        """Get users that this user is following"""
        user = self.get_object()
        following_profiles = user.following.all()
        following_users = [profile.user for profile in following_profiles]
        serializer = UserSerializer(following_users, many=True, context={'request': request})
        return Response(serializer.data)


class NotificationViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API ViewSet for Notification model.
    """
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Notification.objects.filter(
            recipient=self.request.user
        ).order_by('-created_at')
    
    @action(detail=True, methods=['post'])
    def mark_read(self, request, pk=None):
        """Mark a notification as read"""
        notification = self.get_object()
        notification.is_read = True
        notification.save()
        return Response({'status': 'read'})
    
    @action(detail=False, methods=['post'])
    def mark_all_read(self, request):
        """Mark all notifications as read"""
        self.get_queryset().filter(is_read=False).update(is_read=True)
        return Response({'status': 'all_read'})
    
    @action(detail=False, methods=['get'])
    def unread_count(self, request):
        """Get count of unread notifications"""
        count = self.get_queryset().filter(is_read=False).count()
        return Response({'unread_count': count})


class HashtagViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API ViewSet for Hashtag model.
    """
    queryset = Hashtag.objects.all().order_by('-usage_count')
    serializer_class = HashtagSerializer
    lookup_field = 'tag'
    
    @action(detail=True, methods=['get'])
    def threads(self, request, tag=None):
        """Get threads with this hashtag"""
        hashtag = self.get_object()
        from ..models import ThreadHashtag
        thread_ids = ThreadHashtag.objects.filter(hashtag=hashtag).values_list('thread_id', flat=True)
        threads = Thread.objects.filter(id__in=thread_ids).order_by('-created_at')
        
        page = self.paginate_queryset(threads)
        if page is not None:
            serializer = ThreadSerializer(page, many=True, context={'request': request})
            return self.get_paginated_response(serializer.data)
        
        serializer = ThreadSerializer(threads, many=True, context={'request': request})
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def trending(self, request):
        """Get trending hashtags"""
        hashtags = self.queryset[:10]
        serializer = self.get_serializer(hashtags, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def follow(self, request, tag=None):
        """Follow a hashtag"""
        hashtag = self.get_object()
        hashtag.followers.add(request.user)
        return Response({'status': 'following'})
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def unfollow(self, request, tag=None):
        """Unfollow a hashtag"""
        hashtag = self.get_object()
        hashtag.followers.remove(request.user)
        return Response({'status': 'unfollowed'})
