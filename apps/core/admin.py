from django.contrib import admin

from .models import Certification, Contact, Experience, Project, Skill, SkillCategory


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "read", "created_at")
    list_filter = ("read", "created_at")
    search_fields = ("name", "email", "message")
    list_editable = ("read",)
    readonly_fields = ("name", "email", "message", "created_at")


class SkillInline(admin.TabularInline):
    model = Skill
    extra = 0


@admin.register(SkillCategory)
class SkillCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "icon", "order")
    list_editable = ("order",)
    inlines = [SkillInline]


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "tags", "live_url", "order")
    list_editable = ("category", "order")
    list_filter = ("category",)
    search_fields = ("title", "description", "tags")
    prepopulated_fields = {"slug": ("title",)}
    fieldsets = (
        (
            "Card",
            {
                "fields": (
                    "category",
                    ("title", "title_en"),
                    "slug",
                    ("description", "description_en"),
                    ("tags", "tags_en"),
                    "image",
                )
            },
        ),
        (
            "Galeria (página do projeto)",
            {
                "description": "Telas mostradas na página do projeto, no lugar da "
                "capa. Uma por linha: caminho | legenda.",
                "fields": (("gallery", "gallery_en"),),
            },
        ),
        (
            "Página do projeto",
            {
                "description": "Blocos vazios não são mostrados. Em Estudos, use "
                "“Estudos em destaque” no lugar de Problema e Solução.",
                "fields": (
                    ("context", "context_en"),
                    ("problem", "problem_en"),
                    ("flow", "flow_en"),
                    ("highlights", "highlights_en"),
                    ("solution", "solution_en"),
                    ("studies", "studies_en"),
                    ("skills", "skills_en"),
                ),
            },
        ),
        (
            "Links e ordem",
            {
                "fields": (
                    "github_url",
                    "live_url",
                    ("code_note", "code_note_en"),
                    "order",
                )
            },
        ),
    )


@admin.register(Experience)
class ExperienceAdmin(admin.ModelAdmin):
    list_display = ("role", "company", "period", "order")
    list_editable = ("order",)


@admin.register(Certification)
class CertificationAdmin(admin.ModelAdmin):
    list_display = ("name", "institution", "hours", "order")
    list_editable = ("order",)
