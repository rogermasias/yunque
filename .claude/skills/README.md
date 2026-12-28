# Skills y agentes del proyecto

Índice de las skills y de los agentes del TFM, con una línea por cada uno. El detalle está en su `SKILL.md` o en su fichero de agente.

## Skills (`.claude/skills/`)

| Skill | Qué hace |
|---|---|
| [`/estado`](estado/SKILL.md) | Resume el plan: qué está hecho, qué está en curso, qué sigue y qué bloquea. |
| [`/fase`](fase/SKILL.md) | Abre, actualiza o cierra una fase del plan, solo cuando lo pide el autor. |
| [`/spec`](spec/SKILL.md) | Crea o actualiza la spec SDD de una funcionalidad en `specs/NNN-<funcionalidad>/`: `requirements.md` (EARS), `design.md` y `tasks.md`. Mantiene el índice `specs/README.md`. |
| [`/implementar`](implementar/SKILL.md) | Implementa una spec en bucle: el agente principal hace de especificador y escribe la ficha de cada tarea, y dirige al tester, al generador y al evaluador. Termina con el quality gate y el plan al día. |
| [`/revision-arquitectura`](revision-arquitectura/SKILL.md) | Revisa que el código cumple Clean Architecture y SOLID (regla de dependencias, dominio puro, puertos y adaptadores). |
| [`/revision-seguridad`](revision-seguridad/SKILL.md) | Revisa la seguridad con OWASP Top 10 2025, OWASP API Security Top 10 2023 y OWASP GenAI LLM Top 10 2026, apoyada en bandit, pip-audit y detect-secrets. |
| [`/decision`](decision/SKILL.md) | Registra una decisión en `docs/decisiones/`, actualiza `DECISIONES.md` y la propaga según la matriz de `CLAUDE.md`. |
| [`/bitacora`](bitacora/SKILL.md) | Anota por bloques el trabajo con IA en `docs/bitacora-ia/`, como material para la memoria del TFM. |
| [`/coherencia`](coherencia/SKILL.md) | Comprueba que la documentación es coherente y está al día: enlaces, decisiones, skills y agentes, specs, nombres canónicos y sesión del día. |
| [`/cierre`](cierre/SKILL.md) | Cierra la sesión: tareas, decisiones, bitácora, `CONTINUIDAD.md` y `/coherencia`. |

## Agentes (`.claude/agents/`)

Subagentes del bucle de `/implementar` (decisión 0024). Empiezan con el contexto limpio, solo los lanza `/implementar` y solo revisan el último cambio.

| Agente | Modelo | Qué hace |
|---|---|---|
| [`tester`](../agents/tester.md) | Sonnet | Escribe los tests en rojo de la ficha y verifica el cambio del generador: suite entera, casos límite y casos negativos. |
| [`generador`](../agents/generador.md) | Sonnet | Crea la interfaz, escribe el código mínimo hasta el verde, refactoriza y corrige solo los hallazgos que recibe. Nunca toca los tests. |
| [`evaluador`](../agents/evaluador.md) | Opus | Revisa el diff de la vuelta contra la ficha y la spec: tests, capas, SOLID, seguridad y calidad. Solo lee; no corrige. |

Si se crea o se cambia una skill o un agente, este índice se actualiza junto con las demás tablas (matriz de propagación de `CLAUDE.md`). `/coherencia` lo comprueba.
