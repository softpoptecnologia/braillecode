import os

import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.test import Client


def main() -> None:
    c = Client()
    r = c.post('/i18n/setlang/', {'language': 'en', 'next': '/contato/'})
    print('setlang en', r.status_code, r.headers.get('Location'))
    r2 = c.get('/contato/')
    html = r2.content.decode('utf-8')
    print('cookie', c.cookies.get('django_language'))
    print('Institutional request' in html, 'Contact' in html, 'Solicitação institucional' in html)
    r3 = c.post('/i18n/setlang/', {'language': 'yrl', 'next': '/contato/'})
    print('setlang yrl', r3.status_code)
    r4 = c.get('/contato/')
    html4 = r4.content.decode('utf-8')
    print('Nheenhaã' in html4, 'Maã demostração' in html4 or 'Maã demostração' in html4)
    print('sample', 'Nheenhaã' if 'Nheenhaã' in html4 else html4[html4.find('<title>'):html4.find('</title>')+8])


if __name__ == '__main__':
    main()
