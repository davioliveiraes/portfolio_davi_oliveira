from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from .models import Project


class StaticViewSitemap(Sitemap):
    changefreq = "monthly"
    protocol = "https"
    i18n = True
    alternates = True

    def items(self):
        # URLs antigas do site multipágina são redirects 301 e ficam fora do sitemap
        return ["core:home", "core:curriculo"]

    def location(self, item):
        return reverse(item)

    def priority(self, item):
        return 1.0 if item == "core:home" else 0.8


class ProjectSitemap(Sitemap):
    """Uma entrada por página de projeto, nos dois idiomas."""

    changefreq = "monthly"
    priority = 0.7
    protocol = "https"
    i18n = True
    alternates = True

    def items(self):
        return Project.objects.all()
