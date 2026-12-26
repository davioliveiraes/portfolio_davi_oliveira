# Estudos em carrossel: cada linha de `studies` ganha as tecnologias (4ª coluna),
# e a lista passa a aceitar repositórios próprios (URL no lugar da pasta). Os
# quatro primeiros de cada coleção entram no carrossel, por isso a ordem muda.

from importlib import import_module

from django.db import migrations, models

GITHUB = "https://github.com/davioliveiraes/"
PYTHON = ("github_url", GITHUB + "python-projects")
DATA = ("github_url", GITHUB + "data_science_projects")

# (pasta ou URL, tecnologias), na ordem da lista
STUDIES = {
    PYTHON: [
        (GITHUB + "banking_system_api", "Flask, SQLite, Pytest"),
        ("products_api_workshop_fastAPI", "FastAPI, SQLAlchemy, Alembic"),
        (GITHUB + "jwt_order_api", "Flask, JWT, Pytest"),
        ("delivery_mongodb_api", "Flask, MongoDB, Docker"),
        ("payment_api", "Flask, WebSocket"),
        ("custom_calculators_exemples_api", "Flask, Pytest"),
        ("user_auth_api", "Flask, MySQL, Docker"),
        ("py_SOLID_challenge", "Python"),
    ],
    DATA: [
        ("workflow_automate_pipeline_airflow", "Airflow, Docker, SQLite"),
        (
            "cases_studies_business_analytics_machine_learning/"
            "ecommerce_analytics_model",
            "PostgreSQL, PL/pgSQL, Docker",
        ),
        ("geospatial_duckdb_analytics", "DuckDB, GeoPandas, SQL"),
        ("predictive_maintenance_ml_template", "XGBoost, Scikit-learn"),
        ("rfm_customer_segmentation", "Pandas, Plotly"),
        ("sentiment_analysis_template", "Scikit-learn, NLP"),
        ("geo_marketing_ab_test", "Pandas, SciPy"),
    ],
}

# Título e descrição dos estudos novos; os demais mantêm o texto da 0043
NEW_TEXTS = {
    "studies": {
        GITHUB
        + "banking_system_api": (
            "API bancária | Contas de pessoa física e jurídica, com limites de "
            "saque por tipo de cliente e mais de 100 testes."
        ),
        GITHUB
        + "jwt_order_api": (
            "API de pedidos com JWT | Login com senha criptografada; cada usuário "
            "acessa só os próprios pedidos."
        ),
        "geospatial_duckdb_analytics": (
            "Análise geoespacial | SQL espacial sobre 6,4 milhões de edifícios do "
            "Ceará, com recorte de Fortaleza."
        ),
    },
    "studies_en": {
        GITHUB
        + "banking_system_api": (
            "Banking API | Personal and business accounts, with withdrawal limits "
            "by client type and over 100 tests."
        ),
        GITHUB
        + "jwt_order_api": (
            "Orders API with JWT | Login with a hashed password; each user can only "
            "access their own orders."
        ),
        "geospatial_duckdb_analytics": (
            "Geospatial analysis | Spatial SQL over 6.4 million buildings in Ceará, "
            "Brazil, with a subset for Fortaleza."
        ),
    },
}


def _previous():
    pages = import_module("apps.core.migrations.0043_solutions_and_studies").PAGES
    return {
        key: {field: pages[key][field] for field in ("studies", "studies_en")}
        for key in STUDIES
    }


def _update(apps, schema_editor, content):
    Project = apps.get_model("core", "Project")
    projects = Project.objects.using(schema_editor.connection.alias)
    for (key, value), fields in content.items():
        projects.filter(**{key: value}).update(**fields)


def apply_studies(apps, schema_editor):
    content = {}
    for key, fields in _previous().items():
        content[key] = {}
        for field, text in fields.items():
            texts = dict(line.split(" | ", 1) for line in text.splitlines())
            texts.update(NEW_TEXTS[field])
            content[key][field] = "\n".join(
                f"{path} | {texts[path]} | {tags}" for path, tags in STUDIES[key]
            )
    _update(apps, schema_editor, content)


def restore_studies(apps, schema_editor):
    _update(apps, schema_editor, _previous())


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0047_atalho_prancheta_gallery"),
    ]

    operations = [
        migrations.AlterField(
            model_name="project",
            name="studies",
            field=models.TextField(
                blank=True,
                help_text="Para coleções, um por linha: pasta no repositório ou URL | "
                "título | o que foi praticado | tecnologias separadas por vírgula "
                "(opcional). Os primeiros entram no carrossel de Estudos.",
                verbose_name="Estudos em destaque",
            ),
        ),
        migrations.RunPython(apply_studies, restore_studies),
    ]
