from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path
from django.conf.urls.i18n import i18n_patterns
from django.views.generic.base import RedirectView
from django.contrib.sitemaps.views import sitemap

from main import views
from main.sitemaps import StaticViewSitemap, AppDetailViewSitemap

sitemaps = {
    'static': StaticViewSitemap,
    'app_detail': AppDetailViewSitemap,
}

urlpatterns = i18n_patterns(
    path('', RedirectView.as_view(url='/apps/', permanent=True)),
    path('sblpadmin/', admin.site.urls),
    path('apps/', views.app_list, name='app_list'),
    path('app/<slug:slug>/', views.app_detail, name='app_detail'),
    path(
        'sync/<slug:slug1>/<slug:slug2>/',
        views.sync_apps_detail,
        name='sync_apps_detail'
    ),
    path(
        'apps/sitemap.xml',
        sitemap,
        {
            'sitemaps': sitemaps
        },
        name='django.contrib.sitemaps.views.sitemap'
    ),
    prefix_default_language=False
)

urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
