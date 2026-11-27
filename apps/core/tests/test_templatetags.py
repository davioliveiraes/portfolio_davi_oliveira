import json

from django.template import Context, Template
from django.utils.translation import override

import pytest

from apps.core.models import Experience
from apps.core.templatetags.portfolio import accent, skill_symbol, ui_strings


class TestAccentFilter:
    def test_wraps_first_technical_term(self):
        assert accent("Projetos Python e Python") == "Projetos <em>Python</em> e Python"

    def test_escapes_admin_content_before_marking(self):
        result = accent('<img src=x onerror="alert(1)"> Python')
        assert "<img" not in result
        assert "&lt;img" in result
        assert "<em>Python</em>" in result

    def test_whole_words_and_case_only(self):
        assert accent("NoSQL com MongoDB") == "NoSQL com MongoDB"
        assert accent("dados dispersos") == "dados dispersos"

    def test_translated_value_is_not_double_escaped(self):
        # Texto de tradução já chega como seguro: não pode virar "&amp;amp;"
        html = Template(
            '{% load i18n portfolio %}{% trans "R&D em Software" as v %}{{ v|accent }}'
        ).render(Context())
        assert html == "R&D em <em>Software</em>"

    def test_marks_never_go_inside_tags(self):
        from django.utils.safestring import mark_safe

        html = accent(mark_safe('<a title="Python">Curso de Python</a>'))
        assert html == '<a title="Python">Curso de <em>Python</em></a>'


class TestSkillSymbol:
    @pytest.mark.parametrize(
        "icon,symbol",
        [
            ("fas fa-server", "{ }"),
            ("fas fa-table", "[ ]"),
            ("fas fa-database", "SQL"),
            ("fas fa-chart-line", "BI"),
            ("fas fa-brain", "AI"),
            ("fas fa-cloud", "~/"),
            ("fas fa-unknown", "</>"),
            ("", "</>"),
        ],
    )
    def test_symbol_comes_from_admin_icon(self, icon, symbol):
        assert skill_symbol(icon) == symbol


class TestUiStrings:
    def _payload(self, language):
        with override(language):
            html = ui_strings()
        return json.loads(html.split(">", 1)[1].rsplit("</script>", 1)[0])

    def test_portuguese_strings(self):
        payload = self._payload("pt-br")
        assert payload["noResults"] == "Nenhum resultado. Tente outro termo."
        assert payload["switchLanguage"] == "Switch to English"

    def test_english_strings(self):
        payload = self._payload("en")
        assert payload["noResults"] == "No results. Try another term."
        assert payload["termCmdProjects"] == "projects"


class TestExperienceIsCurrent:
    @pytest.mark.parametrize(
        "period,period_en,expected",
        [
            ("Ago 2026 até hoje · Remoto", "", True),
            ("", "Aug 2026 to present", True),
            ("Fev 2026 a Jul 2026 · Morada Nova, CE", "", False),
        ],
    )
    def test_open_period_is_current(self, period, period_en, expected):
        experience = Experience(period=period, period_en=period_en)
        assert experience.is_current is expected
