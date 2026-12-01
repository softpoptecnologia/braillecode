from django.db import models
from django.utils.text import slugify


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField('criado em', auto_now_add=True)
    updated_at = models.DateTimeField('atualizado em', auto_now=True)

    class Meta:
        abstract = True


class PublishableModel(TimeStampedModel):
    class Status(models.TextChoices):
        DRAFT = 'draft', 'Rascunho'
        PUBLISHED = 'published', 'Publicado'
        ARCHIVED = 'archived', 'Arquivado'

    status = models.CharField(
        'status de publicação',
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT,
        db_index=True,
        help_text='Só “Publicado” aparece no site público.',
    )
    is_featured = models.BooleanField('destaque', default=False)
    sort_order = models.PositiveIntegerField(
        'ordem de exibição',
        default=0,
        help_text='Menor número aparece primeiro.',
    )
    published_at = models.DateTimeField('publicado em', blank=True, null=True)

    class Meta:
        abstract = True
        ordering = ['sort_order', '-published_at', '-created_at']

    @property
    def is_public(self):
        return self.status == self.Status.PUBLISHED


class SEOFields(models.Model):
    seo_title = models.CharField('título SEO', max_length=70, blank=True)
    seo_description = models.CharField('descrição SEO', max_length=160, blank=True)

    class Meta:
        abstract = True


class SluggedModel(models.Model):
    slug = models.SlugField(
        'slug (URL)',
        max_length=120,
        unique=True,
        help_text='Identificador na URL. Em geral é gerado automaticamente.',
    )

    class Meta:
        abstract = True

    def ensure_slug(self, source: str):
        if not self.slug and source:
            base = slugify(source)[:110] or 'item'
            candidate = base
            n = 2
            Model = self.__class__
            while Model.objects.filter(slug=candidate).exclude(pk=self.pk).exists():
                candidate = f'{base}-{n}'
                n += 1
            self.slug = candidate
