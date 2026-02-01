"""
Thread-related views for the Threads app.
Handles CRUD operations and interactions for threads.
"""
import re
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.models import User
from django.contrib import messages
from django.urls import reverse, reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.http import JsonResponse
from django.db.models import Count
from django.utils import timezone
from datetime import timedelta

from ..models import (
    Thread, Reply, Like, Repost, Notification, 
    Hashtag, ThreadHashtag, ThreadMedia
)
from ..forms import ThreadForm, ReplyForm, RepostForm, ThreadInteractionForm


class ThreadListView(ListView):
    """List view for threads with pagination"""
    model = Thread
    template_name = 'thread_list.html'
    context_object_name = 'threads'
    ordering = ['-created_at']
    paginate_by = 10
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'All Threads'
        
        if self.request.user.is_authenticated:
            for thread in context['threads']:
                thread.is_liked = Like.objects.filter(
                    user=self.request.user, thread=thread
                ).exists()
                thread.like_count = Like.objects.filter(thread=thread).count()
        
        context['trending_hashtags'] = Hashtag.objects.order_by('-usage_count')[:8]
        
        if self.request.user.is_authenticated:
            following_profiles = self.request.user.following.all()
            following_ids = [profile.user.id for profile in following_profiles]
            following_ids.append(self.request.user.id)
            context['suggested_users'] = User.objects.exclude(
                id__in=following_ids
            ).exclude(id=self.request.user.id)[:8]
        else:
            context['suggested_users'] = User.objects.all()[:8]
        
        context['form'] = ThreadForm()
        return context


class UserThreadListView(ListView):
    """View for displaying threads from a specific user"""
    model = Thread
    template_name = 'user_threads.html'
    context_object_name = 'threads'
    paginate_by = 10
    
    def get_queryset(self):
        user = get_object_or_404(User, username=self.kwargs.get('username'))
        return Thread.objects.filter(author=user).order_by('-created_at')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = get_object_or_404(User, username=self.kwargs.get('username'))
        context['profile_user'] = user
        context['title'] = f"{user.username}'s Threads"
        return context


class ThreadDetailView(DetailView):
    """Detailed view of a single thread with its replies"""
    model = Thread
    template_name = 'thread_detail.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        thread = self.get_object()
        
        replies = Reply.objects.filter(thread=thread, parent=None).order_by('created_at')
        
        like_status = False
        if self.request.user.is_authenticated:
            like_status = Like.objects.filter(
                user=self.request.user, thread=thread
            ).exists()
        
        context['replies'] = replies
        context['like_status'] = like_status
        context['reply_form'] = ReplyForm()
        context['repost_form'] = RepostForm()
        context['interaction_form'] = ThreadInteractionForm(initial={'thread_id': thread.id})
        
        # Notification for thread view
        user = self.request.user
        if user.is_authenticated and user != thread.author:
            now = timezone.now()
            one_day_ago = now - timedelta(days=1)
            recent_view = Notification.objects.filter(
                recipient=thread.author,
                sender=user,
                type='view',
                thread=thread,
                created_at__gte=one_day_ago
            ).exists()
            if not recent_view:
                Notification.objects.create(
                    recipient=thread.author,
                    sender=user,
                    type='view',
                    thread=thread
                )
        
        context['media_files'] = thread.media_files.all()
        return context


class ThreadCreateView(LoginRequiredMixin, CreateView):
    """View for creating a new thread"""
    model = Thread
    form_class = ThreadForm
    template_name = 'thread_form.html'
    success_url = reverse_lazy('thread_list')
    
    def form_valid(self, form):
        form.instance.author = self.request.user
        response = super().form_valid(form)
        
        # Save multiple media files
        media_files = self.request.FILES.getlist('media_files')
        for file in media_files:
            ThreadMedia.objects.create(thread=self.object, file=file)
        
        # Process hashtags
        if 'hashtags' in form.cleaned_data and form.cleaned_data['hashtags']:
            hashtag_text = form.cleaned_data['hashtags']
            hashtag_list = re.findall(r'#(\w+)', hashtag_text)
            for tag_name in hashtag_list:
                tag_name = tag_name.lower()
                hashtag, created = Hashtag.objects.get_or_create(tag=tag_name)
                if created:
                    hashtag.usage_count = 1
                else:
                    hashtag.usage_count += 1
                hashtag.save()
                ThreadHashtag.objects.create(thread=self.object, hashtag=hashtag)
        
        messages.success(self.request, 'Your thread has been created!')
        return response
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Create Thread'
        return context


class ThreadUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    """View for updating an existing thread"""
    model = Thread
    form_class = ThreadForm
    template_name = 'thread_form.html'
    
    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)
    
    def test_func(self):
        thread = self.get_object()
        return self.request.user == thread.author
    
    def get_success_url(self):
        return reverse('thread_detail', kwargs={'pk': self.object.pk})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Update Thread'
        return context


class ThreadDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    """View for deleting an existing thread"""
    model = Thread
    template_name = 'thread_confirm_delete.html'
    success_url = reverse_lazy('thread_list')
    
    def test_func(self):
        thread = self.get_object()
        return self.request.user == thread.author
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Delete Thread'
        return context


@login_required
def like_thread(request, pk):
    """Handle thread likes/unlikes via POST requests"""
    thread = get_object_or_404(Thread, pk=pk)
    like, created = Like.objects.get_or_create(user=request.user, thread=thread)
    
    if not created:
        like.delete()
        liked = False
    else:
        liked = True
        if thread.author != request.user:
            Notification.objects.create(
                recipient=thread.author,
                sender=request.user,
                type='like',
                thread=thread
            )
    
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        like_count = Like.objects.filter(thread=thread).count()
        return JsonResponse({'liked': liked, 'like_count': like_count})
    
    return redirect('thread_detail', pk=pk)


@login_required
def reply_thread(request, pk):
    """Handle creating replies to threads"""
    thread = get_object_or_404(Thread, pk=pk)
    
    if request.method == 'POST':
        form = ReplyForm(request.POST)
        if form.is_valid():
            reply = form.save(commit=False)
            reply.author = request.user
            reply.thread = thread
            
            parent_id = request.POST.get('parent_id')
            if parent_id:
                parent = get_object_or_404(Reply, id=parent_id)
                reply.parent = parent
            
            reply.save()
            
            if reply.parent and reply.parent.author != request.user:
                Notification.objects.create(
                    recipient=reply.parent.author,
                    sender=request.user,
                    type='reply',
                    thread=thread,
                    reply=reply
                )
            elif thread.author != request.user:
                Notification.objects.create(
                    recipient=thread.author,
                    sender=request.user,
                    type='reply',
                    thread=thread,
                    reply=reply
                )
            
            messages.success(request, 'Your reply has been added!')
            return redirect('thread_detail', pk=pk)
    
    return redirect('thread_detail', pk=pk)


@login_required
def repost_thread(request, pk):
    """Handle reposting threads with optional comments"""
    thread = get_object_or_404(Thread, pk=pk)
    
    if request.method == 'POST':
        form = RepostForm(request.POST)
        if form.is_valid():
            repost = form.save(commit=False)
            repost.user = request.user
            repost.thread = thread
            repost.save()
            
            if thread.author != request.user:
                Notification.objects.create(
                    recipient=thread.author,
                    sender=request.user,
                    type='repost',
                    thread=thread
                )
            messages.success(request, 'Thread reposted successfully!')
            return redirect('profile', username=request.user.username)
    else:
        form = RepostForm()
    
    return render(request, 'repost_form.html', {
        'thread': thread,
        'form': form,
        'title': 'Repost Thread'
    })


@login_required
def like_reply(request, pk):
    """Handle reply likes/unlikes"""
    reply = get_object_or_404(Reply, pk=pk)
    like, created = Like.objects.get_or_create(user=request.user, reply=reply)
    
    if not created:
        like.delete()
        liked = False
    else:
        liked = True
        if reply.author != request.user:
            Notification.objects.create(
                recipient=reply.author,
                sender=request.user,
                type='like',
                thread=reply.thread,
                reply=reply
            )
    
    like_count = Like.objects.filter(reply=reply).count()
    return JsonResponse({'liked': liked, 'likes_count': like_count})


def report_thread(request, pk):
    """Simple placeholder view for reporting a thread."""
    thread = get_object_or_404(Thread, pk=pk)
    messages.info(request, 'Thread has been reported. Thank you!')
    return redirect('thread_detail', pk=pk)


# Helper functions for thread interactions
def _handle_like_interaction(user, thread):
    """Process a like/unlike interaction on a thread"""
    like, created = Like.objects.get_or_create(user=user, thread=thread)
    
    if not created:
        like.delete()
    elif thread.author != user:
        Notification.objects.create(
            recipient=thread.author,
            sender=user,
            type='like',
            thread=thread
        )


def _handle_comment_interaction(user, thread, comment_content):
    """Process adding a comment/reply to a thread"""
    if not comment_content:
        return False
    
    reply = Reply(author=user, thread=thread, content=comment_content)
    reply.save()
    
    if thread.author != user:
        Notification.objects.create(
            recipient=thread.author,
            sender=user,
            type='reply',
            thread=thread
        )
    return True


def _handle_repost_interaction(user, thread, repost_comment):
    """Process reposting a thread with optional comment"""
    repost = Repost(user=user, thread=thread, comment=repost_comment or '')
    repost.save()
    
    if thread.author != user:
        Notification.objects.create(
            recipient=thread.author,
            sender=user,
            type='repost',
            thread=thread
        )
    return True


def _handle_share_interaction(user, thread, share_platforms, share_message):
    """Process sharing a thread to external platforms"""
    if not share_platforms:
        return False
    return True


@login_required
def thread_interaction(request, pk):
    """Handle multiple thread interactions from a single form."""
    thread = get_object_or_404(Thread, pk=pk)
    
    if request.method == 'POST':
        form = ThreadInteractionForm(request.POST)
        
        if form.is_valid():
            interaction_type = form.cleaned_data.get('interaction_type')
            
            if interaction_type == 'like':
                _handle_like_interaction(request.user, thread)
            elif interaction_type == 'comment':
                comment_content = form.cleaned_data.get('comment_content')
                if _handle_comment_interaction(request.user, thread, comment_content):
                    messages.success(request, 'Your comment has been added!')
                else:
                    messages.error(request, 'Comment cannot be empty')
            elif interaction_type == 'repost':
                repost_comment = form.cleaned_data.get('repost_comment')
                _handle_repost_interaction(request.user, thread, repost_comment)
                messages.success(request, 'Thread reposted successfully!')
            elif interaction_type == 'share':
                share_platforms = form.cleaned_data.get('share_platforms')
                share_message = form.cleaned_data.get('share_message')
                if _handle_share_interaction(request.user, thread, share_platforms, share_message):
                    platforms_str = ', '.join(share_platforms)
                    messages.success(request, f'Thread shared on {platforms_str}')
        else:
            messages.error(request, 'There was an error processing your request.')
    
    return redirect('thread_detail', pk=pk)
