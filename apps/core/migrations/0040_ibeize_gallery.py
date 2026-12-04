# E-commerce iBeize: galeria no modal com as telas da loja no ar (início,
# vitrine, categoria, produto e versão mobile), capturadas de ibeize.com.br.

from django.db import migrations

LIVE_URL = "https://ibeize.com.br"

GALLERY = (
    "images/projects/ibeize-home.webp | Página inicial: banners, faixa de "
    "benefícios e menu por categoria\n"
    "images/projects/ibeize-vitrine.webp | Vitrine de produtos com preço e "
    "parcelamento sem juros\n"
    "images/projects/ibeize-categoria.webp | Categoria com subcategorias e "
    "filtros por cor, tipo e marca\n"
    "images/projects/ibeize-produto.webp | Página de produto com galeria, "
    "parcelamento e garantias de compra\n"
    "images/projects/ibeize-mobile.webp | Versão mobile: início, categoria e "
    "produto"
)

GALLERY_EN = (
    "images/projects/ibeize-home.webp | Home page: banners, benefits strip, "
    "and category menu\n"
    "images/projects/ibeize-vitrine.webp | Product showcase with prices and "
    "interest-free installments\n"
    "images/projects/ibeize-categoria.webp | Category page with subcategories "
    "and color, type, and brand filters\n"
    "images/projects/ibeize-produto.webp | Product page with image gallery, "
    "installments, and purchase guarantees\n"
    "images/projects/ibeize-mobile.webp | Mobile version: home, category, and "
    "product"
)


def apply_gallery(apps, schema_editor):
    Project = apps.get_model("core", "Project")
    Project.objects.using(schema_editor.connection.alias).filter(
        live_url=LIVE_URL
    ).update(gallery=GALLERY, gallery_en=GALLERY_EN)


def clear_gallery(apps, schema_editor):
    Project = apps.get_model("core", "Project")
    Project.objects.using(schema_editor.connection.alias).filter(
        live_url=LIVE_URL
    ).update(gallery="", gallery_en="")


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0039_apex_reports_demo"),
    ]

    operations = [
        migrations.RunPython(apply_gallery, clear_gallery),
    ]
