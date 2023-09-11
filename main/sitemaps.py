from django.contrib.sitemaps import Sitemap
from django.urls import reverse
from itertools import combinations
from main.models import App


class StaticViewSitemap(Sitemap):
    changefreq = "daily"
    priority = 1.0
    protocol = "https"

    def items(self):
        return ['app_list',]

    def location(self, item):
        return reverse(item)


class AppDetailViewSitemap(Sitemap):
    changefreq = "daily"
    priority = 1.0
    protocol = "https"

    def items(self):
        return App.objects.all()

    def location(self, obj):
        return reverse('app_detail', args=[obj.slug])


class SyncAppsDetailViewSitemap(Sitemap):
    changefreq = "daily"
    priority = 1.0
    protocol = "https"

    def items(self):
        apps = App.objects.all()
        return [(app1, app2) for app1 in apps for app2 in apps if app1.id < app2.id]

    def location(self, obj):
        app1, app2 = obj
        return reverse('sync_apps_detail', args=[app1.slug, app2.slug])
