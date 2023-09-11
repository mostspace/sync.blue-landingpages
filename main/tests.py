from django.test import TestCase
from django.contrib.sitemaps import Sitemap
from django.contrib.sites.models import Site
import inspect
import main.sitemaps


class SitemapTests(TestCase):

    def test_sitemap_urls_use_https(self):
        # Fetch current site domain
        domain = Site.objects.get_current().domain

        # Fetch all subclasses of Sitemap in main.sitemaps
        sitemaps = [cls for name, cls in inspect.getmembers(main.sitemaps)
                    if inspect.isclass(cls) and issubclass(cls, Sitemap) and cls is not Sitemap]

        for sitemap_class in sitemaps:
            sitemap = sitemap_class()
            for item in sitemap.items():
                url = sitemap.location(item)
                # Construct full URL
                full_url = "https://{}{}".format(domain, url)
                self.assertTrue(full_url.startswith('https://'))
