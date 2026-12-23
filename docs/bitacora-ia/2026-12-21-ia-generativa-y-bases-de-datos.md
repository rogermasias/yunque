# Sesión 2026-12-21 — Generación con IA (Genkit, BYOK, Ollama), dos bases de datos y automatismos de documentación

**Fase:** Fase 0 – Cimientos · **Tareas:** 7 (decisiones y bitácora), 8 (`CLAUDE.md`) y 9 (skills y `.claude/settings.json`) de `plan/fase-00-cimientos/tareas.md` · **Usuarios:** `rogermasias`, que pidió todos los bloques (autoría añadida el 2026-12-23, decisión 0021)

## Objetivo de la sesión

Seguir con el plan de la Fase 0 y registrar dos ideas del autor para fases futuras, **sin implementar nada**:
- generar contenido del juego con IA;
- separar los datos en una base de datos local y un repositorio remoto de mundos.

## Qué se pidió a la IA

- **Generación con IA.** Generar mundos, monstruos y otros contenidos con IA usando **Genkit**, para no depender de un modelo. Un prompt base preconfigurado se combina con el prompt del jugador.
  - El autor concretó que lo genera el jugador en tiempo real, con **la IA que él mismo aporte** (el gasto va a su cuenta, no a la del proyecto).
  - Pidió registrarlo como decisión y como fase futura.
- Incluir el **OWASP GenAI LLM Top 10** en el Stack de `CLAUDE.md`.
- Si con esa decisión se podrá usar **IA local con Ollama** para pruebas y generación.
- **Dos bases de datos**:
  - una local, con los mundos descargados, para jugar con ellos;
  - un repositorio remoto con todos los mundos autorizados, que hace de backend.
- Reflejar todas las decisiones en los `.md` y comprobar que se cumple `CLAUDE.md`, sin implementar nada.
- Poner al día la bitácora, que se había quedado atrás, y revisar que todo esté actualizado.
- **Bloque 3:** refactorizar `CLAUDE.md` para que refleje mejor los cambios y sea "más automático, para no tenértelo que pedir".
- **Bloque 4:** un `README.md` en la carpeta de skills con una descripción de una línea de cada una.

## Qué hizo la IA

- **Investigó el estado de Genkit** en su documentación y su repositorio.
  - Es Apache-2.0. El SDK de Python está en Beta/Preview: la versión 1.0 está prevista para 2026, mientras que JS/TS y Go ya son estables.
  - En Python admite Dotprompt y esquemas Pydantic, y tiene plugins para Google, Anthropic, OpenAI, Ollama y otros proveedores.
  - Las fuentes quedaron citadas en la decisión 0015.
- **Dio su opinión con matices.** La idea es buena y cubre mucho temario (IA generativa, modelos locales, LLMOps, OWASP LLM), con estas condiciones:
  - Genkit queda detrás de un puerto, porque está en Beta;
  - la salida del modelo se valida siempre;
  - la clave del jugador nunca pasa por nuestro servidor;
  - todo depende del diseño del juego, que sigue aplazado.
- **Revisó los apuntes del máster** sobre OWASP LLM 2026: su numeración es distinta de la de 2025 (por ejemplo, LLM03 es Excessive Agency). Se adoptó la numeración del curso.
- **Preguntó antes de suponer**, con opciones y una recomendación:
  - quién genera el contenido y cómo se planifica;
  - si confirmaba la 0016;
  - qué nombre dar a la norma OWASP;
  - si ampliaba la 0016 con Ollama;
  - sobre las dos bases de datos: qué significa "siempre en local", qué es un mundo "autorizado" y qué tecnología usar.
- **Registró y actualizó:**
  - las decisiones 0015, 0016 (ampliada con Ollama y aceptada) y 0017;
  - `DECISIONES.md`;
  - `CLAUDE.md`: Stack, mapa de carpetas, capas y dos reglas de seguridad nuevas;
  - las skills `revision-seguridad` (descripción, sección OWASP GenAI LLM y comprobaciones de bases de datos) y `spec` (qué lista OWASP usar en cada `design.md`);
  - el roadmap y la Fase 0 del plan;
  - `CONTINUIDAD.md`.
- **Comprobó:**
  - que los 17 enlaces de `DECISIONES.md` apuntan a ficheros que existen;
  - que el nombre "OWASP GenAI LLM Top 10 2026" es el mismo en todo el proyecto (salvo en la 0006, que es anterior y no se reescribe).
- **Bloque 3, automatismos.** La IA diagnosticó por qué el autor había tenido que pedir cosas:
  - las preferencias solo estaban en `CONTINUIDAD.md` y se perdieron al resumirse la conversación;
  - no había una matriz de qué actualizar con cada cambio;
  - la bitácora solo se escribía al cierre;
  - no había ninguna comprobación de coherencia.

  Propuso tres opciones y el autor eligió las recomendadas. Con eso, la IA:
  - creó un **hook `SessionStart`** en `.claude/settings.json`, con la skill de configuración de Claude Code. Probó el comando con una entrada simulada y validó el JSON con Python, porque `jq` no está instalado;
  - creó la skill **`/coherencia`**;
  - adaptó `/decision`, `/bitacora` y `/cierre`;
  - reorganizó `CLAUDE.md` con "Reglas estables", "Automatismos" y "Matriz de propagación";
  - registró la decisión 0018 y la propagó siguiendo la nueva matriz.
- **Bloque 4, índice de skills.** La IA creó `.claude/skills/README.md`, con una línea por skill y un enlace a su `SKILL.md`. Para que el índice no se desfase, lo añadió a la matriz de propagación de `CLAUDE.md` y a la comprobación de skills de `/coherencia`.
- **Herramientas:**
  - búsqueda y lectura web (Genkit);
  - la skill `update-config`, para el hook;
  - preguntas con opciones al autor;
  - lectura, búsqueda y edición de ficheros;
  - un script de Bash para comprobar los enlaces;
  - lectura de los `.docx` del máster con `unzip`.

## Decisiones tomadas

- [0015 — Generación de contenido con IA en tiempo real, con Genkit y la IA del propio jugador](../decisiones/0015-generacion-con-ia-genkit.md). Aceptada: la idea es del autor y el encaje en la arquitectura, de la IA.
- [0016 — BYOK en el cliente](../decisiones/0016-byok-en-el-cliente.md). La propuso la IA. Por pregunta del autor, se amplió con Ollama:
  - sin clave y solo `localhost` por defecto;
  - el CI usa un generador falso, y las pruebas de integración con Ollama se ejecutan solo en local.

  El autor la aceptó después.
- [0017 — Dos bases de datos](../decisiones/0017-dos-bases-de-datos.md). Aceptada, con la tecnología elegida por el autor entre las opciones de la IA:
  - en local, SQLite, offline-first;
  - el repositorio remoto, en PostgreSQL y solo accesible desde el backend, con validación automática y moderación de un administrador.
- **Nombre de la norma**: se usa "OWASP GenAI LLM Top 10 2026" en todo el proyecto, con la numeración del máster.
- [0018 — Automatismos de documentación](../decisiones/0018-automatismos-de-documentacion.md). Aceptada: lo pidió el autor y eligió entre las opciones de la IA. Incluye:
  - las reglas estables, los automatismos y la matriz de propagación en `CLAUDE.md`;
  - el hook `SessionStart`;
  - la bitácora por bloques;
  - la skill `/coherencia`.

## Correcciones del autor

- **El mismo error de la sesión 1 con el modo plan.** La IA pidió tres veces la aprobación formal del plan (ExitPlanMode), aunque `CONTINUIDAD.md` dice expresamente que el autor la rechaza. El autor la rechazó las tres veces y acabó dando un permiso explícito: "tienes permiso para modificar los md para reflejar todas las decisiones […] pero de momento no vamos a implementar nada".
- **El Stack no mencionaba el OWASP de IA.** La IA había añadido Genkit al Stack de `CLAUDE.md` sin la norma de seguridad que lo acompaña. El autor pidió incluir el OWASP GenAI LLM Top 10.
- **La 0016 no contemplaba la IA local.** Estaba pensada solo para proveedores con clave. La pregunta del autor sobre Ollama sacó a la luz dos huecos: los proveedores sin clave (con su riesgo de red) y la estrategia de pruebas sin coste.
- **La bitácora se quedó atrás.** Se tomaron tres decisiones sin registrar la sesión en la bitácora, y el autor lo detectó. La skill `/cierre` ya prevé usarse "cuando se haya completado un bloque de trabajo importante", y no se aplicó.
- **El método dependía demasiado de que se lo pidieran.** El autor pidió que el método fuera más automático (bloque 3). Es la corrección de fondo detrás de las anteriores, y dio lugar a la decisión 0018.
- **Un detalle técnico:** las ediciones de la cabecera (frontmatter) de las skills se rechazan si no incluyen el bloque completo desde la primera línea. Pasó dos veces (`revision-seguridad` y `bitacora`) y se resolvió repitiendo la edición con el bloque entero.
- **Un detalle de rigor:** la IA ofreció cambiar el nombre de la norma "en todos los ficheros menos en la 0006, que ya está aceptada", pero la 0015 también estaba aceptada. Allí solo se cambió el nombre de la norma, aprobado por el autor; la decisión no cambió.

## Ficheros creados o modificados

- Nuevos:
  - `docs/decisiones/0015-generacion-con-ia-genkit.md`;
  - `docs/decisiones/0016-byok-en-el-cliente.md`;
  - `docs/decisiones/0017-dos-bases-de-datos.md`;
  - esta entrada.
- `DECISIONES.md`, `CLAUDE.md` y `CONTINUIDAD.md`.
- `plan/README.md`, `plan/fase-00-cimientos/README.md` y `plan/fase-00-cimientos/tareas.md`.
- `.claude/skills/revision-seguridad/SKILL.md` y `.claude/skills/spec/SKILL.md`.
- `docs/bitacora-ia/README.md`.
- Bloque 3:
  - nuevos: `.claude/settings.json`, `.claude/skills/coherencia/SKILL.md` y `docs/decisiones/0018-automatismos-de-documentacion.md`;
  - modificados: `CLAUDE.md` (reorganizado) y `.claude/skills/{decision,bitacora,cierre}/SKILL.md`.
- Bloque 4:
  - nuevo: `.claude/skills/README.md`;
  - modificados: `CLAUDE.md` (automatismos, matriz y mapa de carpetas), `.claude/skills/coherencia/SKILL.md`, `plan/fase-00-cimientos/README.md`, `plan/fase-00-cimientos/tareas.md` y `CONTINUIDAD.md`.

## Aprendizajes y prompts útiles

- **Las ideas de fases futuras se registran, pero no se adelantan.** Las decisiones 0015 a 0017 dejan fijado el "qué" y el "por qué", con sus controles de seguridad, sin tocar el diseño del juego (0008) ni escribir código. Así la Fase 0 no cambia de alcance.
- **Antes de registrar una idea ambigua, conviene preguntar.** "Siempre corre con Python en local" admitía tres lecturas, y "mundo autorizado", otras tres. Unas preguntas con opciones lo aclararon en un minuto.
- **Puerto más Genkit da doble independencia.** Genkit desacopla del modelo y el puerto `ContentGenerator` desacopla de Genkit. Es un buen argumento de Clean Architecture para la defensa.
- **Seguridad desde la decisión (shift-left).** Cada decisión ya incluye su tabla OWASP (GenAI LLM en la 0016; Top 10 y API en la 0017), antes de que exista una línea de código.
- **Gestión del contexto.** La conversación se resumió automáticamente a mitad de sesión por su longitud. Gracias a `CONTINUIDAD.md`, `DECISIONES.md` y el plan se pudo seguir sin perder nada. Es una prueba práctica de que el punto de continuidad funciona.
- **La bitácora se actualiza al cerrar cada bloque de trabajo importante**, no solo al final de la sesión.
- **Instrucciones o hooks.** Una instrucción en `CLAUDE.md` depende de que el agente la siga. Un hook lo ejecuta Claude Code siempre. Lo que no puede fallar, como recargar el estado después de un resumen, va en un hook; lo demás, en instrucciones y skills.
- **El hook funcionó en real.** La conversación se resumió por segunda vez después del bloque 3, y el hook `SessionStart` (`compact`) volvió a cargar `CONTINUIDAD.md` sin que nadie lo pidiera.
- **`CLAUDE.md` para las reglas y `CONTINUIDAD.md` para el estado.** Las preferencias permanentes van en `CLAUDE.md`, que siempre se carga; el estado cambiante, en `CONTINUIDAD.md`.

## Siguiente paso

Sin cambios respecto a la sesión 1, porque las ideas de hoy son de fases futuras:
- tarea 2 de la Fase 0, `plan/00-global/` (visión, matriz del máster y requisitos transversales EARS). En la matriz del máster ya se pueden incluir los temas que cubren las decisiones 0015 a 0017: IA generativa, modelos locales, LLMOps, OWASP GenAI LLM y OWASP API;
- después, la tarea 7: `docs/arquitectura/README.md`.

Ver [CONTINUIDAD.md](../../CONTINUIDAD.md).
