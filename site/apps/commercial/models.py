import uuid

from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from apps.core.models import TimeStampedModel


class InterestRequest(TimeStampedModel):
    class InstitutionType(models.TextChoices):
        PUBLIC_SCHOOL = 'public_school', _('Escola pública')
        PRIVATE_SCHOOL = 'private_school', _('Escola privada')
        MUNICIPAL = 'municipal', _('Secretaria municipal')
        STATE = 'state', _('Secretaria estadual')
        NETWORK = 'network', _('Rede de ensino')
        GOVERNMENT = 'government', _('Órgão governamental')
        INCLUSION = 'inclusion', _('Programa de inclusão / AEE')
        OTHER = 'other', _('Outro')

    class Objective(models.TextChoices):
        ACQUISITION = 'acquisition', _('Aquisição de kits')
        DEMO = 'demo', _('Demonstração')
        TRAINING = 'training', _('Formação de professores')
        NETWORK = 'network', _('Implantação em rede')
        PILOT = 'pilot', _('Projeto-piloto')
        PARTNERSHIP = 'partnership', _('Parceria institucional')

    class Status(models.TextChoices):
        NEW = 'new', 'Novo'
        REVIEW = 'review', 'Em análise'
        CONTACTED = 'contacted', 'Contato realizado'
        DEMO_SCHEDULED = 'demo_scheduled', 'Demonstração agendada'
        PROPOSAL = 'proposal', 'Proposta enviada'
        NEGOTIATION = 'negotiation', 'Negociação'
        CONVERTED = 'converted', 'Convertido'
        CLOSED = 'closed', 'Encerrado'

    protocol = models.CharField('protocolo', max_length=32, unique=True, editable=False)
    responsible_name = models.CharField('nome do responsável', max_length=160)
    institution = models.CharField('instituição', max_length=200)
    role = models.CharField('cargo', max_length=120, blank=True)
    institution_type = models.CharField(
        'tipo de instituição',
        max_length=40,
        choices=InstitutionType.choices,
    )
    city = models.CharField('cidade / município', max_length=120)
    state = models.CharField('estado / região', max_length=80)
    email = models.EmailField('e-mail')
    phone = models.CharField('telefone/WhatsApp', max_length=32, blank=True)
    kit_interest = models.ForeignKey(
        'catalog.Kit',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='interest_requests',
        verbose_name='kit de interesse',
    )
    estimated_classes = models.PositiveIntegerField(
        'quantidade estimada de turmas',
        blank=True,
        null=True,
    )
    objective = models.CharField(
        'objetivo',
        max_length=40,
        choices=Objective.choices,
    )
    message = models.TextField('mensagem')
    privacy_accepted = models.BooleanField('privacidade aceita', default=False)
    status = models.CharField(
        'status',
        max_length=30,
        choices=Status.choices,
        default=Status.NEW,
        db_index=True,
    )
    internal_notes = models.TextField('observações internas', blank=True)
    honeypot = models.CharField('honeypot', max_length=100, blank=True, editable=False)
    ip_address = models.GenericIPAddressField('endereço IP', blank=True, null=True)
    user_agent = models.CharField('navegador / user-agent', max_length=255, blank=True)

    class Meta:
        verbose_name = 'manifestação de interesse'
        verbose_name_plural = 'manifestações de interesse'
        ordering = ['-created_at']
        permissions = [
            ('export_interestrequest', 'Pode exportar manifestações em CSV'),
        ]

    def __str__(self):
        return f'{self.protocol} — {self.institution}'

    def save(self, *args, **kwargs):
        if not self.protocol:
            self.protocol = self._generate_protocol()
        self.state = (self.state or '').strip()[:80]
        if self.phone:
            digits = ''.join(ch for ch in self.phone if ch.isdigit())
            self.phone = f'+{digits}' if digits else ''
        super().save(*args, **kwargs)

    @staticmethod
    def _generate_protocol():
        stamp = timezone.now().strftime('%Y%m%d')
        suffix = uuid.uuid4().hex[:8].upper()
        return f'BC-{stamp}-{suffix}'


class InterestStatusHistory(TimeStampedModel):
    interest = models.ForeignKey(
        InterestRequest,
        on_delete=models.CASCADE,
        related_name='history',
        verbose_name='manifestação',
    )
    from_status = models.CharField('status anterior', max_length=30, blank=True)
    to_status = models.CharField('novo status', max_length=30)
    note = models.TextField('nota', blank=True)
    changed_by = models.ForeignKey(
        'auth.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='alterado por',
    )

    class Meta:
        verbose_name = 'histórico de status'
        verbose_name_plural = 'históricos de status'
        ordering = ['-created_at']

    def __str__(self):
        return (
            f'{self.interest.protocol}: '
            f'{self.get_from_status_display()} → {self.get_to_status_display()}'
        )

    def _status_label(self, code: str) -> str:
        if not code:
            return '—'
        try:
            return InterestRequest.Status(code).label
        except ValueError:
            return code

    def get_from_status_display(self):
        return self._status_label(self.from_status)

    def get_to_status_display(self):
        return self._status_label(self.to_status)
