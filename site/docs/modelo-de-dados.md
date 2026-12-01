# Modelo de dados (S01)

## CMS

- `SiteSettings` (singleton): identidade, e-mail, WhatsApp, privacidade
- `HomeSection`, `Banner`, `CTABlock`, `FAQ`, `MediaAsset`, `PageContent`

## Catálogo

- `ProductLine` → `Kit` → `KitImage`
- `LearningPhase` (M2M com kits)
- Status comercial do kit: protótipo, pesquisa, desenvolvimento, disponível, indisponível

## Currículo

- `SchoolStage` → `SchoolYear`
- `CurriculumAxis` → `Skill`
- `PedagogicalLink`: Kit ↔ Fase ↔ Atividade ↔ Habilidade

Habilidades seedadas (texto oficial do anexo ao Parecer CNE/CEB nº 2/2022):

- EF01CO01, EF01CO02, EF01CO03, EF01CO04, EF01CO05

## Academy

- `VideoCategory` → `MiniVideo`
- `LearningTrail`
- `Activity` (filtros por etapa, ano, kit, fase, nível, modalidade, eixo, habilidade, acessibilidade, duração)

## Institucional

- `TeamMember`, `Award`, `Event`, `NewsItem`, `InstitutionalValue`, `MissionVision`

## Comercial

- `InterestRequest`
- `InterestStatusHistory`
