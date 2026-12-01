from django.db import models
from django.urls import reverse

from apps.core.models import PublishableModel, SEOFields, SluggedModel


class ProductLine(PublishableModel, SluggedModel, SEOFields):
    name = models.CharField(max_length=120)
    short_description = models.CharField(max_length=255, blank=True)
    description = models.TextField(blank=True)
    accent_color = models.CharField(max_length=20, default='#c5d8ff')
    icon_labels = models.CharField(
        max_length=40,
        blank=True,
        help_text='Dois símbolos separados por vígula, ex.: SE,→',
    )
    is_research_line = models.BooleanField(
        'linha de pesquisa futura',
        default=False,
        help_text='Ex.: BrailleCode Neuro — sem alegações terapêuticas.',
    )

    class Meta:
        verbose_name = 'linha de produto'
        verbose_name_plural = 'linhas de produto'
        ordering = ['sort_order', 'name']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        self.ensure_slug(self.name)
        super().save(*args, **kwargs)


class LearningPhase(PublishableModel, SluggedModel):
    name = models.CharField(max_length=80)
    focus = models.CharField(max_length=120, blank=True)
    description = models.TextField(blank=True)
    is_available_now = models.BooleanField(
        'capacidade existente',
        default=True,
        help_text='False marca proposta futura (ex.: Automatizar/repetições).',
    )
    future_note = models.CharField(max_length=255, blank=True)

    class Meta:
        verbose_name = 'fase de aprendizagem'
        verbose_name_plural = 'fases de aprendizagem'
        ordering = ['sort_order', 'id']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        self.ensure_slug(self.name)
        super().save(*args, **kwargs)


class Kit(PublishableModel, SluggedModel, SEOFields):
    class CommercialStatus(models.TextChoices):
        PROTOTYPE = 'prototype', 'Protótipo'
        RESEARCH = 'research', 'Em pesquisa'
        DEVELOPMENT = 'development', 'Em desenvolvimento'
        AVAILABLE = 'available', 'Disponível'
        UNAVAILABLE = 'unavailable', 'Indisponível'

    product_line = models.ForeignKey(
        ProductLine,
        on_delete=models.PROTECT,
        related_name='kits',
    )
    name = models.CharField(max_length=120)
    summary = models.CharField(max_length=255)
    description = models.TextField()
    audience = models.CharField(max_length=255, blank=True)
    education_stage = models.CharField(max_length=120, blank=True)
    objectives = models.TextField(blank=True)
    accessibility_features = models.TextField(blank=True)
    usage_modality = models.CharField(
        max_length=80,
        blank=True,
        help_text='Desplugada, Híbrida, Digital integrada etc.',
    )
    commercial_status = models.CharField(
        max_length=20,
        choices=CommercialStatus.choices,
        default=CommercialStatus.DEVELOPMENT,
        db_index=True,
    )
    highlight_existing = models.BooleanField(
        'maior destaque visual (produto existente)',
        default=False,
    )
    learning_phases = models.ManyToManyField(
        LearningPhase,
        blank=True,
        related_name='kits',
    )
    cover_slot = models.CharField(
        max_length=80,
        blank=True,
        default='kit-cover',
        help_text='Chave de mídia administrável.',
    )
    accent_color = models.CharField(max_length=20, blank=True)
    interest_cta_label = models.CharField(
        max_length=80,
        default='Manifeste interesse institucional',
    )

    class Meta:
        verbose_name = 'kit'
        verbose_name_plural = 'kits'
        ordering = ['-highlight_existing', 'sort_order', 'name']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        self.ensure_slug(self.name)
        if not self.accent_color and self.product_line_id:
            self.accent_color = self.product_line.accent_color
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('catalog:kit_detail', kwargs={'slug': self.slug})

    @property
    def is_commercially_available(self):
        return self.commercial_status == self.CommercialStatus.AVAILABLE

    @property
    def display_status(self):
        if self.product_line and self.product_line.is_research_line:
            return 'Linha de pesquisa'
        labels = {
            self.CommercialStatus.PROTOTYPE: 'Kit principal',
            self.CommercialStatus.RESEARCH: 'Linha de pesquisa',
            self.CommercialStatus.DEVELOPMENT: 'Linha pedagógica',
            self.CommercialStatus.AVAILABLE: 'Disponível',
            self.CommercialStatus.UNAVAILABLE: 'Sob consulta',
        }
        return labels.get(self.commercial_status, self.get_commercial_status_display())

    @property
    def objectives_list(self):
        return self._split_lines(self.objectives)

    @property
    def accessibility_list(self):
        return self._split_lines(self.accessibility_features)

    @staticmethod
    def _split_lines(value: str):
        if not value:
            return []
        parts = []
        for chunk in value.replace(';', '\n').split('\n'):
            item = chunk.strip(' -•\t')
            if item:
                parts.append(item)
        return parts


class KitImage(PublishableModel):
    kit = models.ForeignKey(Kit, on_delete=models.CASCADE, related_name='images')
    title = models.CharField(max_length=120)
    image = models.ImageField(upload_to='catalog/kits/', blank=True, null=True)
    alt_text = models.CharField(max_length=255, blank=True)
    is_placeholder = models.BooleanField(
        default=True,
        help_text='True enquanto não houver fotografia real autorizada.',
    )
    caption = models.CharField(max_length=255, blank=True)

    class Meta:
        verbose_name = 'imagem do kit'
        verbose_name_plural = 'imagens dos kits'
        ordering = ['sort_order', 'id']

    def __str__(self):
        return f'{self.kit.name} — {self.title}'
