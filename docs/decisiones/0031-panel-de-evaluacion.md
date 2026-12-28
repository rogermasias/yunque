# 0031 — Panel de evaluación: evaluadores especialistas y verificador de hallazgos

| | |
|---|---|
| **Estado** | Aceptada |
| **Fecha** | 2026-12-28 |
| **Tipo** | Proceso |
| **Fase** | Fase 0 – Cimientos (tarea 9). Se usa desde la primera spec (tarea 10) |
| **Decidido por** | Autor: pidió varios evaluadores con roles, criterios o criticidades distintas, para tener varios puntos de vista y poder determinar si un bug es real, aunque se gasten más tokens. Le preocupan los falsos positivos. Aceptó los roles que propuso la IA y que un bug solo se dé por confirmado con un test en rojo que lo demuestre, y dejó en manos de la IA cuándo actúa cada evaluador, para que encaje con el SDD y el TDD |
| **Usuario** | `rogermasias` |

## Contexto

En la [0024](0024-implementacion-en-bucle.md), un solo evaluador (Opus) revisa cada vuelta: los criterios, los tests, la arquitectura, la seguridad y la calidad. Un solo punto de vista tiene puntos ciegos.

Más evaluadores encuentran más fallos, pero no deciden si un fallo es real:
- un agente al que se le pide buscar fallos casi siempre encuentra alguno, aunque no lo haya. Con más evaluadores hay más falsos positivos, y cada uno gasta una de las tres vueltas de corrección;
- varios agentes del mismo modelo comparten puntos ciegos: que coincidan no demuestra nada;
- en una tarea pequeña, un especialista sin nada que revisar tiende a inventarse algo.

Lo que demuestra que un bug es real es una prueba: un test que falla. Eso ya forma parte del método (TDD, [0020](0020-tdd-con-ia.md)).

Restricciones: los subagentes no pueden lanzar otros, así que el panel lo lanza `/implementar`. Varios subagentes pueden ejecutarse en paralelo.

## Decisión

1. **Un panel de cuatro agentes** en `.claude/agents/`. Todos son de solo lectura (`Read`, `Grep`, `Glob` y `Bash`) y empiezan con el contexto limpio:

   | Agente | Modelo | Qué revisa |
   |---|---|---|
   | `evaluador` | Opus | Lo funcional: la ficha y los criterios EARS, la lógica, los casos límite, los errores, la calidad de los tests y la del código. Si ve un problema evidente de arquitectura o de seguridad, lo anota y recomienda activar al especialista |
   | `evaluador-arquitectura` | Sonnet | Las capas, la regla de dependencias, los puertos y los adaptadores, y SOLID, DRY, KISS y YAGNI, con la lista de `/revision-arquitectura` y `lint-imports` |
   | `evaluador-seguridad` | Opus | OWASP (Top 10 2025 y, cuando apliquen, API Security Top 10 2023 y GenAI LLM Top 10 2026), las reglas de codificación segura de `CLAUDE.md` y los tests negativos, con la lista de `/revision-seguridad` y bandit |
   | `verificador` | Opus | Hace de escéptico: recibe todos los hallazgos, quita los duplicados e intenta refutar cada uno. Su veredicto es `CONFIRMADO`, `PLAUSIBLE` o `DESCARTADO`, con la evidencia |

   - Los modelos se mezclan a propósito: el generador usa Sonnet, y que lo revise Opus aporta otro punto de vista. La arquitectura usa Sonnet porque su lista es sobre todo mecánica y `lint-imports` hace la parte dura.
   - La criticidad no es la personalidad del agente (un evaluador "duro" y otro "blando"). Es el **riesgo de la tarea**, que decide qué especialistas actúan, y la **gravedad de cada hallazgo**.
2. **Cuándo actúa cada uno:**
   - **En cada vuelta**, el evaluador funcional siempre. Los especialistas, solo si la ficha los activa por el riesgo de la tarea:
     - el de **arquitectura**, si la tarea crea módulos, puertos o adaptadores, o cruza capas o el composition root;
     - el de **seguridad**, si toca entradas externas, ficheros, red, configuración, persistencia, usuarios, dependencias o IA (los mismos casos que obligan a tener requisitos de `Tipo: Seguridad`).

     El especificador lo decide al escribir la ficha y explica por qué. En caso de duda, se activa.
   - **El verificador**, solo si hay hallazgos bloqueantes o importantes. Si no los hay, no se lanza.
   - **Al final de la spec**, antes del unificador ([0030](0030-ramas-por-spec-e-integracion.md)), el **panel completo** revisa el diff entero de la rama contra `main` (`git diff main...HEAD`), y el verificador revisa sus hallazgos. Así alguien revisa la spec entera de una vez, con el contexto limpio.
   - Los evaluadores de una misma vuelta se lanzan en paralelo, así que tardan casi lo mismo que uno solo. El verificador va después.
3. **Cómo se confirma un hallazgo:**
   - cada hallazgo bloqueante o importante indica cómo comprobarlo. Si no se puede comprobar, como mucho es `PLAUSIBLE`;
   - el verificador da un hallazgo por `CONFIRMADO` solo con evidencia: una reproducción (el comando y su salida real), la salida de una herramienta o una regla literal de la spec o de `CLAUDE.md` que el código incumple;
   - si el hallazgo viene de un test del tester que falla, el verificador comprueba que el test prueba lo que dice el criterio, y no un comportamiento inventado.
4. **Qué pasa con cada veredicto:**
   - **`CONFIRMADO`, si se puede demostrar con un test** (un comportamiento, un error o un control de seguridad): primero, el tester escribe un **test de regresión en rojo** que lo reproduce y cita el criterio que incumple (modo `REGRESIÓN`). El especificador comprueba que falla por el motivo correcto. Después, el generador lo corrige (modo `CORRECCIÓN`). El test se queda para siempre, para que el bug no vuelva.
   - **`CONFIRMADO`, si no se puede demostrar con un test** (la estructura, el diseño o los nombres): basta la evidencia del verificador, y va directamente al generador.
   - **`CONFIRMADO`, pero pide algo que la spec no dice:** `BLOQUEADO`. Va al autor, y primero se cambia la spec (*spec-anchored*).
   - **`PLAUSIBLE`:** se anota en la ficha y se enseña al autor al cerrar la tarea. No gasta vueltas.
   - **`DESCARTADO`:** se anota en la ficha, con el porqué, y en la bitácora. No gasta vueltas.
   - Los hallazgos menores (estilo) siguen como en la 0024: se anotan y se proponen al autor al cerrar la tarea.
5. **Las vueltas:** el máximo sigue siendo de tres vueltas de corrección por tarea, pero solo cuentan las que corrigen hallazgos confirmados. Después de cada corrección, el tester y los evaluadores de la vuelta revisan **solo esa corrección**, como en la 0024.
6. **Las revisiones completas:** el panel final aplica las listas de `/revision-arquitectura` y `/revision-seguridad` a la spec entera, así que sustituye a esas revisiones al terminar una spec. Las dos skills siguen revisando el proyecto entero antes de cerrar una fase, o cuando lo pida el autor.
7. **Coste:** 0 € adicionales, porque va dentro del plan de Claude Code del autor, pero gasta más cuota:
   - en cada vuelta, de uno a tres evaluadores, más el verificador si hay hallazgos;
   - una vez por spec, el panel completo.

   Se medirá en la primera spec (tarea 10): las fichas anotan las vueltas y los agentes que actuaron, y la bitácora lo resume. Si el gasto no compensa, se ajusta con una decisión nueva.

Esta decisión sustituye en parte a la [0024](0024-implementacion-en-bucle.md): cambia el evaluador único por el panel y añade la confirmación de los hallazgos. El resto de la 0024 sigue vigente.

## Alternativas consideradas

| Alternativa | Por qué no |
|---|---|
| Un solo evaluador, como hasta ahora | Un solo punto de vista. Mezcla en una revisión cosas que piden listas y conocimientos distintos. |
| El panel completo en cada vuelta | En las tareas pequeñas, los especialistas no tienen nada que revisar y tienden a inventarse hallazgos. Más falsos positivos y más cuota, sin más calidad. |
| Votación entre evaluadores | Varios agentes del mismo modelo comparten puntos ciegos, y que coincidan no demuestra que el bug sea real. Una prueba sí. |
| Evaluadores "duros" y "blandos" | La severidad como personalidad añade ruido. Es mejor activar a los especialistas según el riesgo de la tarea y clasificar cada hallazgo según su gravedad. |
| Sin verificador: todos los hallazgos van al generador | Es lo más simple, pero cada falso positivo gasta una vuelta y lleva al generador a cambiar código que estaba bien. Es justo lo que preocupa al autor. |
| Todos los agentes con Opus | Más cuota. La arquitectura se apoya en una lista y en `lint-imports`, y Sonnet basta. |
| Un agente por cada criterio OWASP o por cada principio SOLID | Demasiados agentes para tareas pequeñas, y más duplicados que filtrar. |

## Consecuencias

- **Positivas:**
  - varios puntos de vista, con modelos distintos y listas especializadas;
  - menos falsos positivos: solo vuelve al generador lo que se ha confirmado con evidencia;
  - cada bug confirmado deja un test de regresión, y el TDD sale reforzado;
  - la spec entera se revisa una vez, con el contexto limpio, antes de integrarla;
  - los hallazgos descartados y plausibles quedan registrados: para la memoria, se ve qué detectó la IA, qué era real y qué no.
- **Negativas o riesgos:**
  - más agentes, más cuota y más pasos por tarea;
  - si el especificador no activa a un especialista que hacía falta, ese punto de vista se pierde en la vuelta. Se compensa con el aviso del evaluador funcional, la regla "en caso de duda, se activa" y el panel completo al final;
  - el verificador también puede equivocarse y descartar un bug real. Por eso sus descartes quedan anotados, con el porqué, y el autor los ve;
  - el gasto real se desconoce hasta probarlo en la primera spec.

## Relacionado

[0013](0013-ssdlc.md) · [0020](0020-tdd-con-ia.md) · [0024](0024-implementacion-en-bucle.md) · [0030](0030-ramas-por-spec-e-integracion.md) · skills `implementar` (con la plantilla de la ficha), `revision-arquitectura` y `revision-seguridad` · agentes `evaluador`, `evaluador-arquitectura`, `evaluador-seguridad`, `verificador` y `tester` (modo `REGRESIÓN`)
