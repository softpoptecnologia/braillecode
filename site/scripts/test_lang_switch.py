import os

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

import django

django.setup()

from django.conf import settings
from django.test import Client, override_settings


@override_settings(ALLOWED_HOSTS=['*', 'testserver', 'localhost', '127.0.0.1'])
def main():
    c = Client()
    r = c.get('/idioma/en/?next=/contato/', HTTP_ACCEPT_LANGUAGE='pt-BR')
    print('switch en', r.status_code, r.url, c.cookies.get(settings.LANGUAGE_COOKIE_NAME))
    r2 = c.get('/contato/')
    html = r2.content.decode('utf-8', 'replace')
    print('en ok', 'Institutional request' in html, 'lang="en"' in html, 'Request a demo' in html)
    r3 = c.get('/idioma/es/?next=/contato/')
    r4 = c.get('/contato/')
    html4 = r4.content.decode('utf-8', 'replace')
    print('es ok', 'Solicitud institucional' in html4, 'lang="es"' in html4)
    r5 = c.get('/idioma/yrl/?next=/contato/')
    r6 = c.get('/contato/')
    html6 = r6.content.decode('utf-8', 'replace')
    print('yrl ok', 'Nheenhaã' in html6 or 'Pedido institucional' in html6, 'lang="yrl"' in html6)


if __name__ == '__main__':
    main()
