# Guia de publicação

## Checklist antes de expor publicamente

1. Definir `DJANGO_SECRET_KEY` forte e `DJANGO_DEBUG=False`
2. Configurar `DJANGO_ALLOWED_HOSTS` e `DJANGO_CSRF_TRUSTED_ORIGINS` (com HTTPS)
3. Configurar WhatsApp real no CMS (ou deixar vazio)
4. Inserir fotos/vídeos reais autorizados
5. Confirmar textos de premiação/eventos
6. Revisar matriz BNCC com equipe pedagógica
7. Garantir repositório privado para código proprietário
8. Não publicar APK, lojas ou GitHub público

## Windows — execução local de apresentação

```powershell
cd site
.\.venv\Scripts\Activate.ps1
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

## cPanel + Phusion Passenger

O arquivo `passenger_wsgi.py` na raiz de `site/` substitui o stub padrão do cPanel (`It works!`).

### 1. Enviar o código

Clone ou faça pull do repositório no servidor, mantendo a aplicação em uma pasta como:

```text
/home/USER/braillecode/site/
```

### 2. Ambiente Python

No Terminal do cPanel (ou SSH):

```bash
cd ~/braillecode/site
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edite .env com SECRET_KEY, DEBUG=False, ALLOWED_HOSTS e CSRF_TRUSTED_ORIGINS
python manage.py migrate
python manage.py seed_demo
python manage.py collectstatic --noinput
python manage.py createsuperuser
```

Exemplo de `.env` em produção:

```env
DJANGO_SECRET_KEY=chave-forte-aqui
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=seudominio.com.br,www.seudominio.com.br
DJANGO_CSRF_TRUSTED_ORIGINS=https://seudominio.com.br,https://www.seudominio.com.br
```

### 3. Configurar a aplicação no cPanel

Em **Setup Python App** / **Application Manager**:

- **Application root:** `/home/USER/braillecode/site`
- **Application URL:** o domínio ou subdomínio desejado
- **Application startup file:** `passenger_wsgi.py`
- **Application Entry point:** `application`
- **Passenger Python:** `/home/USER/braillecode/site/.venv/bin/python`

Se o painel gerar um `passenger_wsgi.py` stub, **substitua** pelo arquivo versionado do repositório.

Há um exemplo de `.htaccess` em `.htaccess.example`.

### 4. Estáticos e mídia

- Rode `collectstatic` (destino: `staticfiles/`).
- No cPanel, sirva `/static/` a partir de `staticfiles/` (Alias/Rewrite) ou configure o domínio para a pasta correta.
- Garanta permissão de escrita em `media/` para uploads do CMS.

### 5. Reiniciar a aplicação

Após alterar código ou `.env`, use **Restart** na Python App do cPanel (ou toque em `tmp/restart.txt`):

```bash
mkdir -p ~/braillecode/site/tmp
touch ~/braillecode/site/tmp/restart.txt
```
