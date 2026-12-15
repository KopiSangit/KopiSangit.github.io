from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path

from site_content import views as site_views

urlpatterns = [
    path("", site_views.home, name="home"),
    path("dashboard/", include("dashboard.urls")),
    path("<str:lang>/", site_views.home, name="home_lang"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

