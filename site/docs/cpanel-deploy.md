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
