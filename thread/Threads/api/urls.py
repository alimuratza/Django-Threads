"""
API URL configuration for the Threads app.
Uses Django REST Framework routers for ViewSets.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    ThreadViewSet, ReplyViewSet, UserViewSet, 
    NotificationViewSet, HashtagViewSet
)

# Create router and register viewsets
router = DefaultRouter()
router.register(r'threads', ThreadViewSet, basename='thread')
router.register(r'replies', ReplyViewSet, basename='reply')
router.register(r'users', UserViewSet, basename='user')
router.register(r'notifications', NotificationViewSet, basename='notification')
router.register(r'hashtags', HashtagViewSet, basename='hashtag')

urlpatterns = [
    path('', include(router.urls)),
]
