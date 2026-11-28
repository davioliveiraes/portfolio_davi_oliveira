# Mini README de cada projeto (contexto, problema, solução e habilidades),
# mostrado no modal de detalhes. O card continua igual. Fontes: os READMEs dos
# repositórios (o da Apex é privado) e as experiências já cadastradas.

from django.db import migrations

GITHUB = "https://github.com/davioliveiraes/"

READMES = {
    # A Apex não tem URL (repositório privado): é localizada pelo título
    ("title", "Apex Acelera | Reports"): {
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
    },
    ("github_url", GITHUB + "atalho-prancheta"): {
        "context": (
            "Projeto autoral full stack, do modelo de dados ao deploy. Parte de uma "
            "situação comum em campanhas e material impresso: depois de "
            "distribuído, o link divulgado não pode mais mudar."
        ),
        "context_en": (
            "A personal full-stack project, from data model to deployment. It "
            "starts from a common situation in campaigns and printed material: "
            "once distributed, the shared link can no longer change."
        ),
        "problem": (
            "Um QR Code impresso ou um link já compartilhado fica preso ao destino "
            "original. Se a página muda de endereço, ou ainda nem existe, o "
            "material perde a validade."
        ),
        "problem_en": (
            "A printed QR Code or an already shared link is stuck with its original "
            "destination. If the page moves, or does not exist yet, the material "
            "stops working."
        ),
        "solution": (
            "O código curto nunca muda; o destino por trás dele pode ser trocado a "
            "qualquer momento\n"
            "Cliques totais e únicos por IP, com navegador, origem e horário de "
            "cada acesso\n"
            "Expiração por data e limite de visitantes; fechado, o link avisa sem "
            "revelar o destino\n"
            "QR Code gerado no servidor e contas com JWT, em que cada painel "
            "enxerga só os próprios links\n"
            "API REST com limite de criação por hora e testes de models, "
            "serializers, views e permissões\n"
            "Deploy com Docker em VPS: PostgreSQL, Redis, Gunicorn e Nginx com "
            "HTTPS renovado automaticamente"
        ),
        "solution_en": (
            "The short code never changes; the destination behind it can be "
            "swapped at any time\n"
            "Total and unique clicks per IP, with browser, referrer, and time of "
            "each visit\n"
            "Expiration by date and visitor cap; once closed, the link says so "
            "without revealing the destination\n"
            "Server-side QR Codes and JWT accounts, where each dashboard sees only "
            "its own links\n"
            "REST API with hourly creation limits and tests for models, "
            "serializers, views, and permissions\n"
            "Docker deployment on a VPS: PostgreSQL, Redis, Gunicorn, and Nginx "
            "with auto-renewed HTTPS"
        ),
        "skills": (
            "Design de API REST, Autenticação JWT, Modelagem de dados, Testes "
            "automatizados, Docker, React com TypeScript"
        ),
        "skills_en": (
            "REST API design, JWT authentication, Data modeling, Automated "
            "testing, Docker, React with TypeScript"
        ),
    },
    ("live_url", "https://ibeize.com.br"): {
        "context": (
            "Loja virtual da iBeize na NuvemShop, onde atuei como analista de "
            "e-commerce de fevereiro a julho de 2026."
        ),
        "context_en": (
            "iBeize's online store on NuvemShop, where I worked as e-commerce "
            "analyst from February to July 2026."
        ),
        "problem": (
            "O tema padrão limitava a vitrine, e catálogo, estoque e pedidos "
            "precisavam ficar alinhados entre a loja, o ERP e o frete, sem "
            "retrabalho manual."
        ),
        "problem_en": (
            "The default theme limited the storefront, and catalog, inventory, and "
            "orders had to stay aligned across the store, the ERP, and shipping "
            "without manual rework."
        ),
        "solution": (
            "Storefront customizado em GoTemplate, HTML, CSS e JavaScript\n"
            "Integração contínua de catálogo e pedidos com o ERP GestãoClick\n"
            "SKUs alinhados ao estoque e frete integrado ao Melhor Envio\n"
            "Configuração de DNS do domínio da loja\n"
            "Análise de resultados e experimentos para otimizar a loja de forma "
            "contínua"
        ),
        "solution_en": (
            "Custom storefront built with GoTemplate, HTML, CSS, and JavaScript\n"
            "Continuous catalog and order integration with the GestãoClick ERP\n"
            "SKUs matched to inventory and shipping integrated with Melhor Envio\n"
            "DNS setup for the store's domain\n"
            "Results analysis and experiments to keep optimizing the store"
        ),
        "skills": (
            "Customização de storefront, Integração com ERP, Logística e frete, "
            "Análise de KPIs, DNS"
        ),
        "skills_en": (
            "Storefront customization, ERP integration, Logistics and shipping, "
            "KPI analysis, DNS"
        ),
    },
    ("github_url", GITHUB + "portfolio_davi_oliveira"): {
        "context": (
            "Meu site pessoal, construído do zero para reunir projetos, "
            "experiência e contato em um só lugar, em português e inglês."
        ),
        "context_en": (
            "My personal website, built from scratch to bring projects, "
            "experience, and contact together in one place, in Portuguese and "
            "English."
        ),
        "problem": (
            "Um portfólio estático envelhece rápido e não mostra o trabalho de "
            "backend. A ideia era que o próprio site fosse um projeto: conteúdo "
            "editável, testado e publicado com o cuidado de um sistema em "
            "produção."
        ),
        "problem_en": (
            "A static portfolio ages quickly and does not show backend work. The "
            "idea was for the site itself to be a project: editable content, "
            "tested and shipped with the care of a production system."
        ),
        "solution": (
            "Conteúdo no banco, editável pelo admin, com tradução PT/EN por campo\n"
            "Migrações de dados que mantêm desenvolvimento e produção com o mesmo "
            "conteúdo\n"
            "Design system próprio com temas claro e escuro, busca ⌘K, carrosséis "
            "e diálogos acessíveis\n"
            "Formulário de contato com honeypot contra spam e aviso por e-mail\n"
            "SEO técnico com sitemap e hreflang, URL canônica e Open Graph\n"
            "CI no GitHub Actions e deploy em VPS com Gunicorn, Nginx, systemd e "
            "HTTPS"
        ),
        "solution_en": (
            "Content stored in the database, editable in the admin, with PT/EN "
            "translation per field\n"
            "Data migrations that keep development and production on the same "
            "content\n"
            "Custom design system with light and dark themes, ⌘K search, "
            "carousels, and accessible dialogs\n"
            "Contact form with a spam honeypot and email notification\n"
            "Technical SEO with sitemap and hreflang, canonical URLs, and Open "
            "Graph\n"
            "CI on GitHub Actions and VPS deployment with Gunicorn, Nginx, "
            "systemd, and HTTPS"
        ),
        "skills": (
            "Arquitetura Django, Internacionalização, Acessibilidade, SEO técnico, "
            "CI/CD, Deploy em VPS"
        ),
        "skills_en": (
            "Django architecture, Internationalization, Accessibility, Technical "
            "SEO, CI/CD, VPS deployment"
        ),
    },
    ("github_url", GITHUB + "python-projects"): {
        "context": (
            "Repositório de prática em backend Python, com projetos independentes "
            "que exploram frameworks, bancos de dados e padrões de arquitetura."
        ),
        "context_en": (
            "A practice repository for Python backend work, with standalone "
            "projects that explore frameworks, databases, and architecture "
            "patterns."
        ),
        "problem": (
            "Cada projeto parte de um problema concreto de backend, como "
            "pagamento, autenticação, pedidos e tarefas, e pratica como "
            "estruturar a solução, não só fazê-la funcionar."
        ),
        "problem_en": (
            "Each project starts from a concrete backend problem, such as "
            "payments, authentication, orders, and tasks, and practices how to "
            "structure the solution, not just make it work."
        ),
        "solution": (
            "API de pagamento PIX em Flask, com QR Code, confirmação e atualização "
            "em tempo real por WebSocket\n"
            "API de delivery com MongoDB em camadas (rota, caso de uso e "
            "repositório), testada com mocks\n"
            "APIs de autenticação de usuários e de gerenciamento de tarefas com "
            "Flask e SQLAlchemy\n"
            "Workshop de API de produtos com FastAPI, exercícios de lógica e um "
            "desafio de princípios SOLID"
        ),
        "solution_en": (
            "PIX payment API in Flask, with QR Code, confirmation, and real-time "
            "updates over WebSocket\n"
            "Layered delivery API on MongoDB (route, use case, and repository), "
            "tested with mocks\n"
            "User authentication and task management APIs with Flask and "
            "SQLAlchemy\n"
            "A FastAPI products workshop, logic exercises, and a SOLID principles "
            "challenge"
        ),
        "skills": (
            "Design de API REST, Arquitetura em camadas, Princípios SOLID, Testes "
            "com Pytest, Bancos SQL e NoSQL"
        ),
        "skills_en": (
            "REST API design, Layered architecture, SOLID principles, Testing "
            "with Pytest, SQL and NoSQL databases"
        ),
    },
    ("github_url", GITHUB + "data_science_projects"): {
        "context": (
            "Repositório de estudos e casos práticos em ciência de dados, da "
            "estatística ao machine learning, com dados de problemas reais de "
            "negócio."
        ),
        "context_en": (
            "A repository of studies and hands-on cases in data science, from "
            "statistics to machine learning, using data from real business "
            "problems."
        ),
        "problem": (
            "Cada estudo responde a uma pergunta concreta: quais clientes merecem "
            "atenção, quando uma máquina vai precisar de manutenção, se uma "
            "campanha converte melhor em uma região."
        ),
        "problem_en": (
            "Each study answers a concrete question: which customers need "
            "attention, when a machine will need maintenance, whether a campaign "
            "converts better in one region."
        ),
        "solution": (
            "Segmentação RFM de clientes de um e-commerce brasileiro, com "
            "dashboard interativo para marketing\n"
            "Manutenção preditiva com dados de 178 sensores IoT, comparando "
            "algoritmos e ajustando hiperparâmetros\n"
            "Análise de sentimento em avaliações de usuários com NLP e Naive "
            "Bayes\n"
            "Teste A/B geoespacial validado com testes de normalidade, Levene e "
            "Mann-Whitney\n"
            "Pipeline ETL com Apache Airflow e Docker, coletando dados "
            "meteorológicos por API"
        ),
        "solution_en": (
            "RFM segmentation of a Brazilian e-commerce customer base, with an "
            "interactive marketing dashboard\n"
            "Predictive maintenance on data from 178 IoT sensors, comparing "
            "algorithms and tuning hyperparameters\n"
            "Sentiment analysis of user reviews with NLP and Naive Bayes\n"
            "Geospatial A/B test validated with normality, Levene, and "
            "Mann-Whitney tests\n"
            "ETL pipeline with Apache Airflow and Docker, collecting weather data "
            "from an API"
        ),
        "skills": (
            "Análise exploratória, Estatística, Machine Learning, NLP, Engenharia "
            "de dados, Visualização de dados"
        ),
        "skills_en": (
            "Exploratory analysis, Statistics, Machine learning, NLP, Data "
            "engineering, Data visualization"
        ),
    },
}

README_FIELDS = (
    "context",
    "context_en",
    "problem",
    "problem_en",
    "solution",
    "solution_en",
    "skills",
    "skills_en",
)


def apply_readmes(apps, schema_editor):
    Project = apps.get_model("core", "Project")
    projects = Project.objects.using(schema_editor.connection.alias)
    for (key, value), readme in READMES.items():
        projects.filter(**{key: value}).update(**readme)


def clear_readmes(apps, schema_editor):
    Project = apps.get_model("core", "Project")
    projects = Project.objects.using(schema_editor.connection.alias)
    for key, value in READMES:
        projects.filter(**{key: value}).update(**dict.fromkeys(README_FIELDS, ""))


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0034_project_readme"),
    ]

    operations = [
        migrations.RunPython(apply_readmes, clear_readmes),
    ]
