#!/bin/bash
# Sincroniza o código do Git para a Python App no cPanel e reinicia.
# Uso (SSH / Terminal cPanel):
#   bash ~/repositories/braillecode/site/deploy_cpanel.sh

set -euo pipefail

REPO="${REPO:-$HOME/repositories/braillecode}"
SRC="${SRC:-$REPO/site}"
DEST="${DEST:-$HOME/braillecode.com.br}"
VENV="${VENV:-$HOME/virtualenv/braillecode.com.br/3.11/bin/activate}"

echo "==> Repo:  $REPO"
echo "==> Origem: $SRC"
echo "==> Destino: $DEST"

if [ ! -d "$SRC/apps/painel" ]; then
  echo "ERRO: apps/painel não existe em $SRC"
  echo "Faça git pull no repositório primeiro."
  exit 1
fi

if [ ! -d "$DEST" ]; then
  echo "ERRO: destino $DEST não existe"
  exit 1
fi

echo "==> Atualizando Git..."
cd "$REPO"
git fetch origin
git checkout main
git pull --ff-only origin main || git pull origin main

echo "==> Copiando site/ -> braillecode.com.br/"
/bin/cp -f "$SRC/passenger_wsgi.py" "$DEST/passenger_wsgi.py"
/bin/cp -f "$SRC/manage.py" "$DEST/manage.py"
/bin/cp -f "$SRC/requirements.txt" "$DEST/requirements.txt"
/bin/cp -f "$SRC/install_deps.py" "$DEST/install_deps.py" 2>/dev/null || true

# Substitui pastas inteiras (evita arquivo velho sobrando)
/bin/rm -rf "$DEST/apps" "$DEST/config" "$DEST/templates" "$DEST/locale"
/bin/cp -a "$SRC/apps" "$DEST/"
/bin/cp -a "$SRC/config" "$DEST/"
/bin/cp -a "$SRC/templates" "$DEST/"
/bin/cp -a "$SRC/static" "$DEST/"
/bin/cp -a "$SRC/locale" "$DEST/" 2>/dev/null || true
/bin/cp -a "$SRC/scripts" "$DEST/" 2>/dev/null || true
/bin/mkdir -p "$DEST/media" "$DEST/tmp" "$DEST/staticfiles"

if [ ! -f "$DEST/config/urls.py" ] || ! grep -q "painel" "$DEST/config/urls.py"; then
  echo "ERRO: config/urls.py no destino ainda sem painel"
  exit 1
fi
if [ ! -d "$DEST/apps/painel" ]; then
  echo "ERRO: apps/painel não chegou no destino"
  exit 1
fi

echo "==> OK: painel presente em $DEST/apps/painel"
grep "painel" "$DEST/config/urls.py" || true

if [ -f "$VENV" ]; then
  # shellcheck disable=SC1090
  source "$VENV"
  echo "==> Venv: $(python -V)"
  cd "$DEST"
  python manage.py migrate --noinput
  python manage.py seed_demo
  python manage.py seed_i18n_content
  python manage.py collectstatic --noinput
else
  echo "AVISO: venv não encontrado em $VENV — pule migrate/seed/collectstatic"
fi

/bin/mkdir -p "$DEST/tmp"
/bin/touch "$DEST/tmp/restart.txt"
echo "==> Reinício solicitado (tmp/restart.txt)"
echo "Pronto. Teste: https://braillecode.com.br/painel/"
