# Views package for Threads app
# Split into multiple modules for better organization

from .base import index, handler404, handler500
from .threads import (
    ThreadListView, ThreadDetailView, ThreadCreateView, 
    ThreadUpdateView, ThreadDeleteView, UserThreadListView,
    thread_interaction, like_thread, reply_thread, repost_thread,
    like_reply, report_thread
)
from .auth import (
    login_view, logout_view, register, verify_2fa, 
    login_success_view, switch_account, logout_and_save_account
)
from .profile import (
    profile_view, UserProfileView, UserSettingsView,
    follow_user, unfollow_user
)
from .social import (
    NotificationsListView, mark_notification_read, mark_all_read,
    HashtagThreadListView, follow_hashtag, unfollow_hashtag,
    search_view, ExploreView
)
from .replies import ReplyUpdateView, ReplyDeleteView
from .pages import (
    AboutView, TermsView, PrivacyView, CommunityGuidelinesView,
    CookiePolicyView, CopyrightView, ContactView
)

__all__ = [
    # Base
    'index', 'handler404', 'handler500',
    # Threads
    'ThreadListView', 'ThreadDetailView', 'ThreadCreateView',
    'ThreadUpdateView', 'ThreadDeleteView', 'UserThreadListView',
    'thread_interaction', 'like_thread', 'reply_thread', 'repost_thread',
    'like_reply', 'report_thread',
    # Auth
    'login_view', 'logout_view', 'register', 'verify_2fa',
    'login_success_view', 'switch_account', 'logout_and_save_account',
    # Profile
    'profile_view', 'UserProfileView', 'UserSettingsView',
    'follow_user', 'unfollow_user',
    # Social
    'NotificationsListView', 'mark_notification_read', 'mark_all_read',
    'HashtagThreadListView', 'follow_hashtag', 'unfollow_hashtag',
    'search_view', 'ExploreView',
    # Replies
    'ReplyUpdateView', 'ReplyDeleteView',
    # Pages
    'AboutView', 'TermsView', 'PrivacyView', 'CommunityGuidelinesView',
    'CookiePolicyView', 'CopyrightView', 'ContactView',
]
