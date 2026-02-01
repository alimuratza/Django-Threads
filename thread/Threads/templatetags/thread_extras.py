# thread/Threads/templatetags/thread_extras.py
from django import template

register = template.Library()

@register.filter
def is_followed(user_obj, current_user):
    """
    Returns True if current_user follows user_obj (user_obj.followers is a related manager).
    """
    if not user_obj or not current_user or not current_user.is_authenticated:
        return False
    return user_obj.followers.filter(id=current_user.id).exists()
