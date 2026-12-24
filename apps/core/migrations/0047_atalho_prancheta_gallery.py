# Atalho Prancheta: galeria com as telas do sistema, capturadas no ambiente
# local com uma conta de demonstração e dados fictícios.

from django.db import migrations

SLUG = "atalho-prancheta"

GALLERY = (
    "images/projects/atalho-prancheta-painel.webp | Painel com os links da conta, "
    "cliques totais e únicos e status (dados fictícios)\n"
    "images/projects/atalho-prancheta-metricas.webp | Métricas de um link: cliques "
    "por dia, limite de visitantes e data de expiração\n"
    "images/projects/atalho-prancheta-editar.webp | Troca de destino: quem já tem o "
    "link ou o QR Code impresso cai no endereço novo\n"
    "images/projects/atalho-prancheta-qrcode.webp | QR Code gerado no servidor, "
    "pronto para baixar em PNG\n"
    "images/projects/atalho-prancheta-inicio.webp | Página inicial: a URL colada "
    "vira um link curto com QR Code"
)

GALLERY_EN = (
    "images/projects/atalho-prancheta-painel.webp | Dashboard with the account's "
    "links, total and unique clicks, and status (sample data)\n"
    "images/projects/atalho-prancheta-metricas.webp | Metrics for one link: clicks "
    "per day, visitor limit, and expiration date\n"
    "images/projects/atalho-prancheta-editar.webp | Changing the destination: "
    "anyone with the link or the printed QR Code lands on the new address\n"
    "images/projects/atalho-prancheta-qrcode.webp | QR Code generated on the "
    "server, ready to download as PNG\n"
    "images/projects/atalho-prancheta-inicio.webp | Home page: the pasted URL "
    "becomes a short link with a QR Code"
)


def _update(apps, schema_editor, **values):
    Project = apps.get_model("core", "Project")
    Project.objects.using(schema_editor.connection.alias).filter(slug=SLUG).update(
        **values
    )


def apply_gallery(apps, schema_editor):
    _update(apps, schema_editor, gallery=GALLERY, gallery_en=GALLERY_EN)


def clear_gallery(apps, schema_editor):
    _update(apps, schema_editor, gallery="", gallery_en="")


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0046_apex_shorter_solution"),
    ]

    operations = [
        migrations.RunPython(apply_gallery, clear_gallery),
    ]
