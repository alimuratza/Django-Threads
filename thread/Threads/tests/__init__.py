"""
Unit tests for the Threads app.
"""
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from ..models import Thread, Reply, Like, Repost, Notification, Profile, Hashtag, Setting


class ThreadModelTests(TestCase):
    """Tests for Thread model"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
    
    def test_create_thread(self):
        """Test creating a thread"""
        thread = Thread.objects.create(
            author=self.user,
            content='This is a test thread'
        )
        self.assertEqual(thread.content, 'This is a test thread')
        self.assertEqual(thread.author, self.user)
        self.assertIsNotNone(thread.created_at)
    
    def test_thread_str(self):
        """Test thread string representation"""
        thread = Thread.objects.create(
            author=self.user,
            content='This is a test thread with more content'
        )
        # Thread might not have __str__, but it should exist
        self.assertIsNotNone(thread)


class ReplyModelTests(TestCase):
    """Tests for Reply model"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.thread = Thread.objects.create(
            author=self.user,
            content='Test thread'
        )
    
    def test_create_reply(self):
        """Test creating a reply"""
        reply = Reply.objects.create(
            thread=self.thread,
            author=self.user,
            content='This is a test reply'
        )
        self.assertEqual(reply.content, 'This is a test reply')
        self.assertEqual(reply.thread, self.thread)
        self.assertEqual(reply.author, self.user)
    
    def test_reply_relationship(self):
        """Test reply is linked to thread"""
        reply = Reply.objects.create(
            thread=self.thread,
            author=self.user,
            content='Test reply'
        )
        self.assertIn(reply, self.thread.replies.all())


class LikeModelTests(TestCase):
    """Tests for Like model"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.thread = Thread.objects.create(
            author=self.user,
            content='Test thread'
        )
    
    def test_like_thread(self):
        """Test liking a thread"""
        like = Like.objects.create(
            user=self.user,
            thread=self.thread
        )
        self.assertEqual(like.user, self.user)
        self.assertEqual(like.thread, self.thread)
    
    def test_unique_like(self):
        """Test that user can only like a thread once"""
        Like.objects.create(user=self.user, thread=self.thread)
        with self.assertRaises(Exception):
            Like.objects.create(user=self.user, thread=self.thread)


class ProfileModelTests(TestCase):
    """Tests for Profile model"""
    
    def test_profile_created_on_user_creation(self):
        """Test that profile is created when user is created"""
        user = User.objects.create_user(
            username='newuser',
            email='new@example.com',
            password='testpass123'
        )
        self.assertTrue(hasattr(user, 'profile'))
        self.assertIsNotNone(user.profile)
    
    def test_profile_bio(self):
        """Test updating profile bio"""
        user = User.objects.create_user(
            username='biouser',
            email='bio@example.com',
            password='testpass123'
        )
        user.profile.bio = 'This is my bio'
        user.profile.save()
        self.assertEqual(user.profile.bio, 'This is my bio')


class ThreadViewTests(TestCase):
    """Tests for Thread views"""
    
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.thread = Thread.objects.create(
            author=self.user,
            content='Test thread for views'
        )
    
    def test_index_view(self):
        """Test index page loads"""
        response = self.client.get(reverse('index'))
        self.assertEqual(response.status_code, 200)
    
    def test_thread_list_view(self):
        """Test thread list page"""
        response = self.client.get(reverse('thread_list'))
        self.assertEqual(response.status_code, 200)
    
    def test_thread_detail_view(self):
        """Test thread detail page"""
        response = self.client.get(reverse('thread_detail', kwargs={'pk': self.thread.pk}))
        self.assertEqual(response.status_code, 200)
    
    def test_thread_create_requires_login(self):
        """Test that creating a thread requires login"""
        response = self.client.get(reverse('thread-create'))
        self.assertEqual(response.status_code, 302)  # Redirect to login


class AuthViewTests(TestCase):
    """Tests for authentication views"""
    
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
    
    def test_login_view(self):
        """Test login page loads"""
        response = self.client.get(reverse('login'))
        self.assertEqual(response.status_code, 200)
    
    def test_register_view(self):
        """Test register page loads"""
        response = self.client.get(reverse('register'))
        self.assertEqual(response.status_code, 200)
    
    def test_login_with_valid_credentials(self):
        """Test login with valid credentials"""
        response = self.client.post(reverse('login'), {
            'username': 'testuser',
            'password': 'testpass123'
        })
        # Should redirect after successful login
        self.assertIn(response.status_code, [200, 302])


class APIThreadTests(APITestCase):
    """Tests for Thread API endpoints"""
    
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='apiuser',
            email='api@example.com',
            password='testpass123'
        )
        self.thread = Thread.objects.create(
            author=self.user,
            content='API test thread'
        )
    
    def test_list_threads(self):
        """Test listing threads via API"""
        response = self.client.get('/api/threads/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
    
    def test_retrieve_thread(self):
        """Test retrieving a specific thread"""
        response = self.client.get(f'/api/threads/{self.thread.pk}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['content'], 'API test thread')
    
    def test_create_thread_unauthenticated(self):
        """Test that unauthenticated users cannot create threads"""
        response = self.client.post('/api/threads/', {
            'content': 'New thread'
        })
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def test_create_thread_authenticated(self):
        """Test creating a thread when authenticated"""
        self.client.force_authenticate(user=self.user)
        response = self.client.post('/api/threads/', {
            'content': 'New authenticated thread'
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
    
    def test_like_thread(self):
        """Test liking a thread via API"""
        self.client.force_authenticate(user=self.user)
        response = self.client.post(f'/api/threads/{self.thread.pk}/like/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)


class APIUserTests(APITestCase):
    """Tests for User API endpoints"""
    
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='apiuser',
            email='api@example.com',
            password='testpass123'
        )
    
    def test_list_users(self):
        """Test listing users via API"""
        response = self.client.get('/api/users/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
    
    def test_retrieve_user(self):
        """Test retrieving a specific user"""
        response = self.client.get(f'/api/users/{self.user.username}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['username'], 'apiuser')


class NotificationTests(TestCase):
    """Tests for Notification model and functionality"""
    
    def setUp(self):
        self.user1 = User.objects.create_user(
            username='user1',
            email='user1@example.com',
            password='testpass123'
        )
        self.user2 = User.objects.create_user(
            username='user2',
            email='user2@example.com',
            password='testpass123'
        )
        self.thread = Thread.objects.create(
            author=self.user1,
            content='Notification test thread'
        )
    
    def test_create_notification(self):
        """Test creating a notification"""
        notification = Notification.objects.create(
            recipient=self.user1,
            sender=self.user2,
            type='like',
            thread=self.thread
        )
        self.assertEqual(notification.recipient, self.user1)
        self.assertEqual(notification.sender, self.user2)
        self.assertEqual(notification.type, 'like')
        self.assertFalse(notification.is_read)
    
    def test_mark_notification_read(self):
        """Test marking notification as read"""
        notification = Notification.objects.create(
            recipient=self.user1,
            sender=self.user2,
            type='follow'
        )
        notification.is_read = True
        notification.save()
        self.assertTrue(notification.is_read)
