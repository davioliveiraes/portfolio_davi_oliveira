"""Filtros e tags do design system "Editorial".

A cor de destaque (--accent) marca termos técnicos dentro de textos que vêm do
banco ou das traduções. O texto é sempre escapado antes de receber a marcação,
então nenhum conteúdo do admin vira HTML.
"""

import re

from django import template
from django.urls import reverse
from django.utils.html import conditional_escape, json_script
from django.utils.safestring import mark_safe
from django.utils.translation import get_language
from django.utils.translation import gettext as _
from django.utils.translation import override

from apps.core.links import RESUME_DOWNLOAD_NAME, resume_url

register = template.Library()

# Termos que o design pinta com a cor de destaque (em PT e EN). Só a primeira
# ocorrência de cada texto, com diferenciação de maiúsculas ("dados" corrido
# no meio de uma frase não é destacado).
ACCENT_TERMS = ("Python", "Dados", "Data", "IA", "AI", "SQL", "SOLID", "Software")
_ACCENT_RE = re.compile(
    r"(?<![\w-])(" + "|".join(map(re.escape, ACCENT_TERMS)) + r")(?![\w-])"
)

# Símbolo técnico de cada categoria de habilidade, derivado do ícone já
# cadastrado no admin (classe Font Awesome), e não da posição do card.
SKILL_SYMBOLS = {
    "fa-server": "{ }",
    "fa-code": "{ }",
    "fa-table": "[ ]",
    "fa-database": "SQL",
    "fa-chart-line": "BI",
    "fa-chart-bar": "BI",
    "fa-brain": "AI",
    "fa-robot": "AI",
    "fa-cloud": "~/",
    "fa-terminal": "~/",
}
DEFAULT_SKILL_SYMBOL = "</>"


_TAG_RE = re.compile(r"(<[^>]*>)")


@register.filter(is_safe=True)
def accent(value):
    """Escapa o texto e envolve o primeiro termo técnico em <em>.

    Texto comum (campos do banco) é sempre escapado. Um valor que já chega
    seguro (ex.: `{% trans "..." as var %}`, que o Django escapa) não é
    escapado de novo, e o destaque nunca é inserido dentro de uma tag.
    """
    escaped = str(conditional_escape(value))
    parts = _TAG_RE.split(escaped)
    for index, part in enumerate(parts):
        if index % 2 == 0 and _ACCENT_RE.search(part):
            parts[index] = _ACCENT_RE.sub(r"<em>\1</em>", part, count=1)
            break
    return mark_safe("".join(parts))


@register.filter
def skill_symbol(icon):
    for css_class in str(icon or "").split():
        if css_class in SKILL_SYMBOLS:
            return SKILL_SYMBOLS[css_class]
    return DEFAULT_SKILL_SYMBOL


@register.simple_tag(takes_context=True)
def page_path(context, language):
    """Endereço da página atual em outro idioma, sem query string. Um endereço
    que não existe (página 404) leva ao início."""
    match = context["request"].resolver_match
    with override(language):
        if match is None:
            return reverse("core:home")
        return reverse(match.view_name, args=match.args, kwargs=match.kwargs)


register.simple_tag(resume_url)
register.simple_tag(lambda: RESUME_DOWNLOAD_NAME, name="resume_filename")


@register.simple_tag
def ui_strings():
    """Textos usados pelo JavaScript (paleta, terminal, tema), traduzidos
    pelo i18n do Django e entregues como JSON seguro via json_script."""
    english = (get_language() or "").startswith("en")
    strings = {
        "section": _("Seção"),
        "page": _("Página"),
        "action": _("Ação"),
        "language": _("Idioma"),
        "project": _("Projeto"),
        "link": "Link",
        "hub": "Hub",
        "terminal": "Terminal",
        "pdf": "PDF",
        "toggleTheme": _("Alternar tema claro / escuro"),
        "themeToLight": _("Ativar tema claro"),
        "themeToDark": _("Ativar tema escuro"),
        # Nome do outro idioma escrito nele mesmo, como no seletor
        "switchLanguage": "Mudar para Português" if english else "Switch to English",
        "downloadResume": _("Baixar currículo PDF"),
        "noResults": _("Nenhum resultado. Tente outro termo."),
        "emailCopied": _("E-mail copiado."),
        "emailFallback": _("E-mail:"),
        "menuOpen": _("Abrir menu"),
        "menuClose": _("Fechar menu"),
        "termWelcome": _("Bem-vindo ao meu terminal. Digite help para começar."),
        "termHelp": _("Comandos disponíveis:"),
        "termWhoami": _(
            "Davi Oliveira — Engenheiro de Software, Dados e IA. Python, pipelines e LLMs."
        ),
        "termGoing": _("Indo para"),
        "termTheme": _("Tema alternado."),
        "termSudo": _(
            "davi não está no arquivo sudoers. Este incidente será reportado."
        ),
        "termNotFound": _("comando não encontrado: {cmd}. Digite help."),
        "termCmdProjects": "projects" if english else "projetos",
        "termCmdExperience": "experience" if english else "experiencia",
        "termCmdEducation": "education" if english else "formacao",
        "termCmdContact": "contact" if english else "contato",
        "termDescWhoami": _("quem eu sou"),
        "termDescProjects": _("o que eu construí"),
        "termDescSkills": _("tecnologias que uso"),
        "termDescExperience": _("minha trajetória"),
        "termDescEducation": _("estudos e certificações"),
        "termDescContact": _("vamos conversar"),
        "termDescSocial": _("minhas redes"),
        "termDescGithub": _("meu GitHub"),
        "termDescLinkedin": _("meu LinkedIn"),
        "termDescTheme": _("alternar claro/escuro"),
        "termDescClear": _("limpar a tela"),
        "termDescExit": _("fechar o terminal"),
    }
    return json_script(strings, "pf-i18n")
