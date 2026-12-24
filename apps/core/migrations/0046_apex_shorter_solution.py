# Apex Reports: Solução com cinco pontos. O que já está em Decisões técnicas
# (precisão, conciliação, conferência da IA, papéis e custo) não se repete.

from importlib import import_module

from django.db import migrations

TITLE = "Apex Acelera | Reports"

NEW = {
    "solution": (
        "Lê os exports XLSX do Meta Ads e calcula métricas, taxas e custos em "
        "Python\n"
        "Quatro análises em PDF com identidade visual padronizada (Geral, "
        "Desempenho, Verba e Rastreamento), por operação ou consolidando de 2 a "
        "20 unidades\n"
        "Cobrança Meta: transforma o PDF de pagamentos ou um ZIP de recibos em "
        "relatório para o cliente\n"
        "Leitura Rápida: a IA lê a planilha, o PDF ou o print e escreve a mensagem "
        "para o WhatsApp, que a equipe revisa antes de enviar\n"
        "Mais de 3 mil testes automatizados e deploy em VPS com Nginx, Gunicorn, "
        "systemd e PostgreSQL; login em React e demais telas em Django"
    ),
    "solution_en": (
        "Reads Meta Ads XLSX exports and calculates metrics, rates, and costs in "
        "Python\n"
        "Four PDF analyses with a standardized visual identity (Overview, "
        "Performance, Budget, and Tracking), per operation or consolidating 2 to "
        "20 units\n"
        "Meta Billing: turns the payments PDF or a ZIP of receipts into a client "
        "report\n"
        "Quick Read: the AI reads the spreadsheet, PDF, or screenshot and writes "
        "the WhatsApp message, which the team reviews before sending\n"
        "Over 3,000 automated tests, deployed on a VPS with Nginx, Gunicorn, "
        "systemd, and PostgreSQL; React login, Django for every other screen"
    ),
    "highlights": (
        "Precisão decimal | Nos relatórios, métricas, taxas e custos saem do "
        "Python, nunca da IA. Dado ausente continua ausente: nada é inventado.\n"
        "Conciliação com a Meta | As somas da cobrança são conferidas com os "
        "totais da Meta. Se não baterem, a importação é rejeitada.\n"
        "IA conferida pelo código | No Desempenho, os números que a IA escreve são "
        "comparados com os dados do período. Se o texto for recusado duas vezes, "
        "fica o texto calculado.\n"
        "Acesso e custo sob controle | O Master administra a equipe, e cada gestor "
        "tem o próprio saldo de IA. O gasto é conferido de hora em hora com o "
        "custo real da OpenAI."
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
        "Access and cost under control | The Master account manages the team, and "
        "each manager has their own AI balance. Spending is checked every hour "
        "against the actual OpenAI cost."
    ),
}


def _update(apps, schema_editor, values):
    Project = apps.get_model("core", "Project")
    Project.objects.using(schema_editor.connection.alias).filter(title=TITLE).update(
        **values
    )


def apply_copy(apps, schema_editor):
    _update(apps, schema_editor, NEW)


def revert_copy(apps, schema_editor):
    previous = import_module("apps.core.migrations.0045_apex_reports_roles_and_ai").NEW
    _update(apps, schema_editor, {field: previous[field] for field in NEW})


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0045_apex_reports_roles_and_ai"),
    ]

    operations = [
        migrations.RunPython(apply_copy, revert_copy),
    ]
