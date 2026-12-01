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

### 2. Configurar a aplicação no cPanel (Setup Python App)

Use **Python 3.10 ou 3.11** (Django 4.2 exige 3.8+; evite 3.6/3.7).

- **Application root:** caminho da pasta `site` (onde estão `manage.py`, `requirements.txt` e `passenger_wsgi.py`)
- **Application URL:** `braillecode.com.br` (ou o domínio desejado)
- **Application startup file:** `passenger_wsgi.py`
- **Application Entry point:** `application`
- **Configuration file:** `requirements.txt` (o da pasta `site`)

Se a instalação automática falhar:

1. Confirme que o Application root é a pasta `site`, não a raiz do repo.
2. O `requirements.txt` atual **não inclui Pillow** (ele costuma quebrar o instalador do cPanel).
3. Após criar a app, abra o Terminal do cPanel e instale manualmente:

```bash
# Ative o virtualenv gerado pelo cPanel (ajuste o caminho mostrado no painel)
source ~/virtualenv/caminho_da_app/3.11/bin/activate
cd ~/caminho/para/site
pip install --upgrade pip
pip install -r requirements.txt
# Opcional (imagens no CMS):
# pip install -r requirements-optional.txt
```

Se o painel gerar um `passenger_wsgi.py` stub (`It works!`), **substitua** pelo arquivo versionado do repositório.

### 3. Ambiente e banco

```bash
cd ~/caminho/para/site
cp .env.example .env
# Edite .env com SECRET_KEY, DEBUG=False, ALLOWED_HOSTS e CSRF_TRUSTED_ORIGINS
python manage.py migrate
python manage.py seed_demo
python manage.py collectstatic --noinput
python manage.py createsuperuser
mkdir -p tmp && touch tmp/restart.txt
```

Exemplo de `.env` em produção:

```env
DJANGO_SECRET_KEY=chave-forte-aqui
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=braillecode.com.br,www.braillecode.com.br
DJANGO_CSRF_TRUSTED_ORIGINS=https://braillecode.com.br,https://www.braillecode.com.br,http://braillecode.com.br,http://www.braillecode.com.br
```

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
