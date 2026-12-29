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
- **Bloque 5**, pedido por `rogermasias`:
  - primero, dos preguntas: para qué hace falta instalar uv y si es mejor opción que `pip` y `venv`, que son más estándar;
  - después, dejar documentados los pasos para seguir si uv desapareciera: "no me gusta depender tanto de una herramienta que no es estándar, pero me parece buena opción a nivel de facilidad".
- **Bloque 6**, pedido por `rogermasias`: poner nombre al juego, con un nombre interno y otro comercial. Propuso "RPGMakerworld" como comercial y pidió que el interno no lleve "TFM", para que el proyecto tenga continuidad.
- **Bloque 7**, pedido por `rogermasias` mientras creaba el repositorio en GitHub:
  - qué le parecía a la IA `yunque_project` como nombre del repositorio;
  - qué licencia elegir;
  - si convenía tener el repositorio en una cuenta personal y firmar los commits con otro correo;
  - qué algoritmo de hash elegir;
  - una descripción para el repositorio.
- **Bloque 8**, pedido por `rogermasias`, con una segunda opinión porque le parecía delicado:
  - una rama por spec, con el mismo nombre que la spec, para hacer en ella el bucle;
  - al final, un agente **unificador** que una la rama con `main` cuando todo esté validado;
  - después, varios evaluadores con roles, criterios o criticidades distintos, para tener varios puntos de vista y poder determinar si un bug es real, aunque se gasten más tokens.
- **Bloque 9**, pedido por `rogermasias` antes de empezar la spec: que todo lo reutilizable en el código Python, de UI o de otros niveles, vaya en una carpeta `shared/`, para poder reutilizar componentes en varios puntos.
- **Bloque 10**, pedido por `rogermasias`: "adelante con los permisos del git", es decir, poner en `.claude/settings.json` los permisos de Git del bucle que fija la decisión 0030.
- **Bloque 11**, pedido por `rogermasias`: empezar la spec del esqueleto andante (tarea 10) para probar todo el ciclo. Propuso que, en lugar de una prueba que se tira, fuera una **pantalla de carga** con una criatura en pixel art, elegida al azar entre los monstruos del mundo, con una por defecto para la prueba. A mitad del bloque preguntó si la criatura podía ser mayor de 16 × 16, para que tuviera más detalle.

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
- **Comparó uv con `pip` y `venv`**, con los argumentos de los dos lados:
  - a favor de los estándar: vienen con Python, los conoce todo el mundo y no dependen de ninguna empresa;
  - a favor de uv: con `pip` y `venv` harían falta además `pip-tools` y scripts para fijar las versiones con hashes y para el workspace de tres paquetes;
  - uv usa los formatos estándar (`pyproject.toml`, `.venv` y los paquetes de PyPI), así que la dependencia es baja. Solo `uv.lock` es propio.

  Corrigió también una ventaja que había dado antes: en Windows, `py -3.12` ya elige la versión de Python, así que eso uv lo aporta poco.
- **Preguntó qué nivel de protección quería el autor.** Eligió el más alto: un lock estándar siempre al día y una prueba en el CI.
- **Registró la decisión 0027 y escribió los pasos** en `docs/entorno/sin-uv.md`:
  - un `pyproject.toml` estándar (PEP 621 y 735, con `hatchling` en lugar del empaquetado propio de uv);
  - `requirements-lock.txt`, exportado por uv con hashes y regenerado por un hook de pre-commit;
  - un job del CI que instala el proyecto sin uv y pasa los tests;
  - qué hacer, paso a paso, si hubiera que dejar uv del todo.

  Lo propagó a `CLAUDE.md` (Stack, mapa de carpetas, regla de dependencias y comandos), a `/revision-seguridad` (A03), al plan (tareas 4, 5 y 6 y un criterio de salida) y a `CONTINUIDAD.md`, donde anotó la preferencia del autor por las herramientas estándar.
- **Desaconsejó "RPGMakerworld"**: contiene "RPG Maker", una marca registrada muy conocida. Además, "maker" hace pensar en una herramienta y no en un juego. Pero rescató la idea de fondo (crear mundos) y propuso separar los dos nombres: el interno, en los paquetes, no cambia nunca; el comercial vive en una sola constante y se puede cambiar sin tocar el código. Y explicó que el interno corría prisa, porque la tarea 4 crea los paquetes.
- **Comprobó los candidatos**, gratis:
  - búsquedas en la web, Steam e itch.io: descartó Worldseed, porque ya existe un RPG llamado World Seed, y Pixelmundi, por genérico;
  - la API de PyPI, para que ningún paquete nuestro se llame como uno ajeno (OWASP A03): `tesela`, `fragua`, `crisol`, `brasa` y `telar` estaban ocupados.

  Las marcas registradas (TMview) no se pueden consultar de forma automática; quedan para el autor.
- **El autor eligió Realmsmith** como nombre comercial y **`yunque`** como interno. La IA registró la decisión 0028, cambió `tfm_rpg` por `yunque` en todos los ficheros vivos (las decisiones aceptadas no se tocan) y añadió a `/coherencia` la búsqueda de restos de `tfm_rpg`.
- **Respondió a las preguntas del repositorio:**
  - `yunque`, sin "_project", para que coincida con el paquete;
  - **AGPL-3.0** para el código, frente a MIT, GPL-3.0 o ninguna licencia. Es abierta, pero nadie puede cerrar el código ni ofrecerlo como servicio sin publicar sus cambios. Los recursos del juego y el nombre quedan fuera;
  - **SHA-1**, porque el repositorio local ya lo usa y el remoto tiene que coincidir;
  - crear el repositorio vacío, porque el repositorio local ya tiene historia y un commit creado por GitHub haría fallar el primer push.
- **Planteó los riesgos de firmar con un correo y publicar en otra cuenta** (propiedad, continuidad y privacidad) y propuso la dirección privada de GitHub, corrigiendo los commits anteriores antes del primer push. El autor lo aceptó, pero cambió de idea antes de que la IA terminara de registrarlo (ver "Correcciones del autor").
- **Registró la decisión 0029** y escribió los pasos en `docs/entorno/git-y-github.md`: crear el repositorio, la identidad de los commits y el primer push. Lo propagó a `CLAUDE.md` (mapa de carpetas y convenciones de commits y licencia), al plan (la tarea 6 pasa a "En curso") y a `CONTINUIDAD.md`.
- **Propuso una descripción para el repositorio**, en español y en inglés, y unas etiquetas.
- **Conectó el repositorio local con GitHub**, a petición del autor: añadió el remoto `origin` por SSH y comprobó la conexión con `git ls-remote`, sin subir nada. El primer push lo hizo el autor.
- **Preparó `LICENSE` y el `README.md` de la raíz**, a petición del autor:
  - `LICENSE`: el texto oficial de la AGPL-3.0, descargado de gnu.org y sin cambios. Comprobó que está completo, con las secciones de la 0 a la 17;
  - `README.md`: la portada del repositorio. La primera versión explicaba sobre todo el método y la estructura. A petición del autor, la IA la reescribió para presentar el juego: el lema ("Forja tu reino. Juégalo. Compártelo."), la idea, lo que ofrecerá, la hoja de ruta y unas insignias. El método, la instalación y la licencia quedan en secciones cortas al final.
- **Dio su opinión sobre la rama por spec y el unificador**: a favor de la rama, en contra de que un agente escriba en `main` por su cuenta.
  - A favor de la rama: `main` siempre en verde, un intento fallido no ensucia nada, es el estándar y, para la memoria, cada spec se ve como una unidad en el historial.
  - En contra del merge automático: es el paso más delicado, y el agente juzgaría su propio trabajo (agencia excesiva). Propuso que el unificador compruebe una lista objetiva y prepare un informe, y que el merge lo haga la sesión principal cuando el autor diga "integra".
  - Señaló lo que cambiaba: hasta ahora, los commits los hacía solo el autor, y la 0024 decía que ningún agente los hacía. También que no puede haber commits en rojo (el pre-commit pasa los tests) y que la protección de ramas de GitHub no está en el plan gratuito para repositorios privados (lo comprobó en la documentación de GitHub).
  - El autor eligió: el merge con su "integra", commits de Claude en la rama (uno por tarea), sin la línea de coautor, y el push de las ramas `spec/*` sin preguntar.
- **Dio su opinión sobre varios evaluadores**: a favor, con dos matices.
  - Más evaluadores encuentran más fallos, pero también más falsos positivos, y varios agentes del mismo modelo comparten puntos ciegos: que coincidan no demuestra nada. Lo que demuestra un bug es un test que falla.
  - En una tarea pequeña, un especialista sin nada que revisar tiende a inventarse algo. El panel completo rinde en la spec entera.
  - Propuso un panel de cuatro agentes (funcional, arquitectura, seguridad y un verificador escéptico), con los especialistas según el riesgo de la tarea y el panel completo al final, y que un bug solo se corrija si se confirma, primero con un test de regresión en rojo. Desaconsejó las votaciones y los evaluadores "duros" o "blandos".
  - El autor aceptó los roles ("más claro; el falso positivo me preocupa"), dejó a la IA decidir cuándo actúa cada uno para que encaje con el SDD y el TDD, y aceptó que un bug confirmado necesite un test en rojo.
- **Registró las decisiones 0030 y 0031**, que sustituyen en parte a la 0024, y las propagó:
  - creó los agentes `evaluador-arquitectura`, `evaluador-seguridad`, `verificador` y `unificador`;
  - convirtió el `evaluador` en evaluador funcional, añadió al `tester` el modo `REGRESIÓN` y ajustó el `generador` para que solo corrija hallazgos confirmados;
  - reescribió `/implementar`: la rama, el panel por riesgo, la verificación de hallazgos, la regresión, el commit por tarea, el panel final, el unificador y la integración;
  - actualizó la plantilla de la ficha (sección "Evaluación" y veredictos del verificador), `/spec` y su plantilla `tasks.md`, `/coherencia`, `/cierre` y las dos revisiones;
  - actualizó `CLAUDE.md` (regla estable de los commits, automatismos, mapa de carpetas, procedimiento, "Confirmar antes de", convenciones y tablas), el plan, `specs/README.md`, `docs/entorno/git-y-github.md` (sección "Ramas de las specs") y `CONTINUIDAD.md`.
  - Los permisos de Git de `.claude/settings.json` quedan anotados en la tarea 9, para hacerlos con la confirmación del autor.
- **Explicó el riesgo de una sola carpeta `shared/`** para todo: mezclaría los componentes de UI, que usan Pyxel, con utilidades que deben poder usar el dominio y los casos de uso, y Pyxel solo puede aparecer en `presentation/`. Además, una carpeta compartida sin criterio se convierte en un cajón de sastre. Preguntó dónde ponerla y qué meter en ella. El autor eligió:
  - **una `shared/` por capa**: `core/.../shared/`, `application/shared/`, `infrastructure/shared/` y `presentation/shared/`, cada una con las reglas de su capa;
  - **lo genérico**: lo que no sabe quién lo usa (no importa nada del resto de su capa) y recibe por parámetros lo que cambia. Lo específico pasa a `shared/` cuando aparece su segundo uso.
- **Registró la decisión 0032** y la propagó: "Arquitectura" y "Mapa de carpetas" de `CLAUDE.md`, los README de `core/` y `game/`, el plan (tabla de decisiones, estructura, regla de dependencias, criterio de salida de `lint-imports` y el contrato de import-linter de la tarea 5), `/revision-arquitectura`, el `evaluador-arquitectura`, la plantilla de la ficha y `CONTINUIDAD.md`. Añadió dos reglas que el autor no había pedido, para evitar el cajón de sastre: nada de `utils.py` ni `helpers.py`, y las carpetas se crean cuando hay algo que poner.
- **Consultó la documentación oficial de los permisos de Claude Code** antes de escribir las reglas, con un subagente de consulta. Lo que cambió el diseño:
  - prohibir gana a preguntar, y preguntar gana a permitir; y un `*` también abarca los espacios. Por eso la regla que permite `git push origin spec/*` también encajaría con `spec/x:main`, y hacía falta una regla de preguntar para todo push que contenga `main`;
  - las reglas de `Bash` no cubren la herramienta `PowerShell`, así que cada regla se escribió dos veces;
  - `git -C .` delante de `push` esquiva una regla que empiece por `git push`, así que las prohibiciones del push forzado tienen también esa variante;
  - la propia documentación avisa de que estas reglas son frágiles y de que, si hace falta más, lo indicado es un hook `PreToolUse`.
- **Escribió las reglas** (4 de permitir, 29 de preguntar y 24 de prohibir) y añadió, por coherencia con la decisión, `git pull`, `git rebase`, `git clean`, `--mirror`, el `+` en la rama y `core.hooksPath`. Claude Code avisó de que una regla, `git push *:*`, no funcionaba, porque acabar en `:*` es la sintaxis antigua de prefijo, y la IA la cambió por `*:spec/*`.
- **Probó cada tipo de regla** con comandos que no hacen nada aunque se ejecuten (`--dry-run` y una rama inexistente): 12 prohibiciones bloqueadas en Bash y en PowerShell, la subida a una rama `spec/*` sin preguntar y 7 comandos que pidieron permiso. La IA no podía ver si salía el aviso, así que se lo preguntó al autor, que confirmó que salieron los 7.
- Lo documentó en `docs/entorno/git-y-github.md` (reglas, pruebas y límites), `CLAUDE.md`, el plan y `CONTINUIDAD.md`.
- **Explicó qué es un esqueleto andante** (la funcionalidad más pequeña que atraviesa todo el sistema, que no tiene por qué tirarse) y por qué la pantalla de carga es mejor candidata que el sprite de prueba: usa el azar inyectado en el dominio, un JSON validado (seguridad) y los componentes de `presentation/shared/`. Avisó del límite de la decisión 0008: los monstruos del mundo son diseño del juego, así que la criatura se queda en imagen y nombre.
- **Preguntó lo que no estaba claro.** El autor eligió:
  - la pantalla de carga y, después, mover la criatura por una cuadrícula con las teclas. Como son dos funcionalidades, la IA preguntó si iban en una spec o en dos, y el autor eligió **dos**: `001-pantalla-de-carga` y, cuando esté integrada, `002-movimiento-en-cuadricula`;
  - una criatura provisional dibujada por Claude;
  - la elección al azar ya, con un catálogo de una sola criatura;
  - el nombre `pantalla-de-carga`, que describe lo que hace y que citarán los tests, los commits y la rama.
- **Sobre el tamaño de la criatura**, explicó los límites de Pyxel (bancos de imágenes de 256 × 256 y paleta de 16 colores) y el del tamaño de la ventana, y lo dejó como punto de duda de la spec, con la propuesta de 32 × 32 para la criatura por defecto y de 16 a 64 píxeles en el catálogo.
- **Escribió `requirements.md`** en borrador: siete requisitos (mostrar la pantalla, progreso, elegir la criatura, continuar y salir, la criatura camina, catálogo validado y errores sin detalles), dos de ellos de seguridad, y ocho puntos de duda, todos con una propuesta.
- **Registró la decisión 0033**, que sustituye en parte a la 0008 (solo lo que construye la Fase 0), y la propagó: el plan (tarea 10, que pasa a "En curso", criterios de salida y la idea para la fase de diseño), `specs/README.md`, `CLAUDE.md`, `DECISIONES.md` y `CONTINUIDAD.md`.
- **El autor aprobó `requirements.md`**: aceptó las ocho propuestas de los puntos de duda, entre ellas la criatura por defecto de 32 × 32 píxeles. La IA las anotó en la sección "Decisiones" de la spec.
- **Comprobó en la documentación de Pyxel** (la referencia de la API y el fichero de tipos del paquete) lo que usa el diseño: `init` con el título y la tecla de salida, `blt` con el ancho negativo para voltear la imagen, `btnp`, los tres bancos de imágenes de 256 × 256, `load` y el modo sin ventana para los tests de humo. No encontró qué caracteres tiene la fuente integrada.
- **Escribió `design.md`** en borrador:
  - el dominio, mínimo: la criatura (identificador y nombre) y una elección al azar genérica, con la aleatoriedad inyectada;
  - en `application`, la carga por pasos (con el reloj inyectado), los puertos del catálogo, del reloj y del azar, y el caso de uso que elige la criatura;
  - en `infrastructure`, las rutas seguras y la lectura de JSON con límites, en `shared/`, y el catálogo con un parser estricto escrito a mano, sin dependencias nuevas;
  - en `presentation`, las escenas dibujan sobre un puerto `Screen`, para probar lo que se ve sin abrir una ventana, y los componentes genéricos (barra de progreso, paseo de la criatura, texto centrado) van en `presentation/shared/`;
  - la tabla de seguridad (A03, A05, A06, A08, A09 y A10), dos riesgos aceptados y un test por cada uno de los 28 criterios;
  - los textos, sin tildes de momento ("Muy pronto" en lugar de "Próximamente"), hasta comprobar la fuente con la tarea 4.

## Decisiones tomadas

- [0024 — Implementación en bucle: especificador, tester, generador y evaluador](../decisiones/0024-implementacion-en-bucle.md). Aceptada.
- [0025 — Specs en la carpeta `specs/`, una carpeta numerada por spec](../decisiones/0025-carpeta-specs.md). Aceptada. Sustituye en parte a la [0007](../decisiones/0007-plan-por-fases-abiertas.md): solo cambia dónde viven las specs. Desde ahora existe el estado "Sustituida en parte por NNNN".
- [0026 — Paquete compartido `core/` con las reglas del juego](../decisiones/0026-paquete-core-compartido.md). Aceptada. Sustituye en parte a la [0004](../decisiones/0004-clean-architecture.md): la capa `domain` pasa del cliente a `core/`.
- [0027 — Plan de salida de uv: el proyecto también se instala con pip](../decisiones/0027-plan-de-salida-de-uv.md). Aceptada. Mantiene la [0005](../decisiones/0005-uv-monorepo.md) y la completa.
- [0028 — Nombre del juego: interno `yunque` y comercial Realmsmith](../decisiones/0028-nombre-del-juego.md). Aceptada. Concreta los nombres de paquete que la 0026 dejó como provisionales.
- [0029 — Repositorio en GitHub: cuenta `rogermasias`, licencia AGPL-3.0 y SHA-1](../decisiones/0029-repositorio-licencia-e-identidad.md). Aceptada.
- [0030 — Una rama por spec, commits del bucle e integración con el unificador](../decisiones/0030-ramas-por-spec-e-integracion.md). Aceptada. Sustituye en parte a la [0024](../decisiones/0024-implementacion-en-bucle.md): los commits y el cierre de la funcionalidad.
- [0031 — Panel de evaluación: evaluadores especialistas y verificador de hallazgos](../decisiones/0031-panel-de-evaluacion.md). Aceptada. Sustituye en parte a la 0024: el evaluador único.
- [0032 — Código reutilizable en una carpeta `shared/` por capa](../decisiones/0032-carpetas-shared-por-capa.md). Aceptada. Completa la [0004](../decisiones/0004-clean-architecture.md) y la [0026](../decisiones/0026-paquete-core-compartido.md).
- [0033 — Esqueleto andante: pantalla de carga con una criatura y movimiento por la cuadrícula](../decisiones/0033-esqueleto-andante-pantalla-de-carga.md). Aceptada. Sustituye en parte a la [0008](../decisiones/0008-diseno-del-juego-aplazado.md): solo lo que construye la Fase 0.

## Correcciones del autor

- **Un rol más al principio.** La primera propuesta empezaba por los tests. El autor añadió el especificador para que el desarrollo quede concretado antes de que actúe nadie. La IA propuso que fuera el agente principal y que dejara una ficha por tarea.
- **Las specs, separadas y a la vista.** La IA había previsto guardar la ficha dentro de `tasks.md` y mantener las specs dentro de cada fase. El autor rechazó la primera versión de la decisión y pidió una carpeta `specs/` con cada spec bien separada. La IA vio que eso contradecía la 0007, aceptada, y preguntó cómo registrarlo antes de seguir.
- **Una sola identidad para el TFM.** El autor aceptó primero la dirección privada de GitHub y la corrección de los commits anteriores. Mientras la IA lo registraba, decidió seguir con su cuenta y su correo de siempre, porque todo el TFM está registrado con ellos y quiere que el tribunal lo identifique sin dudas. Como la decisión 0029 todavía no estaba cerrada, la IA la ajustó en lugar de crear otra que la sustituyera, y dejó constancia del cambio en su contexto y en sus alternativas. Avisó también de que no hay que activar en GitHub el bloqueo de pushes que exponen el correo.
- **Una portada que venda el juego.** El primer README hablaba sobre todo de la arquitectura y las decisiones. El autor pidió una descripción del proyecto en sí, "vendible, bonita y llamativa". La IA la reescribió solo con lo que ya está decidido (forjar mundos con IA, mundos de la comunidad, juego sin conexión, navegador, ranking y la clave del jugador en su equipo). No adelantó historia, combate ni personajes, porque el diseño del juego tiene su propia fase (decisión 0008).
- **Sin coautor en los commits de la IA.** La IA propuso que los commits del bucle llevaran la línea `Co-Authored-By: Claude`, para distinguir en el historial lo que escribe la IA. El autor prefirió no ponerla. Lo que ha hecho el bucle se ve por la rama `spec/*` y por las fichas de cada tarea.

## Ficheros creados o modificados

- Nuevos:
  - `docs/decisiones/0024-implementacion-en-bucle.md`, `0025-carpeta-specs.md`, `0026-paquete-core-compartido.md`, `0027-plan-de-salida-de-uv.md`, `0028-nombre-del-juego.md` y `0029-repositorio-licencia-e-identidad.md`;
  - `docs/entorno/sin-uv.md` y `docs/entorno/git-y-github.md`;
  - `README.md` y `LICENSE`, en la raíz;
  - `docs/decisiones/0030-ramas-por-spec-e-integracion.md`, `0031-panel-de-evaluacion.md`, `0032-carpetas-shared-por-capa.md` y `0033-esqueleto-andante-pantalla-de-carga.md`;
  - `specs/001-pantalla-de-carga/requirements.md`, aprobado, y `design.md`, en borrador;
  - `.claude/agents/tester.md`, `generador.md` y `evaluador.md`;
  - `.claude/agents/evaluador-arquitectura.md`, `evaluador-seguridad.md`, `verificador.md` y `unificador.md`;
  - `.claude/skills/implementar/plantillas/ficha.md`;
  - `specs/README.md`;
  - `core/README.md`, `game/README.md` y `server/README.md`;
  - esta entrada.
- `docs/decisiones/0004-clean-architecture.md` y `0007-plan-por-fases-abiertas.md`: solo el estado.
- `DECISIONES.md`: la 0004, la 0007, de la 0024 a la 0029 y la leyenda de estados.
- Nombre de los paquetes (`tfm_rpg` → `yunque`): `CLAUDE.md`, los README de `core/`, `game/` y `server/`, `docs/entorno/sin-uv.md`, la plantilla de la ficha, `/coherencia` y el plan.
- `CLAUDE.md`:
  - "Reglas estables" (modo plan);
  - "Automatismos" y "Matriz de propagación";
  - "Mapa de carpetas", "Stack", "Arquitectura", "Comandos" y la regla de dependencias de "Seguridad";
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
- `.claude/settings.json`: los permisos de Git del bucle (decisión 0030).
- `CONTINUIDAD.md` y `docs/bitacora-ia/README.md`.

## Aprendizajes y prompts útiles

- **Mira lo que permite la herramienta antes de diseñar.** "Una skill con Sonnet" no existe tal cual: el modelo solo se fija en un subagente. Comprobarlo en la documentación evitó un diseño que no habría funcionado.
- **El contexto limpio es una ventaja para revisar.** Un subagente que no ha visto el razonamiento del generador no hereda sus suposiciones. Por eso el tester y el evaluador reciben solo la ficha y el diff.
- **Lo que se puede comprobar no se pide, se comprueba.** La regla de no tocar los tests se controla en el diff de cada vuelta, y el especificador deshace el cambio.
- **Cuando el autor añade algo a mitad de turno, hay que parar y preguntar.** Las dos peticiones nuevas (el especificador y la carpeta `specs/`) cambiaban decisiones del diseño y una decisión aceptada.
- **Lo que no se puede deshacer, se decide antes del primer push**: el algoritmo de hash, la licencia y la historia de los commits. Después, cambiarlos es caro o imposible.
- **Un nombre se elige antes de que el código lo use.** Separar el nombre interno del comercial permite cambiar el segundo cuando haga falta, por una marca o por el diseño, sin tocar el código.
- **Una herramienta cómoda pero no estándar se acepta si la salida está probada, no solo escrita.** Un documento de pasos se queda desfasado sin que nadie lo note; un job del CI que los ejecuta, no.
- **Un agente no debe poder dar por bueno su propio trabajo y publicarlo.** El paso que cambia la versión buena del proyecto lo decide una persona, con un informe objetivo delante. El control se pone también en los permisos, para que no dependa de que la IA se acuerde.
- **Más revisores no es más verdad.** Varios agentes del mismo modelo comparten puntos ciegos, y un agente al que se le pide buscar fallos tiende a encontrarlos. Lo que separa un bug real de un falso positivo es una prueba: un test que falla.
- **Una regla de seguridad que no se ha probado no es una regla.** Una de las 57 estaba mal escrita y no habría hecho nada; solo se vio al escribirla y probarla. Las pruebas, con comandos inofensivos aunque la regla falle, no ponen nada en riesgo.
- **Si la IA no puede ver el resultado, lo pregunta.** Que un comando se ejecute no dice si antes salió el aviso: eso solo lo sabe el autor.
- **"Compartido" tiene que respetar las capas.** Una sola carpeta para todo lo reutilizable choca con la regla de que Pyxel solo vive en la presentación. Una `shared/` en cada capa da lo mismo al autor sin romper la arquitectura, y un criterio objetivo ("no importa nada del resto de su capa") lo puede comprobar una herramienta.
- **Lo que la documentación no dice, no se supone.** La de Pyxel no dice si su fuente tiene tildes. El diseño lo deja escrito como duda, con una salida que funciona en los dos casos, en lugar de dar por hecho que sí.
- **Separar pronto lo que comparten el cliente y el servidor sale barato.** Hoy cuesta una carpeta y un README; hacerlo con código escrito obligaría a mover módulos y tests, y a rehacer los contratos de capas.

## Siguiente paso

- Tarea 4: instalar uv, con la confirmación del autor, y crear el workspace con los paquetes `core` y `game`, con un `pyproject.toml` estándar y `requirements-lock.txt`. Probar a mano los pasos de `docs/entorno/sin-uv.md`.
- Spec `001-pantalla-de-carga`: el autor revisa y aprueba `design.md`, con sus riesgos aceptados (se registran con `/decision`); después, `tasks.md`.
- Probar el bucle por primera vez con esa spec, cuando estén hechas las tareas 4 y 5. Será también la primera rama, `spec/001-pantalla-de-carga`, el primer panel de evaluación y la primera medida de cuántos agentes actúan por tarea.
- Mientras tanto, seguir con la tarea 2 (visión y requisitos transversales) o la tarea 7 (arquitectura).
