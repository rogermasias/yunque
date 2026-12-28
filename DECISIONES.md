# Decisiones del proyecto (resumen)

Resumen **vivo** de las decisiones importantes del proyecto.

- **Para una visión rápida, basta con este fichero**: cada decisión tiene aquí su resumen de qué se decidió y por qué.
- El detalle (contexto, alternativas y consecuencias) está en su fichero, en formato ADR: [docs/decisiones/](docs/decisiones/)`NNNN-titulo.md`.
- Las decisiones se registran en la misma sesión en que se toman, con la skill `/decision`, que también actualiza este resumen.
- Una decisión aceptada **nunca se reescribe**: si cambia, se crea una nueva que la sustituye.

**Estados:** ✅ `Aceptada` (la ha tomado o confirmado el autor) · 🟡 `Propuesta` (la propone la IA y espera confirmación) · ❌ `Rechazada` · ↪️ `Sustituida por NNNN` (o `Sustituida en parte por NNNN`, si la nueva solo cambia una parte y el resto sigue vigente)

## Tecnología

| Nº | Decisión | Estado | Resumen |
|---|---|---|---|
| [0002](docs/decisiones/0002-python-3-12.md) | Python 3.12 | ✅ Aceptada | Python por comodidad del autor y porque encaja con el temario. La versión 3.12 es la madura que ya está instalada (3.15 es demasiado nueva para algunas librerías). |
| [0003](docs/decisiones/0003-pyxel-motor-de-juego.md) | Pyxel como motor | ✅ Aceptada | Pensado para pixel art: editor de sprites, mapas y sonido integrado y exportación a web, para que el tribunal juegue desde un enlace. Descartados Pygame-ce (más trabajo) y Arcade (más pesado). |
| [0005](docs/decisiones/0005-uv-monorepo.md) | uv y monorepo | ✅ Aceptada | uv gestiona Python, entornos y dependencias con un lock reproducible. Un solo repositorio con `game/` y, más adelante, `server/`, para compartir las reglas del juego. |
| [0023](docs/decisiones/0023-alojamiento-del-servidor.md) | Alojamiento del servidor: Railway, con un VPS como plan B | ✅ Aceptada | La API REST y PostgreSQL se alojan juntos, en la misma red privada y con la base de datos sin acceso público. Railway (de 0 a 5 $ al mes) por coste mínimo y poco mantenimiento; un VPS en la UE si cambian sus condiciones. Imagen Docker portable, desarrollo en local con `docker compose` y despliegue solo para la demo y la defensa, con HTTPS, despliegue automático, copias de seguridad, Sentry y límite de gasto. |
| [0027](docs/decisiones/0027-plan-de-salida-de-uv.md) | Plan de salida de uv: el proyecto también se instala con pip | ✅ Aceptada | Se mantiene uv por facilidad, pero sin depender de él, porque no es la herramienta estándar. `pyproject.toml` estándar (PEP 621 y 735, con `hatchling`); un `requirements-lock.txt` con hashes, exportado por uv y siempre al día gracias a un hook de pre-commit; y un job del CI que instala el proyecto sin uv y pasa los tests. Los pasos están en `docs/entorno/sin-uv.md`. Coste: 0 €. |

## Arquitectura

| Nº | Decisión | Estado | Resumen |
|---|---|---|---|
| [0004](docs/decisiones/0004-clean-architecture.md) | Clean Architecture en cuatro capas | ↪️ Sustituida en parte por 0026 | `domain` → `application` → `infrastructure`/`presentation`, con las dependencias siempre hacia dentro y Pyxel solo en `presentation`. Se verifica con import-linter. Así el dominio es testeable y el servidor puede reutilizar las reglas. La 0026 solo cambia dónde vive `domain` (en `core/`); lo demás sigue vigente. |
| [0017](docs/decisiones/0017-dos-bases-de-datos.md) | Dos bases de datos: local y repositorio de mundos | ✅ Aceptada | El juego siempre juega en local, contra una BD **SQLite** con los mundos descargados (offline-first). El **repositorio remoto** (PostgreSQL en Docker, accesible solo a través del backend FastAPI) guarda los mundos autorizados: validación automática y después moderación de un administrador. El cliente revalida lo que descarga. |
| [0019](docs/decisiones/0019-api-rest-publica.md) | API REST pública en el servidor | ✅ Aceptada | Una única API REST (FastAPI, `/api/v1`) es la puerta de entrada al servidor. El cliente se conecta solo para descargar o publicar y se desconecta. La API está abierta a otras aplicaciones con los mismos endpoints y las mismas reglas, y todo exige cuenta. Los terceros usan tokens personales con ámbitos; el juego, un método de conexión propio que queda por decidir en la spec. La autenticación va detrás de una abstracción para poder cambiarla si cambian los estándares. Controles de OWASP API Security Top 10 2023. |
| [0022](docs/decisiones/0022-openapi-contrato-y-documentacion.md) | OpenAPI como contrato y documentación de la API | ✅ Aceptada | El contrato se diseña primero como borrador en el `design.md` de la spec. Después, la fuente de verdad es el código: FastAPI genera la spec, se versiona en `server/openapi.json` y un test de pytest comprueba que coincide. Swagger UI y ReDoc, solo en desarrollo. Para terceros, una página estática de ReDoc sin los endpoints de administración, que siguen en el inventario (API9). Sin dependencias nuevas: se descartan oasdiff y Schemathesis. Alineado con 08.Calidad y 11.05 del máster. |
| [0026](docs/decisiones/0026-paquete-core-compartido.md) | Reglas del juego en un paquete compartido: `core/`, `game/` y `server/` | ✅ Aceptada | Las reglas del juego (la capa `domain`) viven en `core/`, un paquete de Python puro del que dependen el juego (`game/`) y el servidor (`server/`), que no se importan entre sí. Así el servidor valida con las mismas reglas sin instalar Pyxel: imagen más ligera y menos dependencias que auditar. Por ahora, cada carpeta solo tiene su README. Sustituye en parte a la 0004 y amplía la 0005. |

## Alcance

| Nº | Decisión | Estado | Resumen |
|---|---|---|---|
| [0006](docs/decisiones/0006-backend-fastapi.md) | Backend FastAPI (fase futura) | ✅ Aceptada | Cuentas, ranking y partidas en la nube para tener superficie real de OWASP (API Top 10, JWT, antitrampas). El NPC con IA queda como posible ampliación. |
| [0008](docs/decisiones/0008-diseno-del-juego-aplazado.md) | Diseño del juego aplazado | ✅ Aceptada | Será un RPG por turnos, pero el diseño (historia, combate, personajes) tendrá su propia fase. Hasta entonces, solo base técnica. |
| [0015](docs/decisiones/0015-generacion-con-ia-genkit.md) | Generación de contenido con IA (Genkit, BYOK) | ✅ Aceptada | El jugador pide en partida mundos, monstruos y más. Un prompt base (Dotprompt) se combina con su petición y la salida es estructurada. Genkit evita depender de un modelo, y el jugador usa su propia IA (BYOK), así que el coste es suyo, no del proyecto. Fase futura, después del concepto del juego. Riesgo: Genkit Python está en Beta. |
| [0028](docs/decisiones/0028-nombre-del-juego.md) | Nombre del juego: interno `yunque` y comercial Realmsmith | ✅ Aceptada | Dos nombres que no se mezclan. El interno, `yunque`, va en los paquetes (`yunque`, `yunque_core` y `yunque_server`) y no cambia nunca. El comercial, Realmsmith, es lo que ve el jugador y en el código vive en una sola constante, así que se puede cambiar sin tocar los paquetes. Sin "TFM" en el nombre, para que el proyecto tenga continuidad. Se descartó RPGMakerworld porque contiene la marca registrada "RPG Maker". Falta comprobar las marcas en TMview. |
| [0029](docs/decisiones/0029-repositorio-licencia-e-identidad.md) | Repositorio en GitHub: cuenta `rogermasias`, licencia AGPL-3.0 y SHA-1 | ✅ Aceptada | Repositorio `yunque`, privado y en la cuenta del autor (`rogermasias`), creado vacío y con SHA-1, como el local. Los commits siguen con el correo de esa cuenta, porque todo el TFM está registrado con él y así el tribunal identifica al autor sin dudas; no se reescribe la historia. Código con licencia AGPL-3.0: abierto, pero nadie puede cerrarlo ni ofrecerlo como servicio sin publicar sus cambios. Los recursos del juego y el nombre quedan fuera. |

## Proceso

| Nº | Decisión | Estado | Resumen |
|---|---|---|---|
| [0001](docs/decisiones/0001-registro-de-decisiones.md) | Registro vivo de decisiones | ✅ Aceptada | Todas las decisiones importantes se registran, en formato ADR, en la misma sesión en que se toman, para que no se pierdan y para justificar la memoria. |
| [0007](docs/decisiones/0007-plan-por-fases-abiertas.md) | Plan por fases abiertas | ↪️ Sustituida en parte por 0025 | `plan/fase-NN-nombre/`. Las fases se crean cuando hacen falta, sin lista cerrada, y solo el autor las abre o cierra. Se empieza por la Fase 0 – Cimientos. La 0025 solo cambia dónde viven las specs; lo demás sigue vigente. |
| [0009](docs/decisiones/0009-idiomas.md) | Idiomas | ✅ Aceptada | El código, en inglés (convención del sector). El plan, las specs, las decisiones y la documentación, en español (memoria y tribunal). |
| [0010](docs/decisiones/0010-skills-en-el-proyecto.md) | Skills en el proyecto | ✅ Aceptada | Las skills viven en `.claude/skills/`, con sus plantillas dentro. El método forma parte del entregable y se versiona con el código. |
| [0011](docs/decisiones/0011-flujo-de-trabajo.md) | Flujo de trabajo | ✅ Aceptada | `/estado` → plan → `/spec` → `/implementar` (TDD) → quality gate → revisiones → `/decision` → `/cierre`. Se confirma con el autor antes de instalar, hacer commits o borrar. |
| [0012](docs/decisiones/0012-sdd-spec-anchored.md) | SDD spec-anchored (formato del máster) | ✅ Aceptada | Cada funcionalidad tiene `requirements.md` (criterios EARS), `design.md` y `tasks.md`, y el autor aprueba cada paso. La spec se mantiene viva junto al código. Trazabilidad con `<funcionalidad> R<n>.<m>`. |
| [0014](docs/decisiones/0014-continuidad-entre-sesiones.md) | Punto de continuidad entre sesiones | ✅ Aceptada | `CONTINUIDAD.md` es el punto de entrada de cada sesión (dónde estamos, siguiente paso, pendientes, lecciones) y `/cierre` lo actualiza al terminar. El proyecto durará meses y cada sesión empieza sin memoria. |
| [0018](docs/decisiones/0018-automatismos-de-documentacion.md) | Automatismos de documentación | ✅ Aceptada | Para que el autor no tenga que pedirlo: `CLAUDE.md` tiene reglas estables, una tabla de automatismos y una matriz de propagación; un hook `SessionStart` carga `CONTINUIDAD.md` también después de cada resumen automático; la bitácora se escribe por bloques; y la skill `/coherencia` comprueba que todo cuadre. |
| [0020](docs/decisiones/0020-tdd-con-ia.md) | TDD con IA, ligado al SDD | ✅ Aceptada | El TDD tiene el mismo peso que el SDD: cada criterio EARS tiene al menos un test, escrito antes que el código (rojo → verde → refactor). Pirámide de tests por capas con *fakes* de los puertos. Cobertura del 80 % en líneas y ramas y del 100 % en `domain/`. Los tests unitarios se ejecutan en el pre-commit. La IA propone los tests, pero nunca modifica ni debilita uno para que pase: primero se corrige la spec. Alineado con el módulo 08.Calidad del máster. |
| [0021](docs/decisiones/0021-autoria-con-usuario-de-git.md) | Autoría de los registros con el usuario de Git | ✅ Aceptada | Todos los registros indican quién pidió, decidió, hizo o aprobó cada cosa: la bitácora, las decisiones, el historial de sesiones, las tareas y las specs. El usuario sale de `git config user.name` (`rogermasias`, el mismo que en GitHub), y el hook `SessionStart` lo muestra en cada sesión. Solo el nombre de usuario, nunca el email, porque el repositorio irá a GitHub. |
| [0024](docs/decisiones/0024-implementacion-en-bucle.md) | Implementación en bucle: especificador, tester, generador y evaluador | ✅ Aceptada | `/implementar` dirige un bucle por tarea. El agente principal hace de especificador y escribe la ficha de la tarea. Tres subagentes con el contexto limpio: el tester (Sonnet) escribe los tests en rojo, el generador (Sonnet) escribe el código y el evaluador (Opus) revisa. Los hallazgos vuelven al generador, y el tester y el evaluador solo revisan el último cambio, con la suite entera en cada vuelta. Como máximo, tres vueltas de corrección por tarea. Así, quien escribe el test no escribe el código, quien evalúa no ha escrito nada y Sonnet gasta menos cuota. Mantiene la 0020 entera. |
| [0025](docs/decisiones/0025-carpeta-specs.md) | Specs en la carpeta `specs/`, una carpeta numerada por spec | ✅ Aceptada | Todas las specs juntas en `specs/NNN-<funcionalidad>/`, con las fichas de sus tareas en `fichas/`, y un índice (`specs/README.md`) con el estado de cada una: `Borrador`, `Aprobada`, `En curso`, `Implementada`, `Aplazada` o `Descartada`. Así se ve qué specs se hacen y cuáles no, y las descartadas no se pierden. Sustituye en parte a la 0007 (antes, las specs iban dentro de cada fase). |

## Seguridad

| Nº | Decisión | Estado | Resumen |
|---|---|---|---|
| [0013](docs/decisiones/0013-ssdlc.md) | SSDLC explícito | ✅ Aceptada | Seguridad en cada etapa: requisitos de seguridad en la spec, amenazas en el diseño, codificación segura, verificación (bandit, pip-audit, `/revision-seguridad`) y CI. *Shift-left*, no auditoría al final. |
| [0016](docs/decisiones/0016-byok-en-el-cliente.md) | BYOK en el cliente (y Ollama en local) | ✅ Aceptada | La clave de IA del jugador se guarda en el almacén de credenciales del sistema operativo y nunca sale de su equipo ni llega a nuestro servidor. La generación corre en el cliente, todo lo generado se valida (esquema y reglas del dominio) y el servidor lo revalida. La IA es opcional, con un generador procedimental de respaldo. Ollama en local, sin clave y solo `localhost` por defecto, sirve para jugar, desarrollar y probar sin coste; el CI usa un generador falso. Controles de OWASP GenAI LLM Top 10 2026. |

## Pendiente de confirmar por el autor

Ninguna.
