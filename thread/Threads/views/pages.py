"""
Static page views for the Threads app.
Handles about, terms, privacy, and other informational pages.
"""
from django.shortcuts import render, redirect
from django.contrib import messages
from django.views.generic import TemplateView
from django.core.mail import send_mail
from django.conf import settings


class AboutView(TemplateView):
    """About page view"""
    template_name = 'about.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'About'
        return context


class TermsView(TemplateView):
    """Terms of service page view"""
    template_name = 'terms.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Terms of Service'
        return context


class PrivacyView(TemplateView):
    """Privacy policy page view"""
    template_name = 'privacy.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Privacy Policy'
        return context


class CommunityGuidelinesView(TemplateView):
    """Community guidelines page view"""
    template_name = 'community_guidelines.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Community Guidelines'
        return context


class CookiePolicyView(TemplateView):
    """Cookie policy page view"""
    template_name = 'cookie_policy.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Cookie Policy'
        return context


class CopyrightView(TemplateView):
    """Copyright page view"""
    template_name = 'copyright.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Copyright'
        return context


class ContactView(TemplateView):
    """Contact page view"""
    template_name = 'contact.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Contact Us'
        return context
    
    def post(self, request, *args, **kwargs):
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        subject = request.POST.get('subject', '').strip()
        message = request.POST.get('message', '').strip()
        
        if not all([name, email, subject, message]):
            messages.error(request, 'Please fill in all fields.')
            return self.get(request, *args, **kwargs)
        
        try:
            # Send email (configure in settings)
            full_message = f"From: {name} <{email}>\n\n{message}"
            send_mail(
                subject=f"Contact Form: {subject}",
                message=full_message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[settings.DEFAULT_FROM_EMAIL],
                fail_silently=True,
            )
            messages.success(request, 'Your message has been sent successfully!')
        except Exception as e:
            messages.error(request, 'There was an error sending your message. Please try again.')
        
        return redirect('contact')
