# 0007 — Plan por fases abiertas en `plan/`

| | |
|---|---|
| **Estado** | Sustituida en parte por [0025](0025-carpeta-specs.md) (dónde viven las specs) |
| **Fecha** | 2026-12-17 |
| **Tipo** | Proceso |
| **Fase** | Fase 0 – Cimientos |
| **Decidido por** | Autor |
| **Usuario** | `rogermasias` |

## Contexto

El proyecto será muy grande y su alcance se irá descubriendo poco a poco. El autor quiere tener todo el trabajo organizado y visible dentro de la carpeta del TFM.

## Decisión

- El plan vive en `plan/`, con una carpeta por fase: `fase-NN-nombre/`, con su `README.md`, su `tareas.md` y sus `specs/`.
- Las fases son **abiertas**: se crean cuando hacen falta, sin una lista cerrada desde el principio.
- Las fases futuras solo aparecen como un roadmap orientativo.
- Se empieza por la **Fase 0 – Cimientos**, en la que se estará un tiempo.
- Solo el autor abre o cierra fases (skill `/fase`).

## Alternativas consideradas

| Alternativa | Por qué no |
|---|---|
| Roadmap cerrado con todas las fases desde el principio | Es rígido para un proyecto que se irá descubriendo. |
| Un único fichero de plan | No escala a un proyecto grande. |

## Consecuencias

- **Positivas:** se avanza poco a poco y el plan crece con el proyecto. Cada fase tiene sus criterios de salida.
- **Negativas o riesgos:** sin una lista cerrada, hay que vigilar que el alcance total siga siendo abordable para un TFM.

## Relacionado

[0008](0008-diseno-del-juego-aplazado.md) · [0012](0012-sdd-spec-anchored.md) · skill `fase`
