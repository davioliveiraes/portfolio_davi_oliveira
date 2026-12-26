import json
import mimetypes
import re
from smtplib import SMTPException
from unittest.mock import patch

from django.test import Client
from django.urls import reverse
from django.utils.translation import override

import pytest

from apps.core.models import Contact, Project
from apps.core.views import STUDIES_PER_COLLECTION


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
            'href="/static/docs/davi-oliveira.pdf" download="davi-oliveira.pdf"'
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
            'href="/static/docs/davi-oliveira.pdf" download="davi-oliveira.pdf"' in html
        )

    def test_home_palette_lists_real_projects(self, client: Client):
        response = client.get(reverse("core:home"))
        projects = response.context["palette_projects"]
        assert projects
        assert all(p["url"].startswith("/projetos/") for p in projects)
        assert '<script id="palette-projects" type="application/json">' in (
            response.content.decode()
        )


def project_card(html, project):
    """HTML do card de um projeto na página do currículo."""
    card = html.split(f'id="projeto-{project.pk}"', 1)[1]
    return card.split("</article>", 1)[0]


@pytest.mark.django_db
class TestCurriculoPage:
    """A one-page renderiza todas as seções em uma única resposta, em /curriculo."""

    def test_curriculo_returns_200(self, client: Client):
        response = client.get(reverse("core:curriculo"))
        assert response.status_code == 200

    @pytest.mark.parametrize(
        "language, pdf",
        [("pt-br", "davi-oliveira.pdf"), ("en", "en/davi-oliveira.pdf")],
    )
    def test_resume_download_follows_the_language(self, client, language, pdf):
        with override(language):
            html = client.get(reverse("core:curriculo")).content.decode()
        download = f'href="/static/docs/{pdf}" download="davi-oliveira.pdf"'
        # Botão do topo e menu móvel (que a busca ⌘K também usa)
        assert f'<a {download} id="cvButton"' in html
        assert f"<a {download} data-resume-pdf" in html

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
        project = Project.objects.get(slug="apex-reports")
        html = client.get(reverse("core:curriculo")).content.decode()
        card = project_card(html, project)
        assert "github.com/davioliveiraes/apex-reports" not in html
        # Sem repositório, o único botão é o da demonstração pública
        links = card.split('class="project-links"', 1)[1]
        assert links.count("<a href=") == 1
        assert 'href="https://apexreports.davioliveira.tech/demo/"' in links
        assert "Ver demonstração" in links
        assert "Código" not in links

    def test_card_without_links_shows_no_buttons(self, client: Client):
        project = Project.objects.get(slug="apex-reports")
        Project.objects.filter(pk=project.pk).update(live_url="")
        html = client.get(reverse("core:curriculo")).content.decode()
        assert "project-links" not in project_card(html, project)

    def test_demo_link_is_labelled_in_english(self, client: Client):
        with override("en"):
            html = client.get(reverse("core:curriculo")).content.decode()
        assert "View demo" in html

    def test_projects_are_split_into_solutions_and_studies(self, client: Client):
        response = client.get(reverse("core:curriculo"))
        html = response.content.decode()
        section = html.split('id="projetos"', 1)[1].split("</section>", 1)[0]
        solutions, studies = section.split("studies-heading", 1)
        for project in response.context["projects"]:
            block = solutions if project.category == "solucao" else studies
            assert f'id="projeto-{project.pk}"' in block, project.title
        assert "4 projetos" in solutions
        assert '<article class="project"' not in studies
        # Sem filtros nem modal: os blocos já separam e o card abre a página
        assert "data-filter" not in html
        assert "<template" not in html
        assert "project-dialog" not in html

    @pytest.mark.parametrize("empty", ["estudo", "solucao"])
    def test_block_without_projects_is_hidden(self, client: Client, empty):
        Project.objects.filter(category=empty).delete()
        html = client.get(reverse("core:curriculo")).content.decode()
        assert ("studies-heading" in html) == (empty != "estudo")
        assert ("projects-track" in html) == (empty != "solucao")

    def test_cards_link_to_the_project_page(self, client: Client):
        response = client.get(reverse("core:curriculo"))
        html = response.content.decode()
        for project in response.context["solutions"]:
            card = project_card(html, project)
            url = f"/projetos/{project.slug}/"
            assert f'<a class="project-title" href="{url}">' in card
            # A imagem repete o destino: fica fora do Tab e do leitor de tela
            assert f'href="{url}" tabindex="-1" aria-hidden="true"' in card
            assert "project-sheet" not in card

    def test_solutions_studies_and_courses_are_carousels(self, client):
        html = client.get(reverse("core:curriculo")).content.decode()
        # Três trilhos roláveis e focáveis, cada um com as próprias setas ao
        # lado do título. Experiência é linha do tempo; o resto fica em grade
        carousels = html.split('<div class="carousel" data-carousel')[1:]
        expected = [
            ("projects-track", "Soluções"),
            ("studies-track", "Estudos"),
            ("certs-track", "Cursos & certificações"),
        ]
        assert len(carousels) == html.count("carousel-track") == len(expected)
        for carousel, (track, label) in zip(carousels, expected):
            tag = re.search(r'<div class="carousel-track [^>]*>', carousel)[0]
            assert f'class="carousel-track {track}"' in tag
            assert 'tabindex="0"' in tag and 'role="region"' in tag
            assert 'aria-roledescription="carrossel"' in tag
            assert f'aria-label="{label}"' in tag
            heading = carousel.split(tag, 1)[0]
            assert heading.count('aria-label="Anterior"') == 1
            assert heading.count('aria-label="Próximo"') == 1
            assert carousel.count('class="carousel-progress"') == 1
            assert carousel.startswith(">")
        # Os três funcionam do mesmo jeito: nenhum fixa a página
        assert "data-carousel-pin" not in html
        assert "carousel-stage" not in html
        assert 'class="timeline" data-timeline' in html
        assert 'class="skills-grid"' in html
        assert 'class="education-grid"' in html

    def test_study_cards_alternate_between_collections(self, client: Client):
        response = client.get(reverse("core:curriculo"))
        html = response.content.decode()
        cards = response.context["study_cards"]
        python, data = response.context["collections"]
        assert len(cards) == html.count('<article class="study">')
        assert len(cards) == 2 * STUDIES_PER_COLLECTION == 8
        assert [card["collection"] for card in cards] == [
            python.title,
            data.title,
        ] * STUDIES_PER_COLLECTION
        assert [card["path"] for card in cards[::2]] == [
            study["path"] for study in python.study_list[:STUDIES_PER_COLLECTION]
        ]
        first = html.split('<article class="study">', 2)[1]
        assert 'href="https://github.com/davioliveiraes/banking_system_api"' in first
        assert "<li>SQLite</li>" in first
        assert "<img" not in first
        # Abaixo do trilho, os links das duas coleções
        links = html.split('class="study-collections"', 1)[1].split("</ul>", 1)[0]
        for project in (python, data):
            assert f'<li id="projeto-{project.pk}">' in links
            assert f'href="/projetos/{project.slug}/"' in links

    def test_uneven_collections_keep_every_study(self, client: Client):
        Project.objects.filter(slug="projetos-python").update(studies="a | Só um")
        cards = client.get(reverse("core:curriculo")).context["study_cards"]
        assert len(cards) == 1 + STUDIES_PER_COLLECTION
        assert cards[0]["title"] == "Só um"

    def test_collections_without_studies_keep_their_links(self, client: Client):
        Project.objects.filter(category="estudo").update(studies="", studies_en="")
        html = client.get(reverse("core:curriculo")).content.decode()
        assert "studies-track" not in html
        assert 'class="study-collections"' in html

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
        assert "Solutions" in html and "Practice repositories" in html
        assert "Courses & certifications" in html
        assert "Data Science Projects" in html
        assert "Baixar currículo" not in html


def project_page(client, slug, language="pt-br"):
    with override(language):
        url = reverse("core:projeto", args=[slug])
    response = client.get(url)
    assert response.status_code == 200
    return response.content.decode()


@pytest.mark.django_db
class TestProjectPage:
    """Cada projeto tem a sua página, em /projetos/<slug>/."""

    @pytest.mark.parametrize("language", ["pt-br", "en"])
    def test_every_project_has_a_page(self, client: Client, language):
        for project in Project.objects.all():
            html = project_page(client, project.slug, language)
            with override(language):
                title, description = project.title_i18n, project.description_i18n
            assert f"<title>{title} - Davi Oliveira</title>" in html
            assert f'<meta name="description" content="{description}">' in html
            assert html.count("<h1") == 1
            assert f"/static/{project.image}" in html

    def test_unknown_project_returns_404(self, client: Client):
        assert client.get("/projetos/nao-existe/").status_code == 404

    def test_head_points_to_the_page_in_both_languages(self, client, settings):
        host = settings.SITE_URL
        path = "projetos/apex-reports/"
        for language, prefix in (("pt-br", "/"), ("en", "/en/")):
            html = project_page(client, "apex-reports", language)
            assert f'<link rel="canonical" href="{host}{prefix}{path}">' in html
            assert f'hreflang="pt-br" href="{host}/{path}"' in html
            assert f'hreflang="en" href="{host}/en/{path}"' in html
            cover = f"{host}/static/images/projects/apex-reports.webp"
            assert f'<meta property="og:image" content="{cover}">' in html
            assert "banner_site.png" not in html

    def test_language_switch_stays_on_the_project(self, client: Client):
        html = project_page(client, "atalho-prancheta")
        form = html.split('id="langForm"', 1)[1].split("</form>", 1)[0]
        assert 'value="/en/projetos/atalho-prancheta/"' in form

    def test_apex_explains_the_private_code(self, client: Client):
        html = project_page(client, "apex-reports")
        hero = html.split('class="project-hero"', 1)[1].split("</header>", 1)[0]
        assert 'href="https://apexreports.davioliveira.tech/demo/"' in hero
        assert "Código privado" in hero and "fictícios" in hero
        assert "Ver código no GitHub" not in html
        assert "github.com/davioliveiraes/apex-reports" not in html

    def test_apex_shows_flow_and_technical_decisions(self, client: Client):
        html = project_page(client, "apex-reports")
        flow = html.split('<ol class="project-flow">', 1)[1].split("</ol>", 1)[0]
        assert flow.count("<li>") == 4
        assert "Cálculo em Python" in flow and "Relatório em PDF" in flow
        for title in (
            "Precisão decimal",
            "Conciliação com a Meta",
            "IA conferida pelo código",
            "Acesso e custo sob controle",
        ):
            assert f"<dt>{title}</dt>" in html

    def test_apex_gallery_works_without_js(self, client: Client):
        html = project_page(client, "apex-reports")
        assert html.count("data-gallery-thumb") == 5
        assert html.count('aria-current="true"') == 1
        assert "Tela 5 de 5: Login da equipe" in html
        # A miniatura é um link para a imagem; o JS só troca a tela grande
        thumb = html.split('class="gallery-thumb"', 1)[1].split(">", 1)[0]
        assert 'href="/static/images/projects/apex-reports-painel.webp"' in thumb

    def test_gallery_image_enlarges_on_the_page(self, client: Client):
        html = project_page(client, "apex-reports")
        dialog = html.split("data-lightbox ", 1)[1].split("</dialog>", 1)[0]
        assert dialog.count("data-lightbox-step") == 2
        assert "1 / 5" in dialog
        assert 'aria-label="Fechar"' in dialog
        assert 'aria-label="Ampliar imagem"' in html
        english = project_page(client, "apex-reports", "en")
        assert 'aria-label="Enlarge image"' in english
        # Uma tela só: amplia, mas sem setas
        Project.objects.filter(slug="apex-reports").update(
            gallery="images/projects/apex-reports-login.webp | Login"
        )
        html = project_page(client, "apex-reports")
        assert "data-lightbox " in html and "data-lightbox-step" not in html

    def test_webp_is_served_as_an_image(self):
        # Sem o tipo, o navegador baixa o arquivo em vez de mostrar
        assert mimetypes.guess_type("tela.webp")[0] == "image/webp"

    def test_project_without_gallery_shows_the_cover(self, client: Client):
        Project.objects.filter(slug="atalho-prancheta").update(gallery="")
        html = project_page(client, "atalho-prancheta")
        assert '<div class="project-figure">' in html
        assert "project-gallery" not in html
        assert "Ver código no GitHub" in html

    def test_studies_list_links_to_the_repository_folders(self, client: Client):
        html = project_page(client, "ciencia-de-dados")
        repo = "https://github.com/davioliveiraes/data_science_projects"
        assert f'href="{repo}/tree/HEAD/rfm_customer_segmentation"' in html
        studies = html.split('<ul class="study-list">', 1)[1].split("</ul>", 1)[0]
        assert studies.count("<li>") == 7
        # Em Estudos, a lista ocupa o lugar de Problema e Solução
        assert ">Problema</h2>" not in html
        assert ">Solução</h2>" not in html

    def test_empty_blocks_are_hidden(self, client: Client):
        Project.objects.filter(slug="atalho-prancheta").update(problem="", skills="")
        html = project_page(client, "atalho-prancheta")
        assert ">Contexto</h2>" in html
        assert ">Problema</h2>" not in html
        assert "sheet-skills" not in html

    def test_page_in_english(self, client: Client):
        html = project_page(client, "atalho-prancheta", "en")
        for label in ("Context", "Problem", "Solution", "Skills"):
            assert f'<h2 class="eyebrow">{label}</h2>' in html
        assert "The short code never changes" in html
        assert "O código curto nunca muda" not in html

    def test_next_project_goes_through_all_and_returns(self, client: Client):
        slug, seen = "apex-reports", []
        for _ in range(Project.objects.count()):
            seen.append(slug)
            html = project_page(client, slug)
            slug = re.search(r'class="project-next" href="/projetos/([^/]+)/"', html)[1]
        assert slug == "apex-reports"
        assert len(set(seen)) == len(seen)

    def test_single_project_has_no_next(self, client: Client):
        Project.objects.exclude(slug="apex-reports").delete()
        assert "project-next" not in project_page(client, "apex-reports")

    def test_admin_content_is_escaped(self, client: Client):
        Project.objects.filter(slug="apex-reports").update(
            flow="<script>x</script> | <b>y</b>", code_note="<i>z</i>"
        )
        html = project_page(client, "apex-reports")
        assert "<script>x" not in html and "<b>y" not in html and "<i>z" not in html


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

    def test_sitemap_lists_every_project_in_both_languages(
        self, client: Client, settings
    ):
        xml = client.get("/sitemap.xml").content.decode()
        for slug in Project.objects.values_list("slug", flat=True):
            assert f"<loc>{settings.SITE_URL}/projetos/{slug}/</loc>" in xml
            assert f"<loc>{settings.SITE_URL}/en/projetos/{slug}/</loc>" in xml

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


@pytest.mark.django_db
class TestNotFoundPage:
    """Endereço inexistente: a página 404 tem a cara do site e leva aos projetos."""

    @pytest.mark.parametrize(
        "path, title, projects",
        [
            ("/nao-existe/", "Página não encontrada", "/curriculo/#projetos"),
            ("/projetos/nao-existe/", "Página não encontrada", "/curriculo/#projetos"),
            ("/en/nope/", "Page not found", "/en/curriculo/#projetos"),
        ],
    )
    def test_uses_the_site_layout(self, client: Client, path, title, projects):
        # O override devolve o idioma: a visita em inglês o deixaria ativo
        with override("pt-br"):
            response = client.get(path)
        html = response.content.decode()
        assert response.status_code == 404
        assert "404.html" in [t.name for t in response.templates]
        assert f">{title}</h1>" in html
        assert f'class="button solid" href="{projects}"' in html
        assert 'id="paletteTrigger"' in html

    def test_lists_the_solutions(self, client: Client):
        html = client.get("/nao-existe/").content.decode()
        main = html.split('id="main-content"', 1)[1].split("</main>", 1)[0]
        assert 'href="/projetos/apex-reports/"' in main
        assert "/projetos/ciencia-de-dados/" not in main

    def test_is_not_indexed_and_language_switch_goes_home(self, client: Client):
        html = client.get("/nao-existe/").content.decode()
        assert '<meta name="robots" content="noindex">' in html
        assert 'rel="canonical"' not in html and "hreflang" not in html
        assert '<input name="next" type="hidden" value="/en/">' in html
