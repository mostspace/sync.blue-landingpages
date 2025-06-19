from django.contrib.sitemaps import Sitemap
from django.urls import reverse
from main.models import App, SyncCombinationAllowed, Combination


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
        syncCombinationAllowed = SyncCombinationAllowed.objects.all()
        obj = []
        for combination in syncCombinationAllowed:
            obj.append((combination.app1, combination.app2))
        return obj

    def location(self, obj):
        app1, app2 = obj
        return reverse('sync_apps_detail', args=[app1.slug, app2.slug])


class CombinationDetailViewSitemap(Sitemap):
    changefreq = "daily"
    priority = 1.0
    protocol = "https"

    def items(self):
        return Combination.objects.exclude(title='', description='')

    def location(self, obj):
        return reverse('lp_view', args=[obj.app1.slug, obj.app2.slug, obj.feature.slug])
