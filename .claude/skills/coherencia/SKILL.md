---
name: coherencia
description: Comprueba que la documentación del TFM es coherente y está al día (enlaces rotos, recuentos y rangos de decisiones, estados, nombres canónicos, tablas de skills y agentes, índice de specs, bitácora y CONTINUIDAD.md del día). Úsala al terminar cualquier cambio de documentación, al final de /decision y de /cierre, o cuando el autor pregunte si todo está actualizado.
argument-hint: [carpeta o fichero; por defecto, todo el proyecto]
---

# Comprobación de coherencia de la documentación

Skill de **solo lectura**: informa. Las correcciones las aplica quien la llama (`/decision`, `/cierre` o la sesión en curso), con el permiso habitual del autor.

Alcance: `$ARGUMENTS`. Si está vacío, todo el proyecto (sin `.venv` ni cachés).

## Comprobaciones

1. **Enlaces relativos rotos** en todos los `.md`, con Git Bash desde la raíz del proyecto:

   ```bash
   find . -name '*.md' -not -path './.venv/*' -not -path './node_modules/*' | while read -r f; do
     d=$(dirname "$f")
     grep -oE '\]\([^)#]+' "$f" | sed 's/^](//' | grep -v '^http' | while read -r l; do
       [ -e "$d/$l" ] || echo "ROTO en $f -> $l"
     done
   done
   ```

   Falsos positivos conocidos, que se ignoran:
   - los enlaces de ejemplo de las plantillas (`NNNN-slug`);
   - el propio código de esta skill.

2. **Decisiones:**
   - cada fichero `docs/decisiones/NNNN-*.md` tiene su fila en `DECISIONES.md`, y cada fila apunta a un fichero que existe;
   - el estado de cada fichero coincide con el icono de su fila;
   - la lista "Pendiente de confirmar por el autor" contiene exactamente las que están en `Propuesta`;
   - los rangos del tipo "0001 a NNNN" que describen el estado actual (en "Dónde estamos" de `CONTINUIDAD.md` y en el README de la fase) llegan hasta la última decisión. No se cuentan los rangos históricos: el historial de sesiones, las entradas antiguas de la bitácora y las líneas de `tareas.md` marcadas con su sesión.
3. **Skills y agentes:** las carpetas de `.claude/skills/` y los ficheros de `.claude/agents/` (decisión 0024) coinciden con las tablas de skills y de agentes de `CLAUDE.md`, con las del README de la fase actual, con el índice `.claude/skills/README.md` y con el recuento de `CONTINUIDAD.md`. El modelo de cada agente (campo `model`) coincide con el de las tablas.
4. **Plan:** el estado de cada tarea en la tabla de `tareas.md` coincide con su detalle y con "Dónde estamos" de `CONTINUIDAD.md`.
   - **Ramas de las specs** (decisión 0030): `git branch --list 'spec/*'` muestra como mucho una rama sin integrar. Si la hay, su spec está `En curso` en `specs/README.md`, y "Dónde estamos" de `CONTINUIDAD.md` la menciona.
5. **Specs** (decisión 0025):
   - cada carpeta `specs/NNN-*/` tiene su fila en `specs/README.md`, y cada fila apunta a una carpeta que existe. Los números no se repiten;
   - el estado del índice cuadra con el de los ficheros de la spec (por ejemplo, `Implementada` exige `requirements.md` en `Implementado`), y las specs `Aplazada` o `Descartada` indican el motivo;
   - cada spec con una fase asignada tiene su fila "Spec NNN" en el `tareas.md` de esa fase;
   - cada ficha de `fichas/` está enlazada desde su tarea en `tasks.md`.
6. **Sesión del día:**
   - si hoy se ha trabajado, existe la entrada de la bitácora del día, y su fila está en `docs/bitacora-ia/README.md`;
   - "Última actualización" de `CONTINUIDAD.md` tiene la fecha de hoy;
   - al cerrar la sesión, el "Historial de sesiones" tiene la fila de la sesión.
7. **Nombres canónicos y restos antiguos.** Busca con Grep y no debe aparecer nada, salvo en decisiones aceptadas anteriores al cambio (que no se reescriben) y en entradas antiguas de la bitácora:
   - `OWASP LLM Top 10` sin "GenAI" (el nombre canónico es "OWASP GenAI LLM Top 10 2026");
   - `docs/adr`, `/requisito` o `F00-R`, que son formatos antiguos;
   - `docs/decisiones/README.md` usado como resumen (el resumen es `DECISIONES.md`);
   - specs dentro de las fases (`plan/fase-…/specs/`): desde la decisión 0025 viven en `specs/NNN-<funcionalidad>/`;
   - los nombres provisionales de los paquetes (`tfm_rpg`): desde la decisión 0028 son `yunque`, `yunque_core` y `yunque_server`.
8. **Matriz de propagación** (`CLAUDE.md`): por cada cambio de la sesión, comprueba que se actualizaron todos los ficheros que indica la matriz.
9. **Autoría** (decisión 0021):
   - cada decisión tiene su fila "Usuario";
   - cada entrada de la bitácora tiene "Usuarios" en la cabecera, y cada fila del índice tiene su usuario;
   - el historial de sesiones de `CONTINUIDAD.md` y la tabla de `tareas.md` tienen la columna "Usuario";
   - las specs aprobadas tienen "Aprobado por";
   - **ningún registro contiene un email**: busca con Grep `[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[a-z]{2,}` en los `.md`.
10. **Trazabilidad spec → tests** (decisión 0020; solo cuando exista código): cada criterio `R<n>.<m>` de las specs en estado `Implementado` aparece en el docstring de al menos un test, y ningún test lleva `skip` o `xfail` sin justificación.

## Informe

| Comprobación | Resultado | Detalle (fichero:línea) | Corrección propuesta |
|---|---|---|---|
| Enlaces | OK · Falla | … | … |

Termina con el veredicto: **coherente** o **N incoherencias**, y la lista de correcciones en orden.
