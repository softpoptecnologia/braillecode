import os
import sys

APP_DIR = os.path.dirname(os.path.abspath(__file__))
if APP_DIR not in sys.path:
    sys.path.insert(0, APP_DIR)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
os.environ.setdefault(
    'DJANGO_ALLOWED_HOSTS',
    'braillecode.com.br,www.braillecode.com.br,localhost,127.0.0.1',
)
os.environ.setdefault(
    'DJANGO_CSRF_TRUSTED_ORIGINS',
    'https://braillecode.com.br,https://www.braillecode.com.br,'
    'http://braillecode.com.br,http://www.braillecode.com.br',
)

from django.core.wsgi import get_wsgi_application

application = get_wsgi_application()
