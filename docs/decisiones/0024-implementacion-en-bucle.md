# 0024 — Implementación en bucle: especificador, tester, generador y evaluador

| | |
|---|---|
| **Estado** | Sustituida en parte por 0030 (ramas, commits e integración) y 0031 (panel de evaluación) |
| **Fecha** | 2026-12-28 |
| **Tipo** | Proceso |
| **Fase** | Fase 0 – Cimientos (tarea 9). Se usa desde la primera tarea con lógica (tarea 10) |
| **Decidido por** | Autor: pidió implementar las specs en bucle, con un especificador al principio, un generador que usa Sonnet, y un tester y un evaluador que solo revisan el último cambio. Entre las opciones de la IA eligió subagentes dirigidos por `/implementar`, el agente principal como especificador, con una ficha por tarea, el tester escribiendo primero los tests, el evaluador con Opus y la suite entera en cada vuelta |
| **Usuario** | `rogermasias` |

## Contexto

Hasta ahora, `/implementar` lo hacía todo con un solo agente: los tests, el código, el quality gate y su propia revisión. Eso tiene tres problemas:
- quien escribe el código también lo revisa, con su propio razonamiento a la vista, y tiende a darlo por bueno;
- el contexto crece con cada tarea, y la revisión llega al final, sobre todo el conjunto;
- todo el trabajo usa el mismo modelo, también el más mecánico.

El autor quiere un bucle con roles separados:
1. un **especificador** concreta qué se va a hacer antes de que actúe nadie;
2. un **generador** escribe el código, normalmente con Sonnet;
3. un **tester** prueba lo que ha hecho el generador y busca fallos;
4. un **evaluador** revisa lo que han hecho el generador y el tester;
5. si el tester o el evaluador encuentran algo, vuelve al generador, que solo trabaja sobre lo que le piden;
6. el tester y el evaluador **solo revisan el último cambio**, nunca todo otra vez.

Restricciones de Claude Code que condicionan el diseño:
- una skill normal no puede fijar el modelo: cuando Claude la invoca, la sesión sigue con el suyo. Un **subagente** (`.claude/agents/<nombre>.md`) sí puede;
- un subagente empieza con el **contexto limpio**: no ve la conversación ni el razonamiento de los demás;
- los subagentes no pueden hablar con el autor. El bucle lo dirige la sesión principal, que es la que los lanza.

## Decisión

1. **Flujo completo:**
   1. `/spec`, en modo plan, con la aprobación del autor en cada fichero ([0012](0012-sdd-spec-anchored.md)). La spec vive en `specs/NNN-<funcionalidad>/` ([0025](0025-carpeta-specs.md)).
   2. Fuera del modo plan, `/implementar` dirige el bucle tarea a tarea, en el orden de `tasks.md`.
   3. El bucle siempre parte de una spec. Las tareas de infraestructura sin lógica (configurar herramientas) no lo usan. Si una tarea de infraestructura tiene lógica, como el esqueleto andante (tarea 10), se le escribe una spec pequeña para poder usarlo.
2. **Cuatro roles:**

   | Rol | Quién | Modelo | Qué hace |
   |---|---|---|---|
   | Especificador | Agente principal (`/implementar`) | El de la sesión | Antes de cada tarea, escribe su **ficha**. Dirige el bucle y comprueba los diffs. No escribe código de producción ni tests |
   | Tester | Subagente `tester` | Sonnet | **Rojo:** escribe los tests de la ficha y los ve fallar por el motivo correcto. **Verificación:** ejecuta la suite entera, añade casos límite y negativos del cambio y reporta los fallos |
   | Generador | Subagente `generador` | Sonnet | Crea la interfaz, escribe el código mínimo hasta el verde, refactoriza y corrige solo los hallazgos que recibe. Nunca toca los tests |
   | Evaluador | Subagente `evaluador` | Opus | Revisa el diff contra la ficha y la spec: tests, capas, SOLID, seguridad y calidad. Solo lee y ejecuta comprobaciones; no corrige |

   - El especificador es el agente principal porque es el único que puede preguntar al autor y ya tiene la spec en contexto.
   - El tester y el generador usan Sonnet porque hacen el trabajo más voluminoso.
   - El evaluador usa Opus: el último filtro es un modelo distinto y más fuerte, y solo lee diffs pequeños.
3. **La ficha de cada tarea:**
   - se escribe justo antes de la tarea, a partir de la spec aprobada y del código que ya existe;
   - contiene el objetivo, los criterios EARS literales, las capas y los ficheros, la interfaz (firmas), los tests y los casos límite, lo que queda fuera de alcance y la seguridad;
   - va en su propio fichero, `specs/NNN-<funcionalidad>/fichas/tarea-NN.md`, enlazado desde su tarea en `tasks.md`. Así queda versionada y sirve de evidencia;
   - es lo único que reciben los subagentes, y el evaluador revisa el cambio contra ella. Al cerrar la tarea, recoge el registro de sus vueltas;
   - el autor solo la aprueba si necesita algo que la spec aprobada no cubre. En ese caso, primero se corrige la spec, con el autor (*spec-anchored*).
4. **Una tarea, paso a paso:**
   1. **Ficha** (especificador).
   2. **Interfaz** (generador), solo si la tarea crea módulos o símbolos nuevos: las firmas de la ficha, sin lógica (`raise NotImplementedError`). Así el test en rojo falla por el comportamiento y no por un error de importación ([0020](0020-tdd-con-ia.md)).
   3. **Rojo** (tester).
   4. **Verde y refactor** (generador).
   5. **Verificación** (tester), sobre el diff del generador.
   6. **Evaluación** (evaluador), sobre el diff de toda la tarea.
   7. **Correcciones:**
      - los hallazgos bloqueantes e importantes vuelven al generador, con la lista literal;
      - después, el tester y el evaluador revisan **solo esa corrección**;
      - los hallazgos menores se anotan en la ficha y se proponen al autor al cerrar la tarea.
   8. **Máximo 3 vueltas de corrección** por tarea. Si sigue fallando, el bucle se detiene y se pregunta al autor.
   9. Si cualquier rol devuelve `BLOQUEADO` (la spec está mal, es ambigua o hace falta una dependencia nueva), el bucle se detiene y se pregunta al autor.
5. **Solo el último cambio:**
   - antes y después de cada llamada, el especificador guarda una instantánea del árbol de trabajo con `git write-tree` sobre un índice temporal, sin commits ni ramas;
   - los revisores reciben solo el diff entre instantáneas, la ficha y, si es una corrección, los hallazgos que corrige;
   - la **lectura** se limita a ese diff;
   - en cambio, **pytest y el quality gate se ejecutan enteros** en cada vuelta: tardan segundos y detectan regresiones que leyendo solo el diff no se ven.
6. **Controles del especificador**, que no dependen de que el subagente obedezca:
   - si el diff del generador modifica o borra un test existente, el especificador lo restaura desde la instantánea y se lo devuelve al generador como hallazgo bloqueante (regla de oro de la [0020](0020-tdd-con-ia.md));
   - en el rojo, el diff del tester solo puede tocar ficheros de tests;
   - el especificador vuelve a ejecutar los tests en rojo para confirmar que fallan por el motivo correcto, y solo entonces marca "Test que falla" en `tasks.md`;
   - nadie hace commits, push ni ramas: los commits los hace el autor.
7. **Informes con formato fijo:**
   - cada subagente termina con `ESTADO: LISTO`, `HALLAZGOS` o `BLOQUEADO`;
   - cada hallazgo indica fichero y línea, severidad (bloqueante, importante o menor), criterio afectado, cómo reproducirlo y qué hay que corregir.
8. **Las revisiones completas siguen:**
   - el evaluador aplica las listas de `/revision-arquitectura` y `/revision-seguridad` al diff de cada vuelta;
   - las dos skills siguen haciendo la revisión completa al terminar la funcionalidad y antes de cerrar la fase.
9. **Evidencia:**
   - cada ficha recoge sus vueltas y sus hallazgos;
   - la bitácora del día lo resume: qué falló en rojo, qué se corrigió y cuántas vueltas hicieron falta.
10. **Coste:** 0 € adicionales. Todo va dentro del plan de Claude Code del autor, y Sonnet gasta menos cuota que Opus.

Esta decisión no sustituye a ninguna:
- concreta el paso `/implementar` de la [0011](0011-flujo-de-trabajo.md);
- reparte entre roles el ciclo de la [0020](0020-tdd-con-ia.md), que sigue vigente entero.

## Alternativas consideradas

| Alternativa | Por qué no |
|---|---|
| Un solo agente, como hasta ahora | Se revisa a sí mismo, su contexto crece con cada tarea y no puede usar un modelo más barato para el trabajo mecánico. |
| Skills con `context: fork` en lugar de subagentes | También corren en un subagente, pero no permiten cerrar la lista de herramientas de cada rol (por ejemplo, un evaluador de solo lectura). Además, no está documentado qué pasa si lanzan otros agentes. |
| Especificador como subagente | Tendría el contexto limpio, pero no puede preguntar al autor y añade una llamada por tarea. El agente principal ya tiene la spec y la conversación. |
| Sin especificador: `tasks.md` como única orden de trabajo | Es lo más simple, pero los subagentes recibirían menos detalle por tarea, y `tasks.md` no recoge cómo está el código cuando empieza cada tarea. |
| La ficha dentro de `tasks.md`, o solo en el mensaje | Dentro de `tasks.md`, el fichero crece mucho y mezcla tareas. Solo en el mensaje, no queda rastro de qué se pidió a cada agente. |
| Aprobar cada ficha | Más control, pero una parada antes de cada tarea. La ficha sale de una spec ya aprobada. |
| El generador escribe el test y el código | También cumple la 0020, pero el mismo agente escribiría el test y el código, y podría ajustar los tests a su código. |
| Tests después del código | Contradice la [0020](0020-tdd-con-ia.md) y la [0011](0011-flujo-de-trabajo.md), que ya descartaron los tests al final. |
| Los tres subagentes con Sonnet | Es lo que menos cuota gasta, pero los tres comparten los mismos puntos ciegos. |
| Tester y evaluador con Opus | Es la revisión más fuerte, pero también la que más cuota gasta, y el tester hace sobre todo trabajo mecánico. |
| En cada vuelta, solo los tests del cambio | Vueltas más rápidas, pero las regresiones se descubren al final de la tarea. |
| Revisar todo el proyecto en cada vuelta | Lento, caro y repetitivo. Es justo lo contrario de lo que pidió el autor. |
| El generador en un worktree aislado (`isolation: worktree`) | Duplicaría la carpeta dentro de Synology Drive. Las instantáneas con `git write-tree` bastan para aislar cada vuelta. |

## Consecuencias

- **Positivas:**
  - roles separados: quien escribe el test no escribe el código, y quien evalúa no ha escrito nada;
  - revisiones pequeñas y enfocadas: cada revisor ve una ficha y un diff, no todo el proyecto;
  - la regla de no tocar los tests se comprueba de forma mecánica, no solo se pide;
  - menos cuota: Sonnet hace el trabajo voluminoso, y Opus solo lee diffs;
  - evidencia clara del desarrollo con agentes de IA para la memoria: fichas, vueltas y hallazgos.
- **Negativas o riesgos:**
  - más llamadas por tarea: como mínimo cuatro a subagentes, y dos más por cada vuelta de corrección;
  - los subagentes no ven la conversación: si la ficha está incompleta, trabajan a ciegas. Por eso la ficha es obligatoria, y el evaluador la usa como referencia;
  - no está documentado si un subagente puede editar ficheros cuando la sesión está en modo plan. Por eso el bucle se ejecuta fuera del modo plan, y se comprobará en la primera ejecución (tarea 10);
  - los alias `sonnet` y `opus` dependen de Claude Code. Si cambian, se actualiza el campo `model` de cada agente;
  - si la spec es ambigua, el bucle se para más a menudo. Es lo que se busca: primero se corrige la spec.

## Relacionado

[0010](0010-skills-en-el-proyecto.md) · [0011](0011-flujo-de-trabajo.md) · [0012](0012-sdd-spec-anchored.md) · [0013](0013-ssdlc.md) · [0020](0020-tdd-con-ia.md) · [0021](0021-autoria-con-usuario-de-git.md) · [0025](0025-carpeta-specs.md) · skills `implementar` (con la plantilla de la ficha), `spec`, `revision-arquitectura`, `revision-seguridad` y `coherencia` · agentes de `.claude/agents/` (`tester`, `generador` y `evaluador`) · `CLAUDE.md` (procedimiento, pasos 3 y 4)
