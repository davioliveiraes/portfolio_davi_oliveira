"""Botões do hub pessoal ("/"), no estilo link-in-bio. Adicionar um botão é
só acrescentar uma HubLink aqui — o template (core/home.html) itera as listas,
sem precisar ser alterado. Cada destino aparece uma vez só."""

from dataclasses import dataclass

from django.templatetags.static import static
from django.urls import reverse
from django.utils.translation import get_language
from django.utils.translation import gettext as _

# Ícones SVG disponíveis no template do hub (core/_hub_icon.html)
HUB_ICONS = (
    "document",
    "layers",
    "download",
    "mail",
    "linkedin",
    "github",
    "instagram",
    "youtube",
)

# Nome do arquivo baixado, em todos os botões e nos dois idiomas
RESUME_DOWNLOAD_NAME = "davi-oliveira.pdf"


def resume_url() -> str:
    """O PDF do currículo no idioma da página. O arquivo tem o nome que a pessoa
    baixa: o runserver manda o nome real, que vale mais que o do link."""
    english = (get_language() or "").startswith("en")
    return static(f"docs/{'en/' if english else ''}{RESUME_DOWNLOAD_NAME}")


@dataclass(frozen=True)
class HubLink:
    title: str
    url: str
    icon: str = "document"
    # Destaque visual (botão sólido): só o primeiro da lista principal
    primary: bool = False
    external: bool = False
    download: str = ""


def _unique(links: list[HubLink]) -> list[HubLink]:
    # Um destino repetido viraria dois botões iguais: fica só o primeiro
    unique: dict[str, HubLink] = {}
    for link in links:
        unique.setdefault(link.url, link)
    return list(unique.values())


def get_hub_links() -> list[HubLink]:
    """Chamada por request (não um literal de módulo): assim `_()` resolve no
    idioma ativo e `reverse()` roda dentro do ciclo normal de resolução de URL."""
    curriculo = reverse("core:curriculo")
    return _unique(
        [
            HubLink(
                title=_("Portfólio & currículo"),
                url=curriculo,
                icon="document",
                primary=True,
            ),
            HubLink(title=_("Projetos"), url=f"{curriculo}#projetos", icon="layers"),
            HubLink(
                title=_("Baixar currículo PDF"),
                url=resume_url(),
                icon="download",
                download=RESUME_DOWNLOAD_NAME,
            ),
            HubLink(
                title=_("Vamos conversar"), url=f"{curriculo}#contatos", icon="mail"
            ),
        ]
    )


def get_social_links() -> list[HubLink]:
    return _unique(
        [
            HubLink(
                title="LinkedIn",
                url="https://www.linkedin.com/in/davioliveiraes/",
                icon="linkedin",
                external=True,
            ),
            HubLink(
                title="GitHub",
                url="https://github.com/davioliveiraes",
                icon="github",
                external=True,
            ),
            HubLink(
                title="Instagram",
                url="https://instagram.com/davioliveiraes",
                icon="instagram",
                external=True,
            ),
            HubLink(
                title="YouTube",
                url="https://www.youtube.com/@davioliveiraES",
                icon="youtube",
                external=True,
            ),
        ]
    )
