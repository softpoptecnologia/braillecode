# Relatório de testes — S01

## Comandos executados

```text
python manage.py check
python manage.py makemigrations
python manage.py migrate
python manage.py seed_demo
python manage.py test apps.core.tests
```

## Resultado

- `check`: sem issues
- migrations: aplicadas
- `seed_demo`: idempotente, OK
- testes: **11 passed**

## Cobertura validada

- Páginas públicas HTTP 200
- Rascunhos CMS/kits fora do público
- Filtros Academy
- Catálogo e detalhe de kit
- Formulário comercial + protocolo + PRG
- WhatsApp condicional
- Ausência de APK / lojas / GitHub na home
- Admin comercial autenticado
