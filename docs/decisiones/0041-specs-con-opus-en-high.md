# 0041 — Las specs se planifican y se escriben con Opus en High

| | |
|---|---|
| **Estado** | Aceptada |
| **Fecha** | 2027-01-02 |
| **Tipo** | Proceso |
| **Fase** | Fase 0 – Cimientos |
| **Decidido por** | Autor: pidió que los planes se hagan siempre con Opus en High y aprobó fijarlo también en la skill |
| **Usuario** | `rogermasias` |

## Contexto

Un error en la spec se arrastra a los tests y al código. La sesión suele estar en Sonnet, que gasta menos, y había que acordarse de cambiar de modelo antes de planificar.

## Decisión

1. **`/spec` se ejecuta con Opus y esfuerzo alto:** `model: opus` y `effort: high` en la cabecera de su `SKILL.md`. Cubre también los ficheros de la spec, que se escriben fuera del modo plan.
2. **En el modo plan, el modelo lo elige el autor en su configuración**, fuera del repositorio: `/model opusplan` (Opus al planificar y Sonnet al ejecutar) y `/effort high` con Opus activo.

## Alternativas consideradas

| Alternativa | Por qué no |
|---|---|
| Opus para toda la sesión | Gasta cuota en tareas que Sonnet hace bien. El bucle ya reparte los modelos por agente (0024 y 0031) |
| Solo `opusplan` | La spec se escribe ya fuera del modo plan, así que la escribiría Sonnet |
| Fijar el modelo en la configuración del proyecto | Afectaría a todo el trabajo, no solo a las specs |

## Consecuencias

- **Positivas:** no depende de acordarse.
- **Negativas o riesgos:** la cabecera solo actúa en el turno en que el autor escribe `/spec`. Las aprobaciones y los cambios de los turnos siguientes usan el modelo de la sesión, salvo que vuelva a escribirlo. Coste en euros: 0; gasta más cuota.

## Relacionado

[0010](0010-skills-en-el-proyecto.md) · [0024](0024-implementacion-en-bucle.md) · [0031](0031-panel-de-evaluacion.md) · [`/spec`](../../.claude/skills/spec/SKILL.md)
