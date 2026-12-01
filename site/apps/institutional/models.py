from django.db import models

from apps.core.models import PublishableModel, SEOFields, SluggedModel


class TeamMember(PublishableModel):
    name = models.CharField(max_length=120)
    role = models.CharField(max_length=120, blank=True)
    bio = models.TextField(blank=True)
    photo = models.ImageField(upload_to='institutional/team/', blank=True, null=True)
    photo_ready = models.BooleanField(default=False)

    class Meta:
        verbose_name = 'membro da equipe'
        verbose_name_plural = 'equipe'
        ordering = ['sort_order', 'name']

    def __str__(self):
        return self.name


class Award(PublishableModel):
    title = models.CharField(max_length=160)
    year = models.PositiveIntegerField(blank=True, null=True)
    description = models.TextField(blank=True)
    verification_note = models.CharField(
        max_length=255,
        blank=True,
        help_text='Categoria oficial e registros a confirmar quando aplicável.',
    )
    is_verified = models.BooleanField(default=False)

    class Meta:
        verbose_name = 'premição'
        verbose_name_plural = 'premiações'
        ordering = ['sort_order', '-year', 'title']

    def __str__(self):
        return self.title


class Event(PublishableModel):
    title = models.CharField(max_length=160)
    event_date = models.DateField(blank=True, null=True)
    location = models.CharField(max_length=160, blank=True)
    description = models.TextField(blank=True)
    is_planned = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'evento'
        verbose_name_plural = 'eventos'
        ordering = ['sort_order', '-event_date', 'title']

    def __str__(self):
        return self.title


class NewsItem(PublishableModel, SluggedModel, SEOFields):
    title = models.CharField(max_length=180)
    summary = models.TextField(blank=True)
    body = models.TextField(blank=True)
    cover_image = models.ImageField(upload_to='institutional/news/', blank=True, null=True)

    class Meta:
        verbose_name = 'notícia'
        verbose_name_plural = 'notícias'
        ordering = ['sort_order', '-published_at', '-created_at']

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        self.ensure_slug(self.title)
        super().save(*args, **kwargs)


class InstitutionalValue(PublishableModel):
    title = models.CharField(max_length=120)
    description = models.TextField()

    class Meta:
        verbose_name = 'valor institucional'
        verbose_name_plural = 'valores institucionais'
        ordering = ['sort_order', 'id']

    def __str__(self):
        return self.title


class MissionVision(PublishableModel):
    class Kind(models.TextChoices):
        MISSION = 'mission', 'Missão'
        VISION = 'vision', 'Visão'
        ORIGIN = 'origin', 'Origem'

    kind = models.CharField(max_length=20, choices=Kind.choices, unique=True)
    title = models.CharField(max_length=120)
    body = models.TextField()

    class Meta:
        verbose_name = 'missão / visão / origem'
        verbose_name_plural = 'missão, visão e origem'

    def __str__(self):
        return f'{self.get_kind_display()}: {self.title}'
