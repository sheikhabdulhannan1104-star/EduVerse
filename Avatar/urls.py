from django.contrib import admin
from django.urls import include, path
from django.conf import settings
from django.conf.urls.static import static
from django.http import HttpResponse
from django.views.static import serve
from django.contrib.staticfiles.views import serve as static_serve


def root_health(request):
    """Root endpoint for Railway health checks - responds immediately"""
    return HttpResponse("OK", status=200, content_type="text/plain")


urlpatterns = [
    path('health/', root_health, name='health_check'),
    path('admin/', admin.site.urls),
    path('', include('App.urls')),
    path('', include('pwa.urls')),
]

# Serve media files in production
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
else:
    # In production, serve media files directly
    urlpatterns += [
        path('media/<path:path>', serve, {'document_root': settings.MEDIA_ROOT}),
    ]