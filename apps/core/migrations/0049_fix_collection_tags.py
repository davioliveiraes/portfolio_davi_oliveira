# Tags das coleções sem código no repositório: não há Django em python-projects
# nem TensorFlow em data_science_projects. Só troca a tag que ainda tem o valor
# antigo, para não desfazer uma edição do admin. `tags_en` é vazio: vale o PT.

from django.db import migrations

GITHUB = "https://github.com/davioliveiraes/"

# (repositório, tags antigas, tags novas)
TAGS = [
    (
        GITHUB + "python-projects",
        "Python, FastAPI, Flask, Django, Docker",
        "Python, FastAPI, Flask, MongoDB, Docker",
    ),
    (
        GITHUB + "data_science_projects",
        "Python, Pandas, Scikit-learn, TensorFlow, Jupyter",
        "Python, Pandas, Scikit-learn, Airflow, Jupyter",
    ),
]


def _replace(apps, schema_editor, url, current, new):
    Project = apps.get_model("core", "Project")
    Project.objects.using(schema_editor.connection.alias).filter(
        github_url=url, tags=current
    ).update(tags=new)


def fix_tags(apps, schema_editor):
    for url, old, new in TAGS:
        _replace(apps, schema_editor, url, old, new)


def restore_tags(apps, schema_editor):
    for url, old, new in TAGS:
        _replace(apps, schema_editor, url, new, old)


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0048_studies_carousel"),
    ]

    operations = [
        migrations.RunPython(fix_tags, restore_tags),
    ]
