# Reposiciona os textos para as três frentes (Engenharia de Software, de
# Dados e de IA) e reduz o uso de "automação": a coleção de projetos Python,
# a experiência na Apex Acelera, as tags da experiência na Hiper e a skill de
# relatórios via APIs passam a falar em backend, pipelines e ingestão de dados.

from django.db import migrations

PROJECT = {
    "lookup": {"title": "Projetos Python"},
    "old": {
        "description": "Coleção de APIs, integrações e automações em Python com "
        "boas práticas de arquitetura.",
        "description_en": "Collection of Python APIs, integrations, and "
        "automations built with sound architecture.",
    },
    "new": {
        "description": "Coleção de APIs, integrações e serviços backend em "
        "Python com boas práticas de arquitetura.",
        "description_en": "Collection of Python APIs, integrations, and backend "
        "services built with sound architecture.",
    },
}

APEX_DETAILS_HEAD = (
    "Estruturação e gestão de campanhas de tráfego pago, com acompanhamento de "
    "CAC, ROAS e otimização contínua de criativos\n"
    "Consolidação de dados dispersos em indicadores de decisão, com "
    "acompanhamento de métricas do funil de vendas\n"
)
APEX_DETAILS_EN_HEAD = (
    "Structuring and managing paid traffic campaigns, tracking CAC and ROAS "
    "with continuous optimization of creatives\n"
    "Consolidating scattered data into decision-making indicators, tracking "
    "sales funnel metrics\n"
)

APEX = {
    "lookup": {"company": "Apex Acelera"},
    "old": {
        "details": APEX_DETAILS_HEAD
        + "Automações e relatórios em Python consumindo APIs externas",
        "details_en": APEX_DETAILS_EN_HEAD
        + "Automations and reports in Python consuming external APIs",
        "skills": "Meta Ads, Tráfego Pago, CAC, ROAS, Dados, Indicadores, "
        "Python, APIs, Automação",
        "skills_en": "Meta Ads, Paid Traffic, CAC, ROAS, Data, Indicators, "
        "Python, APIs, Automation",
    },
    "new": {
        "details": APEX_DETAILS_HEAD
        + "Pipelines de dados e relatórios em Python integrando APIs externas",
        "details_en": APEX_DETAILS_EN_HEAD
        + "Python data pipelines and reports integrating external APIs",
        "skills": "Meta Ads, Tráfego Pago, CAC, ROAS, Dados, Indicadores, "
        "Python, APIs, ETL",
        "skills_en": "Meta Ads, Paid Traffic, CAC, ROAS, Data, Indicators, "
        "Python, APIs, ETL",
    },
}

HIPER = {
    "lookup": {"company": "Hiper Morada Nova", "role": "Assistente Administrativo"},
    "old": {
        "skills": "NF-e, SysPDV, Excel, Dashboards, Automação de Relatórios",
        "skills_en": "NF-e, SysPDV, Excel, Dashboards, Report Automation",
    },
    "new": {
        "skills": "NF-e, SysPDV, Excel, Dashboards, Relatórios Gerenciais",
        "skills_en": "NF-e, SysPDV, Excel, Dashboards, Management Reports",
    },
}

SKILL = {
    "old": {
        "name": "Automação de relatórios via APIs",
        "name_en": "Report automation via APIs",
    },
    "new": {
        "name": "Ingestão de dados via APIs",
        "name_en": "Data ingestion via APIs",
    },
}


def _update(manager, lookup, values):
    manager.filter(**lookup).update(**values)


def apply_copy(apps, schema_editor):
    alias = schema_editor.connection.alias
    Project = apps.get_model("core", "Project")
    Experience = apps.get_model("core", "Experience")
    Skill = apps.get_model("core", "Skill")

    _update(Project.objects.using(alias), PROJECT["lookup"], PROJECT["new"])
    _update(Experience.objects.using(alias), APEX["lookup"], APEX["new"])
    _update(Experience.objects.using(alias), HIPER["lookup"], HIPER["new"])
    _update(Skill.objects.using(alias), {"name": SKILL["old"]["name"]}, SKILL["new"])


def revert_copy(apps, schema_editor):
    alias = schema_editor.connection.alias
    Project = apps.get_model("core", "Project")
    Experience = apps.get_model("core", "Experience")
    Skill = apps.get_model("core", "Skill")

    _update(Project.objects.using(alias), PROJECT["lookup"], PROJECT["old"])
    _update(Experience.objects.using(alias), APEX["lookup"], APEX["old"])
    _update(Experience.objects.using(alias), HIPER["lookup"], HIPER["old"])
    _update(Skill.objects.using(alias), {"name": SKILL["new"]["name"]}, SKILL["old"])


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0040_ibeize_gallery"),
    ]

    operations = [
        migrations.RunPython(apply_copy, revert_copy),
    ]
