# Skills y agentes del proyecto

Índice de las skills y de los agentes del TFM, con una línea por cada uno. El detalle está en su `SKILL.md` o en su fichero de agente.

## Skills (`.claude/skills/`)

| Skill | Qué hace |
|---|---|
| [`/estado`](estado/SKILL.md) | Resume el plan: qué está hecho, qué está en curso, qué sigue y qué bloquea. |
| [`/fase`](fase/SKILL.md) | Abre, actualiza o cierra una fase del plan, solo cuando lo pide el autor. |
| [`/spec`](spec/SKILL.md) | Crea o actualiza la spec SDD de una funcionalidad en `specs/NNN-<funcionalidad>/`: `requirements.md` (EARS), `design.md` y `tasks.md`. Mantiene el índice `specs/README.md`. Con Opus en High (decisión 0041). |
| [`/implementar`](implementar/SKILL.md) | Implementa una spec en bucle, en su rama `spec/NNN-<funcionalidad>`: el agente principal hace de especificador, escribe la ficha de cada tarea y dirige al tester, al generador y al panel de evaluación. Un commit por tarea; al final, el panel completo y el unificador, y el merge a `main` cuando el autor dice "integra". |
| [`/revision-arquitectura`](revision-arquitectura/SKILL.md) | Revisa que el código cumple Clean Architecture y SOLID (regla de dependencias, dominio puro, puertos y adaptadores). |
| [`/revision-seguridad`](revision-seguridad/SKILL.md) | Revisa la seguridad con OWASP Top 10 2025, OWASP API Security Top 10 2023 y OWASP GenAI LLM Top 10 2026, apoyada en bandit, pip-audit y detect-secrets. |
| [`/decision`](decision/SKILL.md) | Registra una decisión en `docs/decisiones/`, actualiza `DECISIONES.md` y la propaga según la matriz de `CLAUDE.md`. |
| [`/bitacora`](bitacora/SKILL.md) | Anota por bloques el trabajo con IA en `docs/bitacora-ia/`, como material para la memoria del TFM. |
| [`/coherencia`](coherencia/SKILL.md) | Comprueba que la documentación es coherente y está al día: enlaces, decisiones, skills y agentes, specs, nombres canónicos y sesión del día. |
| [`/cierre`](cierre/SKILL.md) | Cierra la sesión: tareas, decisiones, bitácora, `CONTINUIDAD.md` y `/coherencia`. |

## Agentes (`.claude/agents/`)

Subagentes del bucle de `/implementar` (decisiones 0024, 0030 y 0031). Empiezan con el contexto limpio, solo los lanza `/implementar` y solo revisan el último cambio. Ninguno hace commits.

| Agente | Modelo | Qué hace |
|---|---|---|
| [`tester`](../agents/tester.md) | Sonnet | Escribe los tests en rojo de la ficha, verifica el cambio del generador (suite entera, casos límite y casos negativos) y convierte cada bug confirmado en un test de regresión en rojo. |
| [`generador`](../agents/generador.md) | Sonnet | Crea la interfaz, escribe el código mínimo hasta el verde, refactoriza y corrige solo los hallazgos confirmados. Nunca toca los tests. |
| [`evaluador`](../agents/evaluador.md) | Opus | Evaluador funcional, en todas las vueltas: criterios, lógica, casos límite, errores y calidad de los tests y del código. Solo lee. |
| [`evaluador-arquitectura`](../agents/evaluador-arquitectura.md) | Sonnet | Capas, regla de dependencias, puertos, SOLID y `lint-imports`. Actúa si la ficha lo activa y en el panel final. Solo lee. |
| [`evaluador-seguridad`](../agents/evaluador-seguridad.md) | Opus | OWASP, codificación segura, controles de `design.md` y bandit. Actúa si la ficha lo activa y en el panel final. Solo lee. |
| [`verificador`](../agents/verificador.md) | Opus | Intenta refutar cada hallazgo y lo da por confirmado, plausible o descartado, siempre con evidencia. Solo los confirmados vuelven al generador. Solo lee. |
| [`unificador`](../agents/unificador.md) | Sonnet | Al terminar la spec, comprueba la lista de integración de su rama y prepara el informe y el mensaje del merge. No une nada: el merge, cuando el autor dice "integra". Solo lee. |

Si se crea o se cambia una skill o un agente, este índice se actualiza junto con las demás tablas (matriz de propagación de `CLAUDE.md`). `/coherencia` lo comprueba.
