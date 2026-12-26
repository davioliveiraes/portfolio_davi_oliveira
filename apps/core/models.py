from django.db import models
from django.urls import reverse
from django.utils.text import slugify
from django.utils.translation import get_language
from django.utils.translation import gettext_lazy as _


class TranslatableMixin:
    """Resolve campos PT/EN: retorna o campo `_en` quando o idioma ativo é
    inglês e há tradução preenchida; caso contrário, o campo em português."""

    def i18n(self, field):
        if (get_language() or "").startswith("en"):
            return getattr(self, f"{field}_en") or getattr(self, field)
        return getattr(self, field)

    def i18n_rows(self, field, *names):
        """Lê um campo de várias linhas no formato "a | b | c" como uma lista de
        dicionários com as chaves `names`. Linhas sem o primeiro valor somem."""
        rows = []
        for line in self.i18n(field).splitlines():
            values = [value.strip() for value in line.split("|", len(names) - 1)]
            if values[0]:
                values += [""] * (len(names) - len(values))
                rows.append(dict(zip(names, values)))
        return rows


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
        # A ordem daqui é a ordem dos blocos no site
        SOLUCAO = "solucao", _("Soluções")
        ESTUDO = "estudo", _("Estudos")

    category = models.CharField(
        _("Categoria"),
        max_length=20,
        choices=Category.choices,
        default=Category.SOLUCAO,
    )
    title = models.CharField(_("Título"), max_length=150)
    title_en = models.CharField(_("Título (EN)"), max_length=150, blank=True)
    slug = models.SlugField(
        _("Endereço"),
        max_length=160,
        unique=True,
        blank=True,
        help_text="Endereço da página: /projetos/<endereço>/. Vazio: sai do título. "
        "Mudar depois de publicado quebra os links já compartilhados.",
    )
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
    # Galeria: só na página do projeto, no lugar da capa; o card fica com a capa.
    gallery = models.TextField(
        _("Galeria"),
        blank=True,
        help_text="Telas da página do projeto, uma por linha: caminho em static/ | "
        "legenda. Ex.: images/projects/apex-reports-login.webp | Tela de login. "
        "Ideal 2:1 (1440x720). Vazio: a página mostra só a capa.",
    )
    gallery_en = models.TextField(
        _("Galeria (EN)"),
        blank=True,
        help_text="Mesmas linhas com a legenda em inglês. Vazio: usa a galeria PT.",
    )
    code_note = models.CharField(
        _("Nota sobre o código"),
        max_length=255,
        blank=True,
        help_text="Aparece ao lado dos botões da página. Ex.: por que o "
        "repositório é privado.",
    )
    code_note_en = models.CharField(
        _("Nota sobre o código (EN)"), max_length=255, blank=True
    )
    # Blocos da página do projeto, nunca do card. Bloco vazio não aparece.
    context = models.TextField(
        _("Contexto"),
        blank=True,
        help_text="Para quem e por que o projeto existe.",
    )
    context_en = models.TextField(_("Contexto (EN)"), blank=True)
    problem = models.TextField(
        _("Problema"), blank=True, help_text="O que precisava ser resolvido."
    )
    problem_en = models.TextField(_("Problema (EN)"), blank=True)
    flow = models.TextField(
        _("Como funciona"),
        blank=True,
        help_text="Etapas do fluxo, uma por linha: etapa | explicação curta.",
    )
    flow_en = models.TextField(_("Como funciona (EN)"), blank=True)
    highlights = models.TextField(
        _("Decisões técnicas"),
        blank=True,
        help_text="Uma por linha: decisão | por que ela importa.",
    )
    highlights_en = models.TextField(_("Decisões técnicas (EN)"), blank=True)
    solution = models.TextField(
        _("Solução"),
        blank=True,
        help_text="O que foi construído para resolver. Um ponto por linha.",
    )
    solution_en = models.TextField(_("Solução (EN)"), blank=True)
    studies = models.TextField(
        _("Estudos em destaque"),
        blank=True,
        help_text="Para coleções, um por linha: pasta no repositório ou URL | "
        "título | o que foi praticado | tecnologias separadas por vírgula "
        "(opcional). Os primeiros entram no carrossel de Estudos.",
    )
    studies_en = models.TextField(
        _("Estudos em destaque (EN)"),
        blank=True,
        help_text="Mesmas linhas em inglês. Vazio: usa a lista PT.",
    )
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

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = self._free_slug()
        super().save(*args, **kwargs)

    def _free_slug(self):
        """Slug a partir do título, com sufixo numérico se já estiver em uso."""
        base = slugify(self.title)[:150] or "projeto"
        slug, number = base, 2
        while Project.objects.filter(slug=slug).exclude(pk=self.pk).exists():
            slug, number = f"{base}-{number}", number + 1
        return slug

    def get_absolute_url(self):
        return reverse("core:projeto", args=[self.slug])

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
        """Telas da galeria: [{"src": caminho em static/, "caption": ...}]."""
        return self.i18n_rows("gallery", "src", "caption")

    @property
    def code_note_i18n(self):
        return self.i18n("code_note").strip()

    @property
    def flow_list(self):
        return self.i18n_rows("flow", "step", "detail")

    @property
    def highlight_list(self):
        return self.i18n_rows("highlights", "title", "detail")

    @property
    def study_list(self):
        """Estudos da coleção, cada um com as tecnologias e o link do código: a
        pasta no repositório da coleção ou, com "https://", o próprio endereço."""
        studies = self.i18n_rows("studies", "path", "title", "detail", "tags")
        for study in studies:
            study["tags"] = [t.strip() for t in study["tags"].split(",") if t.strip()]
            if study["path"].startswith("https://"):
                study["url"] = study["path"]
            elif self.github_url:
                study["url"] = (
                    f"{self.github_url.rstrip('/')}/tree/HEAD/{study['path']}"
                )
            else:
                study["url"] = ""
        return studies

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
