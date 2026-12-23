# Continuidad del proyecto

> **Punto de entrada para retomar el trabajo en una sesión nueva.**
> El hook `SessionStart` (`.claude/settings.json`) lo carga solo al empezar, al retomar y después de cada resumen automático.
> Se actualiza al cerrar cada bloque de trabajo y, al final de la sesión, con `/cierre` (decisión 0018).
> **Última actualización:** 2026-12-23 (sesión 3).

## Cómo retomar (instrucciones para Claude)

1. `CLAUDE.md` ya está cargado, y este fichero también, gracias al hook. Si no lo ves entero en el contexto, léelo.
2. Ejecuta `/estado`, o lee `plan/README.md` y `plan/fase-00-cimientos/tareas.md`.
3. Lee el resumen de decisiones: [DECISIONES.md](DECISIONES.md).
4. Saluda al autor con un resumen de dos o tres líneas de dónde estamos y **confirma con él el siguiente paso** antes de empezar.
5. Al terminar la sesión, ejecuta `/cierre` para actualizar este fichero.

## Dónde estamos

- **Fase actual: Fase 0 – Cimientos**, en curso. El autor quiere quedarse en ella un tiempo e ir poco a poco.
- **Existen la documentación, el método y un repositorio Git local** (rama `main`, con el primer commit, `2303bc2`, que hizo el autor el 2026-12-23, y **sin remoto**; tarea 3). Todavía **no hay** código, ni entorno uv, ni `pyproject.toml`.
- **Autoría (decisión 0021):** todos los registros llevan el usuario de Git (`rogermasias`), que el hook muestra al empezar. Solo el nombre, nunca el email.
- **Hecho:**
  - `plan/` (índice y Fase 0);
  - `CLAUDE.md`, con "Reglas estables", "Automatismos" y "Matriz de propagación" (decisión 0018);
  - 10 skills en `.claude/skills/`: `estado`, `fase`, `spec`, `implementar`, `revision-arquitectura`, `revision-seguridad`, `decision`, `bitacora`, `coherencia`, `cierre`. Hay un índice con una línea por skill en `.claude/skills/README.md`;
  - `.claude/settings.json`, que de momento solo tiene el hook `SessionStart`: muestra el usuario de Git y carga este fichero (decisiones 0018 y 0021);
  - Git local (tarea 3): `git init -b main`, `.gitignore` y `.gitattributes`. Primer commit (`2303bc2`), hecho por el autor. Sin remoto;
  - registro de decisiones: el resumen está en `DECISIONES.md` y el detalle en `docs/decisiones/` (0001 a 0022, todas aceptadas). Las decisiones 0015 a 0017, la 0019 y la 0022 son de fases futuras (ver "Ideas ya decididas para fases futuras"). La 0020 (TDD con IA, ligado al SDD) da al TDD el mismo peso que al SDD y se aplica desde las tareas 5 y 10. La 0021 añade el usuario de Git a todos los registros. La 0022 fija cómo se trabaja el contrato OpenAPI de la API;
  - bitácora con tres entradas: la sesión 1 (2026-12-17), la sesión 2 (2026-12-21) y la sesión 3 (2026-12-23).
- **Tareas de la Fase 0** (`plan/fase-00-cimientos/tareas.md`):
  - hechas: 1 (plan), 3 (Git local, 2026-12-23) y 8 (`CLAUDE.md`);
  - en curso: 2 (completar `plan/`), 7 (`docs/`; falta la arquitectura) y 9 (skills; faltan los permisos de calidad en `.claude/settings.json`, que llegan con la tarea 5);
  - pendientes: 4 (uv), 5 (herramientas de calidad), 6 (CI), 10 (esqueleto andante) y 11 (cierre de fase).

## Siguiente paso recomendado

Propón estas opciones al autor, en este orden, y deja que elija:

1. **Tarea 2**, completar `plan/00-global/`:
   - `vision.md`: objetivo, alcance y lo que queda fuera;
   - `matriz-master.md`: tema del máster → fase y entregable que lo demuestra (ver "Material del máster"). Incluye ya los temas que cubren las decisiones 0015 a 0017, 0019, 0020 y 0022: IA generativa y prompting (módulo 05), modelos locales con Ollama (06), LLMOps (09), OWASP GenAI LLM (10.04), OWASP API (10.03), TDD con IA, mapa de pruebas y refactor seguro (08.01 y 08.02), documentación de APIs con OpenAPI (08.06) y el proyecto backend con OpenAPI (11.05);
   - `requirements.md`: requisitos transversales de arquitectura, calidad y seguridad, en formato EARS (`global R<n>.<m>`).
2. **Tarea 7**: `docs/arquitectura/README.md`, con el diagrama de capas en Mermaid.
3. **Tareas 4 a 6** (uv, herramientas, CI): **solo cuando el autor diga que empieza la parte técnica**. Instalar uv necesita su confirmación. La tarea 3 (Git local) ya está hecha, con el primer commit; GitHub, cuando el autor lo pida.
4. **Tarea 10**: esqueleto andante con Pyxel, después de las tareas 4 y 5.

## Pendiente de respuesta del autor

- ¿Cuándo se arranca el resto de la parte técnica (uv y código)? Git ya está inicializado y tiene el primer commit; para lo demás, solo documentación hasta que lo diga.
- Instalar uv con `winget install astral-sh.uv`: pendiente de confirmar.
- Repositorio privado en GitHub, para conectar el Git local: pendiente, cuando el autor lo diga. `gh` no está instalado.
- Excluir `.venv` y las cachés de la sincronización de Synology Drive: acción manual del autor, cuando exista el entorno.
- Nombre del juego: el paquete se llama provisionalmente `tfm_rpg`.
- **Diseño del juego (RPG por turnos): aplazado** (decisión 0008). No propongas nada de diseño hasta que el autor abra su fase.

## Ideas ya decididas para fases futuras

Están registradas como decisiones aceptadas, pero **no se implementa nada** hasta que el autor abra su fase.

- **Generación de contenido con IA en tiempo real** (decisiones 0015 y 0016). El jugador pide mundos, monstruos y más; un prompt base (Dotprompt) se combina con su petición.
  - Se usa **Genkit** (Python, en Beta/Preview a fecha de 2026-12-21) para no depender de un modelo.
  - El jugador usa **su propia IA (BYOK)**, con la clave solo en su equipo, u **Ollama en local**, sin clave, solo `localhost` por defecto y sin coste.
  - Pruebas: el CI usa un generador falso, sin red. Los tests de integración con Ollama se marcan `@pytest.mark.llm` y se ejecutan solo en local. El prompt base se ajusta con Ollama.
  - Es una fase futura, después del concepto del juego. Al empezarla, **comprueba de nuevo el estado de Genkit Python**: si ya hay versión 1.0, qué plugins tiene y si el plugin de Ollama admite salida estructurada.
  - Seguridad: **OWASP GenAI LLM Top 10 2026**, con la numeración del máster (`../10.Seguridad/04.OWASP GenAI LLM Top 10 (2026)/`). Es distinta de la de 2025. Este es el nombre que se usa en todo el proyecto.
- **Dos bases de datos** (decisión 0017):
  - **Local, SQLite.** El juego siempre juega contra ella (offline-first), con los mundos descargados o generados.
  - **Repositorio remoto, PostgreSQL en Docker.** Solo accede a ella el backend FastAPI. Guarda los mundos autorizados.
  - Recorrido de un mundo: publicar → validación automática → moderación de un administrador → catálogo → descarga → el cliente lo vuelve a validar.
  - Qué contiene un mundo es diseño del juego, todavía aplazado (0008).
- **API REST pública en el servidor** (decisión 0019):
  - Es la única puerta de entrada al servidor: FastAPI, JSON, sin estado y versionada (`/api/v1`).
  - El cliente **se conecta y se desconecta**: solo cuando el jugador descarga, publica o sincroniza. Nunca juega conectado.
  - Está **abierta a otras aplicaciones**, con los mismos endpoints y las mismas reglas que el juego. **Todo exige cuenta**, también descargar.
  - **Autenticación:**
    - los terceros usan tokens personales con ámbitos, que caducan y se pueden revocar, y nunca llevan ámbitos de administración;
    - el juego usa un **método de conexión propio, que queda por decidir** en la spec de la fase del backend. Candidatos: OAuth 2.0 con PKCE y el navegador del sistema (RFC 8252), Device Authorization Grant (RFC 8628) o un inicio de sesión con contraseña, que el RFC 9700 desaconseja;
    - el método va detrás de una abstracción (identidad común en el servidor y un puerto en el cliente), para poder cambiarlo si cambian los estándares. Fue un requisito del autor.
  - Seguridad: **OWASP API Security Top 10 2023** (`../10.Seguridad/03.Owasp Top 10 API Security (2023)/`). La 0019 tiene la tabla de controles de API1 a API10.
  - **Contrato OpenAPI** (decisión 0022):
    - primero, un borrador en el `design.md` de la spec, que la IA revisa en busca de riesgos de API1, API3, API4 y API5;
    - después, FastAPI genera la spec desde el código. Se versiona en `server/openapi.json` y un test de pytest comprueba que coincide;
    - Swagger y ReDoc, solo en desarrollo. Para terceros, una página estática de ReDoc sin los endpoints de administración, que siguen en el inventario (API9);
    - sin dependencias nuevas: el autor descartó oasdiff y Schemathesis porque no están en el máster y lo básico ya está cubierto. Si hicieran falta, se decide con una decisión nueva en la fase del backend.

## Cómo trabaja el autor

- Habla en español y quiere avanzar poco a poco, con entregables concretos guardados en la carpeta.
- **Aunque esté activo el modo plan**, el autor quiere que edites directamente los `.md` de `plan/`, `docs/`, `CLAUDE.md`, `CONTINUIDAD.md`, `DECISIONES.md` y `.claude/skills/`. Él aprueba cada fichero en la ventana de permisos. **No llames a ExitPlanMode**: lo rechaza siempre (cuatro veces o más en la sesión 1 y tres en la 2). El 2026-12-21 lo dijo así: "tienes permiso para modificar los md para reflejar todas las decisiones […] pero de momento no vamos a implementar nada". Desde la decisión 0018, esta regla también está en "Reglas estables" de `CLAUDE.md`, para que no se pierda tras un resumen automático.
- **No quiere tener que pedir que se actualice la documentación.** Hay que seguir los "Automatismos" y la "Matriz de propagación" de `CLAUDE.md` sin esperar a que lo diga.
- Lo que no se hace sin su visto bueno explícito: código, instalaciones, acciones fuera de la carpeta, commits, remotos y `push`. El `git init` lo aprobó el 2026-12-23.
- **Los commits los hace él.** Para el primero (2026-12-23) pidió que la IA le preparara el mensaje, sin hacer el commit y sin la línea de coautor. Antes de cada commit, revisa con `git status` que no entra nada que se deba ignorar.
- **Quiere saber quién pidió, decidió o hizo cada cosa** (sesión 3, decisión 0021): todos los registros llevan el usuario de Git (`rogermasias`), que carga el hook. Solo el nombre de usuario, **nunca el email**.
- Valora que se le expliquen las opciones con una recomendación y que se le pregunte en lugar de suponer.
- **Va trayendo ideas para fases futuras** (sesión 2: la IA generativa y las dos bases de datos; sesión 3: la API REST pública y su contrato OpenAPI). Hay que registrarlas como decisiones con sus controles de seguridad, sin implementarlas ni entrar en el diseño del juego. Si la idea es ambigua, pregunta primero con opciones.

## Contexto que no está en otros ficheros

### Material del máster

Está en la carpeta superior (`../`), organizado por módulos del 01 al 11. Lo más útil para el TFM:

| Tema | Ruta (desde `../`) |
|---|---|
| SDD (Spec-Driven Development) | `03.Ingeniería de software/03.Spec Driven Development/`. El ejemplo de formato está en `04.requirements.zip` → `requirements.md` (QuickReserve) |
| SOLID y patrones | `03.Ingeniería de software/05.Buenas Prácticas y Principios de Diseño/` |
| Clean Architecture en Python | `04.Arquitectura de software/02.Ejemplo guiado préstamo de biblioteca/python/` |
| Calidad: testing, TDD, coverage, Sentry, ADR, OWASP aplicado | `08.Calidad/` |
| TDD con IA (rojo → verde → refactor, *fake it*, triangulación) y "Setup + Mapa de pruebas" (pirámide y cobertura) | `08.Calidad/01.Testing/03.TDD-con-IA.pdf` y `02.Setup-Mapa-de-Pruebas-Front-vs.-Back.pdf` |
| Refactor seguro con TDD (quality gates, complejidad, Boy Scout) | `08.Calidad/02.Code Smells, refactor y deuda/02.Refactor-Seguro-con-TDD.pdf` |
| Documentación de APIs con OpenAPI (fuente única de verdad, generada desde el código) | `08.Calidad/06.Documentación con IA/02.APIs-y-componentes.pdf` |
| Proyecto backend con OpenAPI (diseño primero: documento de diseño y `openapi.yaml`) | `11.Desarrollo potenciado por IA/05.Proyecto backend API con OpenAPI, Express y PostgreSQL/01.invoices-api.zip`. Contiene un `.env`: no lo leas |
| DevOps, CI/CD, contenedores, cloud | `09.Infraestructura y Cloud/` |
| OWASP Top 10 2025 | `10.Seguridad/02.OWASP Top 10 Web Security (2025)/` |
| OWASP API 2023 (incluye una skill de referencia) | `10.Seguridad/03.Owasp Top 10 API Security (2023)/Skill.zip` |
| OWASP GenAI LLM Top 10 2026 (numeración propia del curso) | `10.Seguridad/04.OWASP GenAI LLM Top 10 (2026)/` |
| SSDLC, DevSecOps, shift-left | `10.Seguridad/05.Metodologías de desarrollo seguro/` |
| Skills, agentes y MCP (ejemplos del curso) | `07.Flujo de desarrollo con IA/02.Contexto, capacidades y extensiones para agentes/` |

Cómo leer el material:
- Los apuntes del autor están en `00.Apuntes.docx`. Se leen con `unzip -p "<fichero>" word/document.xml | sed -e 's/<\/w:p>/\n/g' -e 's/<[^>]*>//g'`.
- Los PDF **sí** se pueden leer como texto desde Git Bash, con `pdftotext "<fichero>" -`, que viene con Git para Windows. No se pueden leer como imagen, porque falta `pdftoppm` (poppler).
- `08.Calidad/01.Testing/00.Apuntes.docx` no es un `.docx` válido (`unzip` falla). Para ese tema, usa los PDF.

### Entorno del equipo

- Windows 11, VS Code con Claude Code, PowerShell y Git Bash.
- Python 3.12 y 3.15 (lanzador `py`). Se usa el 3.12 (decisión 0002).
- git 2.56. El usuario de Git (`git config user.name`) es `rogermasias`, que el autor confirmó que es también su usuario de GitHub. En los registros se usa solo ese nombre, nunca el email (decisión 0021). La configuración del sistema crea la rama `master` por defecto, pero el repositorio usa `main`.
- **Git dentro de Synology Drive:** la carpeta `.git` también se sincroniza. No trabajes desde dos equipos a la vez sobre el repositorio; la copia de seguridad de verdad será GitHub.
- **No están instalados:** uv, `gh` ni poppler completo. `pdftotext` sí está disponible en Git Bash.
- La carpeta está en **Synology Drive** (sincronizada).

### Lecciones de sesiones anteriores

- No escribas ficheros de código ni arranques herramientas sin el visto bueno del autor. Con la documentación, en cambio, avanza (ver "Cómo trabaja el autor").
- Antes de proponer una metodología o un formato, **mira cómo lo enseña el máster** y alinéate con ello. En la sesión 1, el formato propio de requisitos se cambió por el SDD del máster.
- Cuando algo crece (por ejemplo, las decisiones), mantén un resumen legible en un solo fichero.
- **Bitácora al día.** Cuando se cierra un bloque de trabajo importante (por ejemplo, varias decisiones), registra la bitácora en ese momento con `/bitacora` o `/cierre`. En la sesión 2 se quedó atrás y el autor lo detectó.
- **Una decisión aceptada no se reescribe**, ni siquiera si es de la misma sesión. Un cambio de nombre de una norma, aprobado por el autor, se puede aplicar, pero el contenido de la decisión no se toca. Mientras está en `Propuesta`, en cambio, sí se puede ampliar (así se hizo con la 0016 y Ollama).
- Cuando añadas una tecnología al Stack, añade también la norma de seguridad que la acompaña (en la sesión 2, el autor pidió añadir OWASP GenAI LLM junto a Genkit).
- **Lo que solo está en `CONTINUIDAD.md` se puede perder cuando la conversación se resume automáticamente.** En la sesión 2, después del resumen, se volvió a llamar a ExitPlanMode. Por eso las preferencias permanentes van también a `CLAUDE.md`, y el hook vuelve a cargar este fichero después de cada resumen (decisión 0018).
- **Antes de recomendar una herramienta, comprueba si está en el máster y explica qué aporta.** En la sesión 3, la IA marcó oasdiff y Schemathesis como "Recomendado" sin explicarlas. El autor preguntó para qué servían, y se descartaron. Además, lo de que Schemathesis era "experimental" venía de una página antigua de su documentación: mira la versión y la fecha de lo que citas.
- Más detalle en la [bitácora](docs/bitacora-ia/README.md).

## Historial de sesiones

| Sesión | Fecha | Usuario | Resumen | Bitácora |
|---|---|---|---|---|
| 1 | 2026-12-17 | `rogermasias` | Arranque del TFM: plan por fases (Fase 0), `CLAUDE.md`, skills, registro de decisiones 0001 a 0014, SDD con el formato del máster y SSDLC, punto de continuidad | [entrada](docs/bitacora-ia/2026-12-17-arranque-fase-0.md) |
| 2 | 2026-12-21 | `rogermasias` | Ideas para fases futuras, registradas sin implementar: generación con IA con Genkit y BYOK u Ollama (0015, 0016), dos bases de datos (SQLite local y repositorio PostgreSQL con moderación, 0017) y OWASP GenAI LLM Top 10 2026 en `CLAUDE.md` y en las skills. Automatismos de documentación (0018): `CLAUDE.md` reorganizado, hook `SessionStart`, bitácora por bloques y skill `/coherencia` | [entrada](docs/bitacora-ia/2026-12-21-ia-generativa-y-bases-de-datos.md) |
| 3 | 2026-12-23 | `rogermasias` | Idea para una fase futura, registrada sin implementar: API REST pública en el servidor (0019). El cliente se conecta y se desconecta; la API está abierta a terceros con las mismas reglas; todo exige cuenta; tokens personales para terceros y un método de conexión del juego intercambiable, por decidir; controles de OWASP API Security Top 10 2023. Revisión del TDD: estaba como práctica, pero no al nivel del SDD; se incluye con la decisión 0020 (TDD con IA, ligado al SDD), alineada con 08.Calidad. Autoría con el usuario de Git en todos los registros (0021), con el hook ampliado, y Git local inicializado (tarea 3: rama `main`; el autor hizo el primer commit; sin remoto). Contrato OpenAPI de la API (0022): borrador en la spec, generado desde el código y comprobado con un test, sin dependencias nuevas | [entrada](docs/bitacora-ia/2026-12-23-api-rest-publica.md) |
