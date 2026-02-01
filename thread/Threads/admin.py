from django.contrib import admin
from .models import (
    Thread, 
    Reply, 
    Like, 
    Repost, 
    Notification, 
    Hashtag, 
    ThreadHashtag,
    SearchLog,
    SuggestedUser,
    AdminAction,
    MediaStorage,
    Session,
    Trend,
    APIRateLimit,
    Setting,
    Profile
)

class CommentTypeFilter(admin.SimpleListFilter):
    title = 'Comment Type'
    parameter_name = 'comment_type'

    def lookups(self, request, model_admin):
        return (
            ('comment', 'Comments (Top-level)'),
            ('reply', 'Replies (Nested)'),
        )

    def queryset(self, request, queryset):
        if self.value() == 'comment':
            return queryset.filter(parent__isnull=True)
        if self.value() == 'reply':
            return queryset.filter(parent__isnull=False)
        return queryset

class ReplyInline(admin.TabularInline):
    model = Reply
    extra = 0
    readonly_fields = ['created_at']
    fields = ['author', 'content', 'parent', 'created_at']

class LikeInline(admin.TabularInline):
    model = Like
    extra = 0
    readonly_fields = ['created_at']
    fields = ['user', 'created_at']

class ThreadHashtagInline(admin.TabularInline):
    model = ThreadHashtag
    extra = 0

@admin.register(Thread)
class ThreadAdmin(admin.ModelAdmin):
    list_display = ['id', 'author', 'content_preview', 'media_thumbnail', 'media_filename', 'has_media', 'created_at', 'is_featured', 'like_count', 'reply_count', 'hashtags_display']
    list_filter = ['is_featured', 'created_at', 'author']
    search_fields = ['content', 'author__username']
    readonly_fields = ['created_at', 'updated_at', 'like_count', 'reply_count', 'media_preview']
    inlines = [ReplyInline, LikeInline, ThreadHashtagInline]
    actions = ['feature_threads', 'unfeature_threads', 'view_thread_stats']
    list_per_page = 25
    date_hierarchy = 'created_at'
    fieldsets = (
        ('Basic Information', {
            'fields': ('author', 'content', 'is_featured')
        }),
        ('Media', {
            'fields': ('media', 'media_preview'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def content_preview(self, obj):
        return obj.content[:100] + '...' if len(obj.content) > 100 else obj.content
    content_preview.short_description = 'Content'
    
    def media_thumbnail(self, obj):
        if obj.media:
            if obj.media.name.lower().endswith(('.jpg', '.jpeg', '.png', '.gif', '.webp')):
                return "🖼️ Image"
            else:
                return "📎 File"
        return "—"
    media_thumbnail.short_description = 'Media'
    
    def media_filename(self, obj):
        if obj.media:
            return obj.media.name.split('/')[-1]  # Get just the filename
        return "—"
    media_filename.short_description = 'Media File'
    
    def has_media(self, obj):
        return bool(obj.media)
    has_media.short_description = 'Has Media'
    
    def media_preview(self, obj):
        if obj.media:
            if obj.media.name.lower().endswith(('.jpg', '.jpeg', '.png', '.gif', '.webp')):
                return f'<img src="{obj.media.url}" style="max-width: 200px; max-height: 200px;" />'
            else:
                return f'<a href="{obj.media.url}" target="_blank">View Media File</a>'
        return "No media"
    media_preview.short_description = 'Media Preview'
    media_preview.allow_tags = True
    
    def like_count(self, obj):
        return obj.like_set.count()
    like_count.short_description = 'Likes'
    
    def reply_count(self, obj):
        return obj.replies.count()
    reply_count.short_description = 'Replies'
    
    def hashtags_display(self, obj):
        hashtags = obj.threadhashtag_set.all()
        if hashtags:
            return ', '.join([f'#{hashtag.hashtag.tag}' for hashtag in hashtags[:3]])
        return "No hashtags"
    hashtags_display.short_description = 'Hashtags'
    
    def feature_threads(self, request, queryset):
        queryset.update(is_featured=True)
        self.message_user(request, f"{queryset.count()} threads were featured.")
    feature_threads.short_description = "Mark selected threads as featured"
    
    def unfeature_threads(self, request, queryset):
        queryset.update(is_featured=False)
        self.message_user(request, f"{queryset.count()} threads were unfeatured.")
    unfeature_threads.short_description = "Remove featured status from selected threads"
    
    def copy_thread_content(self, request, queryset):
        if queryset.count() == 1:
            thread = queryset.first()
            return f"Thread content: {thread.content}"
        else:
            self.message_user(request, "Please select only one thread to copy content.")
    copy_thread_content.short_description = "Copy thread content"
    
    def view_thread_stats(self, request, queryset):
        total_likes = sum(thread.like_set.count() for thread in queryset)
        total_replies = sum(thread.replies.count() for thread in queryset)
        self.message_user(request, f"Selected threads: {queryset.count()}, Total likes: {total_likes}, Total replies: {total_replies}")
    view_thread_stats.short_description = "View thread statistics"

@admin.register(Reply)
class ReplyAdmin(admin.ModelAdmin):
    list_display = ['id', 'author', 'content_preview', 'thread', 'is_top_level_comment', 'parent', 'created_at']
    list_filter = [CommentTypeFilter, 'created_at', 'parent', 'author']
    search_fields = ['content', 'author__username', 'thread__content']
    readonly_fields = ['created_at']
    list_per_page = 50
    
    def content_preview(self, obj):
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    content_preview.short_description = 'Content'
    
    def is_top_level_comment(self, obj):
        return "Comment" if obj.parent is None else "Reply"
    is_top_level_comment.short_description = 'Type'
    is_top_level_comment.admin_order_field = 'parent'

@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'thread', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username', 'thread__content']
    readonly_fields = ['created_at']

@admin.register(Repost)
class RepostAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'thread', 'comment_preview', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username', 'thread__content', 'comment']
    readonly_fields = ['created_at']
    
    def comment_preview(self, obj):
        if not obj.comment:
            return "No comment"
        return obj.comment[:50] + '...' if len(obj.comment) > 50 else obj.comment
    comment_preview.short_description = 'Comment'

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['id', 'recipient', 'sender', 'type', 'thread', 'is_read', 'created_at']
    list_filter = ['type', 'is_read', 'created_at']
    search_fields = ['recipient__username', 'sender__username']
    readonly_fields = ['created_at']
    actions = ['mark_as_read', 'mark_as_unread']
    
    def mark_as_read(self, request, queryset):
        queryset.update(is_read=True)
        self.message_user(request, f"{queryset.count()} notifications were marked as read.")
    mark_as_read.short_description = "Mark selected notifications as read"
    
    def mark_as_unread(self, request, queryset):
        queryset.update(is_read=False)
        self.message_user(request, f"{queryset.count()} notifications were marked as unread.")
    mark_as_unread.short_description = "Mark selected notifications as unread"

@admin.register(Hashtag)
class HashtagAdmin(admin.ModelAdmin):
    list_display = ['id', 'tag', 'usage_count']
    list_filter = ['usage_count']
    search_fields = ['tag']
    readonly_fields = []
    inlines = [ThreadHashtagInline]

@admin.register(ThreadHashtag)
class ThreadHashtagAdmin(admin.ModelAdmin):
    list_display = ['id', 'thread', 'hashtag']
    list_filter = ['hashtag']
    search_fields = ['thread__content', 'hashtag__tag']

@admin.register(SearchLog)
class SearchLogAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'query', 'searched_at']
    list_filter = ['searched_at']
    search_fields = ['user__username', 'query']
    readonly_fields = ['searched_at']

@admin.register(SuggestedUser)
class SuggestedUserAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'suggested', 'reason', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username', 'suggested__username', 'reason']
    readonly_fields = ['created_at']

@admin.register(AdminAction)
class AdminActionAdmin(admin.ModelAdmin):
    list_display = ['id', 'admin', 'action_type', 'target_user', 'target_thread', 'timestamp']
    list_filter = ['action_type', 'timestamp']
    search_fields = ['admin__username', 'target_user__username', 'action_type']
    readonly_fields = ['timestamp']

@admin.register(MediaStorage)
class MediaStorageAdmin(admin.ModelAdmin):
    list_display = ['id', 'uploader', 'media_type', 'size', 'created_at']
    list_filter = ['media_type', 'created_at']
    search_fields = ['uploader__username']
    readonly_fields = ['created_at']

@admin.register(Session)
class SessionAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'token_preview', 'created_at', 'expires_at']
    list_filter = ['created_at', 'expires_at']
    search_fields = ['user__username', 'token']
    readonly_fields = ['created_at']
    
    def token_preview(self, obj):
        return obj.token[:10] + '...' if len(obj.token) > 10 else obj.token
    token_preview.short_description = 'Token'

@admin.register(Trend)
class TrendAdmin(admin.ModelAdmin):
    list_display = ['id', 'hashtag', 'score', 'recorded_at']
    list_filter = ['recorded_at']
    search_fields = ['hashtag__tag']
    readonly_fields = ['recorded_at']

@admin.register(APIRateLimit)
class APIRateLimitAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'request_count', 'window_start']
    list_filter = ['window_start']
    search_fields = ['user__username']

@admin.register(Setting)
class SettingAdmin(admin.ModelAdmin):
    list_display = ['user', 'email_notifications', 'password_reset_enabled', 'passkey_enabled', 'two_factor_auth', 'updated_at']
    list_filter = ['email_notifications', 'password_reset_enabled', 'passkey_enabled', 'two_factor_auth', 'updated_at']
    search_fields = ['user__username']
    readonly_fields = ['updated_at']

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'bio_preview', 'location', 'follower_count', 'following_count', 'joined_date']
    list_filter = ['joined_date']
    search_fields = ['user__username', 'bio', 'location']
    readonly_fields = ['joined_date']
    
    def bio_preview(self, obj):
        return obj.bio[:50] + '...' if len(obj.bio) > 50 else obj.bio
    bio_preview.short_description = 'Bio'
    
    def follower_count(self, obj):
        return obj.followers.count()
    follower_count.short_description = 'Followers'
    
    def following_count(self, obj):
        return obj.user.following.count()
    following_count.short_description = 'Following'
