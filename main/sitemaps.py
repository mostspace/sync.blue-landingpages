from django.contrib.sitemaps import Sitemap
from django.urls import reverse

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
