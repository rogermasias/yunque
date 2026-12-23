# 0021 — Autoría de los registros con el usuario de Git

| | |
|---|---|
| **Estado** | Aceptada |
| **Fecha** | 2026-12-23 |
| **Tipo** | Proceso |
| **Fase** | Fase 0 – Cimientos |
| **Decidido por** | Autor: la idea, el alcance (todos los registros) y que lo cargue el hook · formato propuesto por la IA |
| **Usuario** | `rogermasias` |

## Contexto

Hasta ahora, los registros del proyecto dicen "el autor" o "la IA", pero no qué persona concreta pidió, decidió, hizo o aprobó cada cosa. El autor quiere que esa autoría conste en todos los registros, con el usuario que tiene configurado para GitHub.

En el equipo no hay ningún usuario de GitHub configurado como tal: `gh` no está instalado y no existe `github.user`. El único dato fiable es `git config user.name`, que vale `rogermasias`, y el autor confirmó que es su usuario de GitHub.

En esta misma sesión se ha inicializado el repositorio Git (tarea 3 de la Fase 0), todavía sin commits y sin conectar a GitHub.

## Decisión

1. **De dónde sale el usuario:** de `git config user.name`, primero la del repositorio y, si no hay, la global.
   - El autor confirmó que coincide con su usuario de GitHub.
   - Si más adelante se instala `gh`, se podrá contrastar con `gh api user`.
   - Si no hay usuario configurado, se escribe `desconocido` y se pregunta.
2. **Cómo llega a la IA:** el hook `SessionStart` lo muestra al empezar la sesión, al retomarla y después de cada resumen automático, junto con `CONTINUIDAD.md` ([0018](0018-automatismos-de-documentacion.md)). Así no depende de que la IA se acuerde.
3. **Solo el nombre de usuario, nunca el email.** Si el repositorio llega a GitHub, el email quedaría expuesto.
4. **Dónde consta: en todos los registros.**

   | Registro | Cómo |
   |---|---|
   | Bitácora (`docs/bitacora-ia/`) | La cabecera de cada entrada indica los usuarios. Cada bloque de "Qué se pidió a la IA" dice quién lo pidió. El índice tiene una columna "Usuario". |
   | Decisiones (`docs/decisiones/`) | Una fila "Usuario" en la cabecera: quién tomó o confirmó la decisión. |
   | Historial de sesiones (`CONTINUIDAD.md`) | Una columna "Usuario". |
   | Tareas de la fase (`tareas.md`) | Una columna "Usuario": quién hizo, o está haciendo, cada tarea. |
   | Specs (`requirements.md`, `design.md` y `tasks.md`) | Un campo "Aprobado por": quién aprobó cada fichero y cuándo. |

5. **Registros anteriores.** Se completan con `rogermasias`, el único usuario hasta hoy. En las decisiones ya aceptadas solo se añade la fila "Usuario", sin tocar su contenido. Lo aprobó el autor, igual que un cambio de término.
6. **Commits.** El autor de cada commit ya es el usuario de Git, así que no hace falta nada más. Los commits se siguen haciendo solo cuando el autor los pide.

## Alternativas consideradas

| Alternativa | Por qué no |
|---|---|
| Leer el usuario con `gh` (GitHub CLI) | `gh` no está instalado, y añadirlo sería una instalación. Git ya tiene el usuario. |
| Que la IA ejecute `git config user.name` cada vez que escribe un registro | Depende de que se acuerde, que es justo el tipo de fallo que corrigió la [0018](0018-automatismos-de-documentacion.md). El hook lo garantiza. |
| Guardar también el email | Son datos personales en un repositorio que se publicará en GitHub. |
| Ponerlo solo en la bitácora | El autor quiere la autoría en todos los registros. |

## Consecuencias

- **Positivas:**
  - se puede saber quién pidió, decidió, hizo o aprobó cada cosa;
  - el proyecto queda preparado para que trabaje más de una persona (por ejemplo, el tutor) cuando el repositorio esté en GitHub;
  - es evidencia para la memoria del TFM.
- **Negativas o riesgos:**
  - cada registro tiene una columna o un campo más;
  - si alguien trabaja con otra configuración de Git, su nombre aparecerá tal cual: hay que revisar que sea el correcto.

## Relacionado

[0001](0001-registro-de-decisiones.md) · [0012](0012-sdd-spec-anchored.md) · [0014](0014-continuidad-entre-sesiones.md) · [0018](0018-automatismos-de-documentacion.md) · [0020](0020-tdd-con-ia.md) · tarea 3 de la Fase 0 (Git)
