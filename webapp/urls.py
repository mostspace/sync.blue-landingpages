from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path
from django.conf.urls.i18n import i18n_patterns
from django.views.generic.base import RedirectView
from django.contrib.sitemaps.views import sitemap

from main import views
from main.sitemaps import StaticViewSitemap, AppDetailViewSitemap, SyncAppsDetailViewSitemap, CombinationDetailViewSitemap

apps_sitemaps = {
    'static': StaticViewSitemap,
    'app_detail': AppDetailViewSitemap,
}

sync_sitemaps = {
    'sync_apps_detail': SyncAppsDetailViewSitemap,
}

urlpatterns = i18n_patterns(
    path('', RedirectView.as_view(url='/apps/', permanent=True)),
    path('sblpadmin/', admin.site.urls),
    path('apps/', views.app_list, name='app_list'),
    path('app/<slug:slug>/', views.app_detail, name='app_detail'),
    path('lp/reviews/', views.reviews, name='reviews'),
    # path('apps/compatible/', views.compatible_apps, name='apps_compatible'),
    path(
        'sync/<slug:slug1>/<slug:slug2>/',
        views.sync_apps_detail,
        name='sync_apps_detail'
    ),
    path('lp/<slug:slug1>/<slug:slug2>/', views.combination_detail, name='lp_view_app1_feature'),
    path('lp/<slug:slug1>/<slug:slug2>/<slug:slug3>/', views.combination_detail, name='lp_view'),
    path(
        'lp/sitemap.xml',
        sitemap,
        {
            'sitemaps': {
                'combination_detail': CombinationDetailViewSitemap
            }
        },
        name='django.contrib.sitemaps.views.sitemap'
    ),
    path(
        'apps/sitemap.xml',
        sitemap,
        {
            'sitemaps': apps_sitemaps
        },
        name='django.contrib.sitemaps.views.sitemap'
    ),
    path(
        'sync/sitemap.xml',
        sitemap,
        {
            'sitemaps': sync_sitemaps
        },
        name='django.contrib.sitemaps.views.sitemap'
    ),
    prefix_default_language=False
)

urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
