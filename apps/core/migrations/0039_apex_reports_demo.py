# Apex Reports ganhou uma demonstração pública com dados fictícios: o card
# passa a levar até ela, a galeria mostra telas da demo e o contexto avisa que
# dá para navegar sem login.

from django.db import migrations

TITLE = "Apex Acelera | Reports"
DEMO_URL = "https://apexreports.davioliveira.tech/demo/"

CONTEXT_BASE = (
    "Ferramenta interna da Apex Acelera, onde atuo como gestor de dados e "
    "tráfego pago. Está em produção, com acesso restrito à equipe, que "
    "acompanha várias operações no Meta Ads e presta contas de cada uma ao "
    "cliente."
)
CONTEXT_BASE_EN = (
    "Internal tool at Apex Acelera, where I work as data and paid traffic "
    "manager. It runs in production, restricted to the team, which manages "
    "several Meta Ads operations and reports on each one to the client."
)

NEW = {
    "live_url": DEMO_URL,
    "context": CONTEXT_BASE
    + " Uma demonstração pública, com loja e números fictícios, mostra a "
    "navegação completa sem login.",
    "context_en": CONTEXT_BASE_EN
    + " A public demo, with a fictional store and figures, shows the full "
    "flow without logging in.",
    "gallery": (
        "images/projects/apex-reports-painel.webp | Painel: escolha entre as "
        "quatro análises e a Leitura Rápida\n"
        "images/projects/apex-reports-geral.webp | Análise Geral na "
        "demonstração: números fictícios lidos da planilha, por etapa do funil\n"
        "images/projects/apex-reports-leitura.webp | Leitura Rápida: mensagem "
        "pronta para enviar ao cliente pelo WhatsApp\n"
        "images/projects/apex-reports-login.webp | Login da equipe, com tema "
        "claro e escuro"
    ),
    "gallery_en": (
        "images/projects/apex-reports-painel.webp | Dashboard: pick one of the "
        "four analyses or the Quick Read\n"
        "images/projects/apex-reports-geral.webp | Overview in the demo: "
        "fictional figures read from the spreadsheet, by funnel stage\n"
        "images/projects/apex-reports-leitura.webp | Quick Read: a message "
        "ready to send to the client on WhatsApp\n"
        "images/projects/apex-reports-login.webp | Team login, with light and "
        "dark themes"
    ),
}

# Valores da 0038, para o caminho de volta
OLD = {
    "live_url": "",
    "context": CONTEXT_BASE,
    "context_en": CONTEXT_BASE_EN,
    "gallery": (
        "images/projects/apex-reports-painel.webp | Painel: escolha entre as "
        "quatro análises e a Leitura Rápida\n"
        "images/projects/apex-reports-login.webp | Login da equipe, com tema "
        "claro e escuro"
    ),
    "gallery_en": (
        "images/projects/apex-reports-painel.webp | Dashboard: pick one of the "
        "four analyses or the Quick Read\n"
        "images/projects/apex-reports-login.webp | Team login, with light and "
        "dark themes"
    ),
}


def apply_demo(apps, schema_editor):
    Project = apps.get_model("core", "Project")
    Project.objects.using(schema_editor.connection.alias).filter(title=TITLE).update(
        **NEW
    )


def revert_demo(apps, schema_editor):
    Project = apps.get_model("core", "Project")
    Project.objects.using(schema_editor.connection.alias).filter(title=TITLE).update(
        **OLD
    )


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0038_apex_reports_gallery_and_copy"),
    ]

    operations = [
        migrations.RunPython(apply_demo, revert_demo),
    ]
