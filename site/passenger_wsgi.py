"""
Entrypoint WSGI para Phusion Passenger (cPanel).

Use este arquivo como Application startup file.
Entry point: application

Application root deve apontar para esta pasta (onde estão manage.py
e requirements.txt), NÃO para um stub "It works!".
"""

import os
import sys

APP_DIR = os.path.dirname(os.path.abspath(__file__))

# Garante imports de `config` e `apps`.
if APP_DIR not in sys.path:
    sys.path.insert(0, APP_DIR)

# Inclui site-packages do venv local (.venv) se existir.
# No cPanel o venv oficial costuma ser injetado pelo Passenger;
# este bloco cobre instalação manual complementar.
_venv_lib = os.path.join(APP_DIR, '.venv', 'lib')
if os.path.isdir(_venv_lib):
    for name in os.listdir(_venv_lib):
        site_packages = os.path.join(_venv_lib, name, 'site-packages')
        if os.path.isdir(site_packages) and site_packages not in sys.path:
            sys.path.insert(0, site_packages)
            break

# Carrega .env antes do Django.
_env_path = os.path.join(APP_DIR, '.env')
if os.path.isfile(_env_path):
    try:
        from dotenv import load_dotenv

        load_dotenv(_env_path)
    except Exception:
        with open(_env_path, encoding='utf-8') as handle:
            for raw in handle:
                line = raw.strip()
                if not line or line.startswith('#') or '=' not in line:
                    continue
                key, value = line.split('=', 1)
                os.environ.setdefault(
                    key.strip(),
                    value.strip().strip('"').strip("'"),
                )

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
os.environ.setdefault('DJANGO_ALLOWED_HOSTS', 'braillecode.com.br,www.braillecode.com.br,localhost,127.0.0.1')
os.environ.setdefault(
    'DJANGO_CSRF_TRUSTED_ORIGINS',
    'https://braillecode.com.br,https://www.braillecode.com.br,http://braillecode.com.br,http://www.braillecode.com.br',
)

from django.core.wsgi import get_wsgi_application

application = get_wsgi_application()
