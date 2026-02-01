from django.contrib import admin
from django.urls import path, include  # <-- include must be imported
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import redirect

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('Threads.urls')),
    path('api/', include('Threads.api.urls')),  # API endpoints
    path('api-auth/', include('rest_framework.urls')),  # DRF auth
    path('accounts/', include('allauth.urls')),
    path('login/', lambda request: redirect('/accounts/login/')),
    path('signup/', lambda request: redirect('/accounts/signup/')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
