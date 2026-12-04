import json
import re
from smtplib import SMTPException
from unittest.mock import patch

from django.test import Client
from django.urls import reverse
from django.utils.translation import override

import pytest

from apps.core.models import Contact, Project


@pytest.mark.django_db
class TestHomePage:
    """O hub pessoal (link-in-bio) em "/". O portfólio completo mora em /curriculo."""

    def test_home_returns_200(self, client: Client):
        response = client.get(reverse("core:home"))
        assert response.status_code == 200

    def test_home_uses_hub_template(self, client: Client):
        response = client.get(reverse("core:home"))
        templates = [t.name for t in response.templates]
        assert "core/home.html" in templates
        assert "base.html" in templates

    def test_home_links_to_curriculo(self, client: Client):
        html = client.get(reverse("core:home")).content.decode()
        assert f'href="{reverse("core:curriculo")}"' in html

    def test_home_first_button_is_the_resume(self, client: Client):
        html = client.get(reverse("core:home")).content.decode()
        button = html.split('class="hub-button primary"', 1)[1].split("</a>", 1)[0]
        assert f'href="{reverse("core:curriculo")}"' in button
        assert "Portfólio &amp; currículo" in button

    def test_home_buttons_point_to_real_destinations(self, client: Client):
        html = client.get(reverse("core:home")).content.decode()
        buttons = html.split('<nav class="hub-buttons"', 1)[1].split("</nav>", 1)[0]
        curriculo = reverse("core:curriculo")
        for href in (f"{curriculo}#projetos", f"{curriculo}#contatos"):
            assert f'href="{href}"' in buttons
        # PDF oficial, com o mesmo nome de download do resto do site
        assert (
            'href="/static/docs/curriculo.pdf" download="davi-oliveira-profile.pdf"'
            in buttons
        )

    def test_home_buttons_come_right_after_the_short_intro(self, client: Client):
        html = client.get(reverse("core:home")).content.decode()
        main = html.split('id="main-content"', 1)[1]
        # Nada entre a apresentação e os botões: no máximo foto, nome e 2 linhas
        intro = main.split('<nav class="hub-buttons"', 1)[0]
        assert intro.count("<p") == 2
        assert "hub-explore" not in html and "discipline-strip" not in html

    def test_home_social_buttons_open_in_new_tab(self, client: Client):
        html = client.get(reverse("core:home")).content.decode()
        social = html.split('<nav class="hub-social"', 1)[1].split("</nav>", 1)[0]
        for name in ("LinkedIn", "GitHub", "Instagram", "YouTube"):
            assert name in social
        assert social.count('target="_blank" rel="noopener"') == 4

    def test_home_does_not_mention_current_job(self, client: Client):
        html = client.get(reverse("core:home")).content.decode()
        main = html.split('id="main-content"', 1)[1].split("</main>", 1)[0]
        assert "Apex" not in main
        assert "tráfego pago" not in html

    def test_home_has_no_location_line(self, client: Client):
        html = client.get(reverse("core:home")).content.decode()
        main = html.split('id="main-content"', 1)[1].split("</main>", 1)[0]
        assert "Morada Nova" not in main
        assert "hub-location" not in html

    def test_home_has_legacy_hash_redirect_script(self, client: Client):
        html = client.get(reverse("core:home")).content.decode()
        for section in (
            "projetos",
            "habilidades",
            "experiencia",
            "formacao",
            "contatos",
        ):
            assert f"'{section}'" in html
        assert reverse("core:curriculo") in html

    @pytest.mark.parametrize("language,path", [("pt-br", "/"), ("en", "/en/")])
    def test_head_has_canonical_and_hreflang(self, client, language, path, settings):
        with override(language):
            html = client.get(reverse("core:home")).content.decode()
        host = settings.SITE_URL
        assert f'<link rel="canonical" href="{host}{path}">' in html
        assert f'<meta property="og:url" content="{host}{path}">' in html
        assert f'<link rel="alternate" hreflang="pt-br" href="{host}/">' in html
        assert f'<link rel="alternate" hreflang="en" href="{host}/en/">' in html
        assert f'<link rel="alternate" hreflang="x-default" href="{host}/">' in html

    def test_home_shares_header_with_search_menu_and_resume(self, client: Client):
        # O hub usa o mesmo cabeçalho do currículo: busca, tema, menu móvel
        # e o PDF oficial no menu.
        html = client.get(reverse("core:home")).content.decode()
        for element_id in ('id="siteNav"', 'id="paletteTrigger"', 'id="themeToggle"'):
            assert element_id in html
        assert 'aria-controls="mobile-nav"' in html
        assert (
            'href="/static/docs/curriculo.pdf" download="davi-oliveira-profile.pdf"'
            in html
        )

    def test_home_palette_lists_real_projects(self, client: Client):
        response = client.get(reverse("core:home"))
        projects = response.context["palette_projects"]
        assert projects
        assert all(p["id"].startswith("projeto-") for p in projects)
        assert '<script id="palette-projects" type="application/json">' in (
            response.content.decode()
        )


@pytest.mark.django_db
class TestCurriculoPage:
    """A one-page renderiza todas as seções em uma única resposta, em /curriculo."""

    def test_curriculo_returns_200(self, client: Client):
        response = client.get(reverse("core:curriculo"))
        assert response.status_code == 200

    @pytest.mark.parametrize("language", ["pt-br", "en"])
    def test_resume_download_uses_profile_filename(self, client, language):
        with override(language):
            html = client.get(reverse("core:curriculo")).content.decode()
        assert (
            '<a href="/static/docs/curriculo.pdf" '
            'download="davi-oliveira-profile.pdf" id="cvButton"'
        ) in html

    def test_curriculo_uses_one_page_template(self, client: Client):
        response = client.get(reverse("core:curriculo"))
        templates = [t.name for t in response.templates]
        assert "core/curriculo.html" in templates
        assert "base.html" in templates

    def test_curriculo_context_has_all_sections(self, client: Client):
        response = client.get(reverse("core:curriculo"))
        for key in ("experiences", "categories", "projects", "certifications", "form"):
            assert key in response.context

    def test_curriculo_contains_section_anchors(self, client: Client):
        html = client.get(reverse("core:curriculo")).content.decode()
        for anchor in (
            'id="inicio"',
            'id="experiencia"',
            'id="habilidades"',
            'id="projetos"',
            'id="formacao"',
            'id="contatos"',
        ):
            assert anchor in html

    def test_curriculo_renders_seeded_content(self, client: Client):
        html = client.get(reverse("core:curriculo")).content.decode()
        assert "Atalho Prancheta" in html
        assert "iBeize" in html
        assert "Ecommerce Control" not in html

    def test_hero_tech_matches_approved_design(self, client: Client):
        html = client.get(reverse("core:curriculo")).content.decode()
        tech = html.split('class="hero-tech"', 1)[1].split("</p>", 1)[0]
        for name in ("Python", "Django", "FastAPI", "SQL", "IA"):
            assert name in tech

    def test_private_apex_repo_is_not_linked(self, client: Client):
        html = client.get(reverse("core:curriculo")).content.decode()
        apex = html.split("Apex Acelera | Reports</button></h3>", 1)[1]
        apex = apex.split("<template", 1)[0]
        assert "github.com/davioliveiraes/apex-reports" not in html
        # Sem repositório, o único botão é o da demonstração pública
        assert apex.count("<a href=") == 1
        assert 'href="https://apexreports.davioliveira.tech/demo/"' in apex
        assert "Ver demonstração" in apex
        assert "Visitar site" not in apex
        assert "Código" not in apex

    def test_business_project_without_links_shows_text_only(self, client: Client):
        Project.objects.filter(title="Apex Acelera | Reports").update(live_url="")
        html = client.get(reverse("core:curriculo")).content.decode()
        apex = html.split("Apex Acelera | Reports</button></h3>", 1)[1]
        apex = apex.split("<template", 1)[0]
        # Sem repositório nem site: nenhum botão falso, só a indicação textual
        assert "<a href=" not in apex
        assert "Projeto empresarial" in apex

    def test_demo_link_is_labelled_in_english(self, client: Client):
        with override("en"):
            html = client.get(reverse("core:curriculo")).content.decode()
        assert "View demo" in html

    def test_projects_have_stable_anchors_filters_and_details(self, client: Client):
        response = client.get(reverse("core:curriculo"))
        html = response.content.decode()
        projects = response.context["projects"]
        for project in projects:
            assert f'id="projeto-{project.pk}"' in html
            assert f'<template id="tpl-projeto-{project.pk}">' in html
        assert f"{len(projects)} projetos" in html
        assert 'data-filter="all" aria-pressed="true"' in html

    def test_every_project_modal_has_a_mini_readme(self, client: Client):
        response = client.get(reverse("core:curriculo"))
        html = response.content.decode()
        for project in response.context["projects"]:
            modal = html.split(f'<template id="tpl-projeto-{project.pk}">', 1)[1]
            modal = modal.split("</template>", 1)[0]
            assert '<dl class="project-readme">' in modal, project.title
            for label in ("Contexto", "Problema", "Solução", "Habilidades"):
                assert f'<dt class="eyebrow">{label}</dt>' in modal, project.title
            assert project.solution_list[0] in modal
            # O card fora do modal continua como antes, sem o mini README
            card = html.split(f'id="projeto-{project.pk}"', 1)[1]
            assert "project-readme" not in card.split("<template", 1)[0]

    def test_mini_readme_hides_empty_blocks(self, client: Client):
        project = Project.objects.get(title="Atalho Prancheta")
        project.problem = project.skills = ""
        project.save()
        html = client.get(reverse("core:curriculo")).content.decode()
        modal = html.split(f'<template id="tpl-projeto-{project.pk}">', 1)[1]
        modal = modal.split("</template>", 1)[0]
        assert '<dt class="eyebrow">Contexto</dt>' in modal
        assert "Problema" not in modal
        assert "readme-skills" not in modal

        Project.objects.filter(pk=project.pk).update(context="", solution="")
        html = client.get(reverse("core:curriculo")).content.decode()
        modal = html.split(f'<template id="tpl-projeto-{project.pk}">', 1)[1]
        assert "project-readme" not in modal.split("</template>", 1)[0]

    def test_apex_modal_shows_gallery_and_card_keeps_cover(self, client: Client):
        project = Project.objects.get(title="Apex Acelera | Reports")
        html = client.get(reverse("core:curriculo")).content.decode()
        card, modal = html.split(f'id="projeto-{project.pk}"', 1)[1].split(
            f'<template id="tpl-projeto-{project.pk}">', 1
        )
        modal = modal.split("</template>", 1)[0]
        assert "apex-reports.webp" in card
        assert "project-gallery" not in card
        # No modal, a galeria toma o lugar da capa
        assert '<figure class="project-gallery" data-gallery>' in modal
        assert "modal-project-media" not in modal
        assert modal.count("data-gallery-thumb") == 4
        assert 'aria-pressed="true"' in modal
        assert "Tela 4 de 4: Login da equipe" in modal
        assert "apex-reports-login.webp" in modal

    def test_projects_without_gallery_keep_cover_in_modal(self, client: Client):
        project = Project.objects.get(title="Atalho Prancheta")
        html = client.get(reverse("core:curriculo")).content.decode()
        modal = html.split(f'<template id="tpl-projeto-{project.pk}">', 1)[1]
        modal = modal.split("</template>", 1)[0]
        assert '<div class="modal-project-media">' in modal
        assert "project-gallery" not in modal

    def test_mini_readme_in_english(self, client: Client):
        with override("en"):
            html = client.get(reverse("core:curriculo")).content.decode()
        for label in ("Context", "Problem", "Solution", "Skills"):
            assert f'<dt class="eyebrow">{label}</dt>' in html
        assert "The short code never changes" in html
        assert "O código curto nunca muda" not in html

    def test_projects_experience_and_courses_are_drag_carousels(self, client):
        html = client.get(reverse("core:curriculo")).content.decode()
        # Projetos, experiência e cursos: um trilho rolável e focável cada,
        # com setas reais; habilidades e formação continuam em grade
        assert html.count('<div class="carousel" data-carousel>') == 3
        tracks = re.findall(r'<div class="carousel-track ([\w-]+)"[^>]*>', html)
        assert tracks == ["projects-track", "experience-track", "certs-track"]
        for tag in re.findall(r'<div class="carousel-track [^>]*>', html):
            assert 'tabindex="0"' in tag and 'role="region"' in tag
            assert 'aria-roledescription="carrossel"' in tag
        assert html.count('aria-label="Anterior"') == 3
        assert html.count('aria-label="Próximo"') == 3
        assert 'class="skills-grid"' in html
        assert 'class="education-grid"' in html

    def test_every_experience_is_listed_in_full(self, client: Client):
        response = client.get(reverse("core:curriculo"))
        html = response.content.decode()
        experiences = list(response.context["experiences"])
        assert html.count('<article class="experience">') == len(experiences)
        # Nada de atividades escondidas em rolagem interna do card
        assert "exp-details-scroll" not in html
        for experience in experiences:
            assert experience.company in html
            for detail in experience.details_list:
                assert detail.split()[-1] in html
        assert html.count('class="current-label"') == sum(
            e.is_current for e in experiences
        )

    def test_certification_totals_come_from_records(self, client: Client):
        response = client.get(reverse("core:curriculo"))
        certifications = response.context["certifications"]
        hours = sum(cert.hours or 0 for cert in certifications)
        assert response.context["certification_hours"] == hours
        html = response.content.decode()
        assert f"{len(certifications)} certificações · {hours}h" in html
        assert html.count('<article class="cert">') == len(certifications)

    def test_skill_categories_are_all_visible(self, client: Client):
        response = client.get(reverse("core:curriculo"))
        html = response.content.decode()
        categories = list(response.context["categories"])
        assert html.count('<article class="skill">') == len(categories)

    def test_ui_strings_are_translated_json(self, client: Client):
        with override("en"):
            html = client.get(reverse("core:curriculo")).content.decode()
        payload = html.split('<script id="pf-i18n" type="application/json">', 1)[1]
        strings = json.loads(payload.split("</script>", 1)[0])
        assert strings["noResults"] == "No results. Try another term."
        assert strings["switchLanguage"] == "Mudar para Português"

    @pytest.mark.parametrize(
        "language,path", [("pt-br", "/curriculo/"), ("en", "/en/curriculo/")]
    )
    def test_head_has_canonical_and_hreflang(self, client, language, path, settings):
        # A query string (?sent=1) não pode vazar para a URL canônica
        with override(language):
            html = client.get(reverse("core:curriculo") + "?sent=1").content.decode()
        host = settings.SITE_URL
        assert f'<link rel="canonical" href="{host}{path}">' in html
        assert f'<meta property="og:url" content="{host}{path}">' in html
        assert (
            f'<link rel="alternate" hreflang="pt-br" href="{host}/curriculo/">' in html
        )
        assert (
            f'<link rel="alternate" hreflang="en" href="{host}/en/curriculo/">' in html
        )
        assert (
            f'<link rel="alternate" hreflang="x-default" href="{host}/curriculo/">'
            in html
        )

    def test_hero_preserves_identity_and_actions(self, client: Client):
        html = client.get(reverse("core:curriculo")).content.decode()
        hero = html.split('<section id="inicio"', 1)[1].split("</section>", 1)[0]

        assert 'aria-labelledby="hero-title"' in hero
        assert 'id="hero-title"' in hero
        # Fotografia aprovada, com dimensões para não deslocar o layout
        assert "images/profile-editorial.webp" in hero
        assert 'width="1086" height="1448"' in hero
        assert 'alt="Retrato de Davi Oliveira"' in hero
        assert 'href="#projetos"' in hero
        assert 'id="cvButton"' in hero
        assert 'class="hero-tech"' in hero
        assert "hero-circuit" not in hero

    @pytest.mark.parametrize(
        "language,lines",
        [
            ("pt-br", ("Software.", "Dados.", "<em>IA aplicada.</em>")),
            ("en", ("Software.", "Data.", "<em>Applied AI.</em>")),
        ],
    )
    def test_hero_keeps_translated_content(self, client, language, lines):
        with override(language):
            html = client.get(reverse("core:curriculo")).content.decode()
        hero = html.split('<section id="inicio"', 1)[1].split("</section>", 1)[0]
        for line in lines:
            assert line in hero

    @pytest.mark.parametrize("language", ["pt-br", "en"])
    def test_about_does_not_mention_current_job(self, client, language):
        with override(language):
            html = client.get(reverse("core:curriculo")).content.decode()
        about = html.split('class="about-note"', 1)[1].split("</section>", 1)[0]
        assert "Apex" not in about
        # A empresa continua no histórico de experiência
        experience = html.split('id="experiencia"', 1)[1].split("</section>", 1)[0]
        assert "Apex Acelera" in experience

    def test_english_page_translates_interface_and_content(self, client: Client):
        with override("en"):
            html = client.get(reverse("core:curriculo")).content.decode()
        assert "View details for" in html
        assert "Courses & certifications" in html
        assert "Data Science Projects" in html
        assert "Baixar currículo" not in html


@pytest.mark.django_db
class TestFavicon:
    @pytest.mark.parametrize("url_name", ["core:home", "core:curriculo"])
    def test_pages_link_the_brand_icon(self, client: Client, url_name):
        html = client.get(reverse(url_name)).content.decode()
        # Os ícones levam versão no endereço (?v=): navegadores guardam favicon
        # por muito tempo e não veriam uma troca de cor sem ela
        icons = re.findall(
            r'<link rel="(?:icon|apple-touch-icon)" href="([^"]+)"', html
        )
        assert [href.split("?")[0] for href in icons] == [
            "/static/images/favicon-32.png",
            "/static/images/favicon.svg",
            "/static/images/apple-touch-icon.png",
        ]
        assert all("?v=" in href for href in icons)
        assert 'type="image/svg+xml"' in html

    def test_favicon_dot_uses_the_brand_blue(self, settings):
        favicon = settings.STATICFILES_DIRS[0] / "images" / "favicon.svg"
        svg = favicon.read_text(encoding="utf-8")
        assert 'fill="#33adcc"' in svg
        assert "#d32e34" not in svg

    @pytest.mark.parametrize("url_name", ["core:home", "core:curriculo"])
    def test_header_brand_shows_the_icon(self, client: Client, url_name):
        html = client.get(reverse(url_name)).content.decode()
        header = html.split('<header class="header">', 1)[1].split("</header>", 1)[0]
        brand = header.split('class="brand"', 1)[1].split("</a>", 1)[0]
        assert '<svg class="brand-icon"' in brand
        assert 'aria-hidden="true"' in brand
        assert 'aria-label="Davi Oliveira — Hub"' in brand

    @pytest.mark.parametrize("url_name", ["core:home", "core:curriculo"])
    def test_footer_brand_shows_the_icon(self, client: Client, url_name):
        html = client.get(reverse(url_name)).content.decode()
        footer = html.split('<footer class="footer">', 1)[1].split("</footer>", 1)[0]
        brand = footer.split('class="brand"', 1)[1].split("</a>", 1)[0]
        assert '<svg class="brand-icon"' in brand
        assert f'href="{reverse("core:home")}"' in footer

    def test_icon_files_exist(self, settings):
        static_dir = settings.STATICFILES_DIRS[0] / "images"
        for name in ("favicon.svg", "favicon-32.png", "apple-touch-icon.png"):
            assert (static_dir / name).is_file()


@pytest.mark.django_db
class TestSeoEndpoints:
    def test_robots_txt_blocks_admin_and_points_to_sitemap(
        self, client: Client, settings
    ):
        response = client.get("/robots.txt")
        assert response.status_code == 200
        assert response["Content-Type"].startswith("text/plain")
        body = response.content.decode()
        assert "Disallow: /admin/" in body
        assert f"Sitemap: {settings.SITE_URL}/sitemap.xml" in body

    def test_sitemap_lists_home_in_both_languages(self, client: Client, settings):
        response = client.get("/sitemap.xml")
        assert response.status_code == 200
        xml = response.content.decode()
        assert f"<loc>{settings.SITE_URL}/</loc>" in xml
        assert f"<loc>{settings.SITE_URL}/en/</loc>" in xml
        assert 'hreflang="en"' in xml

    def test_sitemap_lists_curriculo_in_both_languages(self, client: Client, settings):
        response = client.get("/sitemap.xml")
        xml = response.content.decode()
        assert f"<loc>{settings.SITE_URL}/curriculo/</loc>" in xml
        assert f"<loc>{settings.SITE_URL}/en/curriculo/</loc>" in xml

    def test_sitemap_domain_follows_site_url_setting(self, client: Client, settings):
        settings.SITE_URL = "https://example.com"
        xml = client.get("/sitemap.xml").content.decode()
        assert "<loc>https://example.com/</loc>" in xml
        assert "testserver" not in xml

    def test_json_ld_person_uses_site_url(self, client: Client, settings):
        html = client.get(reverse("core:curriculo")).content.decode()
        assert '"@type": "Person"' in html
        assert f'"url": "{settings.SITE_URL}/"' in html


@pytest.mark.django_db
class TestLegacyRedirects:
    """As URLs do site multipágina viram 301 para as âncoras da one-page."""

    @pytest.mark.parametrize(
        "url_name,anchor",
        [
            ("core:sobre", "#inicio"),
            ("core:competencias", "#habilidades"),
            ("core:projetos", "#projetos"),
            ("core:experiencias", "#experiencia"),
            ("core:formacao", "#formacao"),
            ("core:contato", "#contatos"),
        ],
    )
    def test_legacy_page_redirects_permanently(self, client: Client, url_name, anchor):
        response = client.get(reverse(url_name))
        assert response.status_code == 301
        assert response.url == reverse("core:curriculo") + anchor


VALID_CONTACT = {
    "name": "João Silva",
    "email": "joao@email.com",
    "message": "Mensagem de teste",
}


@pytest.mark.django_db
class TestContatoView:
    """Formulário de contato: POST em /contato/, renderizado na one-page."""

    def test_post_valid_saves_contact(self, client: Client):
        response = client.post(reverse("core:contato"), VALID_CONTACT)
        assert response.status_code == 302
        assert Contact.objects.count() == 1
        contact = Contact.objects.first()
        assert contact.name == "João Silva"
        assert contact.email == "joao@email.com"

    def test_post_valid_sends_email(self, client: Client, mailoutbox, settings):
        settings.CONTACT_EMAIL = "dono@email.com"
        client.post(reverse("core:contato"), VALID_CONTACT)
        assert len(mailoutbox) == 1
        email = mailoutbox[0]
        assert "João Silva" in email.subject
        assert email.to == ["dono@email.com"]
        # Responder a notificação vai direto para quem escreveu
        assert email.reply_to == ["joao@email.com"]

    def test_smtp_failure_still_saves_and_redirects(self, client: Client):
        with patch(
            "apps.core.views.EmailMessage.send", side_effect=SMTPException("down")
        ):
            response = client.post(reverse("core:contato"), VALID_CONTACT)
        assert response.status_code == 302
        assert response.url == reverse("core:curriculo") + "?sent=1#contatos"
        assert Contact.objects.count() == 1

    def test_post_valid_redirects_to_contact_section(self, client: Client):
        response = client.post(reverse("core:contato"), VALID_CONTACT)
        assert response.status_code == 302
        assert response.url == reverse("core:curriculo") + "?sent=1#contatos"

    def test_honeypot_discards_spam_silently(self, client: Client, mailoutbox):
        data = {**VALID_CONTACT, "website": "https://spam.example"}
        response = client.post(reverse("core:contato"), data)
        # O bot vê o mesmo sucesso, mas nada é salvo nem enviado
        assert response.status_code == 302
        assert response.url == reverse("core:curriculo") + "?sent=1#contatos"
        assert Contact.objects.count() == 0
        assert mailoutbox == []

    def test_honeypot_field_is_hidden_from_visitors(self, client: Client):
        html = client.get(reverse("core:curriculo")).content.decode()
        assert '<div class="hp-field" aria-hidden="true">' in html
        assert 'name="website" tabindex="-1" autocomplete="off"' in html

    def test_sent_flag_shows_confirmation(self, client: Client):
        html = client.get(reverse("core:curriculo") + "?sent=1").content.decode()
        assert "form-success" in html

    def test_post_invalid_does_not_save(self, client: Client):
        data = {"name": "", "email": "invalido", "message": ""}
        client.post(reverse("core:contato"), data)
        assert Contact.objects.count() == 0

    def test_post_invalid_rerenders_home_with_errors(self, client: Client):
        data = {"name": "", "email": "invalido", "message": ""}
        response = client.post(reverse("core:contato"), data)
        assert response.status_code == 200
        assert "core/curriculo.html" in [t.name for t in response.templates]
        assert response.context["form"].errors

    def test_invalid_fields_are_marked_and_keep_submitted_values(self, client):
        data = {"name": "Ana", "email": "invalido", "message": ""}
        html = client.post(reverse("core:contato"), data).content.decode()
        # Erro ligado ao campo para leitores de tela, valor digitado preservado
        assert 'aria-invalid="true" aria-describedby="email-error"' in html
        assert 'id="email-error"' in html
        assert 'id="message-error"' in html
        assert 'value="Ana"' in html
        assert 'value="invalido"' in html
        assert "form-success" not in html

    def test_form_posts_to_backend_not_mailto(self, client: Client):
        html = client.get(reverse("core:curriculo")).content.decode()
        form = html.split('id="contact-form"', 1)[0].rsplit("<form", 1)[1]
        assert f'action="{reverse("core:contato")}"' in form
        assert 'method="post"' in form
        assert "csrfmiddlewaretoken" in html


@pytest.mark.django_db
class TestLanguageSwitch:
    def test_switch_keeps_page_and_anchor(self, client: Client):
        response = client.post(
            reverse("set_language"),
            {"language": "en", "next": "/curriculo/#projetos"},
        )
        assert response.status_code == 302
        assert response.url == "/en/curriculo/#projetos"

    def test_switch_back_to_portuguese(self, client: Client):
        # O formulário da página em inglês já envia o caminho em português
        response = client.post(
            reverse("set_language"),
            {"language": "pt-br", "next": "/curriculo/#experiencia"},
        )
        assert response.url == "/curriculo/#experiencia"

    @pytest.mark.parametrize(
        "language,next_path,target",
        [("pt-br", "/en/curriculo/", "en"), ("en", "/curriculo/", "pt-br")],
    )
    def test_header_form_targets_the_other_language(
        self, client, language, next_path, target
    ):
        with override(language):
            html = client.get(reverse("core:curriculo")).content.decode()
        form = html.split('id="langForm"', 1)[1].split("</form>", 1)[0]
        assert f'name="next" type="hidden" value="{next_path}"' in form
        assert f'name="language" type="hidden" value="{target}"' in form
