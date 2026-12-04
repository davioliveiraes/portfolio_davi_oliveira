# Apex Reports: galeria no modal (painel e login) e texto revisado a partir do
# repositório atual: Cobrança Meta, painel React, quase 2 mil testes e o fato de
# a ferramenta estar em produção. O repositório continua privado (sem URL).

from django.db import migrations

TITLE = "Apex Acelera | Reports"

NEW = {
    "description": (
        "Relatórios PDF e mensagens ao cliente a partir do Meta Ads, em produção e "
        "com quase 2 mil testes."
    ),
    "description_en": (
        "PDF reports and client messages from Meta Ads data, live in production "
        "with nearly 2,000 tests."
    ),
    "tags": "Django, React, PostgreSQL, WeasyPrint, OpenAI",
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
    "context": (
        "Ferramenta interna da Apex Acelera, onde atuo como gestor de dados e "
        "tráfego pago. Está em produção, com acesso restrito à equipe, que "
        "acompanha várias operações no Meta Ads e presta contas de cada uma ao "
        "cliente."
    ),
    "context_en": (
        "Internal tool at Apex Acelera, where I work as data and paid traffic "
        "manager. It runs in production, restricted to the team, which manages "
        "several Meta Ads operations and reports on each one to the client."
    ),
    "problem": (
        "Os resultados saem do Meta Ads em planilhas XLSX e em PDFs de cobrança. "
        "Transformar esses arquivos em relatórios exigia calcular métricas à mão, "
        "conferir valores financeiros e montar cada documento do zero, com risco "
        "de erro e sem padrão visual entre clientes."
    ),
    "problem_en": (
        "Results come out of Meta Ads as XLSX spreadsheets and billing PDFs. "
        "Turning those files into reports meant calculating metrics by hand, "
        "checking financial figures, and building each document from scratch, "
        "with room for error and no visual standard across clients."
    ),
    "solution": (
        "Importa os exports XLSX do Meta Ads e calcula métricas, taxas e custos em "
        "Python, com precisão decimal e sem inventar dados ausentes\n"
        "Quatro análises em PDF com identidade visual padronizada (Geral, "
        "Desempenho, Verba e Rastreamento), por operação ou consolidando de 2 a "
        "20 unidades\n"
        "Cobrança Meta: lê o PDF de pagamentos ou um ZIP de recibos, confere as "
        "somas com os totais da Meta e rejeita importações inconsistentes\n"
        "Leitura Rápida: resumo curto, pronto para copiar e enviar ao cliente "
        "pelo WhatsApp, inclusive o pedido de recarga\n"
        "IA opcional só na redação: recebe fatos já validados, nunca a planilha "
        "bruta, e, se falhar, o texto calculado continua disponível\n"
        "Quase 2 mil testes automatizados cobrindo parsers, cálculos, fallback da "
        "IA e PDFs, com a IA simulada por mocks\n"
        "Painel em React com login pela sessão do Django e deploy em VPS com "
        "Nginx, Gunicorn, systemd e PostgreSQL"
    ),
    "solution_en": (
        "Imports Meta Ads XLSX exports and calculates metrics, rates, and costs in "
        "Python with decimal precision, never inventing missing data\n"
        "Four PDF analyses with a standardized visual identity (Overview, "
        "Performance, Budget, and Tracking), per operation or consolidating 2 to "
        "20 units\n"
        "Meta Billing: reads the payments PDF or a ZIP of receipts, checks the "
        "sums against Meta's totals, and rejects inconsistent imports\n"
        "Quick Read: a short summary ready to copy and send to the client on "
        "WhatsApp, including the top-up request\n"
        "Optional AI for wording only: it gets validated facts, never the raw "
        "spreadsheet, and if it fails the calculated text stays available\n"
        "Nearly 2,000 automated tests covering parsers, calculations, AI "
        "fallback, and PDFs, with the AI mocked\n"
        "React dashboard with Django session login, deployed on a VPS with "
        "Nginx, Gunicorn, systemd, and PostgreSQL"
    ),
    "skills": (
        "Tratamento de dados, Cálculo de KPIs, Conciliação financeira, Geração de "
        "PDF, IA aplicada, Testes automatizados, Deploy em VPS"
    ),
    "skills_en": (
        "Data processing, KPI calculation, Financial reconciliation, PDF "
        "generation, Applied AI, Automated testing, VPS deployment"
    ),
}

# Valores de 0030/0035, para o caminho de volta
OLD = {
    "description": (
        "Gerador de relatórios PDF a partir do Meta Ads, com KPIs automatizados e "
        "deploy em VPS."
    ),
    "description_en": (
        "PDF report generator from Meta Ads data, with automated KPIs and VPS "
        "deployment."
    ),
    "tags": "Django, PostgreSQL, WeasyPrint",
    "gallery": "",
    "gallery_en": "",
    "context": (
        "Ferramenta interna da Apex Acelera, onde atuo como gestor de dados e "
        "tráfego pago. A equipe acompanha várias operações no Meta Ads e "
        "precisa prestar contas de cada uma ao cliente."
    ),
    "context_en": (
        "Internal tool at Apex Acelera, where I work as data and paid traffic "
        "manager. The team runs several Meta Ads operations and has to report "
        "on each one to the client."
    ),
    "problem": (
        "Os resultados saem do Meta Ads em planilhas XLSX. Transformar esses "
        "exports em relatórios exigia calcular métricas à mão e montar cada "
        "documento do zero, com risco de erro e sem padrão visual entre "
        "clientes."
    ),
    "problem_en": (
        "Results come out of Meta Ads as XLSX spreadsheets. Turning those "
        "exports into reports meant calculating metrics by hand and building "
        "each document from scratch, with room for error and no visual "
        "standard across clients."
    ),
    "solution": (
        "Importa o XLSX do Meta Ads e calcula métricas, taxas e custos em "
        "Python, com precisão decimal\n"
        "Quatro análises em PDF (Geral, Desempenho, Verba e Rastreamento), por "
        "operação ou consolidando de 2 a 20 unidades\n"
        "Leitura Rápida: um resumo curto, pronto para copiar e enviar ao "
        "cliente pelo WhatsApp\n"
        "IA opcional só na redação: os números nunca dependem dela e, se ela "
        "falhar, o texto calculado continua disponível\n"
        "PDFs com identidade visual padronizada e deploy em VPS com Nginx, "
        "Gunicorn e systemd"
    ),
    "solution_en": (
        "Imports the Meta Ads XLSX and calculates metrics, rates, and costs in "
        "Python with decimal precision\n"
        "Four PDF analyses (Overview, Performance, Budget, and Tracking), per "
        "operation or consolidating 2 to 20 units\n"
        "Quick Read: a short summary ready to copy and send to the client on "
        "WhatsApp\n"
        "Optional AI for wording only: numbers never depend on it, and if it "
        "fails the calculated text stays available\n"
        "PDFs with a standardized visual identity, deployed on a VPS with "
        "Nginx, Gunicorn, and systemd"
    ),
    "skills": (
        "Tratamento de dados, Cálculo de KPIs, Geração de PDF, IA aplicada, "
        "Testes automatizados, Deploy em VPS"
    ),
    "skills_en": (
        "Data processing, KPI calculation, PDF generation, Applied AI, "
        "Automated testing, VPS deployment"
    ),
}


def apply_copy(apps, schema_editor):
    Project = apps.get_model("core", "Project")
    Project.objects.using(schema_editor.connection.alias).filter(title=TITLE).update(
        **NEW
    )


def revert_copy(apps, schema_editor):
    Project = apps.get_model("core", "Project")
    Project.objects.using(schema_editor.connection.alias).filter(title=TITLE).update(
        **OLD
    )


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0037_project_gallery"),
    ]

    operations = [
        migrations.RunPython(apply_copy, revert_copy),
    ]
