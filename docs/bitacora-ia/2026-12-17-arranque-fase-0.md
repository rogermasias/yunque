# Sesión 2026-12-17 — Arranque del TFM y Fase 0

**Fase:** Fase 0 – Cimientos · **Tareas:** 1, 2, 7, 8 y 9 de `plan/fase-00-cimientos/tareas.md` · **Usuarios:** `rogermasias`, que pidió todos los bloques (autoría añadida el 2026-12-23, decisión 0021)

## Objetivo de la sesión

Arrancar el TFM: decidir la tecnología y montar la base de gestión del proyecto (plan, `CLAUDE.md`, skills y registro de decisiones), sin empezar todavía a programar.

## Qué se pidió a la IA

- Opinión sobre la tecnología para un videojuego pixel art en Python, con un front basado en un framework de Python.
- Un plan básico que incluya los temas del máster: SOLID, Clean Architecture, OWASP y seguridad.
- Una carpeta `plan/` pensada para un proyecto muy grande y organizada por fases, empezando por la Fase 0.
- `CLAUDE.md` con el procedimiento de trabajo y skills guardadas en el proyecto.
- Una carpeta con las decisiones importantes, actualizada constantemente, y después un resumen de todas ellas.
- Valorar el uso de SDD (Spec-Driven Development) del máster.
- Un mecanismo de continuidad entre sesiones.

## Qué hizo la IA

- **Exploró el material del máster** (módulos 01 a 11) para alinear el plan con el temario: SDD, SOLID, Clean Architecture, testing, OWASP 2025, OWASP API 2023, SSDLC, CI/CD y skills/MCP.
  - Leyó los apuntes `.docx` del autor con `unzip`; los PDF no se podían leer porque falta poppler.
- **Propuso opciones con una recomendación**, y el autor eligió:
  - Pyxel, frente a Pygame-ce y Arcade;
  - un backend FastAPI, frente a "backend + NPC con IA" y "solo offline";
  - el género RPG por turnos, con el diseño aplazado.
- **Creó:**
  - `plan/`: índice y Fase 0 (README y tareas);
  - `CLAUDE.md`;
  - 9 skills en `.claude/skills/`: `estado`, `fase`, `spec`, `implementar`, `revision-arquitectura`, `revision-seguridad`, `decision`, `bitacora`, `cierre`;
  - `docs/decisiones/`, con las decisiones 0001 a 0014 y su resumen;
  - `CONTINUIDAD.md`;
  - esta bitácora.
- Usó la herramienta de preguntas al usuario para las elecciones (framework, parte online, género, formato SDD, SSDLC y confirmación de las decisiones propuestas).

## Decisiones tomadas

Todas aceptadas. Resumen en [DECISIONES.md](../../DECISIONES.md).

- [0001](../decisiones/0001-registro-de-decisiones.md) Registro vivo de decisiones
- [0002](../decisiones/0002-python-3-12.md) Python 3.12
- [0003](../decisiones/0003-pyxel-motor-de-juego.md) Pyxel
- [0004](../decisiones/0004-clean-architecture.md) Clean Architecture
- [0005](../decisiones/0005-uv-monorepo.md) uv y monorepo
- [0006](../decisiones/0006-backend-fastapi.md) Backend FastAPI (fase futura)
- [0007](../decisiones/0007-plan-por-fases-abiertas.md) Fases abiertas
- [0008](../decisiones/0008-diseno-del-juego-aplazado.md) Diseño del juego aplazado
- [0009](../decisiones/0009-idiomas.md) Idiomas
- [0010](../decisiones/0010-skills-en-el-proyecto.md) Skills en el proyecto
- [0011](../decisiones/0011-flujo-de-trabajo.md) Flujo de trabajo
- [0012](../decisiones/0012-sdd-spec-anchored.md) SDD spec-anchored
- [0013](../decisiones/0013-ssdlc.md) SSDLC
- [0014](../decisiones/0014-continuidad-entre-sesiones.md) Continuidad entre sesiones

## Correcciones del autor

- **Fases cerradas → fases abiertas.** La IA propuso de entrada una lista cerrada de fases (F01 a F08). El autor prefirió fases abiertas, que se crean cuando hacen falta, empezando por la Fase 0.
- **El modo plan y los permisos.** La IA escribió ficheros estando en modo plan, luego se corrigió y pidió varias veces la aprobación formal del plan, que el autor rechazó. El autor lo aclaró: en modo plan **sí** se editan los ficheros del plan y la documentación, con su permiso en cada ventana, pero no se empieza a programar.
- **ADR de arquitectura → registro de todas las decisiones.** La IA había previsto `docs/adr/` solo para decisiones de arquitectura. El autor pidió un registro vivo de **todas** las decisiones importantes, que pasó a ser `docs/decisiones/` con la skill `/decision`.
- **Formato propio → SDD del máster.** La IA había definido su propio formato de requisitos (un fichero por requisito, con criterios Dado/Cuando/Entonces). El autor sacó el tema de SDD, la IA revisó el material del máster y se adoptó el formato del curso: estilo Kiro, con `requirements.md`, `design.md` y `tasks.md`, criterios EARS y enfoque spec-anchored.
- **Demasiados ficheros → resumen.** Con 13 decisiones, el autor pidió un resumen único porque leerlas una a una era impracticable. El README del registro pasó a tener el resumen agrupado por tipo.
- **Malentendido sobre las skills.** El autor creía que ya estaban creadas cuando solo estaban planificadas. La IA lo aclaró y las creó.

## Ficheros creados o modificados

- `CLAUDE.md` y `CONTINUIDAD.md`
- `plan/README.md`, `plan/fase-00-cimientos/README.md` y `plan/fase-00-cimientos/tareas.md`
- `.claude/skills/*/SKILL.md` y las plantillas de `fase`, `spec`, `decision` y `bitacora`
- `DECISIONES.md` (resumen; al principio estaba en `docs/decisiones/README.md`, y el autor pidió moverlo a la raíz para tenerlo más a mano) y `docs/decisiones/` con las decisiones 0001 a 0014
- `docs/bitacora-ia/README.md` y esta entrada

## Aprendizajes y prompts útiles

- Antes de proponer un método o un formato, **revisa el material del máster**: el tribunal valorará que el TFM use lo enseñado.
- Preguntar con opciones, una recomendación y una vista previa (por ejemplo, fragmentos de código de cada framework) agiliza mucho las decisiones.
- Para un proyecto largo con IA hacen falta tres piezas: reglas estables (`CLAUDE.md`), estado y siguiente paso (`CONTINUIDAD.md`) e historia (bitácora y decisiones).

## Siguiente paso

Tarea 2 de la Fase 0: `plan/00-global/` (visión, matriz del máster y requisitos transversales EARS). Después, la tarea 7: el documento de arquitectura. Ver [CONTINUIDAD.md](../../CONTINUIDAD.md).
