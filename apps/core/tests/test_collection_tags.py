from importlib import import_module
from types import SimpleNamespace

from django.apps import apps
from django.db import connection
from django.utils import translation

import pytest

from apps.core.models import Project

migration = import_module("apps.core.migrations.0049_fix_collection_tags")

NEW_TAGS = {
    "projetos-python": ["Python", "FastAPI", "Flask", "MongoDB", "Docker"],
    "ciencia-de-dados": ["Python", "Pandas", "Scikit-learn", "Airflow", "Jupyter"],
}


@pytest.mark.django_db
class TestCollectionTags:
    """As tags das coleções só citam tecnologias com código no repositório."""

    @pytest.mark.parametrize("language", ["pt-br", "en"])
    @pytest.mark.parametrize("slug", NEW_TAGS)
    def test_tags_have_code_in_the_repository(self, slug, language):
        with translation.override(language):
            assert Project.objects.get(slug=slug).tag_list == NEW_TAGS[slug]

    def test_fix_is_reversible(self):
        editor = SimpleNamespace(connection=connection)
        projects = Project.objects.filter(slug__in=NEW_TAGS)

        migration.restore_tags(apps, editor)
        assert {p.tags for p in projects.all()} == {old for _, old, _ in migration.TAGS}

        migration.fix_tags(apps, editor)
        assert {p.slug: p.tag_list for p in projects.all()} == NEW_TAGS

    @pytest.mark.parametrize("run", [migration.fix_tags, migration.restore_tags])
    def test_tags_edited_in_the_admin_are_kept(self, run):
        projects = Project.objects.filter(slug__in=NEW_TAGS)
        projects.update(tags="Python, Outra")
        run(apps, SimpleNamespace(connection=connection))
        assert {p.tags for p in projects.all()} == {"Python, Outra"}
