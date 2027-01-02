# Continuidad del proyecto

> **Punto de entrada para retomar el trabajo en una sesión nueva.**
> El hook `SessionStart` (`.claude/settings.json`) lo carga solo al empezar, al retomar y después de cada resumen automático.
> Se actualiza al cerrar cada bloque de trabajo y, al final de la sesión, con `/cierre` (decisión 0018).
> **Última actualización:** 2027-01-02 (sesión 9).

## Cómo retomar (instrucciones para Claude)

1. `CLAUDE.md` ya está cargado, y este fichero también, gracias al hook. Si no lo ves entero en el contexto, léelo.
2. Ejecuta `/estado`, o lee `plan/README.md` y `plan/fase-00-cimientos/tareas.md`.
3. Lee el resumen de decisiones: [DECISIONES.md](DECISIONES.md).
4. Saluda al autor con un resumen de dos o tres líneas de dónde estamos y **confirma con él el siguiente paso** antes de empezar.
5. Al terminar la sesión, ejecuta `/cierre` para actualizar este fichero.

## Dónde estamos

- **Fase actual: Fase 0 – Cimientos**, en curso. El autor quiere quedarse en ella un tiempo e ir poco a poco.
- **Existen la documentación, el método y un repositorio Git local** (rama `main`, con el primer commit, `2303bc2`, que hizo el autor el 2026-12-23; tarea 3), **subido a GitHub** desde el 2026-12-28 (el repositorio privado `yunque`, con `LICENSE` y el README de la raíz; decisión 0029). Existen las carpetas de los tres paquetes, `core/` (reglas del juego), `game/` (cliente Pyxel) y `server/` (backend, fase futura), (decisión 0026); `server/`, solo con su README. Ya existen el workspace de uv, los `pyproject.toml`, `requirements-lock.txt` y el pre-commit (2026-12-29). El primer código de producto, la pantalla de carga (spec 001), está **integrado en `main`** y subido a GitHub desde el 2026-12-30. Ese día se integró y se subió también la spec 002: el juego tiene sus textos en `es-ES` y `en-US` y la fuente PixelMplus10, con tildes. El idioma se fija con `LANGUAGE` en `game/src/yunque/main.py`; no hay menú de idioma. La spec 003, el inicio de sesión, se integró en `main` el 2027-01-01 (`2011d01`). **La spec 004, `toolbar`, está aprobada** en `specs/004-toolbar/`, sin implementar y sin rama todavía; `main` se subió a GitHub ese día (`d39ed33`) y la rama `spec/003-inicio-de-sesion` está borrada en local y en GitHub. Los commits de documentación posteriores están sin subir (`git status -sb` lo dice).
- **Autoría (decisión 0021):** todos los registros llevan el usuario de Git (`rogermasias`), que el hook muestra al empezar. Solo el nombre, nunca el email.
- **Hecho:**
  - `plan/` (índice y Fase 0);
  - `specs/` en la raíz, con su índice `specs/README.md` (decisión 0025). La primera spec, `specs/001-pantalla-de-carga/`, está **aprobada** (2026-12-29): `requirements.md` (el autor aceptó las ocho propuestas de los puntos de duda), `design.md` y `tasks.md`, subidas a `main`. El 2026-12-29 cambió con la decisión 0035 (los dibujos de las criaturas son datos y el catálogo vive en memoria), y el autor aprobó los tres ficheros ese mismo día. **Implementada** ese día e **integrada en `main`** el 2026-12-30 (`98503e3`), con su rama ya borrada en local y en GitHub. La segunda, `specs/002-textos-multiidioma/`, está **implementada e integrada en `main`** (2026-12-30, `073c0f8`). La tercera, `specs/003-inicio-de-sesion/`, está **implementada e integrada en `main`** (2027-01-01);
  - `CLAUDE.md`, con "Reglas estables", "Automatismos" y "Matriz de propagación" (decisión 0018);
  - 10 skills en `.claude/skills/`: `estado`, `fase`, `spec`, `implementar`, `revision-arquitectura`, `revision-seguridad`, `decision`, `bitacora`, `coherencia`, `cierre`;
  - 7 agentes en `.claude/agents/` para el bucle de `/implementar` (decisiones 0024, 0030 y 0031): `tester` y `generador` (Sonnet); el panel de evaluación, con `evaluador` (funcional, Opus), `evaluador-arquitectura` (Sonnet), `evaluador-seguridad` (Opus) y `verificador` (Opus); y `unificador` (Sonnet). Claude Code ya reconocía los tres primeros; los cuatro nuevos se comprueban con `/agents`. El bucle se probó con la spec 001 (2026-12-29);
  - un índice con una línea por skill y por agente en `.claude/skills/README.md`;
  - `.claude/settings.json`, con el hook `SessionStart`, que muestra el usuario de Git y carga este fichero (decisiones 0018 y 0021), y los permisos de Git del bucle (decisión 0030, 2026-12-28): el push de las ramas `spec/*` no pregunta; el merge, el push a `main`, el borrado de ramas y `git reset --hard` preguntan siempre; y el push forzado y `--no-verify` están prohibidos. Hay reglas para Bash y para PowerShell, probadas una a una (`docs/entorno/git-y-github.md`);
  - Git local (tarea 3): `git init -b main`, `.gitignore` y `.gitattributes`. Primer commit (`2303bc2`), hecho por el autor. Remoto `origin` por SSH: el repositorio privado `yunque` de la cuenta `rogermasias` (decisión 0029). El autor hizo el primer push el 2026-12-28;
  - `README.md` (la portada del repositorio) y `LICENSE` (AGPL-3.0) en la raíz (decisión 0029);
  - registro de decisiones: el resumen está en `DECISIONES.md` y el detalle en `docs/decisiones/` (0001 a 0041; todas aceptadas, salvo ocho sustituidas en parte: la 0033, por la 0035 y la 0036; la 0036, por la 0038; la 0038, por la 0040; la 0034, por la 0035; la 0004, por la 0026; la 0007, por la 0025; la 0008, por la 0033; y la 0024, por la 0030 y la 0031). Las decisiones 0015 a 0017, la 0019, la 0022 y la 0023 son de fases futuras (ver "Ideas ya decididas para fases futuras"). La 0020 (TDD con IA, ligado al SDD) da al TDD el mismo peso que al SDD y se aplica desde las tareas 5 y 10. La 0021 añade el usuario de Git a todos los registros. La 0022 fija cómo se trabaja el contrato OpenAPI de la API, y la 0023, dónde se aloja el servidor. La 0024 implementa cada spec en bucle (especificador, tester, generador y evaluador), y la 0025 junta todas las specs en `specs/`, con su estado. La 0026 pone las reglas del juego en un paquete compartido, `core/`, del que dependen `game/` y `server/`, para que el servidor valide con las mismas reglas sin instalar Pyxel. La 0027 es el plan de salida de uv: el proyecto también se instala con `venv` y `pip`, desde un `requirements-lock.txt` con hashes que se mantiene al día solo, y el CI lo comprueba. Los pasos están en `docs/entorno/sin-uv.md`. La 0028 pone nombre al juego: **Realmsmith** es el comercial y **`yunque`** el interno, el de los paquetes (`yunque`, `yunque_core` y `yunque_server`). No se mezclan, así que el comercial se puede cambiar sin tocar el código. La 0029 fija el repositorio de GitHub: `yunque`, privado, en la cuenta `rogermasias` y con SHA-1; los commits siguen con el correo de esa cuenta, sin reescribir la historia; y el código, con licencia AGPL-3.0 (`docs/entorno/git-y-github.md`). La 0030 implementa cada spec en su rama, `spec/NNN-<funcionalidad>` (una sola abierta a la vez): Claude hace un commit por tarea en la rama, sin coautor, y la sube sin preguntar; al final, el `unificador` comprueba la lista de integración, y el merge a `main` solo se hace cuando el autor dice "integra". La 0031 cambia el evaluador único por un panel: el funcional siempre, los de arquitectura y seguridad según el riesgo de la tarea, y un `verificador` que intenta refutar cada hallazgo. Solo vuelven al generador los bugs confirmados, si se puede primero con un test de regresión en rojo. La 0032 pone el código reutilizable en una carpeta `shared/` por capa (los componentes de UI, en `presentation/shared/`): va allí lo genérico, que no importa nada del resto de su capa, y lo específico pasa allí con su segundo uso. Lo comprobará import-linter (tarea 5). La 0033 convierte el esqueleto andante (tarea 10) en dos specs: `001-pantalla-de-carga` (el nombre del juego, una criatura en pixel art que camina y una barra de progreso) y, después, el movimiento por la cuadrícula, hoy `005-movimiento-en-cuadricula`. La criatura es solo imagen y nombre, elegida al azar de un catálogo JSON validado; hoy hay una, provisional, que dibujará Claude. La 0034 registra los dos riesgos que acepta el diseño de la spec 001: el jugador puede modificar el catálogo y los dibujos de su copia (se validan, pero no se impide), y `assets/` se busca a partir del código fuente hasta que se aborde el empaquetado. La 0035 guarda el dibujo de cada criatura como datos, un carácter por píxel, para crear criaturas dinámicamente: ahora el catálogo vive en memoria y más adelante en SQLite. La 0038 define el inicio de sesión local: solo se guarda el hash de la contraseña, con Argon2id, y hay una cuenta de desarrollo desde variables de entorno. La 0039 anula las capturas de Pyxel en las pantallas con datos sensibles. La 0040 define la toolbar, que es la spec 004, y pasa la cuadrícula a la 005. La 0041 fija Opus en High para `/spec`;
  - bitácora con diez entradas: la sesión 1 (2026-12-17), la sesión 2 (2026-12-21), la sesión 3 (2026-12-23), la sesión 4 (2026-12-24), la sesión 5 (2026-12-28) la sesión 6 (2026-12-29), la sesión 7 (2026-12-30), la sesión 8 (2026-12-31 y 2027-01-01, dos entradas) y la sesión 9 (2027-01-02).
- **Tareas de la Fase 0** (`plan/fase-00-cimientos/tareas.md`):
  - hechas: 1 (plan), 3 (Git local, 2026-12-23), 4 y 5 (uv, workspace y herramientas de calidad, 2026-12-29) y 8 (`CLAUDE.md`);
  - en curso: 2 (completar `plan/`), 7 (`docs/`; falta la arquitectura) y 9 (skills y agentes; faltan los permisos de calidad en `.claude/settings.json`, que el autor tiene que confirmar, el bucle ya está probado);
  - en curso también: 6 (repositorio en GitHub y CI). El repositorio ya está en GitHub, con el primer push, `LICENSE` y el README de la raíz; falta el CI;
  - en curso también: 10 (esqueleto andante), con la spec 001 integrada; falta la 005, el movimiento por la cuadrícula;
  - hecha: la spec 002, `textos-multiidioma` (decisión 0036), integrada en `main` el 2026-12-30. Su rama está borrada en local y en GitHub;
  - integrada también: la spec 003, `inicio-de-sesion` (decisión 0038), aprobada el 2026-12-30 e **implementada el 2027-01-01** en la rama `spec/003-inicio-de-sesion` e **integrada en `main`** ese día (`2011d01`). Hechas las 9 tareas de código (correo y usuario; espera tras fallos; caso de uso `LogIn`; `Argon2PasswordHasher`, con `argon2-cffi` ya instalado; cuentas en memoria, cuenta de desarrollo y `.env.example`; lectura del teclado y campo de texto; pantalla de inicio de sesión, conectada al juego, y cómo arrancar; y, tras el panel final, las capturas de Pyxel anuladas en el inicio de sesión, decisión 0039). Trazabilidad, panel final y unificador, hechos; el autor la dio por buena y pidió integrarla;
  - en curso también: la spec 004, `toolbar` (decisión 0040): `requirements.md`, `design.md` y `tasks.md`, aprobados el 2027-01-02; falta implementarla;
  - pendiente: 11 (cierre de fase).
- **Entorno:** el juego se abre con `uv run --env-file .env --package yunque python -m yunque` (cómo crear el `.env`, en `README.md`). `main` tiene 1161 tests, con cobertura del 99,92 % (100 % en `core/`) y el quality gate en verde. La spec 003 trajo una dependencia nueva, `argon2-cffi`: en otro equipo, `uv sync`.

## Siguiente paso recomendado

Propón estas opciones al autor, en este orden, y deja que elija:

1. **Spec 004 `toolbar`**: que el autor haga en `main` el commit de la spec aprobada (`git log -1 -- specs/004-toolbar/` dice si ya está); después, fuera del modo plan, `/implementar 004`. Las siguientes: `005-movimiento-en-cuadricula` (tarea 10), la segunda parte del esqueleto andante, y crear cuentas. Menores de la 003 que puede decidir: el primer fotograma del inicio de sesión sin anular las capturas (ficha 12), `PasswordHasher.hash` sin documentar su excepción, y una letra que, si llega a la vez que Tab, va al campo siguiente.
2. **Tarea 2**, completar `plan/00-global/`:
   - `vision.md`: objetivo, alcance y lo que queda fuera;
   - `requirements.md`: requisitos transversales de arquitectura, calidad y seguridad, en formato EARS (`global R<n>.<m>`).
3. **Tarea 7**: `docs/arquitectura/README.md`, con el diagrama de capas en Mermaid.
4. **Tarea 6**, el CI con GitHub Actions. El repositorio ya está en GitHub (decisión 0029), y las tareas 3 a 5 (Git, uv y herramientas de calidad) están hechas.

## Pendiente de respuesta del autor

- Repositorio en GitHub (decisión 0029): `yunque`, privado y con SHA-1, conectado como `origin` por SSH. El primer push lo hizo el autor el 2026-12-28. Los pushes de `main`, solo cuando él lo pida; las ramas `spec/*` del bucle se suben sin preguntar (decisión 0030). Los commits siguen con el correo de esa cuenta; en GitHub no debe activar "Block command line pushes that expose my email". `LICENSE` y el README de la raíz ya están hechos; falta el CI. `gh` no está instalado y no hace falta.
- Excluir `.venv` y las cachés de la sincronización de Synology Drive: acción manual del autor. El entorno ya existe desde el 2026-12-29.
- Comprobar en TMview (https://www.tmdn.org/tmview/) que **Realmsmith** no es una marca registrada, sobre todo en las clases 9 (software y videojuegos) y 41 (entretenimiento). Lo hace el autor; si lo fuera, se cambia el nombre comercial sin tocar el código (decisión 0028).
- **Spec 003 `inicio-de-sesion`**, menores que no bloquean (detalle en las fichas): los correos con letras no ASCII no se normalizan en Unicode (deniega, nunca concede; se decide en la spec de crear cuentas); algún hash dañado pero bien formado da "contraseña errónea" sin registrarse como dañado; no hay un coste máximo para los parámetros de un hash guardado (se fija en la spec de SQLite); y el contrato de `argon2`, como el de `pyxel`, no incluye `yunque.__main__`.
- **Diseño del juego (RPG por turnos): aplazado** (decisión 0008). No propongas nada de diseño hasta que el autor abra su fase. La 0033 solo cambia el esqueleto andante de la Fase 0: la criatura de la pantalla de carga es solo imagen y nombre.

## Ideas ya decididas para fases futuras

Están registradas como decisiones aceptadas, pero **no se implementa nada** hasta que el autor abra su fase.

- **Monstruos del mundo en la pantalla de carga** (decisión 0033): cuando la fase de diseño defina los monstruos y los mundos, la pantalla de carga elegirá al azar entre ellos, incluidos los descargados o generados con IA, que se validan como cualquier contenido externo. El catálogo y el sorteo ya existirán desde la spec 001; solo habrá que darles los datos.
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
- **Alojamiento del servidor** (decisión 0023):
  - la API y PostgreSQL, juntos en **Railway**, en la misma red privada y con la base de datos sin acceso público. Plan Free (5 $ de crédito al mes) o Hobby (5 $ al mes);
  - plan B: un VPS en la UE con Docker Compose, por unos 5 a 7 € al mes;
  - coste mínimo: todo en local con `docker compose` y despliegue solo para la demo y la defensa, con límite de gasto;
  - lo más real posible: HTTPS, despliegue automático desde GitHub Actions, copias de seguridad con restauración probada, Sentry y región en la UE;
  - al abrir la fase de despliegue, **comprueba de nuevo los precios y las condiciones** de Railway y del VPS, porque cambian a menudo.

## Cómo trabaja el autor

- Habla en español y quiere avanzar poco a poco, con entregables concretos guardados en la carpeta.
- **Aunque esté activo el modo plan**, el autor quiere que edites directamente los `.md` de `plan/`, `specs/`, `docs/`, `CLAUDE.md`, `CONTINUIDAD.md`, `DECISIONES.md`, `.claude/skills/` y `.claude/agents/`. Él aprueba cada fichero en la ventana de permisos. **No llames a ExitPlanMode**: lo rechaza siempre (cuatro veces o más en la sesión 1 y tres en la 2). El 2026-12-21 lo dijo así: "tienes permiso para modificar los md para reflejar todas las decisiones […] pero de momento no vamos a implementar nada". Desde la decisión 0018, esta regla también está en "Reglas estables" de `CLAUDE.md`, para que no se pierda tras un resumen automático.
- **No quiere tener que pedir que se actualice la documentación.** Hay que seguir los "Automatismos" y la "Matriz de propagación" de `CLAUDE.md` sin esperar a que lo diga.
- Lo que no se hace sin su visto bueno explícito: código, instalaciones, acciones fuera de la carpeta, commits, remotos y `push`. El `git init` lo aprobó el 2026-12-23.
- **Los commits de `main` los hace él.** Para el primero (2026-12-23) pidió que la IA le preparara el mensaje, sin hacer el commit y sin la línea de coautor. Antes de cada commit, revisa con `git status` que no entra nada que se deba ignorar.
- **Excepción, el bucle de `/implementar`** (sesión 5, decisión 0030): Claude hace un commit por tarea en la rama `spec/NNN-<funcionalidad>`, sin la línea de coautor, y la sube sin preguntar. A `main` solo se integra cuando él dice **"integra"**, después de leer el informe del unificador, y el push de `main` lo pide él.
- **Le preocupan los falsos positivos** (sesión 5, decisión 0031): quiere varios puntos de vista sobre el código, aunque se gasten más tokens, pero que solo se corrija lo que se ha demostrado, si se puede con un test en rojo.
- **Quiere saber quién pidió, decidió o hizo cada cosa** (sesión 3, decisión 0021): todos los registros llevan el usuario de Git (`rogermasias`), que carga el hook. Solo el nombre de usuario, **nunca el email**.
- Valora que se le expliquen las opciones con una recomendación y que se le pregunte en lugar de suponer.
- **Explícale los problemas sin jerga** (sesión 8): con qué pulsa el jugador y qué pasa. Una explicación con términos de Pyxel no se entendió.
- **Coste mínimo, pero realista** (2026-12-24): es un TFM y no puede gastar mucho, pero quiere que el despliegue sea lo más real posible. Ante cualquier servicio externo, di el coste mensual y prioriza lo gratuito o muy barato que no se duerma, no caduque ni pueda desaparecer sin aviso.
- **Cada decisión se justifica por sí misma** (2026-12-24). El material de referencia se revisa y sirve para alinearse, pero ningún registro lo cita como motivo ni enlaza sus ficheros. Lo escrito antes de esa fecha no se toca. Las rutas al material están en la memoria del asistente, fuera del repositorio.
- **Quiere roles separados y specs muy ordenadas** (sesión 5, decisiones 0024 y 0025): implementa en bucle, con un especificador al principio y el trabajo voluminoso con Sonnet, y quiere ver de un vistazo qué specs se han hecho y cuáles no. Suele afinar la petición a mitad de turno: si llega una indicación nueva, intégrala y pregunta antes de seguir escribiendo.
- **Las specs se planifican con Opus en High** (sesión 9, decisión 0041): la skill `/spec` ya lo fija; en el modo plan lo pone él con `opusplan`.
- **Quiere specs pequeñas** (sesión 7, decisión 0036): una sola capacidad por spec, que se cuente en una frase. La 001 le pareció demasiado grande.
- **Prefiere las herramientas estándar** (sesión 5, decisión 0027): acepta uv por facilidad, pero no quiere depender de una herramienta que no es estándar sin un plan de salida documentado y probado. Cuando propongas una herramienta que no sea la estándar, explica cuál es la estándar y cómo se saldría de la propuesta.
- **Va trayendo ideas para fases futuras** (sesión 2: la IA generativa y las dos bases de datos; sesión 3: la API REST pública y su contrato OpenAPI; sesión 4: el alojamiento del servidor). Hay que registrarlas como decisiones con sus controles de seguridad, sin implementarlas ni entrar en el diseño del juego. Si la idea es ambigua, pregunta primero con opciones.

## Contexto que no está en otros ficheros

### Entorno del equipo

- Windows 11, VS Code con Claude Code, PowerShell y Git Bash.
- Python 3.12 y 3.15 (lanzador `py`). Se usa el 3.12 (decisión 0002).
- git 2.56. El usuario de Git (`git config user.name`) es `rogermasias`, que el autor confirmó que es también su usuario de GitHub. En los registros se usa solo ese nombre, nunca el email (decisión 0021). La configuración del sistema crea la rama `master` por defecto, pero el repositorio usa `main`.
- Spec 002: en `PyxelScreen`, la fuente de Pyxel se salta los caracteres que no tiene. La carpeta `game/assets/` está vacía y no se usa; los recursos van en `game/src/yunque/assets/` (decisión 0037).
- Quedan menores sin corregir de la spec 002, para cuando el autor quiera: se acepta un nombre de idioma hecho de caracteres invisibles; un elemento que no es `Language` en la lista da `AttributeError`; una fuente truncada puede cargarse y no pintar nada; y el punto de duda 3 de su `requirements.md` dice que las tildes salen "en blanco", cuando se saltan.
- **Git dentro de Synology Drive:** la carpeta `.git` también se sincroniza. No trabajes desde dos equipos a la vez sobre el repositorio; la copia de seguridad de verdad será GitHub.
- **Pyxel tiene atajos propios que no se pueden desactivar** (Alt+1, captura; Alt+3, GIF; Alt+R, reinicio), y en Windows AltGr cuenta como Alt. Las pantallas con datos sensibles se declaran privadas (decisión 0039). Ninguna prueba debe escribir en el escritorio del autor.
- uv 0.14 instalado con winget el 2026-12-29; los terminales abiertos antes no lo ven hasta reiniciarse.
- **No están instalados:** `gh` ni poppler completo. `pdftotext` sí está disponible en Git Bash.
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
- **Ningún comando puede quedarse esperando la entrada estándar.** En la sesión 7, un `cat` suelto dejó colgada una orden varios minutos y el autor tuvo que preguntar. Añade `< /dev/null` a los comandos de uv y git, y ve diciendo en pocas palabras qué se está esperando.
- **Prueba las instrucciones de arranque antes de darlas por buenas** (sesión 8): dos de las que escribió la IA fallaban (sin `.env`, y una contraseña con apóstrofo).
- **detect-secrets salta con etiquetas y ejemplos** como «Contraseña» o una variable `PASSWORD` con valor: se reescribe el texto, sin excepciones en el control. Además, `pre-commit run --all-files` no mira los ficheros sin seguimiento.
- **El commit del autor puede estar aún en marcha** cuando avisa: el pre-commit tarda. Comprueba `git log` antes de decirle que falta.
- Más detalle en la [bitácora](docs/bitacora-ia/README.md).

## Historial de sesiones

| Sesión | Fecha | Usuario | Resumen | Bitácora |
|---|---|---|---|---|
| 1 | 2026-12-17 | `rogermasias` | Arranque del TFM: plan por fases (Fase 0), `CLAUDE.md`, skills, registro de decisiones 0001 a 0014, SDD con el formato del máster y SSDLC, punto de continuidad | [entrada](docs/bitacora-ia/2026-12-17-arranque-fase-0.md) |
| 2 | 2026-12-21 | `rogermasias` | Ideas para fases futuras, registradas sin implementar: generación con IA con Genkit y BYOK u Ollama (0015, 0016), dos bases de datos (SQLite local y repositorio PostgreSQL con moderación, 0017) y OWASP GenAI LLM Top 10 2026 en `CLAUDE.md` y en las skills. Automatismos de documentación (0018): `CLAUDE.md` reorganizado, hook `SessionStart`, bitácora por bloques y skill `/coherencia` | [entrada](docs/bitacora-ia/2026-12-21-ia-generativa-y-bases-de-datos.md) |
| 3 | 2026-12-23 | `rogermasias` | Idea para una fase futura, registrada sin implementar: API REST pública en el servidor (0019). El cliente se conecta y se desconecta; la API está abierta a terceros con las mismas reglas; todo exige cuenta; tokens personales para terceros y un método de conexión del juego intercambiable, por decidir; controles de OWASP API Security Top 10 2023. Revisión del TDD: estaba como práctica, pero no al nivel del SDD; se incluye con la decisión 0020 (TDD con IA, ligado al SDD), alineada con 08.Calidad. Autoría con el usuario de Git en todos los registros (0021), con el hook ampliado, y Git local inicializado (tarea 3: rama `main`; el autor hizo el primer commit; sin remoto). Contrato OpenAPI de la API (0022): borrador en la spec, generado desde el código y comprobado con un test, sin dependencias nuevas | [entrada](docs/bitacora-ia/2026-12-23-api-rest-publica.md) |
| 4 | 2026-12-24 | `rogermasias` | Duda sobre middlewares en la API (explicada, sin registro). Cada decisión se justifica por sí misma: el material de referencia se revisa, pero no se cita (regla estable). Alojamiento del servidor (0023): la API y PostgreSQL juntos en Railway, con un VPS en la UE como plan B, al coste mínimo pero realista (regla estable de coste). La sesión terminó sin `/cierre`; esta fila se añadió en la sesión 5 | [entrada](docs/bitacora-ia/2026-12-24-middleware-y-justificacion.md) |
| 5 | 2026-12-28 | `rogermasias` | Implementación en bucle con especificador y fichas (0024), carpeta `specs/` (0025), paquete compartido `core/` (0026), plan de salida de uv (0027), nombre del juego Realmsmith y `yunque` (0028), repositorio privado en GitHub con AGPL-3.0 y SHA-1 (0029), una rama por spec con el unificador (0030), panel de evaluación con verificador (0031) y `shared/` por capa (0032). Permisos de Git del bucle en `.claude/settings.json`, probados uno a uno. El esqueleto andante pasa a ser la pantalla de carga y el movimiento por la cuadrícula, en dos specs (0033); `requirements.md` de la spec 001 aprobado y `design.md` en borrador. La sesión siguió pasada la medianoche; esta fila se añadió en la sesión 6 | [entrada](docs/bitacora-ia/2026-12-28-bucle-de-implementacion.md) |
| 6 | 2026-12-29 | `rogermasias` | uv y herramientas de calidad (tareas 4 y 5). `design.md` y `tasks.md` de la spec 001, riesgos aceptados (0034), dibujos de las criaturas como datos (0035) e implementación en bucle: 516 tests y cobertura del 100 % | [2026-12-29](docs/bitacora-ia/2026-12-29-diseno-y-tareas-pantalla-de-carga.md) |
| 7 | 2026-12-30 | `rogermasias` | Spec 001, probada e integrada en `main`. Specs pequeñas, con una sola capacidad (0036). Spec 002, `textos-multiidioma`, especificada, implementada en bucle, integrada y subida: idiomas con códigos ISO, traducciones es-ES y en-US y fuente con tildes (0037); 695 tests y cobertura del 100 %. La cuadrícula pasa a ser la spec 003. Spec 003, `inicio-de-sesion` (0038), aprobada, con la cuadrícula como 004, e implementada hasta la tarea 4 de 8 en su rama | [entrada](docs/bitacora-ia/2026-12-30-specs-pequenas-y-textos-multiidioma.md) |
| 8 | 2027-01-01 | `rogermasias` | Spec 003, `inicio-de-sesion`, terminada (empezó la sesión el 2026-12-31): login local con Argon2id y cuenta de desarrollo, y capturas de Pyxel anuladas en esa pantalla (0039); 1161 tests. Integrada en `main`, subida, y su rama borrada | [2026-12-31](docs/bitacora-ia/2026-12-31-inicio-de-sesion.md) y [2027-01-01](docs/bitacora-ia/2027-01-01-inicio-de-sesion.md) |
