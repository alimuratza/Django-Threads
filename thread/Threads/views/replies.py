"""
Reply-related views for the Threads app.
Handles reply updates and deletions.
"""
from django.shortcuts import redirect
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib import messages
from django.urls import reverse_lazy
from django.views.generic import UpdateView, DeleteView

from ..models import Reply
from ..forms import ReplyForm


class ReplyUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    """View for updating a reply"""
    model = Reply
    form_class = ReplyForm
    template_name = 'reply_form.html'
    
    def test_func(self):
        reply = self.get_object()
        return self.request.user == reply.author
    
    def get_success_url(self):
        return reverse_lazy('thread-detail', kwargs={'pk': self.object.thread.pk})
    
    def form_valid(self, form):
        messages.success(self.request, 'Reply updated successfully!')
        return super().form_valid(form)


class ReplyDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    """View for deleting a reply"""
    model = Reply
    template_name = 'reply_confirm_delete.html'
    
    def test_func(self):
        reply = self.get_object()
        return self.request.user == reply.author
    
    def get_success_url(self):
        return reverse_lazy('thread-detail', kwargs={'pk': self.object.thread.pk})
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Reply deleted successfully!')
        return super().delete(request, *args, **kwargs)
