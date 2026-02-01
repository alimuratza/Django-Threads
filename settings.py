import os

# ... existing code ...
STATIC_URL = '/static/'
STATICFILES_DIRS = [
    os.path.join(BASE_DIR, 'static'),
]
# Uncomment the following line if you deploy to production:
# STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')
# ... existing code ... 