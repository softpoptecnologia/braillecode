# Deploy cPanel (fluxo correto)

## Modelo

1. **Git** fica em: `/home/braillecode/repositories/braillecode`
2. **Site / Python App** fica em: `/home/braillecode/braillecode.com.br`
3. O deploy **copia** o conteúdo de `site/` para `braillecode.com.br/`

Não aponte a raiz da Python App para `repositories/...`.

## 1. Recriar a Python App

- **Raiz do aplicativo:** `braillecode.com.br`
- **URL:** `braillecode.com.br`
- **Startup file:** `passenger_wsgi.py`
- **Entry point:** `application`
- **Python:** 3.11
- **Configuration files:** `requirements.txt`

Isso cria o venv em:

`/home/braillecode/virtualenv/braillecode.com.br`

## 2. Deploy pelo Git do cPanel

1. Abra o repositório → aba **Puxar ou Implementar**
2. Faça **Pull** / **Update from Remote** (commit `e581167` ou mais novo)
3. Clique em **Deploy HEAD Commit**

O arquivo `.cpanel.yml` na raiz do repo copia `site/` → `braillecode.com.br/`.

## 3. Pip + Django

Na Python App:

1. Configuration files → `requirements.txt` → **Executar Pip Install**
2. Scripts:

```text
manage.py migrate
```

```text
manage.py seed_demo
```

```text
manage.py collectstatic --noinput
```

## 4. Arquivo `.env`

Crie em `/home/braillecode/braillecode.com.br/.env`:

```env
DJANGO_SECRET_KEY=chave-forte
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=braillecode.com.br,www.braillecode.com.br
DJANGO_CSRF_TRUSTED_ORIGINS=https://braillecode.com.br,https://www.braillecode.com.br,http://braillecode.com.br,http://www.braillecode.com.br
```

## 5. Reiniciar

**Salvar** / Restart na Python App.

## Se o cPanel mostra o commit novo mas o site não muda

Isso é o caso mais comum. **Pull ≠ site no ar.**

1. Em Git Version Control: **Update from Remote** e depois **Deploy HEAD Commit** (não só o Pull).
2. No Terminal SSH do cPanel, rode o sync forçado:

```bash
bash ~/repositories/braillecode/site/deploy_cpanel.sh
```

Isso faz: `git pull` → apaga/copia `apps`, `config`, `templates`, `static`, `locale` → `migrate` → `seed_demo` → `collectstatic` → `touch tmp/restart.txt`.

3. Confirme que o destino recebeu o código:

```bash
ls ~/braillecode.com.br/locale/en/LC_MESSAGES/
grep -n "lang-switch\|contact-page\|i18n" ~/braillecode.com.br/templates/components/header.html ~/braillecode.com.br/static/css/main.css | head
ls ~/braillecode.com.br/staticfiles/css/main.css
```

4. Se o seletor de idioma / formulário novo ainda não aparecer: na Python App, **Restart** e limpe o cache do navegador (Ctrl+F5).

Se `apps/painel` ou `locale/` não existirem em `~/braillecode.com.br`, o Deploy HEAD não rodou — faça Deploy HEAD de novo e rode o script.
