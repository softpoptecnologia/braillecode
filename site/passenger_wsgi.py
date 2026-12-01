"""
Entrypoint WSGI para Phusion Passenger (cPanel).

Substitua o passenger_wsgi.py padrão do cPanel por este arquivo
na raiz da aplicação Django (pasta site/).
"""

import os
import sys

# Diretório deste arquivo = raiz do projeto Django (onde está manage.py).
APP_DIR = os.path.dirname(os.path.abspath(__file__))

# Garante que o Python encontre o pacote `config` e os apps.
if APP_DIR not in sys.path:
    sys.path.insert(0, APP_DIR)

# Virtualenv do projeto (caminho típico no cPanel/Linux).
VENV_DIR = os.path.join(APP_DIR, '.venv')
VENV_SITEPACKAGES = None
if os.path.isdir(os.path.join(VENV_DIR, 'lib')):
    for name in os.listdir(os.path.join(VENV_DIR, 'lib')):
        candidate = os.path.join(VENV_DIR, 'lib', name, 'site-packages')
        if os.path.isdir(candidate):
            VENV_SITEPACKAGES = candidate
            break

if VENV_SITEPACKAGES and VENV_SITEPACKAGES not in sys.path:
    sys.path.insert(0, VENV_SITEPACKAGES)

# Carrega variáveis de ambiente do arquivo .env, se existir.
env_path = os.path.join(APP_DIR, '.env')
if os.path.isfile(env_path):
    try:
        from dotenv import load_dotenv

        load_dotenv(env_path)
    except Exception:
        # Fallback mínimo caso python-dotenv não esteja disponível.
        with open(env_path, encoding='utf-8') as handle:
            for line in handle:
                line = line.strip()
                if not line or line.startswith('#') or '=' not in line:
                    continue
                key, value = line.split('=', 1)
                os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

from django.core.wsgi import get_wsgi_application

application = get_wsgi_application()
