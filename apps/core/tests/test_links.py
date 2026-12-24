from django.conf import settings
from django.urls import reverse
from django.utils.translation import override

import pytest

from apps.core.links import (
    HUB_ICONS,
    RESUME_DOWNLOAD_NAME,
    HubLink,
    get_hub_links,
    get_social_links,
)


@pytest.mark.django_db
class TestHubLinks:
    def test_first_link_is_the_resume_and_the_only_primary(self):
        links = get_hub_links()
        assert isinstance(links[0], HubLink)
        assert links[0].url == reverse("core:curriculo")
        assert links[0].title == "Portfólio & currículo"
        assert [link.primary for link in links] == [True] + [False] * (len(links) - 1)

    def test_approved_buttons_without_duplicate_destinations(self):
        urls = [link.url for link in get_hub_links()]
        curriculo = reverse("core:curriculo")
        assert urls == [
            curriculo,
            f"{curriculo}#projetos",
            "/static/docs/davi-oliveira.pdf",
            f"{curriculo}#contatos",
        ]
        assert len(urls) == len(set(urls))

    def test_resume_button_downloads_the_official_pdf(self):
        pdf = next(link for link in get_hub_links() if link.icon == "download")
        assert pdf.download == RESUME_DOWNLOAD_NAME == "davi-oliveira.pdf"

    def test_resume_pdf_follows_the_language(self):
        for language, name in (
            ("pt-br", "davi-oliveira.pdf"),
            ("en", "en/davi-oliveira.pdf"),
        ):
            with override(language):
                pdf = next(link for link in get_hub_links() if link.icon == "download")
            assert pdf.url == f"/static/docs/{name}"
            assert (settings.BASE_DIR / "static" / "docs" / name).exists()

    def test_social_links_are_external_and_unique(self):
        social = get_social_links()
        assert [link.title for link in social] == [
            "LinkedIn",
            "GitHub",
            "Instagram",
            "YouTube",
        ]
        assert all(link.external and link.url.startswith("https://") for link in social)
        assert len({link.url for link in social}) == len(social)

    def test_every_link_uses_a_known_icon(self):
        links = get_hub_links() + get_social_links()
        assert all(link.icon in HUB_ICONS for link in links)
