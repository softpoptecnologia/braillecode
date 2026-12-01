# Design system — BrailleCode

## Princípios

- Identidade própria inspirada no HTML de referência e em EdTechs hands-on (sem copiar marcas).
- Produto físico como âncora visual.
- Tipografia expressiva: **Fraunces** (display) + **Manrope** (texto).
- Logomarca oficial preservada (`static/images/logo.png`).

## Tokens

| Token | Valor |
|---|---|
| `--ink` | `#17243b` |
| `--paper` | `#fffdf7` |
| `--blue` | `#1648d5` |
| `--yellow` | `#ffda50` |
| `--mint` | `#b8ead6` |
| `--lilac` | `#e9e5ff` |
| `--sand` | `#fff1c8` |
| `--coral` | `#ff9b75` |

## Componentes

- Botões com sombra deslocada
- Tiles do hero (Braille / SE / código)
- Cards de kit com destaque para o protótipo existente
- Faixa de premiação
- Painéis de demonstração interativa
- FAB WhatsApp (somente com número configurado)
- Toolbar de a11y integrada (fonte, contraste, movimento)

## Acessibilidade

Meta WCAG 2.2 AA: skip link, foco visível, labels, `aria-live`, teclado nas demos, `prefers-reduced-motion`, alto contraste.
