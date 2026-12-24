# Duas categorias no lugar de três: Soluções (o que resolve um problema real) e
# Estudos (os repositórios de prática). Cada projeto ganha o endereço da sua
# página; o Apex, o fluxo, as decisões técnicas e o aviso de código privado; as
# coleções, a lista dos estudos em destaque no lugar de Problema e Solução.

from importlib import import_module

from django.db import migrations
from django.utils.text import slugify

GITHUB = "https://github.com/davioliveiraes/"
APEX = ("title", "Apex Acelera | Reports")
PYTHON = ("github_url", GITHUB + "python-projects")
DATA = ("github_url", GITHUB + "data_science_projects")

# (busca do projeto): (endereço, categoria nova, categoria anterior)
PROJECTS = {
    APEX: ("apex-reports", "solucao", "empresarial"),
    ("github_url", GITHUB + "atalho-prancheta"): (
        "atalho-prancheta",
        "solucao",
        "tecnico",
    ),
    ("live_url", "https://ibeize.com.br"): (
        "ecommerce-ibeize",
        "solucao",
        "empresarial",
    ),
    ("github_url", GITHUB + "portfolio_davi_oliveira"): (
        "portfolio-pessoal",
        "solucao",
        "sites",
    ),
    PYTHON: ("projetos-python", "estudo", "tecnico"),
    DATA: ("ciencia-de-dados", "estudo", "tecnico"),
}

PAGES = {
    APEX: {
        "code_note": (
            "Código privado: é uma ferramenta interna da Apex Acelera. A "
            "demonstração usa loja e números fictícios."
        ),
        "code_note_en": (
            "Private code: this is an internal tool at Apex Acelera. The demo uses "
            "a fictional store and figures."
        ),
        "flow": (
            "Planilha do Meta Ads | Export XLSX importado pela equipe\n"
            "Cálculo em Python | Métricas, taxas e custos com precisão decimal\n"
            "Redação com IA | Opcional: recebe só fatos já validados\n"
            "Relatório em PDF | O mesmo padrão visual para todos os clientes"
        ),
        "flow_en": (
            "Meta Ads spreadsheet | XLSX export imported by the team\n"
            "Calculation in Python | Metrics, rates, and costs with decimal "
            "precision\n"
            "AI wording | Optional: it only gets validated facts\n"
            "PDF report | The same visual standard for every client"
        ),
        "highlights": (
            "Precisão decimal | Métricas, taxas e custos saem do Python, nunca da "
            "IA. Dado ausente continua ausente: nada é inventado.\n"
            "Conciliação com a Meta | As somas da cobrança são conferidas com os "
            "totais da Meta. Se não baterem, a importação é rejeitada.\n"
            "IA com limite | A IA só redige e nunca recebe a planilha bruta. Se "
            "falhar, o texto calculado continua disponível."
        ),
        "highlights_en": (
            "Decimal precision | Metrics, rates, and costs come from Python, never "
            "from the AI. Missing data stays missing: nothing is made up.\n"
            "Reconciliation with Meta | Billing sums are checked against Meta's "
            "totals. If they do not match, the import is rejected.\n"
            "AI with limits | The AI only writes and never gets the raw "
            "spreadsheet. If it fails, the calculated text stays available."
        ),
    },
    PYTHON: {
        "problem": "",
        "problem_en": "",
        "solution": "",
        "solution_en": "",
        "studies": (
            "payment_api | API de pagamento PIX | QR Code, confirmação e "
            "atualização em tempo real por WebSocket, com Flask.\n"
            "delivery_mongodb_api | API de delivery | MongoDB em camadas (rota, "
            "caso de uso e repositório), testada com mocks.\n"
            "products_api_workshop_fastAPI | API de produtos | CRUD assíncrono com "
            "FastAPI, SQLAlchemy 2.0 e migrações com Alembic.\n"
            "custom_calculators_exemples_api | API de calculadoras | Clean "
            "Architecture, padrões de projeto e tratamento de erros.\n"
            "user_auth_api | Autenticação de usuários | API com Flask, SQLAlchemy "
            "e MySQL em Docker.\n"
            "py_SOLID_challenge | Princípios SOLID | Um exemplo de código para "
            "cada um dos cinco princípios."
        ),
        "studies_en": (
            "payment_api | PIX payment API | QR Code, confirmation, and real-time "
            "updates over WebSocket, with Flask.\n"
            "delivery_mongodb_api | Delivery API | Layered MongoDB access (route, "
            "use case, and repository), tested with mocks.\n"
            "products_api_workshop_fastAPI | Products API | Async CRUD with "
            "FastAPI, SQLAlchemy 2.0, and Alembic migrations.\n"
            "custom_calculators_exemples_api | Calculators API | Clean "
            "Architecture, design patterns, and error handling.\n"
            "user_auth_api | User authentication | API with Flask, SQLAlchemy, and "
            "MySQL in Docker.\n"
            "py_SOLID_challenge | SOLID principles | One code example for each of "
            "the five principles."
        ),
    },
    DATA: {
        "problem": "",
        "problem_en": "",
        "solution": "",
        "solution_en": "",
        "studies": (
            "cases_studies_business_analytics_machine_learning/"
            "ecommerce_analytics_model | Data warehouse de e-commerce | Modelo em "
            "PostgreSQL com processos ETL em PL/pgSQL.\n"
            "workflow_automate_pipeline_airflow | Pipeline ETL com Airflow | Coleta "
            "e transformação de dados meteorológicos por API, com Docker.\n"
            "rfm_customer_segmentation | Segmentação RFM | Clientes de um "
            "e-commerce brasileiro, com dashboard interativo para marketing.\n"
            "predictive_maintenance_ml_template | Manutenção preditiva | Dados de "
            "178 sensores IoT, comparação de algoritmos e ajuste de "
            "hiperparâmetros.\n"
            "sentiment_analysis_template | Análise de sentimento | Avaliações de "
            "usuários classificadas com NLP e Naive Bayes.\n"
            "geo_marketing_ab_test | Teste A/B geoespacial | Conversão de dois "
            "grupos comparada com testes de Levene e Mann-Whitney."
        ),
        "studies_en": (
            "cases_studies_business_analytics_machine_learning/"
            "ecommerce_analytics_model | E-commerce data warehouse | PostgreSQL "
            "model with ETL processes in PL/pgSQL.\n"
            "workflow_automate_pipeline_airflow | ETL pipeline with Airflow | "
            "Weather data collected from an API and transformed, with Docker.\n"
            "rfm_customer_segmentation | RFM segmentation | Customers of a "
            "Brazilian e-commerce, with an interactive marketing dashboard.\n"
            "predictive_maintenance_ml_template | Predictive maintenance | Data "
            "from 178 IoT sensors, algorithm comparison, and hyperparameter "
            "tuning.\n"
            "sentiment_analysis_template | Sentiment analysis | User reviews "
            "classified with NLP and Naive Bayes.\n"
            "geo_marketing_ab_test | Geospatial A/B test | Conversion of two groups "
            "compared with Levene and Mann-Whitney tests."
        ),
    },
}


def apply_content(apps, schema_editor):
    Project = apps.get_model("core", "Project")
    projects = Project.objects.using(schema_editor.connection.alias)
    for (key, value), (slug, category, _old) in PROJECTS.items():
        projects.filter(**{key: value}).update(slug=slug, category=category)
    for (key, value), fields in PAGES.items():
        projects.filter(**{key: value}).update(**fields)

    # Projeto cadastrado só pelo admin: endereço a partir do título, e Soluções
    for project in projects.filter(slug=""):
        base = slugify(project.title)[:140] or "projeto"
        taken = projects.filter(slug=base).exists()
        project.slug = f"{base}-{project.pk}" if taken else base
        project.save(update_fields=["slug"])
    projects.exclude(category__in=["solucao", "estudo"]).update(category="solucao")


def restore_content(apps, schema_editor):
    Project = apps.get_model("core", "Project")
    projects = Project.objects.using(schema_editor.connection.alias)
    projects.update(category="tecnico")
    for (key, value), (_slug, _category, old) in PROJECTS.items():
        projects.filter(**{key: value}).update(category=old)
    # Problema e Solução das coleções voltam ao texto da 0035
    readmes = import_module("apps.core.migrations.0035_seed_project_readmes").READMES
    for key, value in (PYTHON, DATA):
        readme = readmes[(key, value)]
        fields = ("problem", "problem_en", "solution", "solution_en")
        projects.filter(**{key: value}).update(**{f: readme[f] for f in fields})


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0042_project_pages"),
    ]

    operations = [
        migrations.RunPython(apply_content, restore_content),
    ]
