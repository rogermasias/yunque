# Fase 0 – Cimientos

| | |
|---|---|
| **Estado** | En curso |
| **Inicio** | 2026-12-17 |
| **Tareas** | [tareas.md](tareas.md) |

## Contexto

TFM del Máster de Desarrollo con IA (BIG School). El TFM debe demostrar lo trabajado en el máster: SDD, SOLID, Clean Architecture, testing/TDD, calidad, seguridad (OWASP), DevSecOps, CI/CD, ADRs y desarrollo con agentes de IA (CLAUDE.md, skills).

El proyecto es un **videojuego pixel art, un RPG por turnos**. El diseño del juego **no forma parte de la Fase 0**: se pensará con calma y tendrá su propia fase.

## Objetivo

La Fase 0 monta **los cimientos** del proyecto:
- el plan;
- `CLAUDE.md` y las skills;
- las herramientas de calidad y seguridad;
- la estructura con Clean Architecture;
- un esqueleto andante mínimo, que demuestra que todo funciona.

## Decisiones tomadas

| Tema | Decisión |
|---|---|
| Lenguaje | Python **3.12** (instalado; tiene wheels para Pyxel y FastAPI; 3.15 es demasiado nuevo) |
| Gestor de entorno y dependencias | **uv** (no está instalado: `winget install astral-sh.uv`, previa confirmación), **con plan de salida**: el proyecto también se instala con `venv` y `pip`, desde un `requirements-lock.txt` con hashes que se mantiene al día solo, y el CI lo comprueba (0005 y 0027) |
| Motor del juego | **Pyxel**: pixel art, editor de recursos integrado, export a web |
| Parte online (para OWASP) | **Backend API con FastAPI**: cuentas, ranking, partidas en la nube y repositorio de mundos. Se hará en una fase futura |
| API del servidor | **API REST pública** (FastAPI, `/api/v1`): el cliente se conecta y se desconecta; abierta a otras aplicaciones con las mismas reglas; todo exige cuenta; autenticación intercambiable; OWASP API Security Top 10 2023. Fase futura (0019) |
| Contrato de la API | **OpenAPI**: primero, un borrador en la spec; después, generado desde el código por FastAPI, versionado y comprobado con un test. Swagger solo en desarrollo y documentación estática pública. Sin dependencias nuevas. Fase futura (0022) |
| Persistencia | **Dos bases de datos**: SQLite en local (el juego siempre juega en local) y PostgreSQL como repositorio de mundos autorizados, con moderación. Fase futura (0017) |
| Alojamiento del servidor | **Railway**, con la API y PostgreSQL juntos en una red privada, y un VPS en la UE como plan B. Coste mínimo: desarrollo en local con `docker compose` y despliegue solo para la demo y la defensa. Fase futura (0023) |
| Generación con IA | **Genkit** con la IA del jugador (BYOK) u **Ollama** en local; la clave nunca sale de su equipo. Fase futura (0015 y 0016) |
| Tests | **TDD con IA, ligado al SDD**: rojo → verde → refactor, al menos un test por criterio EARS, pirámide de tests con *fakes* de los puertos, cobertura del 80 % en líneas y ramas y del 100 % en el dominio, `core/` (0020 y 0026), y tests unitarios en el pre-commit |
| Implementación | **En bucle**: el agente principal especifica cada tarea en una ficha; el tester (Sonnet) escribe los tests en rojo, el generador (Sonnet) escribe el código y el panel de evaluación revisa. Solo se revisa el último cambio, con la suite entera, y hay un máximo de tres vueltas de corrección por tarea (0024) |
| Evaluación | **Panel**: el evaluador funcional (Opus) siempre, y los de arquitectura (Sonnet) y seguridad (Opus) según el riesgo de la tarea. Un verificador (Opus) intenta refutar cada hallazgo, y solo los confirmados vuelven al generador, si se puede con un test de regresión en rojo. Al final de la spec, el panel completo (0031) |
| Ramas | **Una rama por spec**, `spec/NNN-<funcionalidad>`, y una sola abierta a la vez. Claude hace un commit por tarea en la rama, sin coautor, y la sube a GitHub. El unificador comprueba la lista de integración, y el merge a `main` solo se hace cuando el autor dice "integra" (0030) |
| Paquetes | **Tres paquetes en el workspace**: `core/` (las reglas del juego, en Python puro y sin dependencias), `game/` (el cliente Pyxel) y `server/` (el backend). Los dos últimos dependen de `core/` y no se importan entre sí, así que el servidor valida con las mismas reglas sin instalar Pyxel (0026) |
| Código reutilizable | **Una carpeta `shared/` por capa**: los componentes de UI con Pyxel en `presentation/shared/`, las utilidades de E/S en `infrastructure/shared/`, lo común de los casos de uso en `application/shared/` y lo común del dominio en `core/.../shared/`. Va allí lo genérico, que no importa nada del resto de su capa, y lo específico pasa allí con su segundo uso. Lo comprueba import-linter (0032) |
| Esqueleto andante | **La pantalla de carga y, después, el movimiento por la cuadrícula**, en dos specs: `001-pantalla-de-carga` y `005-movimiento-en-cuadricula`. Una criatura en pixel art, solo imagen y nombre, elegida al azar de un catálogo validado; hoy, una provisional dibujada por Claude (0033) |
| Dibujos de las criaturas | **Datos, no un recurso binario**: filas de texto, un carácter por píxel. El catálogo vive en memoria, definido en el código, y más adelante en SQLite (0035) |
| Riesgos aceptados | **De la spec 001**: eran que el jugador modificara los ficheros de su copia y que `assets/` se buscara junto al código (0034). Sin ficheros de criaturas, dejan de aplicarse (0035) |
| Specs | **Carpeta `specs/` en la raíz**, con una carpeta numerada por spec (y sus fichas) y un índice con el estado de cada una: hechas, en curso, aplazadas o descartadas (0025) |
| Tamaño de las specs | **Una sola capacidad por spec**, que se cuenta en una frase, se prueba a mano y se integra por sí sola (0036) |
| Fuente y recursos | **PixelMplus10**, con tildes, y los recursos dentro del paquete, en `game/src/yunque/assets/` (0037) |
| Inicio de sesión | **Local, con correo y contraseña**: solo se guarda el hash, con Argon2id. Cuentas en memoria y una de desarrollo desde variables de entorno (0038) |
| Capturas de Pyxel | **Anuladas en las pantallas con datos sensibles**, que se declaran privadas; en el resto del juego se conservan (0039) |
| Toolbar | **Una barra común a las pantallas**, con los botones que elige cada una: ajustes, usuario y modo online. Con ratón y con teclado (0040) |
| Modelo para las specs | **Opus en High**, fijado en la cabecera de `/spec` (0041) |
| Método | **Automatismos de documentación**: reglas estables, automatismos y matriz de propagación en `CLAUDE.md`, hook `SessionStart`, bitácora por bloques y `/coherencia` (0018) |
| Autoría | **Usuario de Git en todos los registros** (`git config user.name`, que muestra el hook): bitácora, decisiones, historial de sesiones, tareas y specs. Solo el nombre de usuario, nunca el email (0021) |
| Control de versiones | **Git local**, rama `main`, con el primer commit hecho por el autor (2026-12-23). Remoto: el repositorio **privado `yunque`** de la cuenta `rogermasias`, creado vacío y con SHA-1. Los commits siguen con el correo de esa cuenta (tareas 3 y 6; 0029) |
| Licencia | **AGPL-3.0** para el código; los recursos del juego y el nombre Realmsmith, con todos los derechos reservados (0029) |
| Nombre | **Realmsmith** (comercial, lo que ve el jugador) y **`yunque`** (interno, en los paquetes: `yunque`, `yunque_core` y `yunque_server`). No se mezclan: el comercial se puede cambiar sin tocar el código. Falta comprobar las marcas en TMview (0028) |
| Género | RPG por turnos; el diseño va en una fase futura |
| Ubicación | Todo dentro de la carpeta `TFM/` |
| Idiomas | Código en inglés; documentación y plan en español |

## Estructura objetivo de la carpeta TFM

```
TFM/
├── CLAUDE.md                 ← contexto y reglas para el agente
├── CONTINUIDAD.md            ← punto de continuidad entre sesiones (/cierre)
├── DECISIONES.md             ← resumen de todas las decisiones
├── README.md                 ← qué es, cómo instalar y ejecutar, y la licencia de los recursos
├── LICENSE                   ← AGPL-3.0, texto oficial (decisión 0029)
├── pyproject.toml            ← workspace de uv y configuración de las herramientas
├── uv.lock                   ← versiones exactas, para uv
├── requirements-lock.txt     ← las mismas, con hashes, para pip (exportado; decisión 0027)
├── .pre-commit-config.yaml   ← quality gate local (equivalente a Husky)
├── .gitignore  .gitattributes  .env.example
├── .claude/
│   ├── settings.json         ← hook SessionStart (usuario de Git y CONTINUIDAD.md), permisos de Git del bucle y, con la tarea 5, permisos de calidad
│   ├── agents/               ← tester, generador, panel de evaluación y unificador (bucle de /implementar)
│   └── skills/
│       ├── README.md         ← índice: una línea por skill y por agente
│       └── <skill>/          ← SKILL.md y sus plantillas
├── .github/workflows/ci.yml  ← CI: lint, tipos, tests, arquitectura, seguridad
├── plan/                     ← QUÉ y CUÁNDO: fases y tareas
├── specs/                    ← specs SDD: NNN-<funcionalidad>/ con sus fichas, e índice con su estado
├── docs/                     ← CÓMO y POR QUÉ
│   ├── decisiones/           ← detalle de cada decisión (formato ADR)
│   ├── arquitectura/         ← capas y diagramas (Mermaid)
│   ├── seguridad/            ← modelo de amenazas y matriz OWASP
│   ├── entorno/              ← instalar y ejecutar sin uv (0027); Git y GitHub (0029)
│   └── bitacora-ia/          ← registro de sesiones con IA (material para la memoria)
├── core/                     ← reglas del juego (domain), compartidas (paquete de uv, decisión 0026)
│   ├── src/yunque_core/      ← reglas puras: sin dependencias, sin Pyxel ni E/S
│   │   └── shared/           ← lo común a varios módulos del dominio (decisión 0032)
│   └── tests/
├── game/                     ← cliente Pyxel (paquete de uv); depende de core
│   ├── src/yunque/           ← nombre interno del juego (decisión 0028)
│   │   ├── application/      ← casos de uso y puertos (typing.Protocol)
│   │   │   └── shared/       ← lo común a varios casos de uso (decisión 0032)
│   │   ├── infrastructure/   ← adaptadores: guardado, config/env y, más adelante, cliente HTTP
│   │   │   └── shared/       ← rutas seguras, JSON validado… (decisión 0032)
│   │   ├── presentation/     ← Pyxel: escenas, input, render
│   │   │   └── shared/       ← componentes de UI: botón, panel, menú… (decisión 0032)
│   │   └── main.py           ← composition root (inyección de dependencias)
│   ├── assets/               ← .pyxres (sprites, mapas, sonido)
│   └── tests/{unit,integration}/
└── server/                   ← backend FastAPI; depende de core (fase futura, no en la Fase 0)
```

Hoy, `core/`, `game/` y `server/` solo tienen su `README.md`. El resto llega con las tareas 4 y 10, y `server/` con su fase.

**Regla de dependencias (Clean Architecture):**
- el dominio (`core`) no depende de nada;
- `application` depende solo de `core`;
- `infrastructure` y `presentation` dependen de `application` y de `core`;
- `game` y `server` no se importan entre sí;
- Pyxel solo puede aparecer en `presentation`, y el servidor nunca lo instala;
- dentro de cada capa, `shared/` no importa nada del resto de su capa: el resto de la capa usa `shared/`, y no al revés (decisión 0032). Las carpetas `shared/` se crean cuando hay algo que poner.

## Tareas

Resumen. El detalle y el estado de cada tarea están en [tareas.md](tareas.md).

1. Guardar el plan en `plan/` como Fase 0.
2. Completar `plan/`: visión global y requisitos transversales.
3. Git: repositorio, `.gitignore` y `.gitattributes`.
4. uv y workspace con Python 3.12 y dependencias.
5. Herramientas de calidad: ruff, mypy, pytest-cov, import-linter, pre-commit.
6. Repositorio en GitHub y CI con GitHub Actions.
7. `docs/`: registro de decisiones, arquitectura y bitácora de IA.
8. `CLAUDE.md`.
9. Skills y agentes del proyecto, y `.claude/settings.json`.
10. Esqueleto andante con Pyxel: la pantalla de carga y el movimiento por la cuadrícula, en dos specs (decisión 0033).
11. Cierre de la Fase 0.

## Skills del proyecto (`.claude/skills/`)

| Skill | Tipo | Qué hace |
|---|---|---|
| `fase` | Gestión | Crea o actualiza una carpeta de fase desde la plantilla y refresca el índice de `plan/README.md` |
| `spec` | Gestión (SDD) | Crea o actualiza la spec de una funcionalidad en `specs/NNN-<funcionalidad>/`: `requirements.md` (EARS), `design.md` (con seguridad SSDLC) y `tasks.md`, y su fila en el índice `specs/README.md` |
| `estado` | Gestión | Lee `plan/` y el índice de `specs/`, y resume qué está hecho, qué está en curso, qué sigue y qué bloquea |
| `decision` | Gestión | Registra una decisión importante en `docs/decisiones/`, actualiza el resumen y la propaga según la matriz de `CLAUDE.md` |
| `bitacora` | Gestión | Anota, por bloques y durante la sesión, el trabajo con IA (qué se pidió, qué se hizo, qué se corrigió) para la memoria |
| `coherencia` | Gestión | Comprueba que la documentación es coherente y está al día: enlaces, rangos, estados, tablas de skills y agentes, índice de specs, nombres canónicos y sesión del día |
| `cierre` | Gestión | Cierra la sesión: plan, decisiones, bitácora, `CONTINUIDAD.md` al día y `/coherencia` |
| `implementar` | Desarrollo | Implementa una spec en bucle y en su rama (decisiones 0024, 0030 y 0031): el agente principal escribe la ficha de cada tarea y dirige al tester, al generador y al panel de evaluación → commit en la rama → panel final y unificador → merge cuando el autor dice "integra" |
| `revision-arquitectura` | Calidad | Revisa Clean Architecture y SOLID y ejecuta `lint-imports` |
| `revision-seguridad` | Seguridad | Revisión OWASP Top 10 2025 (API Top 10 2023 cuando exista el backend y GenAI LLM Top 10 2026 cuando exista la generación con IA), con bandit y pip-audit. Se basa en la skill `owasp-api-security` del módulo 10 del máster |

## Agentes del proyecto (`.claude/agents/`)

Subagentes del bucle de `/implementar` (decisiones 0024, 0030 y 0031). Empiezan con el contexto limpio y solo revisan el último cambio. Ninguno hace commits.

| Agente | Modelo | Qué hace |
|---|---|---|
| `tester` | Sonnet | Escribe los tests en rojo de la ficha, verifica el cambio del generador (suite entera, casos límite y casos negativos) y convierte cada bug confirmado en un test de regresión en rojo |
| `generador` | Sonnet | Crea la interfaz, escribe el código mínimo hasta el verde, refactoriza y corrige solo los hallazgos confirmados. Nunca toca los tests |
| `evaluador` | Opus | Evaluación funcional, en todas las vueltas: criterios, lógica, casos límite, errores y calidad de los tests y del código. Solo lee |
| `evaluador-arquitectura` | Sonnet | Capas, regla de dependencias, puertos, SOLID y `lint-imports`, si la ficha lo activa y en el panel final. Solo lee |
| `evaluador-seguridad` | Opus | OWASP, codificación segura, controles de `design.md` y bandit, si la ficha lo activa y en el panel final. Solo lee |
| `verificador` | Opus | Intenta refutar cada hallazgo y lo da por confirmado, plausible o descartado, siempre con evidencia. Solo lee |
| `unificador` | Sonnet | Al terminar la spec, comprueba la lista de integración de su rama y prepara el informe y el mensaje del merge. No une nada. Solo lee |

## Decisiones relacionadas

Las decisiones 0001 a 0041 se tomaron en esta fase. Ocho están sustituidas en parte:
- la 0033 y la 0034, por la 0035, que guarda los dibujos como datos y deja el catálogo en memoria. La 0033, también por la 0036, que cambia el número y el orden de la spec de la cuadrícula;
- la 0036, por la 0038, que vuelve a cambiar ese número. La 0038, por la 0040, que lo cambia otra vez: ahora es la 005;
- la 0004, por la 0026, que lleva el dominio a `core/`;
- la 0008, por la 0033, que convierte el esqueleto andante en la pantalla de carga y el movimiento por la cuadrícula;
- la 0007, por la 0025, que cambia dónde viven las specs;
- la 0024, por la 0030, que añade la rama por spec, los commits del bucle y la integración, y por la 0031, que cambia el evaluador único por un panel.

Ver el [resumen de decisiones](../../DECISIONES.md).

Las decisiones 0015 a 0017 (generación con IA, BYOK con Ollama y las dos bases de datos), la 0019 (API REST pública), la 0022 (su contrato OpenAPI) y la 0023 (alojamiento del servidor) se planifican en la Fase 0, pero se implementan en fases futuras: la Fase 0 no cambia de alcance.

## Riesgo: la carpeta está en Synology Drive

Hay que excluir de la sincronización `.venv`, `__pycache__`, `.pytest_cache`, `.mypy_cache` y `.ruff_cache`, porque son miles de ficheros. Conviene usar GitHub (repositorio privado) como copia de seguridad real del código.

La carpeta `.git` también se sincroniza. Si dos equipos trabajan a la vez sobre el repositorio, Synology puede crear copias en conflicto de sus ficheros internos y dañarlo. Hay que trabajar desde un solo equipo cada vez hasta que el repositorio esté en GitHub.

## Criterios de salida

- [ ] `uv run pytest --cov` en verde, con cobertura ≥ 80 % de líneas y ramas y del 100 % en el dominio, `core/` (decisiones 0020 y 0026).
- [ ] `ruff check`, `ruff format --check` y `mypy` sin errores.
- [ ] `uv run lint-imports` en verde. Para comprobar que los contratos funcionan, importar `pyxel` a propósito en `core` o en `application` debe hacerlo fallar, y también importar una escena desde `presentation/shared/` (decisión 0032).
- [ ] `bandit` y `pip-audit` sin hallazgos.
- [ ] `pre-commit run --all-files` en verde.
- [ ] El proyecto se instala sin uv, con `venv` y `pip` desde `requirements-lock.txt`, y pasa los tests: lo comprueba un job del CI (decisión 0027).
- [ ] El esqueleto andante abre la ventana de Pyxel, muestra la pantalla de carga con la criatura caminando y, después, el jugador mueve la criatura por la cuadrícula (decisión 0033).
- [ ] La lógica del esqueleto andante se ha hecho con TDD (rojo → verde → refactor), en bucle (decisión 0024) y a partir de sus dos specs en `specs/`. Sus fichas y la bitácora lo recogen.
- [ ] Cada spec del esqueleto andante se ha implementado en su rama (`spec/001-pantalla-de-carga` y `spec/005-movimiento-en-cuadricula`), con un commit por tarea, el panel de evaluación y el unificador, y se ha integrado en `main` cuando el autor dijo "integra" (decisiones 0030 y 0031).
- [ ] Las skills y los agentes aparecen en Claude Code (`/agents` muestra el `tester`, el `generador`, el `evaluador`, el `evaluador-arquitectura`, el `evaluador-seguridad`, el `verificador` y el `unificador`). `/estado` resume correctamente el plan.
