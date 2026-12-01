from django.db import models

from apps.core.models import PublishableModel, TimeStampedModel


class SchoolStage(PublishableModel):
    name = models.CharField('nome', max_length=80, unique=True)
    code = models.CharField('código', max_length=40, blank=True)

    class Meta:
        verbose_name = 'etapa escolar'
        verbose_name_plural = 'etapas escolares'
        ordering = ['sort_order', 'name']

    def __str__(self):
        return self.name


class SchoolYear(PublishableModel):
    stage = models.ForeignKey(
        SchoolStage,
        on_delete=models.CASCADE,
        related_name='years',
        verbose_name='etapa escolar',
    )
    name = models.CharField('nome', max_length=80)
    code = models.CharField('código', max_length=40, blank=True)

    class Meta:
        verbose_name = 'ano escolar'
        verbose_name_plural = 'anos escolares'
        ordering = ['sort_order', 'name']
        unique_together = [('stage', 'name')]

    def __str__(self):
        return f'{self.name} ({self.stage.name})'


class CurriculumAxis(PublishableModel):
    name = models.CharField('nome', max_length=120, unique=True)
    description = models.TextField('descrição', blank=True)
    focus_note = models.CharField('nota de foco', max_length=255, blank=True)

    class Meta:
        verbose_name = 'eixo curricular'
        verbose_name_plural = 'eixos curriculares'
        ordering = ['sort_order', 'name']

    def __str__(self):
        return self.name


class Skill(PublishableModel):
    class VerificationStatus(models.TextChoices):
        VERIFIED = 'verified', 'Verificada em fonte oficial'
        PENDING = 'pending', 'Pendente de verificação'
        PROPOSED = 'proposed', 'Associação pedagógica proposta'

    code = models.CharField('código', max_length=40, unique=True)
    description = models.TextField('descrição')
    official_source = models.CharField(
        'fonte oficial',
        max_length=255,
        default='Anexo ao Parecer CNE/CEB nº 2/2022',
    )
    source_url = models.URLField(
        'URL da fonte',
        blank=True,
        default=(
            'https://www.gov.br/mec/pt-br/cne/pdf/pareceres-do-cne/ceb/2022/'
            'anexo-ao-parecer-cneceb-no-2-2022-bncc-computacao.pdf'
        ),
    )
    year = models.ForeignKey(
        SchoolYear,
        on_delete=models.PROTECT,
        related_name='skills',
        null=True,
        blank=True,
        verbose_name='ano / série',
    )
    axis = models.ForeignKey(
        CurriculumAxis,
        on_delete=models.PROTECT,
        related_name='skills',
        verbose_name='eixo curricular',
    )
    knowledge_object = models.CharField('objeto de conhecimento', max_length=160, blank=True)
    verification_status = models.CharField(
        'status de verificação',
        max_length=20,
        choices=VerificationStatus.choices,
        default=VerificationStatus.PENDING,
        db_index=True,
    )

    class Meta:
        verbose_name = 'habilidade BNCC'
        verbose_name_plural = 'habilidades BNCC'
        ordering = ['code']

    def __str__(self):
        return f'{self.code} — {self.description[:60]}'


class PedagogicalLink(TimeStampedModel):
    """Rastreabilidade Kit → Fase → Atividade → Habilidade."""

    kit = models.ForeignKey(
        'catalog.Kit',
        on_delete=models.CASCADE,
        related_name='pedagogical_links',
        null=True,
        blank=True,
        verbose_name='kit',
    )
    learning_phase = models.ForeignKey(
        'catalog.LearningPhase',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='pedagogical_links',
        verbose_name='fase de aprendizagem',
    )
    activity = models.ForeignKey(
        'academy.Activity',
        on_delete=models.CASCADE,
        related_name='pedagogical_links',
        null=True,
        blank=True,
        verbose_name='atividade',
    )
    skill = models.ForeignKey(
        Skill,
        on_delete=models.CASCADE,
        related_name='pedagogical_links',
        verbose_name='habilidade',
    )
    assessment_note = models.TextField('nota de avaliação', blank=True)
    is_proposed_association = models.BooleanField(
        'associação proposta (ainda não confirmada)',
        default=True,
        help_text=(
            'Marcado = associação pedagógica proposta, sem alegar homologação MEC.'
        ),
    )

    class Meta:
        verbose_name = 'relacionamento pedagógico'
        verbose_name_plural = 'relacionamentos pedagógicos'

    def __str__(self):
        parts = [self.skill.code]
        if self.activity_id:
            parts.append(str(self.activity))
        if self.kit_id:
            parts.append(str(self.kit))
        return ' → '.join(parts)
