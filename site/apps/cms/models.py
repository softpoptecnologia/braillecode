import os
import re

from django.db import models
from django.core.exceptions import ValidationError

from apps.core.models import PublishableModel, SEOFields, TimeStampedModel
from apps.cms.translatable import TranslatableMixin


class SiteSettings(TranslatableMixin, TimeStampedModel):
    """Configuração singleton da plataforma."""

    site_name = models.CharField('nome do site', max_length=120, default='BrailleCode')
    tagline = models.CharField(
        'slogan',
        max_length=255,
        default='Todo estudante pode aprender computação.',
    )
    support_sentence = models.TextField(
        'frase de apoio',
        default=(
            'Transformamos o ensino de computação em experiências físicas, '
            'digitais e sensoriais, criando novas possibilidades de aprendizagem para todos.'
        ),
    )
    contact_email = models.EmailField('e-mail de contato', blank=True)
    whatsapp_number = models.CharField(
        'WhatsApp (somente dígitos com DDI)',
        max_length=20,
        blank=True,
        help_text='Ex.: 5581999999999. Deixe vazio para ocultar o botão público.',
    )
    whatsapp_default_message = models.CharField(
        'mensagem padrão do WhatsApp',
        max_length=255,
        default=(
            'Olá! Gostaria de conhecer as soluções educacionais da BrailleCode '
            'para nossa instituição.'
        ),
    )
    privacy_summary = models.TextField(
        'resumo de privacidade',
        blank=True,
        default=(
            'Coletamos apenas dados institucionais necessários para responder '
            'manifestações de interesse comercial. Não coletamos dados pessoais '
            'de estudantes, diagnósticos ou informações de saúde.'
        ),
    )
    footer_text = models.CharField(
        'texto do rodapé',
        max_length=255,
        default='Tecnologia educacional inclusiva · Pernambuco, Brasil',
    )
    show_accessibility_toolbar = models.BooleanField(
        'exibir barra de acessibilidade',
        default=True,
    )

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


class HomeSection(TranslatableMixin, PublishableModel, SEOFields):
    class SectionKey(models.TextChoices):
        HERO = 'hero', 'Abertura (hero)'
        PROBLEM = 'problem', 'Problema educacional'
        SOLUTION = 'solution', 'Solução'
        KITS = 'kits', 'Kits'
        LEARNING = 'learning', 'Jornada / aprendizagem'
        INCLUSION = 'inclusion', 'Inclusão'
        BNCC = 'bncc', 'BNCC'
        UNPLUGGED = 'unplugged', 'Computação desplugada'
        SCIENCE = 'science', 'Ciência e inovação'
        ACTIVITIES = 'activities', 'Atividades'
        CTA = 'cta', 'Chamada comercial'
        CUSTOM = 'custom', 'Personalizada'

    key = models.CharField(
        'chave da seção',
        max_length=40,
        choices=SectionKey.choices,
        unique=True,
        help_text='Define qual faixa da página inicial este bloco alimenta.',
    )
    eyebrow = models.CharField('chapéu / etiqueta', max_length=120, blank=True)
    title = models.CharField('título', max_length=200)
    subtitle = models.TextField('subtítulo', blank=True)
    body = models.TextField('texto', blank=True)
    primary_cta_label = models.CharField('texto do botão principal', max_length=80, blank=True)
    primary_cta_url = models.CharField('link do botão principal', max_length=200, blank=True)
    secondary_cta_label = models.CharField('texto do botão secundário', max_length=80, blank=True)
    secondary_cta_url = models.CharField('link do botão secundário', max_length=200, blank=True)
    media_slot_label = models.CharField(
        'rótulo do espaço de mídia',
        max_length=120,
        blank=True,
        help_text='Área reservada para foto ou vídeo real.',
    )

    class Meta:
        verbose_name = 'seção da página inicial'
        verbose_name_plural = 'seções da página inicial'
        ordering = ['sort_order', 'id']

    def __str__(self):
        return f'{self.get_key_display()}: {self.title}'


class Banner(TranslatableMixin, PublishableModel):
    title = models.CharField('título', max_length=160)
    subtitle = models.CharField('subtítulo', max_length=255, blank=True)
    cta_label = models.CharField('texto do botão', max_length=80, blank=True)
    cta_url = models.CharField('link do botão', max_length=200, blank=True)
    tone = models.CharField(
        'tom visual',
        max_length=40,
        default='award',
        help_text='Identificador visual: award (prêmio), info ou cta.',
    )

    class Meta:
        verbose_name = 'banner'
        verbose_name_plural = 'banners'
        ordering = ['sort_order', '-created_at']

    def __str__(self):
        return self.title


class CTABlock(TranslatableMixin, PublishableModel):
    title = models.CharField('título', max_length=160)
    body = models.TextField('texto', blank=True)
    button_label = models.CharField('texto do botão', max_length=80)
    button_url = models.CharField('link do botão', max_length=200)
    page_slug = models.CharField(
        'slug da página (onde aparece)',
        max_length=80,
        blank=True,
        help_text='Vazio ou “home” = página inicial; “instituicoes” = escolas e governos.',
    )

    class Meta:
        verbose_name = 'chamada comercial'
        verbose_name_plural = 'chamadas comerciais'
        ordering = ['sort_order', 'id']

    def __str__(self):
        return self.title


class FAQ(TranslatableMixin, PublishableModel):
    question = models.CharField('pergunta', max_length=255)
    answer = models.TextField('resposta')
    category = models.CharField('categoria', max_length=80, blank=True)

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

    title = models.CharField('título', max_length=160)
    media_type = models.CharField('tipo de mídia', max_length=20, choices=MediaType.choices)
    file = models.FileField('arquivo', upload_to='cms/media/', blank=True, null=True)
    external_url = models.URLField('URL externa', blank=True)
    alt_text = models.CharField('texto alternativo', max_length=255, blank=True)
    caption = models.CharField('legenda', max_length=255, blank=True)
    transcript = models.TextField('transcrição', blank=True)
    is_ready = models.BooleanField(
        'conteúdo disponível',
        default=False,
        help_text='Se desmarcado, a interface indica que o conteúdo ainda está em preparação.',
    )
    slot_key = models.CharField('chave do slot', max_length=80, blank=True, db_index=True)

    class Meta:
        verbose_name = 'mídia'
        verbose_name_plural = 'mídias'
        ordering = ['sort_order', '-created_at']

    def __str__(self):
        return self.title


class PageContent(TranslatableMixin, PublishableModel, SEOFields):
    """Conteúdo administrável de páginas institucionais."""

    slug = models.SlugField(
        'slug (URL)',
        unique=True,
        help_text='Ex.: quem-somos, bncc-computacao, privacidade.',
    )
    title = models.CharField('título', max_length=160)
    eyebrow = models.CharField('chapéu / etiqueta', max_length=120, blank=True)
    lead = models.TextField('lead / introdução', blank=True)
    body = models.TextField('texto principal', blank=True)
    template_hint = models.CharField('dica de template', max_length=80, blank=True)

    class Meta:
        verbose_name = 'conteúdo de página'
        verbose_name_plural = 'conteúdos de páginas'
        ordering = ['sort_order', 'title']

    def __str__(self):
        return self.title
