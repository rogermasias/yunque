# 0011 — Flujo de trabajo: plan → spec → TDD → quality gate → registro

| | |
|---|---|
| **Estado** | Aceptada |
| **Fecha** | 2026-12-17 |
| **Tipo** | Proceso |
| **Fase** | Fase 0 – Cimientos |
| **Decidido por** | Propuesta de la IA · confirmada por el autor (2026-12-17), que la irá ajustando |
| **Usuario** | `rogermasias` |

## Contexto

El autor pidió definir el procedimiento habitual de trabajo con la IA, sabiendo que se irá adaptando. Tiene que demostrar el temario del máster y evitar el "vibe coding" (desarrollo sin control).

## Decisión

Flujo de trabajo:
1. `/estado` al empezar.
2. El trabajo sale del plan.
3. Spec SDD con `/spec` (ver [0012](0012-sdd-spec-anchored.md)).
4. `/implementar` con TDD.
5. Quality gate en verde antes de dar algo por hecho.
6. Revisiones de arquitectura y seguridad.
7. Registro de decisiones con `/decision`.
8. Actualizar el plan y registrar la sesión con `/bitacora` al cerrar.

Se confirma con el autor antes de instalar software, añadir dependencias, hacer commits o push, borrar ficheros o ir contra una decisión aceptada. El detalle está en `CLAUDE.md`.

## Alternativas consideradas

| Alternativa | Por qué no |
|---|---|
| Desarrollo libre sin specs ("vibe coding") | Es rápido, pero no se controla, no se puede mantener y no demuestra el temario. |
| Flujo sin TDD (tests al final) | Peor cobertura y peor diseño. El máster trabaja TDD con IA. |

## Consecuencias

- **Positivas:** control, trazabilidad (spec → test → commit) y evidencia del uso de la IA para la memoria.
- **Negativas o riesgos:** más ceremonia en cambios pequeños. Se mitiga ajustando el tamaño de la spec al del cambio.

## Relacionado

[0010](0010-skills-en-el-proyecto.md) · [0012](0012-sdd-spec-anchored.md) · [0013](0013-ssdlc.md) · `CLAUDE.md`
