# Apex Reports: textos e galeria conferidos com o sistema atual. A IA deixou de
# só redigir (no Desempenho ela interpreta e o código confere; na Leitura Rápida
# lê o anexo inteiro), o painel ganhou os papéis Master e Gestor com saldo de IA,
# a suíte passou de 3 mil testes e só o login é React.

from importlib import import_module

from django.db import migrations

TITLE = "Apex Acelera | Reports"
IMAGES = "images/projects/apex-reports-"

NEW = {
    "description": (
        "Relatórios PDF e mensagens ao cliente a partir do Meta Ads, em produção e "
        "com mais de 3 mil testes."
    ),
    "description_en": (
        "PDF reports and client messages from Meta Ads data, live in production "
        "with over 3,000 tests."
    ),
    "solution": (
        "Importa os exports XLSX do Meta Ads e calcula métricas, taxas e custos em "
        "Python, com precisão decimal e sem inventar dados ausentes\n"
        "Quatro análises em PDF com identidade visual padronizada (Geral, "
        "Desempenho, Verba e Rastreamento), por operação ou consolidando de 2 a "
        "20 unidades\n"
        "Cobrança Meta: lê o PDF de pagamentos ou um ZIP de recibos, confere as "
        "somas com os totais da Meta e rejeita importações inconsistentes\n"
        "Leitura Rápida: a IA lê a planilha, o PDF ou o print e escreve a mensagem "
        "para o WhatsApp, que a equipe revisa antes de enviar\n"
        "IA opcional nos relatórios: se ela falhar, o texto calculado continua "
        "disponível\n"
        "Dois papéis de acesso: o Master administra gestores e créditos de IA; o "
        "Gestor usa as análises com o próprio saldo\n"
        "Mais de 3 mil testes automatizados cobrindo parsers, cálculos, fallback "
        "da IA e PDFs, com a IA simulada por mocks\n"
        "Login em React, demais telas em Django e deploy em VPS com Nginx, "
        "Gunicorn, systemd e PostgreSQL"
    ),
    "solution_en": (
        "Imports Meta Ads XLSX exports and calculates metrics, rates, and costs in "
        "Python with decimal precision, never inventing missing data\n"
        "Four PDF analyses with a standardized visual identity (Overview, "
        "Performance, Budget, and Tracking), per operation or consolidating 2 to "
        "20 units\n"
        "Meta Billing: reads the payments PDF or a ZIP of receipts, checks the "
        "sums against Meta's totals, and rejects inconsistent imports\n"
        "Quick Read: the AI reads the spreadsheet, PDF, or screenshot and writes "
        "the WhatsApp message, which the team reviews before sending\n"
        "Optional AI in the reports: if it fails, the calculated text stays "
        "available\n"
        "Two access roles: the Master manages the managers and the AI credits; "
        "each Manager runs the analyses on their own balance\n"
        "Over 3,000 automated tests covering parsers, calculations, AI fallback, "
        "and PDFs, with the AI mocked\n"
        "React login, Django for every other screen, deployed on a VPS with Nginx, "
        "Gunicorn, systemd, and PostgreSQL"
    ),
    "skills": (
        "Tratamento de dados, Cálculo de KPIs, Conciliação financeira, Geração de "
        "PDF, IA aplicada, Controle de acesso, Testes automatizados, Deploy em VPS"
    ),
    "skills_en": (
        "Data processing, KPI calculation, Financial reconciliation, PDF "
        "generation, Applied AI, Access control, Automated testing, VPS deployment"
    ),
    "flow": (
        "Planilha do Meta Ads | Export XLSX importado pela equipe\n"
        "Cálculo em Python | Métricas, taxas e custos com precisão decimal\n"
        "Análise com IA | Opcional: parte dos números já calculados\n"
        "Relatório em PDF | O mesmo padrão visual para todos os clientes"
    ),
    "flow_en": (
        "Meta Ads spreadsheet | XLSX export imported by the team\n"
        "Calculation in Python | Metrics, rates, and costs with decimal precision\n"
        "AI analysis | Optional: it starts from the calculated figures\n"
        "PDF report | The same visual standard for every client"
    ),
    "highlights": (
        "Precisão decimal | Nos relatórios, métricas, taxas e custos saem do "
        "Python, nunca da IA. Dado ausente continua ausente: nada é inventado.\n"
        "Conciliação com a Meta | As somas da cobrança são conferidas com os "
        "totais da Meta. Se não baterem, a importação é rejeitada.\n"
        "IA conferida pelo código | No Desempenho, os números que a IA escreve são "
        "comparados com os dados do período. Se o texto for recusado duas vezes, "
        "fica o texto calculado.\n"
        "Acesso e custo sob controle | Cada gestor tem o próprio saldo de IA, com "
        "histórico permanente. O gasto é conferido de hora em hora com o custo "
        "real da OpenAI."
    ),
    "highlights_en": (
        "Decimal precision | In the reports, metrics, rates, and costs come from "
        "Python, never from the AI. Missing data stays missing: nothing is made "
        "up.\n"
        "Reconciliation with Meta | Billing sums are checked against Meta's "
        "totals. If they do not match, the import is rejected.\n"
        "AI checked by code | In the Performance analysis, the figures the AI "
        "writes are compared with the period data. If the text is rejected twice, "
        "the calculated text stays.\n"
        "Access and cost under control | Each manager has their own AI balance, "
        "with a permanent history. Spending is checked every hour against the "
        "actual OpenAI cost."
    ),
    "gallery": (
        f"{IMAGES}painel.webp | Início do gestor: quatro análises, Leitura Rápida "
        "e o próprio saldo de IA\n"
        f"{IMAGES}geral.webp | Análise Geral na demonstração: números fictícios "
        "lidos da planilha, por etapa do funil\n"
        f"{IMAGES}leitura.webp | Leitura Rápida: mensagem pronta para enviar ao "
        "cliente pelo WhatsApp\n"
        f"{IMAGES}gestores.webp | Gestores, na conta Master: acessos e saldo de IA "
        "da equipe, com dados fictícios\n"
        f"{IMAGES}login.webp | Login da equipe, com tema claro e escuro"
    ),
    "gallery_en": (
        f"{IMAGES}painel.webp | Manager's home: four analyses, the Quick Read, and "
        "their own AI balance\n"
        f"{IMAGES}geral.webp | Overview in the demo: fictional figures read from "
        "the spreadsheet, by funnel stage\n"
        f"{IMAGES}leitura.webp | Quick Read: a message ready to send to the client "
        "on WhatsApp\n"
        f"{IMAGES}gestores.webp | Managers, on the Master account: team access and "
        "AI balances, with fictional data\n"
        f"{IMAGES}login.webp | Team login, with light and dark themes"
    ),
}


def _previous():
    """Os valores publicados antes desta migração, de onde cada um foi escrito."""
    copy = import_module("apps.core.migrations.0038_apex_reports_gallery_and_copy")
    demo = import_module("apps.core.migrations.0039_apex_reports_demo")
    pages = import_module("apps.core.migrations.0043_solutions_and_studies")
    values = {**copy.NEW, **demo.NEW, **pages.PAGES[pages.APEX]}
    return {field: values[field] for field in NEW}


def _update(apps, schema_editor, values):
    Project = apps.get_model("core", "Project")
    Project.objects.using(schema_editor.connection.alias).filter(title=TITLE).update(
        **values
    )


def apply_copy(apps, schema_editor):
    _update(apps, schema_editor, NEW)


def revert_copy(apps, schema_editor):
    _update(apps, schema_editor, _previous())


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0044_unique_project_slug"),
    ]

    operations = [
        migrations.RunPython(apply_copy, revert_copy),
    ]
