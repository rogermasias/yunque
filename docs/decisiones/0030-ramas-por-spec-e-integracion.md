# 0030 — Una rama por spec, commits del bucle e integración con el unificador

| | |
|---|---|
| **Estado** | Aceptada |
| **Fecha** | 2026-12-28 |
| **Tipo** | Proceso |
| **Fase** | Fase 0 – Cimientos (tarea 9). Se usa desde la primera spec (tarea 10) |
| **Decidido por** | Autor: pidió una rama por spec, con el mismo nombre que la spec, y un agente unificador al final que una la rama con `main` cuando todo esté validado. Pidió una segunda opinión porque le parecía delicado. De las propuestas de la IA eligió: el merge solo cuando él diga "integra", commits de Claude en la rama (uno por tarea), commits sin línea de coautor y push de las ramas de las specs sin tener que pedirlo |
| **Usuario** | `rogermasias` |

## Contexto

Con la [0024](0024-implementacion-en-bucle.md), el bucle de `/implementar` trabaja directamente sobre `main` y no hace commits: los hace el autor al terminar. Eso tiene tres problemas:
- el código que la IA está escribiendo, y que todavía no se ha validado, vive en la misma rama que el código bueno;
- si el bucle se bloquea o agota sus tres vueltas, el trabajo a medias se queda en `main`;
- en el historial no se ve qué commits forman cada funcionalidad.

El autor propuso una rama por spec y un agente final que la una con `main`. La IA estuvo de acuerdo con la rama, pero no con que un agente escriba en `main` por su cuenta:
- es el único paso que cambia la versión buena del proyecto;
- "todo validado" lo juzgaría el mismo sistema que ha escrito el código. Dar a un agente ese poder sin supervisión es lo que en seguridad de IA se llama agencia excesiva.

Restricciones:
- los subagentes no pueden hablar con el autor ni lanzar otros subagentes: lo que necesita al autor lo hace la sesión principal;
- en un repositorio privado del plan gratuito de GitHub no hay protección de ramas: hace falta GitHub Pro (unos 4 $ al mes) o un repositorio público. El control se pone en local;
- la carpeta está en Synology Drive, que también sincroniza `.git/`.

## Decisión

1. **Una rama por spec**: `spec/NNN-<funcionalidad>`, con el mismo nombre que la carpeta de la spec (`specs/NNN-<funcionalidad>/`, [0025](0025-carpeta-specs.md)). El prefijo `spec/` la distingue de cualquier otra rama.
   - La spec aprobada (sus tres ficheros) se sube a `main` antes de implementarla, con un commit del autor. Así, el índice `specs/README.md` de `main` muestra también las specs aprobadas que esperan su implementación.
   - `/implementar` crea la rama al empezar, desde un `main` limpio y actualizado. Si hay cambios sin commit, se para y pregunta.
   - **Una sola spec abierta a la vez.** Mientras la rama esté abierta, todo lo que se haga va en ella, también la bitácora y la documentación de ese trabajo. Si hace falta trabajar en `main` con la rama abierta, se decide con el autor.
2. **Commits en la rama:**
   - los hace la sesión principal (`/implementar`), **uno por tarea validada** y **solo en la rama de la spec, nunca en `main`**. Los subagentes siguen sin hacer commits;
   - formato: Conventional Commits en español, con `Refs: <funcionalidad> R<n>.<m>` y la tarea de `tasks.md`. **Sin la línea `Co-Authored-By`**, por decisión del autor. Usan la identidad de Git global, como el resto ([0029](0029-repositorio-licencia-e-identidad.md));
   - el pre-commit se ejecuta siempre, y nunca se usa `--no-verify`. Por eso no hay commits "en rojo": el pre-commit pasa los tests. El rojo queda registrado en la ficha de la tarea y en la bitácora;
   - qué ha hecho la IA se ve por dónde está: todo lo que llega a `main` desde una rama `spec/*` lo ha hecho el bucle, y cada tarea tiene su ficha.
3. **Push:**
   - las ramas `spec/*` se suben a GitHub sin preguntar, después de cada commit. Sirven de copia de seguridad y, cuando exista, para que pase el CI;
   - `main`, **nunca sin que el autor lo pida**;
   - el push forzado está prohibido.
4. **El unificador**, un subagente nuevo (`.claude/agents/unificador.md`, Sonnet, solo lectura), comprueba la **lista de integración** cuando todas las tareas están hechas y el panel final ha revisado la spec ([0031](0031-panel-de-evaluacion.md)):
   - la rama contiene a `main` y se puede unir sin conflictos;
   - no hay cambios sin commit;
   - todas las tareas de `tasks.md` están hechas, y cada ficha tiene su registro del bucle;
   - el quality gate entero está en verde: tests con cobertura (≥ 80 % y 100 % en `core/`), ruff, mypy, import-linter, bandit, pip-audit y pre-commit;
   - cada criterio `R<n>.<m>` aparece en el docstring de al menos un test, y no hay `skip` ni `xfail` sin justificar;
   - ningún test que ya estaba en `main` se ha modificado ni borrado en la rama (regla de oro de la [0020](0020-tdd-con-ia.md), comprobada sobre la spec entera);
   - el panel final no tiene hallazgos confirmados pendientes;
   - la documentación está al día: la spec y `requirements.md`, `specs/README.md`, el `tareas.md` de la fase, la bitácora y `CONTINUIDAD.md`;
   - el CI está en verde, cuando exista. Mientras no haya forma de consultarlo desde aquí, lo confirma el autor en GitHub.

   El unificador no une nada: termina con `LISTO PARA INTEGRAR`, `NO LISTO` o `BLOQUEADO`, un informe para el autor y el mensaje del merge.
5. **La integración**, solo cuando el autor diga **"integra"** después de leer el informe:
   - la sesión principal hace `git switch main` y `git merge --no-ff spec/NNN-<funcionalidad>`. El merge conserva los commits de cada tarea, agrupa la spec y se puede deshacer entera con un `git revert` del merge;
   - vuelve a ejecutar los tests en `main`;
   - el push de `main`, solo si el autor lo pide;
   - borrar la rama, en local y en GitHub, solo con la confirmación del autor.
6. **Si algo falla**, la rama se queda como está y la spec sigue `En curso`. El autor decide si se sigue, si se corrige la spec o si se descarta. Si se descarta, la spec pasa a `Descartada` o `Aplazada`, y la rama solo se borra si él lo confirma.
7. **Controles que no dependen de que la IA se acuerde**, en `.claude/settings.json` (tarea 9, con la confirmación del autor):
   - el merge, el push a `main`, el borrado de ramas y `git reset --hard` siempre piden permiso;
   - el push forzado y `--no-verify` están prohibidos;
   - el push de las ramas `spec/*` no pregunta.

   Las reglas exactas se escriben y se prueban al implementarlas. Son una red de seguridad: el control principal sigue siendo el "integra" del autor.
8. **Synology Drive:** cambiar de rama reescribe muchos ficheros de golpe en la carpeta sincronizada. Se trabaja desde un solo equipo a la vez y no se usan *worktrees*.
9. **Coste:** 0 €. Las ramas y los merges no cuestan nada, y la protección de ramas de pago no hace falta.

Esta decisión sustituye en parte a la [0024](0024-implementacion-en-bucle.md): cambia la regla "nadie hace commits, push ni ramas" y el cierre de la funcionalidad. El resto de la 0024 sigue vigente. También cambia la regla estable de los commits de `CLAUDE.md`: fuera del bucle, los commits los sigue haciendo el autor.

## Alternativas consideradas

| Alternativa | Por qué no |
|---|---|
| Seguir sin ramas, todo en `main` | El código sin validar convive con el bueno, y un intento fallido deja `main` a medias. |
| Merge automático del unificador, sin el autor | Es el paso de más riesgo y el más difícil de deshacer cuando ya se ha subido. Un agente juzgaría su propio trabajo y escribiría en `main` sin supervisión: agencia excesiva. |
| El autor hace todos los commits, también los del bucle | El bucle se pararía en cada tarea. Con la rama, los commits de la IA no tocan `main` hasta que el autor dice "integra". |
| Commits con la línea `Co-Authored-By: Claude` | Lo propuso la IA, para distinguir en el historial lo que escribe la IA. El autor prefirió no ponerla. La rama `spec/*` y las fichas ya dejan claro qué ha hecho el bucle. |
| Un commit del test en rojo y otro del código | Dejaría el TDD a la vista en el historial, pero el pre-commit pasa los tests y lo impediría, y saltárselo está prohibido. |
| Merge con *squash* | Se pierden los commits de cada tarea y su `Refs`. |
| *Rebase* y avance rápido | El historial queda lineal, pero la spec deja de verse como una unidad. |
| Pull requests en GitHub | Es el estándar, pero hoy no hay CI ni `gh`, y en un repositorio privado gratuito no se pueden proteger las ramas. Se puede volver a valorar cuando exista el CI. |
| Protección de `main` en GitHub | Necesita GitHub Pro (unos 4 $ al mes) o un repositorio público. Los permisos de `.claude/settings.json` dan el mismo control en local, gratis. |
| Varias specs abiertas a la vez | Más conflictos en los ficheros que cambian en cada sesión (`CONTINUIDAD.md`, la bitácora, `tareas.md`). |
| Una rama por tarea | Demasiadas ramas para tareas tan pequeñas. La unidad que se valida y se integra es la spec. |
| *Worktrees* para el bucle | Duplicarían la carpeta dentro de Synology Drive. |

## Consecuencias

- **Positivas:**
  - `main` solo recibe código validado, y siempre con el visto bueno del autor;
  - un intento fallido no ensucia nada: se queda en su rama;
  - es el estándar (una rama por funcionalidad), y no cuesta nada;
  - para la memoria, cada spec se ve como una unidad en el historial: su rama, un commit por tarea con su `Refs` y su merge;
  - el unificador revisa la spec entera con una lista objetiva, y el "integra" del autor se apoya en un informe y no en una impresión.
- **Negativas o riesgos:**
  - más pasos de Git y más cambios de rama en una carpeta sincronizada;
  - los commits de la IA llevan la identidad del autor y no tienen la línea de coautor: su origen se ve en la rama y en las fichas, no en cada commit;
  - con una sola spec abierta, el trabajo en `main` espera a que se integre la rama;
  - las reglas de permisos se pueden esquivar escribiendo el comando de otra forma. Son una red de seguridad, no el único control;
  - hasta que exista el CI, la validación es solo local.

## Relacionado

[0011](0011-flujo-de-trabajo.md) · [0020](0020-tdd-con-ia.md) · [0024](0024-implementacion-en-bucle.md) · [0025](0025-carpeta-specs.md) · [0029](0029-repositorio-licencia-e-identidad.md) · [0031](0031-panel-de-evaluacion.md) · skill `implementar` · agente `unificador` · `docs/entorno/git-y-github.md` · `CLAUDE.md` (reglas estables, "Confirmar antes de", procedimiento y convenciones)
