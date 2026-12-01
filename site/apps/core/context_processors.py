from apps.cms.models import SiteSettings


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
        'nav_items': [
            {'label': 'Kits', 'url': '/kits/'},
            {'label': 'Como funciona', 'url': '/como-funciona/'},
            {'label': 'Academy', 'url': '/academy/'},
            {'label': 'BNCC', 'url': '/bncc-computacao/'},
            {'label': 'Instituições', 'url': '/para-escolas-e-governos/'},
        ],
    }
