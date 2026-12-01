from django.db import models
from django.urls import reverse

from apps.core.models import PublishableModel, SEOFields, SluggedModel


class VideoCategory(PublishableModel, SluggedModel):
    name = models.CharField('nome', max_length=120)
    description = models.TextField('descrição', blank=True)

    class Meta:
        verbose_name = 'categoria de vídeo'
        verbose_name_plural = 'categorias de vídeo'
        ordering = ['sort_order', 'name']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        self.ensure_slug(self.name)
        super().save(*args, **kwargs)


class MiniVideo(PublishableModel, SluggedModel, SEOFields):
    category = models.ForeignKey(
        VideoCategory,
        on_delete=models.PROTECT,
        related_name='videos',
        verbose_name='categoria',
    )
    title = models.CharField('título', max_length=160)
    summary = models.TextField('resumo', blank=True)
    duration_seconds = models.PositiveIntegerField('duração (segundos)', blank=True, null=True)
    cover_image = models.ImageField('imagem de capa', upload_to='academy/covers/', blank=True, null=True)
    local_file = models.FileField('arquivo local', upload_to='academy/videos/', blank=True, null=True)
    external_url = models.URLField('URL externa', blank=True)
    captions_text = models.TextField('legendas', blank=True)
    transcript = models.TextField('transcrição', blank=True)
    is_media_ready = models.BooleanField(
        'mídia pronta para reprodução',
        default=False,
    )
    script_notes = models.TextField(
        'roteiro proposto',
        blank=True,
        help_text='Usado quando o vídeo ainda não foi gravado.',
    )

    class Meta:
        verbose_name = 'mini vídeo'
        verbose_name_plural = 'mini vídeos'
        ordering = ['sort_order', 'title']

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        self.ensure_slug(self.title)
        super().save(*args, **kwargs)

    @property
    def can_play(self):
        return self.is_media_ready and bool(self.local_file or self.external_url)


class LearningTrail(PublishableModel, SluggedModel, SEOFields):
    title = models.CharField('título', max_length=160)
    summary = models.TextField('resumo', blank=True)
    level = models.CharField('nível', max_length=80, blank=True)

    class Meta:
        verbose_name = 'trilha'
        verbose_name_plural = 'trilhas'
        ordering = ['sort_order', 'title']

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        self.ensure_slug(self.title)
        super().save(*args, **kwargs)


class Activity(PublishableModel, SluggedModel, SEOFields):
    class Level(models.TextChoices):
        INTRO = 'intro', 'Introdutório'
        INTERMEDIATE = 'intermediate', 'Intermediário'
        ADVANCED = 'advanced', 'Avançado'

    class Modality(models.TextChoices):
        UNPLUGGED = 'unplugged', 'Desplugada'
        HYBRID = 'hybrid', 'Híbrida'
        DIGITAL = 'digital', 'Digital integrada'

    title = models.CharField('título', max_length=160)
    cover_art_label = models.CharField('rótulo da capa', max_length=40, blank=True)
    accent_color = models.CharField('cor de destaque', max_length=20, default='#c5d8ff')
    cover_image = models.ImageField('imagem de capa', upload_to='academy/activities/', blank=True, null=True)
    summary = models.TextField('resumo')
    objectives = models.TextField('objetivos', blank=True)
    duration_minutes = models.PositiveIntegerField('duração (minutos)', default=30)
    materials = models.TextField('materiais', blank=True)
    steps = models.TextField('passo a passo', blank=True)
    pedagogical_notes = models.TextField('orientações pedagógicas', blank=True)
    accessibility_notes = models.TextField('notas de acessibilidade', blank=True)
    challenges = models.TextField('desafios', blank=True)
    assessment = models.TextField('avaliação', blank=True)
    level = models.CharField('nível', max_length=20, choices=Level.choices, default=Level.INTRO)
    modality = models.CharField(
        'modalidade',
        max_length=20,
        choices=Modality.choices,
        default=Modality.UNPLUGGED,
    )
    school_stage = models.ForeignKey(
        'curriculum.SchoolStage',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='activities',
        verbose_name='etapa escolar',
    )
    school_year = models.ForeignKey(
        'curriculum.SchoolYear',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='activities',
        verbose_name='ano / série',
    )
    kit = models.ForeignKey(
        'catalog.Kit',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='activities',
        verbose_name='kit',
    )
    learning_phase = models.ForeignKey(
        'catalog.LearningPhase',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='activities',
        verbose_name='fase de aprendizagem',
    )
    curriculum_axes = models.ManyToManyField(
        'curriculum.CurriculumAxis',
        blank=True,
        related_name='activities',
        verbose_name='eixos curriculares',
    )
    skills = models.ManyToManyField(
        'curriculum.Skill',
        blank=True,
        related_name='activities',
        verbose_name='habilidades',
    )
    accessibility_tags = models.CharField(
        'tags de acessibilidade',
        max_length=255,
        blank=True,
        help_text='Ex.: tátil, visual, sonora, colaboração',
    )
    video = models.ForeignKey(
        MiniVideo,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='activities',
        verbose_name='vídeo',
    )
    video_script = models.TextField('roteiro do vídeo', blank=True)
    transcript = models.TextField('transcrição', blank=True)
    trails = models.ManyToManyField(
        LearningTrail,
        blank=True,
        related_name='activities',
        verbose_name='trilhas',
    )
    topic = models.CharField('tópico', max_length=80, blank=True)

    class Meta:
        verbose_name = 'atividade'
        verbose_name_plural = 'atividades'
        ordering = ['sort_order', 'title']

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        self.ensure_slug(self.title)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('academy:activity_detail', kwargs={'slug': self.slug})

    @property
    def steps_list(self):
        return [s.strip() for s in self.steps.split('\n') if s.strip()]

    @property
    def materials_list(self):
        return self._split_lines(self.materials)

    @property
    def challenges_list(self):
        return self._split_lines(self.challenges)

    @property
    def assessment_list(self):
        raw = self._split_lines(self.assessment)
        if raw:
            return raw
        if self.assessment:
            return [self.assessment]
        return []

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
