import os
import re

from django.db import models
from django.core.exceptions import ValidationError

from apps.core.models import PublishableModel, SEOFields, TimeStampedModel


class SiteSettings(TimeStampedModel):
    """Configuração singleton da plataforma."""

    site_name = models.CharField(max_length=120, default='BrailleCode')
    tagline = models.CharField(
        max_length=255,
        default='Todo estudante pode aprender computação.',
    )
    support_sentence = models.TextField(
        default=(
            'Transformamos o ensino de computação em experiências físicas, '
            'digitais e sensoriais, criando novas possibilidades de aprendizagem para todos.'
        ),
    )
    contact_email = models.EmailField(blank=True)
    whatsapp_number = models.CharField(
        'WhatsApp (somente dígitos com DDI)',
        max_length=20,
        blank=True,
        help_text='Ex.: 5581999999999. Deixe vazio para ocultar o botão público. Pode vir de WHATSAPP_NUMBER no .env.',
    )
    whatsapp_default_message = models.CharField(
        max_length=255,
        default=(
            'Olá! Gostaria de conhecer as soluções educacionais da BrailleCode '
            'para nossa instituição.'
        ),
    )
    privacy_summary = models.TextField(
        blank=True,
        default=(
            'Coletamos apenas dados institucionais necessários para responder '
            'manifestações de interesse comercial. Não coletamos dados pessoais '
            'de estudantes, diagnósticos ou informações de saúde.'
        ),
    )
    footer_text = models.CharField(
        max_length=255,
        default='Tecnologia educacional inclusiva · Pernambuco, Brasil',
    )
    show_accessibility_toolbar = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'configuração do site'
        verbose_name_plural = 'configurações do site'

    def __str__(self):
        return self.site_name

    def clean(self):
        if self.whatsapp_number and not self.whatsapp_number.isdigit():
            raise ValidationError(
                {'whatsapp_number': 'Informe apenas dígitos (DDI + DDD + número).'}
            )

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        updates = []
        # .env preenche apenas quando o CMS ainda está vazio (não sobrescreve limpeza manual).
        env_wa = re.sub(r'\D', '', os.getenv('WHATSAPP_NUMBER', '') or '')
        if env_wa and not obj.whatsapp_number:
            obj.whatsapp_number = env_wa
            updates.append('whatsapp_number')
        env_email = (os.getenv('CONTACT_EMAIL') or os.getenv('DEFAULT_FROM_EMAIL') or '').strip()
        if env_email and not obj.contact_email:
            obj.contact_email = env_email
            updates.append('contact_email')
        if updates:
            obj.save(update_fields=updates)
        return obj


class HomeSection(PublishableModel, SEOFields):
    class SectionKey(models.TextChoices):
        HERO = 'hero', 'Hero'
        PROBLEM = 'problem', 'Problema educacional'
        SOLUTION = 'solution', 'Solução'
        KITS = 'kits', 'Kits'
        LEARNING = 'learning', 'Aprendizagem'
        INCLUSION = 'inclusion', 'Inclusão'
        BNCC = 'bncc', 'BNCC'
        UNPLUGGED = 'unplugged', 'Desplugada'
        SCIENCE = 'science', 'Ciência'
        ACTIVITIES = 'activities', 'Atividades'
        CTA = 'cta', 'Chamada comercial'
        CUSTOM = 'custom', 'Personalizada'

    key = models.CharField(max_length=40, choices=SectionKey.choices, unique=True)
    eyebrow = models.CharField(max_length=120, blank=True)
    title = models.CharField(max_length=200)
    subtitle = models.TextField(blank=True)
    body = models.TextField(blank=True)
    primary_cta_label = models.CharField(max_length=80, blank=True)
    primary_cta_url = models.CharField(max_length=200, blank=True)
    secondary_cta_label = models.CharField(max_length=80, blank=True)
    secondary_cta_url = models.CharField(max_length=200, blank=True)
    media_slot_label = models.CharField(
        max_length=120,
        blank=True,
        help_text='Área administrável para foto/vídeo real futuro.',
    )

    class Meta:
        verbose_name = 'seção da página inicial'
        verbose_name_plural = 'seções da página inicial'
        ordering = ['sort_order', 'id']

    def __str__(self):
        return f'{self.get_key_display()}: {self.title}'


class Banner(PublishableModel):
    title = models.CharField(max_length=160)
    subtitle = models.CharField(max_length=255, blank=True)
    cta_label = models.CharField(max_length=80, blank=True)
    cta_url = models.CharField(max_length=200, blank=True)
    tone = models.CharField(
        max_length=40,
        default='award',
        help_text='Identificador visual (award, info, cta).',
    )

    class Meta:
        verbose_name = 'banner'
        verbose_name_plural = 'banners'
        ordering = ['sort_order', '-created_at']

    def __str__(self):
        return self.title


class CTABlock(PublishableModel):
    title = models.CharField(max_length=160)
    body = models.TextField(blank=True)
    button_label = models.CharField(max_length=80)
    button_url = models.CharField(max_length=200)
    page_slug = models.CharField(
        max_length=80,
        blank=True,
        help_text='Opcional: restringe exibição a uma página (ex.: kits).',
    )

    class Meta:
        verbose_name = 'chamada comercial'
        verbose_name_plural = 'chamadas comerciais'
        ordering = ['sort_order', 'id']

    def __str__(self):
        return self.title


class FAQ(PublishableModel):
    question = models.CharField(max_length=255)
    answer = models.TextField()
    category = models.CharField(max_length=80, blank=True)

    class Meta:
        verbose_name = 'pergunta frequente'
        verbose_name_plural = 'perguntas frequentes'
        ordering = ['sort_order', 'id']

    def __str__(self):
        return self.question


class MediaAsset(PublishableModel):
    class MediaType(models.TextChoices):
        IMAGE = 'image', 'Imagem'
        VIDEO = 'video', 'Vídeo'
        DOCUMENT = 'document', 'Documento'
        SLOT = 'slot', 'Área reservada'

    title = models.CharField(max_length=160)
    media_type = models.CharField(max_length=20, choices=MediaType.choices)
    file = models.FileField(upload_to='cms/media/', blank=True, null=True)
    external_url = models.URLField(blank=True)
    alt_text = models.CharField(max_length=255, blank=True)
    caption = models.CharField(max_length=255, blank=True)
    transcript = models.TextField(blank=True)
    is_ready = models.BooleanField(
        'conteúdo disponível',
        default=False,
        help_text='Se falso, a interface indica que o conteúdo está em preparação.',
    )
    slot_key = models.CharField(max_length=80, blank=True, db_index=True)

    class Meta:
        verbose_name = 'mídia'
        verbose_name_plural = 'mídias'
        ordering = ['sort_order', '-created_at']

    def __str__(self):
        return self.title


class PageContent(PublishableModel, SEOFields):
    """Conteúdo administrável de páginas institucionais."""

    slug = models.SlugField(unique=True)
    title = models.CharField(max_length=160)
    eyebrow = models.CharField(max_length=120, blank=True)
    lead = models.TextField(blank=True)
    body = models.TextField(blank=True)
    template_hint = models.CharField(max_length=80, blank=True)

    class Meta:
        verbose_name = 'conteúdo de página'
        verbose_name_plural = 'conteúdos de páginas'
        ordering = ['sort_order', 'title']

    def __str__(self):
        return self.title
