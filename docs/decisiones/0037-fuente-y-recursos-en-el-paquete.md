# 0037 — Fuente PixelMplus10 para los textos, y los recursos dentro del paquete del juego

| | |
|---|---|
| **Estado** | Aceptada |
| **Fecha** | 2026-12-30 |
| **Tipo** | Arquitectura |
| **Fase** | Fase 0 – Cimientos |
| **Decidido por** | Autor (propuesta de la IA) |
| **Usuario** | `rogermasias` |

## Contexto

La fuente integrada de Pyxel no dibuja tildes, eñes, `¿` ni `¡`. Con el juego multiidioma (spec 002), los textos tienen que leerse bien escritos. Además, es el primer recurso de terceros del juego, y había que fijar dónde viven los recursos.

## Decisión

El juego pinta sus textos con **PixelMplus10-Regular** (M+ FONT LICENSE). Los recursos del juego viven **dentro del paquete**, en `game/src/yunque/assets/`, con la licencia de cada recurso de terceros al lado. La fuente de Pyxel queda de reserva.

## Alternativas consideradas

| Alternativa | Por qué no |
|---|---|
| Seguir con la fuente de Pyxel, sin tildes | Los textos en español quedan mal escritos |
| PixelMplus12 o las fuentes `umplus` | Cada letra mide 6 píxeles y el texto más largo no cabe en 256 |
| Usar la copia que Pyxel instala con sus ejemplos | Puede cambiar o desaparecer al actualizar Pyxel |
| `game/assets/`, fuera del paquete | No viajaría con el juego al instalarlo o empaquetarlo |

## Consecuencias

- **Positivas:** tildes y eñes; sirve también para catalán, francés, alemán, portugués e italiano (salvo `œ`); 0 €, sin dependencias nuevas.
- **Negativas o riesgos:** el repositorio gana un binario de 1,1 MB; la letra es más ancha que la de Pyxel.

## Relacionado

Spec [002 `textos-multiidioma`](../../specs/002-textos-multiidioma/design.md). Decisiones [0029](0029-repositorio-licencia-e-identidad.md) (licencias de terceros) y [0036](0036-specs-pequenas.md).
