from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path

from site_content import views as site_views

urlpatterns = [
    path("", site_views.home, name="home"),
    path("dashboard/", include("dashboard.urls")),
    path("products/", site_views.products, name="products"),
    path("activities/", site_views.activities, name="activities"),
    path("<str:lang>/", site_views.home, name="home_lang"),
    path("<str:lang>/products/", site_views.products, name="products_lang"),
    path("<str:lang>/activities/", site_views.activities, name="activities_lang"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

