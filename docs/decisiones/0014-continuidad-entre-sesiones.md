# 0014 — Punto de continuidad entre sesiones (`CONTINUIDAD.md` + `/cierre`)

| | |
|---|---|
| **Estado** | Aceptada |
| **Fecha** | 2026-12-17 |
| **Tipo** | Proceso |
| **Fase** | Fase 0 – Cimientos |
| **Decidido por** | Autor (pidió un punto de continuidad) · Propuesta de la IA (formato) |
| **Usuario** | `rogermasias` |

## Contexto

El TFM durará meses, repartido en muchas sesiones de Claude Code. Cada sesión empieza sin memoria de la anterior. `CLAUDE.md` recoge las reglas estables, pero no el punto exacto en que se dejó el trabajo, las preguntas abiertas ni las lecciones aprendidas.

## Decisión

- `CONTINUIDAD.md`, en la raíz, es el **punto de entrada de cada sesión**. Recoge:
  - cómo retomar;
  - dónde estamos;
  - el siguiente paso;
  - lo pendiente de respuesta del autor;
  - cómo trabaja el autor;
  - el contexto que no está en otros ficheros (material del máster, entorno);
  - las lecciones;
  - el historial de sesiones.
- La skill **`/cierre`** lo actualiza al terminar cada sesión, junto con `tareas.md`, las decisiones y la bitácora.
- `CLAUDE.md` obliga a leerlo al empezar.

## Alternativas consideradas

| Alternativa | Por qué no |
|---|---|
| Confiar solo en `CLAUDE.md` | Mezclaría reglas estables con un estado que cambia cada día, y crecería sin control. |
| Confiar solo en la memoria interna del asistente | No es visible ni versionable, y no forma parte del entregable del TFM. |
| Usar solo la bitácora | Es un histórico: para saber dónde estamos habría que leer todas las entradas. |

## Consecuencias

- **Positivas:**
  - cualquier sesión nueva retoma el trabajo en minutos;
  - el autor solo tiene que decir "Continuamos con el TFM";
  - es evidencia del método de trabajo con IA.
- **Negativas o riesgos:** si no se ejecuta `/cierre`, el fichero se desactualiza. Se mitiga con la regla de `CLAUDE.md` y con `/estado`, que contrasta con el plan.

## Relacionado

[0001](0001-registro-de-decisiones.md) · [0011](0011-flujo-de-trabajo.md) · skills `cierre` y `bitacora`
