# O card do Atalho Prancheta passa a citar os 280 testes do README do
# repositório (antes: 272).

from django.db import migrations

GITHUB_URL = "https://github.com/davioliveiraes/atalho-prancheta"

NEW = {
    "description": (
        "Encurtador de links com destino editável, QR Code, métricas de cliques "
        "e 280 testes."
    ),
    "description_en": (
        "Link shortener with editable destinations, QR Codes, click metrics, "
        "and 280 tests."
    ),
}

OLD = {
    "description": (
        "Encurtador de links com destino editável, QR Code, métricas de cliques "
        "e 272 testes."
    ),
    "description_en": (
        "Link shortener with editable destinations, QR Codes, click metrics, "
        "and 272 tests."
    ),
}


def apply_count(apps, schema_editor):
    Project = apps.get_model("core", "Project")
    Project.objects.using(schema_editor.connection.alias).filter(
        github_url=GITHUB_URL, description=OLD["description"]
    ).update(**NEW)


def revert_count(apps, schema_editor):
    Project = apps.get_model("core", "Project")
    Project.objects.using(schema_editor.connection.alias).filter(
        github_url=GITHUB_URL, description=NEW["description"]
    ).update(**OLD)


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0035_seed_project_readmes"),
    ]

    operations = [
        migrations.RunPython(apply_count, revert_count),
    ]
