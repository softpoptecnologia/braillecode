# Arquitetura — BrailleCode S01

## Visão geral

Django 5 atua como backend + CMS. O frontend é HTML semântico, CSS próprio e JavaScript modular (navegação, a11y e demonstrações educativas). SQLite é o banco da fase; a configuração admite evolução para PostgreSQL via `DATABASE_URL` (sem ativar dependência agora).

```text
Browser → Django URLs → Views (core/catalog/academy/commercial)
                      → ORM / SQLite
                      → Templates + static/
Administradores → Django Admin (CMS + comercial)
```

## Fronteiras

- Tudo público e comercial reside em `site/`.
- Flutter, visão computacional, painel analítico e experimentos de IA permanecem fora e não são acoplados.
- Demonstrações JS não chamam APIs externas nem executam código arbitrário.

## Publicação de conteúdo

Modelos publicáveis usam `status` (`draft` / `published` / `archived`). Views públicas filtram `status=published`.

## Comercial

`InterestRequest` gera protocolo único `BC-YYYYMMDD-XXXXXXXX`, persiste no SQLite e aparece apenas no Admin. Exportação CSV exige permissão `commercial.export_interestrequest` ou superusuário.

## Preparação futura

- PostgreSQL
- Áreas restritas na Academy
- Integrações de IA locais/externas (documentadas em `roadmap-ia.md`)
- Mídias reais via `MediaAsset` / campos de upload
