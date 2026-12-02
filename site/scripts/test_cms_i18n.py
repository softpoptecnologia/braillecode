import os

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
import django

django.setup()

from django.conf import settings
from django.test import Client, override_settings


@override_settings(ALLOWED_HOSTS=['*', 'testserver', 'localhost', '127.0.0.1'])
def main():
    c = Client()
    c.get('/idioma/en/?next=/')
    home = c.get('/').content.decode('utf-8', 'replace')
    print('home EN title', 'Every student can learn computing.' in home)
    print('home EN challenge', 'Computing still reaches classrooms unevenly.' in home)
    print('home PT leftover hero?', 'Todo estudante pode aprender computação.' in home)
    c.get('/idioma/es/?next=/contato/')
    contact = c.get('/contato/').content.decode('utf-8', 'replace')
    print('contact ES', 'Hable con BrailleCode' in contact)
    print('cookie', c.cookies.get(settings.LANGUAGE_COOKIE_NAME))


if __name__ == '__main__':
    main()
