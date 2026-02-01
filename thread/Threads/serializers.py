"""
Serializers for the Threads API.
Converts model instances to JSON and validates input data.
"""
from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Thread, Reply, Like, Repost, Notification, Profile, Hashtag, Setting


class UserSerializer(serializers.ModelSerializer):
    """Serializer for User model"""
    followers_count = serializers.SerializerMethodField()
    following_count = serializers.SerializerMethodField()
    avatar = serializers.SerializerMethodField()
    bio = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'email', 
                  'date_joined', 'followers_count', 'following_count', 'avatar', 'bio']
        read_only_fields = ['id', 'date_joined']
    
    def get_followers_count(self, obj):
        return obj.profile.followers.count() if hasattr(obj, 'profile') else 0
    
    def get_following_count(self, obj):
        return obj.profile.following_count if hasattr(obj, 'profile') else 0
    
    def get_avatar(self, obj):
        if hasattr(obj, 'profile') and obj.profile.avatar:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.profile.avatar.url)
            return obj.profile.avatar.url
        return None
    
    def get_bio(self, obj):
        return obj.profile.bio if hasattr(obj, 'profile') else ''


class UserMinimalSerializer(serializers.ModelSerializer):
    """Minimal user serializer for nested representations"""
    avatar = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = ['id', 'username', 'avatar']
    
    def get_avatar(self, obj):
        if hasattr(obj, 'profile') and obj.profile.avatar:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.profile.avatar.url)
            return obj.profile.avatar.url
        return None


class ProfileSerializer(serializers.ModelSerializer):
    """Serializer for Profile model"""
    user = UserMinimalSerializer(read_only=True)
    followers_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Profile
        fields = ['id', 'user', 'bio', 'avatar', 'followers_count', 'following_count', 
                  'verified', 'date_of_birth', 'created_at']
        read_only_fields = ['id', 'created_at', 'verified']
    
    def get_followers_count(self, obj):
        return obj.followers.count()


class HashtagSerializer(serializers.ModelSerializer):
    """Serializer for Hashtag model"""
    thread_count = serializers.SerializerMethodField()
    name = serializers.CharField(source='tag')  # Map 'tag' to 'name' for API consistency
    
    class Meta:
        model = Hashtag
        fields = ['id', 'name', 'thread_count', 'usage_count']
        read_only_fields = ['id', 'usage_count']
    
    def get_thread_count(self, obj):
        return obj.threadhashtag_set.count()


class ReplySerializer(serializers.ModelSerializer):
    """Serializer for Reply model"""
    author = UserMinimalSerializer(read_only=True)
    likes_count = serializers.SerializerMethodField()
    is_liked = serializers.SerializerMethodField()
    
    class Meta:
        model = Reply
        fields = ['id', 'thread', 'author', 'content', 'media', 'created_at', 
                  'updated_at', 'likes_count', 'is_liked']
        read_only_fields = ['id', 'author', 'created_at', 'updated_at']
    
    def get_likes_count(self, obj):
        return obj.likes.count() if hasattr(obj, 'likes') else 0
    
    def get_is_liked(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return Like.objects.filter(user=request.user, reply=obj).exists()
        return False


class ThreadSerializer(serializers.ModelSerializer):
    """Serializer for Thread model"""
    author = UserMinimalSerializer(read_only=True)
    hashtags = serializers.SerializerMethodField()
    likes_count = serializers.SerializerMethodField()
    replies_count = serializers.SerializerMethodField()
    reposts_count = serializers.SerializerMethodField()
    is_liked = serializers.SerializerMethodField()
    is_reposted = serializers.SerializerMethodField()
    
    class Meta:
        model = Thread
        fields = ['id', 'author', 'content', 'media', 'hashtags', 'created_at', 
                  'updated_at', 'likes_count', 'replies_count', 'reposts_count',
                  'is_liked', 'is_reposted']
        read_only_fields = ['id', 'author', 'created_at', 'updated_at']
    
    def get_hashtags(self, obj):
        from .models import ThreadHashtag
        thread_hashtags = ThreadHashtag.objects.filter(thread=obj).select_related('hashtag')
        return [{'id': th.hashtag.id, 'tag': th.hashtag.tag} for th in thread_hashtags]
    
    def get_likes_count(self, obj):
        return Like.objects.filter(thread=obj).count()
    
    def get_replies_count(self, obj):
        return obj.replies.count()
    
    def get_reposts_count(self, obj):
        return Repost.objects.filter(thread=obj).count()
    
    def get_is_liked(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return Like.objects.filter(user=request.user, thread=obj).exists()
        return False
    
    def get_is_reposted(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return Repost.objects.filter(user=request.user, thread=obj).exists()
        return False


class ThreadDetailSerializer(ThreadSerializer):
    """Detailed thread serializer including replies"""
    replies = ReplySerializer(many=True, read_only=True)
    
    class Meta(ThreadSerializer.Meta):
        fields = ThreadSerializer.Meta.fields + ['replies']


class ThreadCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating threads"""
    
    class Meta:
        model = Thread
        fields = ['content', 'media']
    
    def create(self, validated_data):
        validated_data['author'] = self.context['request'].user
        return super().create(validated_data)


class ReplyCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating replies"""
    
    class Meta:
        model = Reply
        fields = ['thread', 'content', 'media']
    
    def create(self, validated_data):
        validated_data['author'] = self.context['request'].user
        return super().create(validated_data)


class LikeSerializer(serializers.ModelSerializer):
    """Serializer for Like model"""
    user = UserMinimalSerializer(read_only=True)
    
    class Meta:
        model = Like
        fields = ['id', 'user', 'thread', 'reply', 'created_at']
        read_only_fields = ['id', 'user', 'created_at']


class RepostSerializer(serializers.ModelSerializer):
    """Serializer for Repost model"""
    user = UserMinimalSerializer(read_only=True)
    thread = ThreadSerializer(read_only=True)
    
    class Meta:
        model = Repost
        fields = ['id', 'user', 'thread', 'created_at']
        read_only_fields = ['id', 'user', 'created_at']


class NotificationSerializer(serializers.ModelSerializer):
    """Serializer for Notification model"""
    sender = UserMinimalSerializer(read_only=True)
    thread = ThreadSerializer(read_only=True)
    
    class Meta:
        model = Notification
        fields = ['id', 'sender', 'type', 'thread', 'message', 'is_read', 'created_at']
        read_only_fields = ['id', 'sender', 'type', 'thread', 'message', 'created_at']


class SettingSerializer(serializers.ModelSerializer):
    """Serializer for Setting model"""
    
    class Meta:
        model = Setting
        fields = ['id', 'dark_mode', 'email_notifications', 'push_notifications', 
                  'private_account', 'two_factor_enabled', 'language']
        read_only_fields = ['id']
