"""
URLs (the Django version of Laravel's routes/web.php).

  /            public one-page site, default language (English)
  /id/         same page in Indonesian
  /dashboard/  the owner's content editor (login required)
"""
from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path

from site_content import views as site_views

urlpatterns = [
    path("", site_views.home, name="home"),
    path("dashboard/", include("dashboard.urls")),
    path("products/", site_views.products, name="products"),
    path("<str:lang>/", site_views.home, name="home_lang"),
    path("<str:lang>/products/", site_views.products, name="products_lang"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
