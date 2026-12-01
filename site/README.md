# BrailleCode — Plataforma comercial, institucional e pedagógica (S01)

Estado alvo: `BRAILLECODE_S01_MARKETING_CMS_DEMO_READY`

Portal Django para marketing educacional, catálogo de kits, Academy, BNCC Computação e captação comercial institucional. A tecnologia proprietária **não** é disponibilizada para download.

A versão HTML original permanece em `reference/` para consulta visual.

## Requisitos

- Windows 10/11
- Python 3.11+

## Setup (Windows / PowerShell)

```powershell
cd site
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
python manage.py migrate
python manage.py seed_demo
python manage.py createsuperuser
python manage.py runserver
```

Acesse:

- Site: http://127.0.0.1:8000/
- CMS: http://127.0.0.1:8000/admin/

## Comandos de validação

```powershell
python manage.py check
python manage.py makemigrations
python manage.py migrate
python manage.py seed_demo
python manage.py test
```

## Apps

| App | Função |
|---|---|
| `core` | Home, páginas institucionais, a11y, contexto global |
| `cms` | Configurações, seções, banners, FAQs, mídias, páginas |
| `catalog` | Linhas, kits, fases de aprendizagem |
| `academy` | Atividades, filtros, mini vídeos |
| `curriculum` | Etapas, eixos, habilidades BNCC, vínculos pedagógicos |
| `institutional` | Equipe, prêmios, eventos, missão/visão |
| `commercial` | Formulário de interesse, protocolos, gestão comercial |

## Restrições desta fase

- Sem download de aplicativo / APK / lojas
- Sem links públicos para GitHub
- Sem compra direta ou preços fictícios
- Sem métricas de impacto inventadas
- WhatsApp só aparece se o número estiver configurado no CMS

## Documentação

Veja a pasta `docs/` para arquitetura, modelo de dados, design system, CMS, publicação, roadmap de IA e relatórios.
