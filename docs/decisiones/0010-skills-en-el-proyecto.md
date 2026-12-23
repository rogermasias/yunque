# 0010 — Skills y plantillas guardadas en el proyecto

| | |
|---|---|
| **Estado** | Aceptada |
| **Fecha** | 2026-12-17 |
| **Tipo** | Proceso |
| **Fase** | Fase 0 – Cimientos |
| **Decidido por** | Autor (skills en el proyecto) · Propuesta de la IA (plantillas dentro de las skills) |
| **Usuario** | `rogermasias` |

## Contexto

El procedimiento de trabajo se apoya en skills de Claude Code (gestión del plan, SDD, revisiones, decisiones y bitácora). El autor quiere que formen parte del proyecto.

## Decisión

- Las skills se guardan en `.claude/skills/<skill>/SKILL.md`, dentro del repositorio.
- Las plantillas (fase, spec, decisión, bitácora) viven dentro de la skill que las usa. Así cada skill es autocontenida y no hace falta una carpeta `plan/_plantillas/`.
- Skills iniciales: `estado`, `fase`, `spec`, `implementar`, `revision-arquitectura`, `revision-seguridad`, `decision` y `bitacora`.

## Alternativas consideradas

| Alternativa | Por qué no |
|---|---|
| Skills a nivel de usuario (`~/.claude/skills`) | No viajan con el repositorio y el tribunal no las vería. |
| Plantillas en `plan/_plantillas/` | Separaría cada plantilla de la skill que la usa: dos sitios que mantener. |

## Consecuencias

- **Positivas:** el método de trabajo es parte del entregable del TFM, es reproducible y se versiona con el código.
- **Negativas o riesgos:** cuando cambie el procedimiento, habrá que mantener alineados `CLAUDE.md` y las skills.

## Relacionado

[0011](0011-flujo-de-trabajo.md) · [0012](0012-sdd-spec-anchored.md)
