# CLAUDE.md

Guía para Claude Code en este repositorio.
Proyecto: **TFM del Máster de Desarrollo con IA (BIG School)**: videojuego **RPG por turnos en pixel art** con Python + Pyxel, y backend FastAPI en fases futuras. Nombre comercial: **Realmsmith**; nombre interno: **`yunque`** (decisión 0028).

Este fichero tiene las **reglas estables** y se carga siempre, también después de que la conversación se resuma. El **estado** del proyecto está en [CONTINUIDAD.md](CONTINUIDAD.md), y las **decisiones** en [DECISIONES.md](DECISIONES.md).

## Al empezar cada sesión (obligatorio)

1. Un hook (`.claude/settings.json`, decisiones 0018 y 0021) muestra el **usuario de Git** y carga **[CONTINUIDAD.md](CONTINUIDAD.md)** al empezar, al retomar y después de cada resumen automático. Si no los ves en el contexto, léelos tú (`git config user.name`).
2. Ejecuta `/estado` y lee el resumen de decisiones [DECISIONES.md](DECISIONES.md).
3. Resume al autor en dos o tres líneas dónde estamos y **confirma con él el siguiente paso** antes de empezar.

## Reglas estables

- **Modo plan:** aunque esté activo, edita directamente los `.md` de documentación (`plan/`, `specs/`, `docs/`, `CLAUDE.md`, `CONTINUIDAD.md`, `DECISIONES.md`, `.claude/skills/`, `.claude/agents/`). El autor aprueba cada fichero en la ventana de permisos. **No llames a ExitPlanMode**: el autor lo rechaza siempre. Usa AskUserQuestion solo para dudas reales.
- **Sin visto bueno explícito del autor, no se hace:** código de producto, `git init`, instalaciones, acciones fuera de esta carpeta ni commits (ver "Confirmar antes de"). La única excepción son los commits del bucle de `/implementar`, solo en la rama de la spec; a `main` solo se integra cuando el autor dice "integra" (decisión 0030).
- El **diseño del juego** (historia, combate, personajes, qué contiene un mundo…) **no se toca** hasta que el autor abra su fase (decisión 0008). Si surge una idea, se anota y se sigue.
- **Ideas para fases futuras:** se registran como decisión, con sus controles de seguridad, pero **no se implementan** ni cambian el alcance de la fase actual.
- **Specs pequeñas** (decisión 0036): cada spec hace una sola cosa, que se cuenta en una frase, se prueba a mano y se integra por sí sola. Si la petición trae varias, propón dividirla antes de escribir.
- **Ante una petición ambigua, pregunta primero**, con opciones y una recomendación. No supongas.
- No uses comandos ni herramientas que aún no existan. `CONTINUIDAD.md` indica qué está creado e instalado.
- Alinéate con **cómo lo enseña el máster** (SDD estilo Kiro, numeración OWASP del curso…) antes de proponer un formato propio. Es una referencia de trabajo, **no una justificación**: desde el 2026-12-24, ningún registro (decisiones, `DECISIONES.md`, bitácora, plan, tareas, specs ni `CONTINUIDAD.md`) cita el máster como motivo ni enlaza su material. Cada decisión se justifica por sí misma. Lo escrito antes no se toca. Las rutas al material están en la memoria del asistente.
- **Coste mínimo, pero realista:** es un TFM y no hay presupuesto para servicios de pago. Ante cualquier servicio externo, di el coste mensual y prioriza las opciones gratuitas o muy baratas que sigan siendo realistas. Evita los planes gratuitos que se duermen, caducan o pueden desaparecer sin aviso.
- **Autoría en todos los registros** (decisión 0021): la bitácora, las decisiones, el historial de sesiones, las tareas y las specs indican el usuario de Git que pidió, decidió, hizo o aprobó cada cosa. Solo el nombre de usuario, nunca el email. Ver "Convenciones".

## Automatismos: lo que haces sin que te lo pidan

| Cuándo | Qué haces |
|---|---|
| Empieza la sesión | Ver "Al empezar cada sesión" |
| Se toma, confirma, cambia o descarta una decisión | `/decision`, que incluye la propagación (matriz de abajo), la bitácora y `/coherencia` |
| Se cierra un **bloque de trabajo**: una o varias decisiones, una tarea, una spec aprobada o un cambio de método | Actualiza `tareas.md`, añade el bloque a la bitácora del día (`/bitacora`) y actualiza "Dónde estamos" en `CONTINUIDAD.md` |
| Se añade una tecnología o una dependencia | Stack de este fichero **y la norma de seguridad que la acompaña**. Es una decisión, y si es una instalación, se confirma antes |
| Se crea o cambia una skill o un agente | Tablas de skills y de agentes de este fichero, las del README de la fase, el índice `.claude/skills/README.md` y el recuento de `CONTINUIDAD.md` |
| El autor expresa una preferencia permanente | "Reglas estables" de este fichero y "Cómo trabaja el autor" de `CONTINUIDAD.md` |
| Termina cualquier cambio de documentación | `/coherencia` y corrige lo que salga |
| Termina una spec en bucle (fases con código) | Quality gate, panel final, `unificador` e informe al autor. El merge a `main`, solo cuando diga "integra" (decisiones 0030 y 0031) |
| Se va a cerrar una fase | `/revision-arquitectura` y `/revision-seguridad` sobre el proyecto entero |
| El autor dice que lo deja ("cerramos", "hasta mañana", "la sesión se va a cerrar"…) | `/cierre` |

## Matriz de propagación

Cuando cambia algo, se actualizan **todos** los ficheros de su fila. `/coherencia` lo comprueba.

| Cambio | Ficheros que se actualizan |
|---|---|
| Decisión nueva o cambio de estado | `docs/decisiones/NNNN-….md`, `DECISIONES.md` (fila y pendientes), README de la fase ("Decisiones tomadas" y "Decisiones relacionadas"), "Dónde estamos" de `CONTINUIDAD.md` y la bitácora del día |
| … de una fase futura | Además: el roadmap de `plan/README.md` y "Ideas ya decididas para fases futuras" de `CONTINUIDAD.md` |
| … de tecnología | Además: el Stack de este fichero y, si añade trabajo, `tareas.md` |
| … de seguridad | Además: las reglas de seguridad de este fichero, la tabla OWASP de `/revision-seguridad` y, si cambia qué norma aplicar, `/spec` |
| … de arquitectura o de carpetas | Además: "Arquitectura" y "Mapa de carpetas" de este fichero y `docs/arquitectura/` (cuando exista) |
| … de proceso | Además: "Procedimiento de trabajo" y "Automatismos" de este fichero y las skills afectadas |
| Estado de una tarea | `tareas.md` (tabla y detalle) y "Dónde estamos" de `CONTINUIDAD.md` |
| Spec nueva o cambio de estado | `specs/README.md`, la fila "Spec NNN" del `tareas.md` de la fase y "Dónde estamos" de `CONTINUIDAD.md` |
| Skill o agente nuevo o modificado | Las tablas de skills y de agentes de este fichero, las del README de la fase, el índice `.claude/skills/README.md` y el recuento de `CONTINUIDAD.md` |
| Nombre canónico de una norma o un término | Todos los `.md`, salvo decisiones aceptadas anteriores y entradas antiguas de la bitácora |
| Preferencia del autor | "Reglas estables" (si es permanente), `CONTINUIDAD.md` y la memoria del asistente |

## Mapa de carpetas

| Carpeta | Contenido | Estado |
|---|---|---|
| `README.md` y `LICENSE` | La portada del repositorio (qué es Realmsmith y qué ofrecerá, la hoja de ruta, cómo se construye, cómo instalarlo y la licencia) y el texto oficial de la AGPL-3.0, sin cambios (decisión 0029) | Existe |
| `CONTINUIDAD.md` | **Estado y punto de continuidad entre sesiones** (lo carga el hook; se actualiza por bloques y con `/cierre`) | Existe |
| `DECISIONES.md` | **Resumen de todas las decisiones** (qué y por qué) | Existe |
| `plan/` | Qué y cuándo: fases y tareas | Existe |
| `specs/` | Specs SDD: una carpeta numerada por spec (`specs/NNN-<funcionalidad>/`), con las fichas de sus tareas, y el índice con el estado de cada una (`README.md`; decisión 0025) | Existe. La 001, `pantalla-de-carga`, integrada en `main` (decisión 0033); la 002, `textos-multiidioma`, también integrada; la 003, `inicio-de-sesion`, también integrada; la 004, `toolbar`, aprobada (decisión 0040) |
| `docs/decisiones/` | Detalle de cada decisión (formato ADR) | Existe |
| `docs/bitacora-ia/` | Bitácora de trabajo con IA, una entrada por día | Existe |
| `docs/entorno/` | Cómo instalar y ejecutar el proyecto también sin uv (`sin-uv.md`, decisión 0027), y el repositorio de GitHub, la identidad de los commits y las ramas de las specs (`git-y-github.md`, decisiones 0029 y 0030) | Existe |
| `docs/` (resto) | `arquitectura/` y `seguridad/` | Se crean bajo demanda |
| `.claude/skills/` | Skills del proyecto (gestión y desarrollo) con sus plantillas, y un índice de una línea por skill y por agente (`README.md`) | Existe |
| `.claude/agents/` | Subagentes del bucle de implementación: `tester`, `generador`, el panel de evaluación (`evaluador`, `evaluador-arquitectura`, `evaluador-seguridad` y `verificador`) y el `unificador` (decisiones 0024, 0030 y 0031) | Existe |
| `.claude/settings.json` | Hook `SessionStart` que muestra el usuario de Git y carga `CONTINUIDAD.md` (decisiones 0018 y 0021). Permisos de Git del bucle (decisión 0030): el push de las ramas `spec/*` no pregunta; el merge, el push a `main`, el borrado de ramas y `git reset --hard` preguntan siempre; el push forzado y `--no-verify`, prohibidos. Detalle y pruebas, en `docs/entorno/git-y-github.md`. Los permisos de calidad llegan con la tarea 5 | Existe |
| `.git/`, `.gitignore` y `.gitattributes` | Repositorio Git local, rama `main`, con commits. Remoto `origin`: el repositorio privado `yunque` de la cuenta `rogermasias` en GitHub, por SSH (decisión 0029; tarea 6). Cada spec se implementa en su rama, `spec/NNN-<funcionalidad>`, y solo hay una abierta a la vez (decisión 0030) | Existe |
| `core/` | Reglas del juego (la capa `domain`), compartidas por `game/` y `server/`: Python puro, sin dependencias (decisión 0026). Lo común a varios módulos, en `shared/` (decisión 0032) | Paquete `yunque_core`, con `Creature`, `PixelSprite` y `shared/` (spec 001), y `EmailAddress` y `User` (spec 003) |
| `game/` | Cliente Pyxel: `src/yunque/`, los recursos, dentro del paquete, en `src/yunque/assets/` (decisión 0037), y `tests/`. Depende de `core/`. Cada capa tiene su `shared/` para lo reutilizable, como los componentes de UI en `presentation/shared/` (decisión 0032) | Paquete `yunque`, con la pantalla de carga (spec 001), los textos en dos idiomas (spec 002) y el inicio de sesión (spec 003) |
| `server/` | Backend FastAPI: API REST pública (decisión 0019), con su contrato `openapi.json` versionado (decisión 0022), y repositorio de mundos (PostgreSQL). Depende de `core/` | Solo el README; fase futura |

## Stack

Python 3.12 · Pyxel · uv (workspace, con plan de salida a `venv` + `pip`: decisión 0027) · pytest + pytest-cov · ruff · mypy strict · import-linter · bandit · pip-audit · pre-commit + detect-secrets · GitHub Actions. Con la spec 003 se añade `argon2-cffi`, para proteger las contraseñas (decisión 0038).

Más adelante:
- FastAPI, con una API REST pública y versionada (decisión 0019) y su contrato OpenAPI, generado desde el código (decisión 0022). Seguridad con **OWASP API Security Top 10 2023**;
- SQLite en local, con los mundos descargados, y PostgreSQL como repositorio remoto de mundos (decisión 0017);
- Genkit, para generar contenido con la IA del propio jugador (BYOK) u Ollama en local (decisiones 0015 y 0016). Seguridad con **OWASP GenAI LLM Top 10 2026**;
- Docker y Sentry;
- Railway para alojar juntos la API y PostgreSQL, con un VPS en la UE como plan B (decisión 0023). Despliegue solo para la demo y la defensa, con límite de gasto.

## Arquitectura (Clean Architecture)

Tres paquetes en el workspace de uv (decisión 0026): `core/` (las reglas del juego), `game/` (el cliente) y `server/` (el backend, fase futura). Capas, de dentro hacia fuera:

- **`domain`, en `core/src/yunque_core/`:** entidades, value objects y reglas del juego, compartidas por el juego y el servidor. Python puro: **sin dependencias externas, sin Pyxel, sin E/S y sin usar directamente `datetime.now()` ni `random`**. El reloj y la aleatoriedad se inyectan, con semilla, para que el combate sea reproducible y testeable.
- **El cliente, en `game/src/yunque/`:**
  - `application/`: casos de uso y **puertos** (`typing.Protocol`). Solo depende de `core`.
  - `infrastructure/`: adaptadores que implementan los puertos (guardado, configuración, HTTP y, más adelante, la BD local SQLite, la sesión con la API del servidor y la generación con IA mediante Genkit). El método de conexión con el servidor es un adaptador intercambiable (decisión 0019).
  - `presentation/`: Pyxel (escenas, input, render). Convierte el input en llamadas a casos de uso y el estado en dibujo. Sin reglas de juego.
  - `main.py`: composition root, el único sitio que crea y conecta los adaptadores.
- **El servidor, en `server/`** (fase futura): el backend FastAPI, con sus propias capas, que también depende de `core`.

**Regla de dependencias:**
- las dependencias apuntan siempre hacia dentro;
- `core` no importa nada de `game` ni de `server`;
- `game` y `server` no se importan entre sí: se hablan solo por la API REST;
- `pyxel` solo se importa en `presentation/` y en `main.py`, y el servidor nunca lo instala;
- dentro de cada capa, `shared/` no importa nada del resto de su capa.

Se verificará con `import-linter`.

**Código reutilizable (decisión 0032):** cada capa tiene su carpeta `shared/`, que cumple las reglas de su capa:
- `core/src/yunque_core/shared/`: lo común a varios módulos del dominio;
- `application/shared/`: lo común a varios casos de uso;
- `infrastructure/shared/`: utilidades comunes de los adaptadores, como las rutas seguras o el JSON validado;
- `presentation/shared/`: los componentes de UI, con Pyxel (botón, panel, menú, caja de texto…).

Va a `shared/` lo **genérico**: lo que no sabe quién lo usa y recibe por parámetros lo que cambia. Lo específico pasa allí cuando aparece su segundo uso. Los módulos se llaman por lo que hacen, nunca `utils.py`, `helpers.py` ni `common.py`, y las carpetas se crean cuando hay algo que poner.

Principios: SOLID, DRY, KISS, YAGNI. Composición antes que herencia. Sin singletons ni estado global fuera de `presentation/`.

## Procedimiento de trabajo

1. **Arranque**: ver "Al empezar cada sesión".
2. **Todo sale del plan**: cada trabajo corresponde a una tarea de la fase actual. Si aparece algo nuevo, primero se añade a `tareas.md` (o se crea su spec) y después se hace.
3. **SDD spec-anchored, en el formato del máster (estilo Kiro): sin spec no hay código de producto.**
   - `/spec`, en modo plan y con Opus en High (decisión 0041), crea `specs/NNN-<funcionalidad>/` (decisión 0025) con tres ficheros, en este orden y con la aprobación del autor en cada paso:
     - `requirements.md`: actores, glosario, puntos de duda y criterios **EARS** ("CUANDO…, EL Sistema DEBERÁ…");
     - `design.md`;
     - `tasks.md`.
   - Cada spec tiene su fila y su estado en `specs/README.md`: `Borrador`, `Aprobada`, `En curso`, `Implementada`, `Aplazada` o `Descartada`.
   - La spec aprobada se sube a `main` con un commit del autor.
   - Después, fuera del modo plan, `/implementar` (paso 4).
   - La spec acompaña al código toda su vida: si cambia el comportamiento, **primero se actualiza la spec**.
   - Las tareas de infraestructura de la Fase 0 sin lógica no necesitan spec; se citan por su número de tarea. Si tienen lógica, como el esqueleto andante, llevan una spec pequeña para usar el bucle (decisión 0024).
4. **TDD con IA, ligado al SDD (decisión 0020)**: el mismo peso que la spec.
   - Ciclo rojo → verde → refactor: el test se escribe antes que el código y se ve fallar por el motivo correcto; después, el código mínimo; después, el refactor con los tests en verde. También en el código sin spec.
   - **En bucle (decisión 0024)**, dirigido por `/implementar`. Por cada tarea:
     - el agente principal hace de **especificador** y escribe la ficha de la tarea (`fichas/tarea-NN.md`);
     - el `tester` (Sonnet) escribe los tests en rojo, el `generador` (Sonnet) escribe el código mínimo y refactoriza, y el `tester` verifica;
     - el **panel de evaluación** revisa (decisión 0031): el `evaluador` funcional (Opus) siempre, y el `evaluador-arquitectura` (Sonnet) y el `evaluador-seguridad` (Opus) cuando la ficha los activa por el riesgo de la tarea;
     - el `verificador` (Opus) intenta refutar cada hallazgo. Solo los confirmados vuelven al generador y, si se pueden demostrar con un test, primero el `tester` escribe un test de regresión en rojo. Los plausibles y los descartados se anotan y no gastan vueltas;
     - los revisores solo revisan el último cambio, pero pytest y el quality gate se ejecutan enteros;
     - como máximo, tres vueltas de corrección por tarea; después, decide el autor.
   - **En su rama (decisión 0030)**: cada spec se implementa en `spec/NNN-<funcionalidad>`, y solo hay una abierta a la vez.
     - Claude hace un commit por tarea validada, solo en esa rama y sin la línea `Co-Authored-By`, y la sube a GitHub. Nunca `--no-verify` ni `--force`.
     - Al terminar la spec, el panel completo la revisa entera y el `unificador` comprueba la lista de integración.
     - El merge a `main` (`--no-ff`) solo se hace cuando el autor dice **"integra"**, y el push de `main`, solo si lo pide.
   - Cada criterio EARS tiene al menos un test, que lo cita en su docstring (`<funcionalidad> R<n>.<m>`).
   - Pirámide de tests: unitarios en `domain` y `application`, con *fakes* de los puertos; integración en `infrastructure`; pocos E2E; tests negativos de seguridad.
   - **Nunca se modifica, borra, salta ni debilita un test para que pase.** Si el test está mal, primero se corrige la spec, con el autor.
5. **Quality gate** antes de dar algo por hecho (ver Comandos). Sin quality gate en verde no hay "Hecho".
6. **Revisiones**: al terminar una spec, el panel final del bucle la revisa entera con las listas de arquitectura y de seguridad (decisión 0031). `/revision-arquitectura` y `/revision-seguridad` revisan el proyecto entero siempre antes de cerrar una fase, o cuando lo pida el autor.
7. **Documentación al día, por bloques**: decisiones con `/decision`, bitácora por bloques y `/coherencia` (ver "Automatismos" y "Matriz de propagación").
8. **Cierre de sesión**: `/cierre`. Remata `tareas.md`, las specs, las decisiones, la bitácora y `CONTINUIDAD.md`, y termina con `/coherencia`.
9. **Fases**: solo el autor decide abrir o cerrar una fase (`/fase`). No se salta de fase ni se adelanta trabajo de fases futuras.

### Confirmar antes de

- Instalar software o añadir dependencias nuevas.
- Crear repositorios remotos, hacer `push` o cualquier acción fuera de esta carpeta. Excepción: el push de las ramas `spec/*` del bucle no pregunta (decisión 0030). El push forzado nunca se hace.
- Hacer commits (solo cuando el autor lo pida). Excepción: los commits del bucle en la rama de la spec (decisión 0030).
- Integrar una rama en `main`: solo cuando el autor diga "integra" (decisión 0030).
- Borrar una rama.
- Borrar ficheros o ir en contra de una decisión `Aceptada`.
- Cambiar la configuración de Claude Code (`.claude/settings.json`: hooks, permisos).

## Registro de decisiones (`docs/decisiones/`)

Es un registro **vivo** de las decisiones importantes del proyecto, en formato ADR. **[DECISIONES.md](DECISIONES.md)**, en la raíz, contiene el **resumen de cada decisión** (qué y por qué), agrupado por tipo: léelo antes de abrir los ficheros individuales de `docs/decisiones/`.

- **Qué se registra**: cualquier decisión de tecnología o dependencias, arquitectura o estructura, alcance del TFM o del juego, procedimiento de trabajo, seguridad (incluidos los riesgos aceptados), o cualquier cosa difícil de revertir.
- **Cuándo**: en la misma sesión en que se toma, **sin esperar a que el autor lo pida**, con `/decision`.
- **Estados**:
  - `Aceptada`: la ha tomado o confirmado el autor.
  - `Propuesta`: la propone la IA y espera la confirmación del autor. Mientras está así, se puede ampliar.
  - `Rechazada`: también se registra, porque el porqué de no hacer algo también sirve.
  - `Sustituida por NNNN`, o `Sustituida en parte por NNNN` si la nueva solo cambia una parte y el resto sigue vigente.
- **Nunca se reescribe** una decisión aceptada. Si cambia, se crea una nueva que la sustituye. Solo se admite cambiar el nombre de una norma o un término, si el autor lo aprueba.
- **Antes de proponer** algo, consulta el índice: no contradigas decisiones aceptadas sin decirlo.

## Convenciones

- **Idioma**: código, identificadores y docstrings en inglés. Plan, docs, decisiones y bitácora en español.
- Type hints en todo el código; `mypy --strict` sin errores. Nombres descriptivos y funciones pequeñas.
- Value objects inmutables (`@dataclass(frozen=True)`).
- **Commits**: Conventional Commits (`feat:`, `fix:`, `test:`, `refactor:`, `docs:`, `chore:`) con la descripción en español y, en el cuerpo, `Refs: <funcionalidad> R<n>.<m>` o el número de tarea.
- **Referencias SDD**: `<funcionalidad> R<n>.<m>` es el requisito n, criterio m, de la spec de esa funcionalidad. Los requisitos transversales se citan como `global R<n>.<m>`. Ver [plan/README.md](plan/README.md).
- **Nombres del juego (decisión 0028)**: el nombre interno, `yunque`, va en los paquetes (`yunque`, `yunque_core` y `yunque_server`) y no cambia nunca. El comercial, **Realmsmith**, solo aparece en los textos que ve el jugador y, en el código, en una sola constante de `presentation/`; nunca en nombres de paquetes, módulos ni identificadores.
- **Nombres canónicos**: "OWASP Top 10 2025", "OWASP API Security Top 10 2023" y "OWASP GenAI LLM Top 10 2026" (con la numeración del máster).
- **Autoría (decisión 0021)**: el usuario es el de `git config user.name` (hoy, `rogermasias`), y lo muestra el hook al empezar. Se registra:
  - en la bitácora: "Usuarios" en la cabecera, "pedido por" en cada bloque y la columna del índice;
  - en las decisiones: la fila "Usuario";
  - en el historial de sesiones de `CONTINUIDAD.md` y en `tareas.md`: la columna "Usuario";
  - en las specs: "Aprobado por" en cada fichero.

  Nunca se registra el email.
- **Commits (decisión 0029)**: se firman con el correo de la cuenta de GitHub del autor (`rogermasias`), el de la configuración global de Git. No se cambia ni se reescribe la historia. Ver `docs/entorno/git-y-github.md`.
- **Commits del bucle (decisión 0030)**: los hace Claude, uno por tarea validada, solo en la rama `spec/NNN-<funcionalidad>` y nunca en `main`. Ningún commit lleva la línea `Co-Authored-By`.
- **Licencia (decisión 0029)**: el código, con AGPL-3.0; los recursos del juego y el nombre Realmsmith, con todos los derechos reservados. Cada dependencia o recurso de terceros nuevo debe tener una licencia compatible.

## Seguridad (SSDLC)

La seguridad se trabaja en todo el ciclo de vida, no al final (*shift-left*):

| Etapa | Qué se hace |
|---|---|
| Requisitos | Requisitos de `Tipo: Seguridad` en `requirements.md` siempre que intervengan datos, ficheros, red o usuarios |
| Diseño | Sección "Seguridad (SSDLC)" en `design.md`: activos, amenazas (OWASP), controles y riesgos aceptados |
| Implementación | Las reglas de codificación segura de abajo y tests negativos |
| Verificación | pre-commit (detect-secrets), bandit, pip-audit y `/revision-seguridad` |
| Despliegue y operación | CI en cada cambio; en fases futuras, Docker, Sentry y monitorización |

Reglas de codificación segura:

- Ningún secreto en el repositorio: las variables van en `.env` (ignorado) y se documentan en `.env.example`.
- Nunca `pickle`, `eval`, `exec` ni `yaml.load` inseguro para cargar datos. Partidas y configuración en JSON validado contra un esquema.
- Toda entrada externa (ficheros de guardado, configuración, red) se valida. Las rutas de fichero se protegen contra path traversal.
- Dependencias fijadas en `uv.lock`, exportadas con sus hashes a `requirements-lock.txt` (decisión 0027) y auditadas con `pip-audit`.
- Errores: mensaje genérico para el jugador; el detalle, solo en logs y sin datos sensibles.
- El cliente nunca es de confianza: cuando exista el backend, el servidor valida (antitrampas).
- Bases de datos: solo consultas parametrizadas. El cliente nunca accede a la BD remota ni conoce sus credenciales: todo pasa por la API. Lo que se descarga se vuelve a validar en el cliente (decisión 0017).
- API del servidor (decisiones 0019 y 0022):
  - cada endpoint cumple OWASP API Security Top 10 2023 y pasa el checklist por endpoint del máster;
  - todo exige cuenta, con las mismas reglas para nuestro juego y para las aplicaciones de terceros;
  - la autorización se decide en el servidor, solo con la identidad (usuario, roles y ámbitos);
  - el método de conexión va detrás de una abstracción, para poder cambiarlo;
  - los tokens del jugador se guardan en el almacén de credenciales del sistema operativo;
  - el contrato OpenAPI se diseña primero en la spec, después se genera desde el código y se versiona en `server/openapi.json`, y un test comprueba que coincide. `/docs`, `/redoc` y `/openapi.json` solo existen en desarrollo, y la documentación pública no sustituye a la autorización (decisión 0022).
- Despliegue (decisión 0023):
  - la base de datos solo es accesible desde la red privada del proveedor, nunca de forma pública;
  - los secretos van en las variables del servicio y en los secretos de GitHub, nunca en el repositorio ni en la imagen Docker;
  - solo HTTPS y modo debug apagado;
  - `pip-audit` en verde antes de desplegar;
  - límite de gasto y alertas en el proveedor.
- Capturas de Pyxel (decisión 0039): una escena que muestre datos sensibles se declara privada, para que sus atajos no guarden imágenes en el escritorio.
- Contraseñas (decisión 0038): solo se guarda su hash, con Argon2id, una sal por cuenta y, como mínimo, los parámetros de OWASP. Ni la contraseña, ni el hash, ni el correo van a logs, errores o `repr`. El mismo mensaje y el mismo trabajo si falla el correo o la contraseña, y una espera después de varios fallos. Las de desarrollo, en `.env`, nunca en el código. Referencia: A04 y A07 de OWASP Top 10 2025.
- La clave de IA del jugador (BYOK) solo se guarda en el almacén de credenciales del sistema operativo. Nunca va a ficheros, logs, prompts ni a nuestro servidor. Todo lo que genera la IA se valida contra el esquema y las reglas del dominio. Los tests y el CI no llaman a ninguna IA real (decisión 0016).
- Referencias: OWASP Top 10 2025; con el backend, OWASP API Security Top 10 2023; con la generación con IA, **OWASP GenAI LLM Top 10 2026** (numeración del máster). Ver `/revision-seguridad`.

## Comandos

> Con uv en el `PATH` (tareas 4 y 5 de la Fase 0, hechas). `python -m yunque` abre la pantalla de carga (spec 001) y el inicio de sesión (spec 003), cuya cuenta sale del `.env` (ver `README.md`).

```bash
uv sync                                    # instalar dependencias
uv run --env-file .env --package yunque python -m yunque   # ejecutar el juego
uv run pytest --cov                        # tests y cobertura (≥ 80 % de líneas y ramas; 100 % en el dominio, core/)
uv run ruff check . && uv run ruff format --check .
uv run mypy
uv run lint-imports                        # contratos de capas
uv run bandit -r core/src game/src && uv run pip-audit --skip-editable
uv run coverage report --include=core/src/* --fail-under=100   # después de pytest --cov
uv run pre-commit run --all-files          # quality gate local: lint, tipos, capas, secretos y tests unitarios
```

Sin uv, con `venv` y `pip`: ver [docs/entorno/sin-uv.md](docs/entorno/sin-uv.md) (decisión 0027).

## Skills del proyecto

| Skill | Para qué |
|---|---|
| `/estado` | Resumen del plan: qué está hecho, qué está en curso, qué sigue y qué bloquea |
| `/fase` | Abrir, actualizar o cerrar una fase (solo a petición del autor) |
| `/spec` | Crear o actualizar la spec SDD de una funcionalidad en `specs/NNN-<funcionalidad>/`: `requirements.md` (EARS), `design.md` y `tasks.md`, y su fila en `specs/README.md`. Con Opus en High (decisión 0041) |
| `/implementar` | Implementar una spec en bucle y en su rama (decisiones 0024, 0030 y 0031): ficha de cada tarea → tester, generador y panel de evaluación → commit en la rama → panel final y unificador → merge a `main` cuando el autor dice "integra" |
| `/revision-arquitectura` | Revisión de Clean Architecture y SOLID |
| `/revision-seguridad` | Revisión OWASP (Top 10 2025, API 2023 y GenAI LLM 2026) con bandit, pip-audit y detect-secrets |
| `/decision` | Registrar una decisión en `docs/decisiones/` y propagarla según la matriz |
| `/bitacora` | Registrar en la bitácora, por bloques, el trabajo con IA (material para la memoria del TFM) |
| `/coherencia` | Comprobar que la documentación es coherente y está al día (enlaces, rangos, estados, skills y agentes, specs, nombres, sesión del día) |
| `/cierre` | Cerrar la sesión: plan, decisiones, bitácora, `CONTINUIDAD.md` y `/coherencia` |

## Agentes del proyecto

Subagentes de `.claude/agents/` (decisiones 0024, 0030 y 0031). Solo los lanza `/implementar`, empiezan con el contexto limpio y solo revisan el último cambio. Ninguno hace commits.

| Agente | Modelo | Para qué |
|---|---|---|
| `tester` | Sonnet | Escribir los tests en rojo de la ficha, verificar el cambio del generador (suite entera, casos límite y casos negativos) y convertir cada bug confirmado en un test de regresión en rojo |
| `generador` | Sonnet | Crear la interfaz, escribir el código mínimo hasta el verde, refactorizar y corregir solo los hallazgos confirmados. Nunca toca los tests |
| `evaluador` | Opus | Evaluación funcional, en todas las vueltas: criterios, lógica, casos límite, errores y calidad de los tests y del código. Solo lee |
| `evaluador-arquitectura` | Sonnet | Capas, regla de dependencias, puertos, SOLID y `lint-imports`, si la ficha lo activa y en el panel final. Solo lee |
| `evaluador-seguridad` | Opus | OWASP, codificación segura, controles de `design.md` y bandit, si la ficha lo activa y en el panel final. Solo lee |
| `verificador` | Opus | Intentar refutar cada hallazgo y darlo por confirmado, plausible o descartado, siempre con evidencia. Solo lee |
| `unificador` | Sonnet | Al terminar la spec, comprobar la lista de integración de su rama y preparar el informe y el mensaje del merge. No une nada. Solo lee |

## Entorno

Windows 11 · PowerShell y Git Bash · Python 3.12 (`py -3.12`; también está instalado el 3.15, que no se usa).
La carpeta está en Synology Drive: no versionar ni sincronizar `.venv` ni las cachés.
