from django.db import models
from django.utils.translation import get_language
from django.utils.translation import gettext_lazy as _


class TranslatableMixin:
    """Resolve campos PT/EN: retorna o campo `_en` quando o idioma ativo é
    inglês e há tradução preenchida; caso contrário, o campo em português."""

    def i18n(self, field):
        if (get_language() or "").startswith("en"):
            return getattr(self, f"{field}_en") or getattr(self, field)
        return getattr(self, field)


class Contact(models.Model):
    name = models.CharField(_("Nome"), max_length=150)
    email = models.EmailField(_("Email"))
    message = models.TextField(_("Mensagem"))
    read = models.BooleanField(_("Lida"), default=False)
    created_at = models.DateTimeField(_("Enviado em"), auto_now_add=True)

    class Meta:
        verbose_name = _("Mensagem")
        verbose_name_plural = _("Mensagens")
        # O id desempata mensagens gravadas no mesmo instante
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.name} - {self.email}"


class SkillCategory(TranslatableMixin, models.Model):
    name = models.CharField(_("Nome"), max_length=100)
    name_en = models.CharField(_("Nome (EN)"), max_length=100, blank=True)
    icon = models.CharField(
        _("Ícone"), max_length=50, help_text="Classe Font Awesome, ex: fas fa-server"
    )
    order = models.PositiveSmallIntegerField(_("Ordem"), default=0)

    class Meta:
        verbose_name = _("Categoria de competência")
        verbose_name_plural = _("Categorias de competências")
        ordering = ["order", "id"]

    def __str__(self):
        return self.name

    @property
    def name_i18n(self):
        return self.i18n("name")


class Skill(TranslatableMixin, models.Model):
    category = models.ForeignKey(
        SkillCategory,
        on_delete=models.CASCADE,
        related_name="skills",
        verbose_name=_("Categoria"),
    )
    name = models.CharField(_("Nome"), max_length=100)
    name_en = models.CharField(_("Nome (EN)"), max_length=100, blank=True)
    detail = models.CharField(_("Detalhe"), max_length=150, blank=True)
    detail_en = models.CharField(_("Detalhe (EN)"), max_length=150, blank=True)
    icon = models.CharField(
        _("Ícone"), max_length=50, help_text="Classe Font Awesome, ex: fab fa-python"
    )
    order = models.PositiveSmallIntegerField(_("Ordem"), default=0)

    class Meta:
        verbose_name = _("Competência")
        verbose_name_plural = _("Competências")
        ordering = ["order", "id"]

    def __str__(self):
        return self.name

    @property
    def name_i18n(self):
        return self.i18n("name")

    @property
    def detail_i18n(self):
        return self.i18n("detail")


class Project(TranslatableMixin, models.Model):
    class Category(models.TextChoices):
        TECNICO = "tecnico", _("Projetos Técnicos")
        EMPRESARIAL = "empresarial", _("Soluções Empresariais")
        SITES = "sites", _("Sites & Landing Pages")

    category = models.CharField(
        _("Categoria"),
        max_length=20,
        choices=Category.choices,
        default=Category.TECNICO,
    )
    title = models.CharField(_("Título"), max_length=150)
    title_en = models.CharField(_("Título (EN)"), max_length=150, blank=True)
    description = models.TextField(_("Descrição"))
    description_en = models.TextField(_("Descrição (EN)"), blank=True)
    tags = models.CharField(
        _("Tags"), max_length=255, help_text="Separadas por vírgula"
    )
    tags_en = models.CharField(_("Tags (EN)"), max_length=255, blank=True)
    github_url = models.URLField(_("URL do GitHub"), blank=True)
    live_url = models.URLField(_("URL do site no ar"), blank=True)
    image = models.CharField(
        _("Preview"),
        max_length=200,
        blank=True,
        help_text="Caminho dentro de static/, ex.: images/projects/apex-reports.webp. "
        "Ideal 2:1 (920x460); outras proporções são cortadas pelo card. "
        "Vazio: o card usa a capa neutra (projeto sem interface).",
    )
    # Galeria: só no modal. Substitui a capa ali; o card continua com a capa.
    gallery = models.TextField(
        _("Galeria"),
        blank=True,
        help_text="Telas extras para o modal, uma por linha: caminho em static/ | "
        "legenda. Ex.: images/projects/apex-reports-login.webp | Tela de login. "
        "Ideal 2:1 (1440x720). Vazio: o modal mostra só a capa.",
    )
    gallery_en = models.TextField(
        _("Galeria (EN)"),
        blank=True,
        help_text="Mesmas linhas com a legenda em inglês. Vazio: usa a galeria PT.",
    )
    # Mini README: só aparece no modal de detalhes, nunca no card. Cada bloco
    # vazio some do modal; sem nenhum, o modal fica como antes.
    context = models.TextField(
        _("Contexto"),
        blank=True,
        help_text="Para quem e por que o projeto existe. Aparece no modal.",
    )
    context_en = models.TextField(_("Contexto (EN)"), blank=True)
    problem = models.TextField(
        _("Problema"), blank=True, help_text="O que precisava ser resolvido."
    )
    problem_en = models.TextField(_("Problema (EN)"), blank=True)
    solution = models.TextField(
        _("Solução"),
        blank=True,
        help_text="O que foi construído para resolver. Um ponto por linha.",
    )
    solution_en = models.TextField(_("Solução (EN)"), blank=True)
    skills = models.CharField(
        _("Habilidades"),
        max_length=255,
        blank=True,
        help_text="Competências aplicadas no projeto, separadas por vírgula. "
        "As tecnologias continuam em Tags.",
    )
    skills_en = models.CharField(_("Habilidades (EN)"), max_length=255, blank=True)
    order = models.PositiveSmallIntegerField(
        _("Destaque"),
        default=0,
        help_text="Maior valor aparece primeiro. Deixe 0 para seguir a ordem de "
        "cadastro (o mais recente primeiro).",
    )

    class Meta:
        verbose_name = _("Projeto")
        verbose_name_plural = _("Projetos")
        # Sem destaque manual, o cadastro mais recente vem primeiro
        ordering = ["-order", "-id"]

    def __str__(self):
        return self.title

    @property
    def title_i18n(self):
        return self.i18n("title")

    @property
    def description_i18n(self):
        return self.i18n("description")

    @property
    def tag_list(self):
        return [t.strip() for t in self.i18n("tags").split(",") if t.strip()]

    @property
    def context_i18n(self):
        return self.i18n("context").strip()

    @property
    def problem_i18n(self):
        return self.i18n("problem").strip()

    @property
    def solution_list(self):
        return [s.strip() for s in self.i18n("solution").splitlines() if s.strip()]

    @property
    def skill_list(self):
        return [s.strip() for s in self.i18n("skills").split(",") if s.strip()]

    @property
    def gallery_list(self):
        """Telas da galeria do modal: [{"src": caminho em static/, "caption": ...}]."""
        items = []
        for line in self.i18n("gallery").splitlines():
            src, _sep, caption = line.partition("|")
            if src.strip():
                items.append({"src": src.strip(), "caption": caption.strip()})
        return items

    @property
    def has_readme(self):
        """Há algum bloco do mini README preenchido para mostrar no modal."""
        return bool(
            self.context_i18n
            or self.problem_i18n
            or self.solution_list
            or self.skill_list
        )

    @property
    def live_is_demo(self):
        """O link no ar leva a uma demonstração (ex.: .../demo/), não ao produto."""
        return "/demo" in self.live_url.lower()

    @property
    def repo_name(self):
        """Nome do repositório extraído da URL, para casar com a API do GitHub."""
        return self.github_url.rstrip("/").rsplit("/", 1)[-1]


class Experience(TranslatableMixin, models.Model):
    role = models.CharField(_("Cargo"), max_length=150)
    role_en = models.CharField(_("Cargo (EN)"), max_length=150, blank=True)
    company = models.CharField(_("Empresa"), max_length=150)
    company_url = models.URLField(_("Site da empresa"), blank=True)
    period = models.CharField(_("Período"), max_length=150)
    period_en = models.CharField(_("Período (EN)"), max_length=150, blank=True)
    details = models.TextField(_("Atividades"), help_text="Uma por linha")
    details_en = models.TextField(_("Atividades (EN)"), blank=True)
    skills = models.CharField(_("Habilidades"), max_length=255, blank=True)
    skills_en = models.CharField(_("Habilidades (EN)"), max_length=255, blank=True)
    order = models.PositiveSmallIntegerField(_("Ordem"), default=0)

    class Meta:
        verbose_name = _("Experiência")
        verbose_name_plural = _("Experiências")
        ordering = ["order", "id"]

    def __str__(self):
        return f"{self.role} - {self.company}"

    @property
    def role_i18n(self):
        return self.i18n("role")

    @property
    def period_i18n(self):
        return self.i18n("period")

    @property
    def skills_i18n(self):
        return self.i18n("skills")

    @property
    def details_list(self):
        return [d.strip() for d in self.i18n("details").splitlines() if d.strip()]

    # Marcas de período em aberto ("Ago 2026 até hoje", "to present"). O período
    # é texto livre no admin, então o selo "Atual" sai dele, sem campo novo.
    CURRENT_PERIOD_MARKERS = ("até hoje", "atual", "presente", "present", "current")

    @property
    def is_current(self):
        period = f"{self.period} {self.period_en}".lower()
        return any(marker in period for marker in self.CURRENT_PERIOD_MARKERS)


class Certification(TranslatableMixin, models.Model):
    name = models.CharField(_("Nome"), max_length=200)
    name_en = models.CharField(_("Nome (EN)"), max_length=200, blank=True)
    institution = models.CharField(_("Instituição"), max_length=150)
    hours = models.PositiveSmallIntegerField(
        _("Carga horária (h)"), null=True, blank=True
    )
    order = models.PositiveSmallIntegerField(
        _("Destaque"),
        default=0,
        help_text="Maior valor aparece primeiro. Deixe 0 para seguir a ordem de "
        "cadastro (a mais recente primeiro).",
    )

    class Meta:
        verbose_name = _("Certificação")
        verbose_name_plural = _("Certificações")
        # Sem destaque manual, o cadastro mais recente vem primeiro
        ordering = ["-order", "-id"]

    def __str__(self):
        return self.name

    @property
    def name_i18n(self):
        return self.i18n("name")
