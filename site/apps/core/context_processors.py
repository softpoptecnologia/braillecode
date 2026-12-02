from django.utils.translation import gettext as _

from apps.cms.models import MediaAsset, SiteSettings

# Telas do app: imagem padrão em static + slot no painel (Mídias) para trocar.
APP_SHOWCASE_DEFAULTS = (
    {
        'slot': 'app-home',
        'static': 'images/app/app-home.jpg',
        'title': '01 · Abrir o app',
        'caption': 'Digitalizar lógica com orientação por áudio para enquadrar os blocos.',
        'alt': 'Tela inicial do app BrailleCode: Digitalizar Lógica',
    },
    {
        'slot': 'app-capture',
        'static': 'images/app/app-capture.jpg',
        'title': '02 · Ler os blocos',
        'caption': 'A câmera captura a montagem física; o áudio guia o enquadramento.',
        'alt': 'Tela de câmera do app BrailleCode lendo os blocos físicos',
    },
    {
        'slot': 'app-result',
        'static': 'images/app/app-result.jpg',
        'title': '03 · Narrar e gerar Python',
        'caption': 'O app explica o que foi construído e mostra o código Python.',
        'alt': 'Tela de resultado do app BrailleCode com narração e código Python',
    },
)


def _app_showcase_shots():
    slots = {
        a.slot_key: a
        for a in MediaAsset.objects.filter(
            slot_key__in=[d['slot'] for d in APP_SHOWCASE_DEFAULTS],
            status='published',
            is_ready=True,
        )
        if a.slot_key
    }
    shots = []
    for default in APP_SHOWCASE_DEFAULTS:
        asset = slots.get(default['slot'])
        url = ''
        title = default['title']
        caption = default['caption']
        alt = default['alt']
        if asset and asset.file:
            url = asset.file.url
            if asset.caption:
                caption = asset.caption
            if asset.alt_text:
                alt = asset.alt_text
            if asset.title:
                title = asset.title
        shots.append({
            'slot': default['slot'],
            'static': default['static'],
            'url': url,
            'title': title,
            'caption': caption,
            'alt': alt,
        })
    return shots


def site_globals(request):
    settings_obj = SiteSettings.load()
    whatsapp_url = ''
    if settings_obj.whatsapp_number:
        from urllib.parse import quote

        page = request.path
        msg = settings_obj.whatsapp_default_message
        if '/kits/' in page and page.count('/') >= 2:
            slug = page.rstrip('/').split('/')[-1]
            msg = (
                f'Olá! Gostaria de conhecer o kit {slug.replace("-", " ").title()} '
                f'da BrailleCode para nossa instituição.'
            )
        whatsapp_url = f'https://wa.me/{settings_obj.whatsapp_number}?text={quote(msg)}'

    return {
        'site_settings': settings_obj,
        'whatsapp_url': whatsapp_url,
        'app_showcase_shots': _app_showcase_shots(),
        'nav_items': [
            {'label': _('Kits'), 'url': '/kits/'},
            {'label': _('Aplicativo'), 'url': '/aplicativo/'},
            {'label': _('Como funciona'), 'url': '/como-funciona/'},
            {'label': _('Academy'), 'url': '/academy/'},
            {'label': _('BNCC'), 'url': '/bncc-computacao/'},
            {'label': _('Instituições'), 'url': '/para-escolas-e-governos/'},
        ],
    }
