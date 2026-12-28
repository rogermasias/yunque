# Sesión 2026-12-28 — Implementación en bucle, carpeta de specs y paquetes del proyecto

**Fase:** Fase 0 – Cimientos · **Tareas:** 2 (completar `plan/`), 4 (carpetas de los paquetes), 7 (decisiones y bitácora), 8 (`CLAUDE.md`) y 9 (skills y agentes) de `plan/fase-00-cimientos/tareas.md` · **Usuarios:** `rogermasias`

## Objetivo de la sesión

Reorganizar cómo se implementan las specs: en bucle, con roles separados (especificador, tester, generador y evaluador), revisando solo el último cambio. Juntar todas las specs en una carpeta propia, con su estado. Y crear las carpetas del juego y del servidor.

## Qué se pidió a la IA

- **Bloque 1**, pedido por `rogermasias`: implementar las specs en bucle. La spec se hace primero, en modo plan. Después:
  - un **generador** escribe el código, normalmente con Sonnet;
  - un **tester** lo prueba;
  - un **evaluador** revisa lo que han hecho los dos.

  Si el tester o el evaluador encuentran algo, vuelve al generador. El tester y el evaluador solo revisan lo último que se ha generado, nunca todo otra vez.
- **Bloque 2**, pedido por `rogermasias` a mitad del bloque 1: un primer paso, el **especificador**, que concreta el desarrollo antes de que actúen los demás. Como subagente o, quizá, el agente principal.
- **Bloque 3**, pedido por `rogermasias` al revisar la primera versión de la decisión: una carpeta `specs/` en el proyecto, con cada spec muy separada, para controlar cuáles se hacen y cuáles no.
- **Bloque 4**, pedido por `rogermasias`:
  - primero, una pregunta: qué es la tarea 10, "Esqueleto andante";
  - después, crear de momento dos carpetas, una para el juego en Python y otra para el webservice, y saber si la IA tenía una idea mejor.

## Qué hizo la IA

- **Investigó cómo funciona Claude Code** antes de diseñar, con un subagente de consulta de la documentación oficial:
  - una skill normal no puede fijar el modelo; un subagente (`.claude/agents/`) sí;
  - un subagente empieza con el contexto limpio y se le puede cerrar la lista de herramientas;
  - el bucle lo tiene que dirigir la sesión principal;
  - no está documentado si un subagente puede editar con la sesión en modo plan.

  También revisó el flujo `/cambio` que el autor ya usa en otro proyecto (orquestador más subagentes con Sonnet y un máximo de tres vueltas), para seguir el mismo patrón.
- **Preguntó lo que no estaba claro**, con opciones y una recomendación. El autor eligió:
  - **formato:** tres subagentes, dirigidos por `/implementar`;
  - **TDD:** el tester escribe primero los tests en rojo y el generador escribe el código sin tocarlos. Así se cumple la [0020](../decisiones/0020-tdd-con-ia.md), que no hace falta sustituir;
  - **modelos:** el tester y el generador con Sonnet, y el evaluador con Opus, para que el último filtro sea un modelo distinto;
  - **alcance:** la lectura se limita al diff de la vuelta, pero pytest y el quality gate se ejecutan enteros, para detectar regresiones;
  - **especificador:** el agente principal, porque es el único que puede preguntar al autor. Escribe una ficha por tarea, que solo hay que aprobar si cambia la spec;
  - **specs:** `specs/NNN-<funcionalidad>/`, con las fichas en su propio fichero y un índice con el estado de cada spec;
  - **registro:** la 0025 sustituye en parte a la 0007, que ponía las specs dentro de cada fase.
- **Añadió dos detalles al diseño**, que explicó al autor:
  - un paso de **interfaz** antes del rojo, para que el test falle por el comportamiento y no por un error de importación, como pide la 0020;
  - **instantáneas** del árbol de trabajo con `git write-tree` sobre un índice temporal, sin commits ni ramas, para pasar a los revisores solo el diff de cada vuelta y poder deshacer un test que haya tocado el generador.
- **Registró las decisiones 0024 y 0025** y las propagó según la matriz:
  - creó los agentes y la plantilla de la ficha;
  - reescribió `/implementar`;
  - actualizó `/spec`, `/estado`, `/coherencia`, `/decision`, las revisiones, `CLAUDE.md`, el plan y `CONTINUIDAD.md`.
- **Puso al día lo que faltaba de la sesión 4**, que terminó sin `/cierre`: su fila en el historial de sesiones y su línea en la tarea 7.
- **Explicó el esqueleto andante (tarea 10):** una ventana de Pyxel con un sprite que se mueve por una cuadrícula. Tiene poca lógica, pero atraviesa todas las capas y todas las herramientas de calidad, y será la primera prueba real del bucle.
- **Propuso una tercera carpeta para las reglas del juego.** El servidor tiene que validar con las mismas reglas que el cliente, porque el cliente nunca es de confianza, y no debe instalar Pyxel. Con solo dos carpetas, o el servidor dependería del juego o habría que duplicar las reglas. El autor eligió:
  - **tres paquetes:** `core/` (las reglas del juego), `game/` (el cliente Pyxel) y `server/` (el backend, fase futura);
  - **solo un README** en cada carpeta, sin código ni `pyproject.toml`, que llegan con la tarea 4;
  - **el nombre `server/`**, el que ya usaba el plan.
- **Registró la decisión 0026** y la propagó:
  - los README de las tres carpetas;
  - "Mapa de carpetas", "Arquitectura" y "Comandos" de `CLAUDE.md`;
  - las revisiones, el generador, el evaluador y la plantilla de la ficha;
  - el plan, con la tarea 4 en curso, y `CONTINUIDAD.md`.

  La 0004 queda "Sustituida en parte por 0026", porque la capa `domain` cambia de sitio: sale del cliente y pasa a `core/`. La pregunta al autor hablaba de "ampliar" la 0004; la IA lo registró como sustitución parcial, porque una decisión aceptada no se reescribe, y se lo explicó.

## Decisiones tomadas

- [0024 — Implementación en bucle: especificador, tester, generador y evaluador](../decisiones/0024-implementacion-en-bucle.md). Aceptada.
- [0025 — Specs en la carpeta `specs/`, una carpeta numerada por spec](../decisiones/0025-carpeta-specs.md). Aceptada. Sustituye en parte a la [0007](../decisiones/0007-plan-por-fases-abiertas.md): solo cambia dónde viven las specs. Desde ahora existe el estado "Sustituida en parte por NNNN".
- [0026 — Paquete compartido `core/` con las reglas del juego](../decisiones/0026-paquete-core-compartido.md). Aceptada. Sustituye en parte a la [0004](../decisiones/0004-clean-architecture.md): la capa `domain` pasa del cliente a `core/`.

## Correcciones del autor

- **Un rol más al principio.** La primera propuesta empezaba por los tests. El autor añadió el especificador para que el desarrollo quede concretado antes de que actúe nadie. La IA propuso que fuera el agente principal y que dejara una ficha por tarea.
- **Las specs, separadas y a la vista.** La IA había previsto guardar la ficha dentro de `tasks.md` y mantener las specs dentro de cada fase. El autor rechazó la primera versión de la decisión y pidió una carpeta `specs/` con cada spec bien separada. La IA vio que eso contradecía la 0007, aceptada, y preguntó cómo registrarlo antes de seguir.

## Ficheros creados o modificados

- Nuevos:
  - `docs/decisiones/0024-implementacion-en-bucle.md`, `0025-carpeta-specs.md` y `0026-paquete-core-compartido.md`;
  - `.claude/agents/tester.md`, `generador.md` y `evaluador.md`;
  - `.claude/skills/implementar/plantillas/ficha.md`;
  - `specs/README.md`;
  - `core/README.md`, `game/README.md` y `server/README.md`;
  - esta entrada.
- `docs/decisiones/0004-clean-architecture.md` y `0007-plan-por-fases-abiertas.md`: solo el estado.
- `DECISIONES.md`: la 0004, la 0007, la 0024, la 0025, la 0026 y la leyenda de estados.
- `CLAUDE.md`:
  - "Reglas estables" (modo plan);
  - "Automatismos" y "Matriz de propagación";
  - "Mapa de carpetas", "Arquitectura" y "Comandos";
  - "Procedimiento de trabajo" (pasos 3, 4 y 6);
  - los estados de las decisiones;
  - las tablas de skills y de agentes.
- Skills:
  - `implementar`, reescrita;
  - `spec` y su plantilla `tasks.md`;
  - `estado`, `coherencia` y `decision`;
  - `revision-arquitectura` y `revision-seguridad`;
  - la plantilla de `fase`;
  - el índice `.claude/skills/README.md`.
- `plan/README.md`, `plan/fase-00-cimientos/README.md` y `plan/fase-00-cimientos/tareas.md`.
- `CONTINUIDAD.md` y `docs/bitacora-ia/README.md`.

## Aprendizajes y prompts útiles

- **Mira lo que permite la herramienta antes de diseñar.** "Una skill con Sonnet" no existe tal cual: el modelo solo se fija en un subagente. Comprobarlo en la documentación evitó un diseño que no habría funcionado.
- **El contexto limpio es una ventaja para revisar.** Un subagente que no ha visto el razonamiento del generador no hereda sus suposiciones. Por eso el tester y el evaluador reciben solo la ficha y el diff.
- **Lo que se puede comprobar no se pide, se comprueba.** La regla de no tocar los tests se controla en el diff de cada vuelta, y el especificador deshace el cambio.
- **Cuando el autor añade algo a mitad de turno, hay que parar y preguntar.** Las dos peticiones nuevas (el especificador y la carpeta `specs/`) cambiaban decisiones del diseño y una decisión aceptada.
- **Separar pronto lo que comparten el cliente y el servidor sale barato.** Hoy cuesta una carpeta y un README; hacerlo con código escrito obligaría a mover módulos y tests, y a rehacer los contratos de capas.

## Siguiente paso

- Tarea 4: instalar uv, con la confirmación del autor, y crear el workspace con los paquetes `core` y `game`.
- Probar el bucle por primera vez con la tarea 10 (esqueleto andante), con su spec pequeña en `specs/001-esqueleto-andante/`, cuando el autor arranque la parte técnica (tareas 4 y 5).
- Mientras tanto, seguir con la tarea 2 (visión y requisitos transversales) o la tarea 7 (arquitectura).
