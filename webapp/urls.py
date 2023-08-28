from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, re_path
from django.conf.urls.i18n import i18n_patterns

from main import views


urlpatterns = i18n_patterns(
    path('sblpadmin/', admin.site.urls),
    path('apps/', views.app_list, name='app_list'),
    prefix_default_language=False
)

urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

