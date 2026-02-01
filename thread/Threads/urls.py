from django.contrib import admin
from django.urls import path, reverse_lazy, include
from . import views
from django.contrib.auth import views as auth_views
from .forms import UsernamePasswordResetForm

urlpatterns = [
    # Basic views
    path('', views.index, name='index'),
    path('threads/', views.ThreadListView.as_view(), name='thread_list'),
    path('threads/list/', views.ThreadListView.as_view(), name='thread-list'),
    path('thread/new/', views.ThreadCreateView.as_view(), name='thread-create'),
    path('thread/create/', views.ThreadCreateView.as_view(), name='create_thread'),
    path('thread/<int:pk>/', views.ThreadDetailView.as_view(), name='thread_detail'),
    path('thread/<int:pk>/detail/', views.ThreadDetailView.as_view(), name='thread-detail'),
    path('thread/<int:pk>/update/', views.ThreadUpdateView.as_view(), name='thread-update'),
    path('thread/<int:pk>/delete/', views.ThreadDeleteView.as_view(), name='delete_thread'),
    path('thread/<int:pk>/edit/', views.ThreadUpdateView.as_view(), name='edit_thread'),
    
    # Thread interaction
    path('thread/<int:pk>/like/', views.like_thread, name='thread-like'),
    path('thread/<int:pk>/reply/', views.reply_thread, name='thread_reply'),
    path('thread/<int:pk>/repost/', views.repost_thread, name='repost'),
    path('thread/<int:pk>/interact/', views.thread_interaction, name='thread-interaction'),
    
    # User profiles and threads
    path('user/<str:username>/', views.UserProfileView.as_view(), name='user-profile'),
    path('user/<str:username>/threads/', views.UserThreadListView.as_view(), name='user-threads'),
    path('profile/<str:username>/', views.profile_view, name='profile'),
    
    # Settings
    path('settings/', views.UserSettingsView.as_view(), name='settings'),
    
    # Hashtags
    path('hashtag/<str:tag>/', views.HashtagThreadListView.as_view(), name='hashtag-threads'),
    path('hashtag/<str:tag>/follow/', views.follow_hashtag, name='follow_hashtag'),
    path('hashtag/<str:tag>/unfollow/', views.unfollow_hashtag, name='unfollow_hashtag'),
    
    # Search
    path('search/', views.search_view, name='search'),
    
    # Notifications
    path('notifications/', views.NotificationsListView.as_view(), name='notifications'),
    path('notification/<int:pk>/read/', views.mark_notification_read, name='notification-read'),
    path('notifications/mark_all_read/', views.mark_all_read, name='mark_all_read'),
    
    # Explore
    path('explore/', views.ExploreView.as_view(), name='explore'),
    
    # Static pages
    path('about/', views.AboutView.as_view(), name='about'),
    path('terms/', views.TermsView.as_view(), name='terms'),
    path('privacy/', views.PrivacyView.as_view(), name='privacy'),
    path('community-guidelines/', views.CommunityGuidelinesView.as_view(), name='community_guidelines'),
    path('cookie-policy/', views.CookiePolicyView.as_view(), name='cookie_policy'),
    path('contact/', views.ContactView.as_view(), name='contact'),
    path('copyright/', views.CopyrightView.as_view(), name='copyright'),

    # Authentication Views
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('password-reset/', 
        auth_views.PasswordResetView.as_view(
            template_name='password_reset.html',
            success_url=reverse_lazy('password_reset_done'),
            form_class=UsernamePasswordResetForm
        ), 
        name='password_reset'),
    path('password-reset/done/', 
        auth_views.PasswordResetDoneView.as_view(template_name='password_reset_done.html'), 
        name='password_reset_done'),
    path('password-reset-confirm/<uidb64>/<token>/', 
        auth_views.PasswordResetConfirmView.as_view(template_name='password_reset_confirm.html'), 
        name='password_reset_confirm'),
    path('password-reset-complete/', 
        auth_views.PasswordResetCompleteView.as_view(template_name='password_reset_complete.html'), 
        name='password_reset_complete'),
    path('register/', views.register, name='register'),
    path('password-change/', auth_views.PasswordChangeView.as_view(template_name='password_change.html'), name='password_change'),
    path('password-change/done/', auth_views.PasswordChangeDoneView.as_view(template_name='password_change_done.html'), name='password_change_done'),

    # Reply (comment) edit and delete
    path('reply/<int:pk>/edit/', views.ReplyUpdateView.as_view(), name='edit_reply'),
    path('reply/<int:pk>/delete/', views.ReplyDeleteView.as_view(), name='delete_reply'),
    path('reply/<int:pk>/like/', views.like_reply, name='reply-like'),

    # Follow and unfollow
    path('user/<str:username>/follow/', views.follow_user, name='follow_user'),
    path('user/<str:username>/unfollow/', views.unfollow_user, name='unfollow_user'),

    # Report thread (add this route)
    path('thread/<int:pk>/report/', views.report_thread, name='report_thread'),

    # Account switching
    path('switch_account/', views.switch_account, name='switch_account'),

    # New logout_and_save_account view
    path('logout_and_save_account/', views.logout_and_save_account, name='logout_and_save_account'),

    # Verify 2FA
    path('verify-2fa/', views.verify_2fa, name='verify_2fa'),
    
    # Login success (welcome animation)
    path('login-success/', views.login_success_view, name='login_success'),
]

# Configure error handlers
handler404 = 'Threads.views.handler404'
handler500 = 'Threads.views.handler500'
