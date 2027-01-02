# Fase 0 – Tareas

Estados: `Pendiente` · `En curso` · `Hecho` · `Descartado` · **Usuario:** usuario de Git que hizo la tarea o la está haciendo (decisión 0021)

| # | Tarea | Estado | Usuario |
|---|---|---|---|
| 1 | Guardar el plan en `plan/` como Fase 0 | Hecho (2026-12-17) | `rogermasias` |
| 2 | Completar `plan/` (visión global y requisitos transversales) | En curso | `rogermasias` |
| 3 | Git: repositorio, `.gitignore` y `.gitattributes` | Hecho (2026-12-23) | `rogermasias` |
| 4 | uv y workspace | Hecho (2026-12-29) | `rogermasias` |
| 5 | Herramientas de calidad | Hecho (2026-12-29) | `rogermasias` |
| 6 | Repositorio en GitHub y CI con GitHub Actions | En curso | `rogermasias` |
| 7 | `docs/`: decisiones, arquitectura y bitácora | En curso | `rogermasias` |
| 8 | `CLAUDE.md` | Hecho (2026-12-17) | `rogermasias` |
| 9 | Skills y agentes del proyecto | En curso | `rogermasias` |
| 10 | Esqueleto andante con Pyxel: pantalla de carga y movimiento por la cuadrícula | En curso | `rogermasias` |
| Spec 001 | [`pantalla-de-carga`](../../specs/001-pantalla-de-carga/requirements.md) (tarea 10) | Hecho (2026-12-30) | `rogermasias` |
| Spec 002 | [`textos-multiidioma`](../../specs/002-textos-multiidioma/requirements.md) | Hecho (2026-12-30) | `rogermasias` |
| Spec 003 | [`inicio-de-sesion`](../../specs/003-inicio-de-sesion/requirements.md) | Integrada en `main` | `rogermasias` |
| Spec 004 | [`toolbar`](../../specs/004-toolbar/requirements.md) | Aprobada | `rogermasias` |
| 11 | Cierre de la Fase 0 | Pendiente | — |

## Detalle

### 1. Guardar el plan — Hecho
- [x] Crear `plan/README.md` (índice y funcionamiento por fases).
- [x] Crear `plan/fase-00-cimientos/README.md` y `tareas.md`.

### 2. Completar `plan/` — En curso
- [x] Plantillas: viven dentro de las skills (`fase`, `spec`, `decision`, `bitacora`), no en `plan/_plantillas/` (decisión [0010](../../docs/decisiones/0010-skills-en-el-proyecto.md)).
- [x] Carpeta `specs/` en la raíz, con su índice [specs/README.md](../../specs/README.md): una carpeta numerada por spec y el estado de cada una (decisión [0025](../../docs/decisiones/0025-carpeta-specs.md), 2026-12-28).
- [ ] `plan/00-global/vision.md`: objetivo, alcance y lo que queda fuera.
- [ ] `plan/00-global/requirements.md`: requisitos transversales de arquitectura, calidad y seguridad, en formato SDD/EARS (se citan como `global R<n>.<m>`).

### 3. Git — Hecho
- [x] `git init -b main`: rama `main`, como en GitHub, aunque la configuración del equipo crea `master` (2026-12-23).
- [x] `.gitignore`: `.venv`, `__pycache__`, `.env` (salvo `.env.example`), cachés, cobertura, `.claude/settings.local.json`, ficheros de Synology y del sistema operativo.
- [x] `.gitattributes`: LF en el repositorio, CRLF para los scripts de Windows y binarios para los recursos de Pyxel.
- [x] Primer commit (`2303bc2`), hecho por el autor el 2026-12-23. La IA preparó el mensaje, como él pidió.
- Sin remoto hasta el 2026-12-28. La conexión con GitHub va en la tarea 6 (decisión 0029).

### 4. uv y workspace — Hecho
- [x] Carpetas de los tres paquetes, solo con su `README.md`: `core/` (reglas del juego), `game/` (cliente Pyxel) y `server/` (backend, fase futura). Decisión [0026](../../docs/decisiones/0026-paquete-core-compartido.md), pedida por el autor (2026-12-28).
- [x] Instalar uv (`winget install astral-sh.uv`), **previa confirmación**.
- [x] Plan de salida de uv, pedido por el autor: decisión [0027](../../docs/decisiones/0027-plan-de-salida-de-uv.md) y los pasos en [docs/entorno/sin-uv.md](../../docs/entorno/sin-uv.md) (2026-12-28).
- [x] Nombre del juego, pedido por el autor: interno `yunque` y comercial Realmsmith (decisión [0028](../../docs/decisiones/0028-nombre-del-juego.md), 2026-12-28). Se decidió antes de crear los paquetes para no tener que renombrarlos.
- [x] `pyproject.toml` raíz con el workspace y los paquetes `core/` (`yunque_core`) y `game/` (`yunque`), fijados a Python 3.12. `core/` sin dependencias; `game/` depende de `core/`. `server/` entra en el workspace en su fase.
- [x] Los `pyproject.toml`, en formato estándar (decisión 0027): `[project]` (PEP 621), `[dependency-groups]` (PEP 735) y `hatchling` como sistema de empaquetado, **previa confirmación**. Lo único propio de uv: `[tool.uv.workspace]`, `[tool.uv.sources]` y `uv.lock`.
- [x] `requirements-lock.txt` exportado con hashes (`uv export`) y versionado junto a `uv.lock`.
- [x] Probar a mano los pasos de `docs/entorno/sin-uv.md` en un entorno limpio, y corregir el documento si algo no funciona tal como está escrito.
- [x] Dependencias de `game/`: `pyxel`.
- [x] Dependencias de desarrollo: `pytest`, `pytest-cov`, `ruff`, `mypy`, `import-linter`, `bandit`, `pip-audit`, `pre-commit`, `detect-secrets`.

### 5. Herramientas de calidad — Hecho
- [x] ruff (lint y formato), con la regla de complejidad C901 y un máximo de 10 (decisión 0020).
- [x] mypy en modo `strict`.
- [x] pytest con cobertura de líneas y ramas: mínimo del 80 % global y del 100 % en el dominio, `core/` (decisiones 0020 y 0026).
- [x] import-linter: contrato de capas de `game/`; `core` sin imports de `game`, `server` ni librerías externas; `game` y `server` independientes entre sí; y `pyxel` prohibido en `core` y en `application` (decisión 0026). Además, en cada capa, `shared/` sin imports del resto de su capa (decisión 0032).
- [x] `.pre-commit-config.yaml` con ruff, mypy, detect-secrets y los tests unitarios. La suite completa con cobertura, en el pre-push y en el CI (decisión 0020).
- [x] Hook `uv-export` en el pre-commit, que regenera `requirements-lock.txt` cada vez que cambia `uv.lock` (decisión 0027), **previa confirmación**.
- [x] Hooks locales en el pre-commit, con las versiones de `uv.lock`: necesitan uv. Cobertura del 100 % de `core/` comprobada en el pre-push. Probado en positivo y en negativo (un `import pyxel` en `application` y una clave falsa se rechazan) (2026-12-29).
- El contrato de `shared/` se añade a `pyproject.toml` con la tarea de cada spec que cree una carpeta `shared/`, porque import-linter falla si el módulo no existe. Es un contrato `forbidden` de `<capa>.shared` a `<capa>.*`.

### 6. Repositorio en GitHub y CI — En curso
- [x] Repositorio, licencia e identidad de los commits, pedido por el autor: decisión [0029](../../docs/decisiones/0029-repositorio-licencia-e-identidad.md) y los pasos en [docs/entorno/git-y-github.md](../../docs/entorno/git-y-github.md) (2026-12-28).
- [x] `LICENSE` con el texto oficial de la AGPL-3.0, descargado de gnu.org y sin cambios, y un `README.md` en la raíz que presenta Realmsmith (la idea, lo que ofrecerá y la hoja de ruta), cómo se construye, cómo instalarlo y que los recursos y el nombre quedan fuera de la licencia. Pedidos por el autor (2026-12-28).
- [x] Repositorio privado `yunque` en la cuenta `rogermasias`, vacío y con SHA-1, creado por el autor. Remoto `origin` por SSH (`git@github.com:rogermasias/yunque.git`), añadido a petición del autor, con la conexión comprobada (2026-12-28).
- [x] Primer push (`git push -u origin main`), hecho por el autor (2026-12-28).
- [ ] `.github/workflows/ci.yml` con el quality gate, bandit y pip-audit.
- [ ] Job "sin uv" en el CI: Python 3.12, `venv`, `pip install --require-hashes -r requirements-lock.txt`, los paquetes locales en modo editable y los tests, como en `docs/entorno/sin-uv.md` (decisión 0027).

### 7. `docs/` — En curso
- [x] Registro de decisiones `docs/decisiones/` con su resumen y las decisiones 0001 a 0014 (sesión 1, 2026-12-17).
- [x] Decisiones 0015 a 0017 (generación con IA con Genkit, BYOK con Ollama y dos bases de datos), registradas y aceptadas el 2026-12-21. Se implementan en fases futuras.
- [x] Decisión 0018 (automatismos de documentación), aceptada el 2026-12-21.
- [x] Decisión 0019 (API REST pública en el servidor, con OWASP API Security Top 10 2023), aceptada el 2026-12-23. Se implementa en la fase del backend.
- [x] Decisión 0020 (TDD con IA, ligado al SDD), aceptada el 2026-12-23. Se aplica desde la tarea 5 (quality gates) y la tarea 10 (esqueleto andante).
- [x] Decisión 0021 (autoría de los registros con el usuario de Git), aceptada el 2026-12-23. Se ha aplicado también a todos los registros anteriores.
- [x] Decisión 0022 (OpenAPI como contrato y documentación de la API), aceptada el 2026-12-23. Se implementa en la fase del backend.
- [x] Decisión 0023 (alojamiento del servidor: Railway, con un VPS como plan B), aceptada el 2026-12-24. Se implementa en la fase de despliegue.
- [x] Decisiones 0024 (implementación en bucle: especificador, tester, generador y evaluador) y 0025 (carpeta `specs/`, que sustituye en parte a la 0007), aceptadas el 2026-12-28.
- [x] Decisión 0026 (reglas del juego en el paquete compartido `core/`, que sustituye en parte a la 0004 y amplía la 0005), aceptada el 2026-12-28.
- [x] Decisión 0027 (plan de salida de uv: el proyecto también se instala con pip) y `docs/entorno/sin-uv.md`, aceptada el 2026-12-28.
- [x] Decisión 0028 (nombre del juego: interno `yunque` y comercial Realmsmith), aceptada el 2026-12-28.
- [x] Decisión 0029 (repositorio `yunque` en la cuenta `rogermasias`, licencia AGPL-3.0 y SHA-1) y `docs/entorno/git-y-github.md`, aceptada el 2026-12-28.
- [x] Decisiones 0030 (una rama por spec, commits del bucle e integración con el unificador) y 0031 (panel de evaluación con verificador de hallazgos), que sustituyen en parte a la 0024, aceptadas el 2026-12-28.
- [x] Decisión 0032 (código reutilizable en una carpeta `shared/` por capa), aceptada el 2026-12-28. Se aplica desde la tarea 10.
- [x] Decisión 0033 (el esqueleto andante es la pantalla de carga con una criatura y el movimiento por la cuadrícula, en dos specs), que sustituye en parte a la 0008, aceptada el 2026-12-28.
- [x] Decisión 0034 (riesgos aceptados de la pantalla de carga: ficheros del juego modificables y recursos junto al código), aceptada el 2026-12-29 al aprobar el `design.md` de la spec 001.
- [x] Decisión 0035 (dibujos de las criaturas como datos, en memoria y después en SQLite), aceptada por `rogermasias` el 2026-12-29.
- [x] Decisión 0036 (specs pequeñas, y la cuadrícula pasa a ser la spec 003), aceptada por `rogermasias` el 2026-12-30.
- [x] Decisión 0038 (inicio de sesión local con Argon2id y cuenta de desarrollo; la cuadrícula pasa a ser la spec 004), aceptada por `rogermasias` el 2026-12-30.
- [x] `CONTINUIDAD.md`: punto de continuidad entre sesiones (decisión 0014).
- [x] Revisar con el autor las decisiones en estado `Propuesta`: 0005, 0009 y 0011, aceptadas el 2026-12-17; 0016, aceptada el 2026-12-21.
- [ ] `docs/arquitectura/README.md` con el diagrama de capas.
- [x] Primera entrada de `docs/bitacora-ia/` (2026-12-17).
- [x] Entrada de la sesión 2 en `docs/bitacora-ia/` (2026-12-21).
- [x] Entrada de la sesión 3 en `docs/bitacora-ia/` (2026-12-23).
- [x] Entradas de las sesiones 4 (2026-12-24) y 5 (2026-12-28) en `docs/bitacora-ia/`.
- [x] Entrada de la sesión 6 (2026-12-29) en `docs/bitacora-ia/`.
- [x] Entrada de la sesión 7 (2026-12-30) en `docs/bitacora-ia/`.

### 8. `CLAUDE.md` — Hecho
- [x] Proyecto, stack y mapa de carpetas.
- [x] Regla de dependencias y convenciones.
- [x] Flujo de trabajo: SDD spec-anchored (formato del máster) → TDD → quality gate → actualizar el plan, decisiones y bitácora.
- [x] Registro de decisiones.
- [x] Seguridad (SSDLC) y reglas de codificación segura.
- [x] Comandos y lista de skills.
- [x] Actualizado con las decisiones 0015 a 0017: Stack, mapa de carpetas, capas, reglas de seguridad (bases de datos y BYOK) y OWASP GenAI LLM Top 10 2026 (2026-12-21).
- [x] Reorganizado con la decisión 0018: "Reglas estables", "Automatismos" y "Matriz de propagación" (2026-12-21).
- [x] Procedimiento (paso 4) y comandos ampliados con la decisión 0020: TDD con IA, pirámide de tests, cobertura y la regla de no tocar los tests (2026-12-23).
- [x] Stack, mapa de carpetas y reglas de seguridad de la API ampliados con la decisión 0022: contrato OpenAPI (2026-12-23).
- [x] Stack y reglas de seguridad del despliegue ampliados con la decisión 0023, y regla estable de coste mínimo pero realista (2026-12-24).
- [x] Procedimiento (pasos 3, 4 y 6), mapa de carpetas (`specs/` y `.claude/agents/`), automatismos, matriz y tablas de skills y agentes, con las decisiones 0024 y 0025 (2026-12-28).
- [x] "Arquitectura", mapa de carpetas (`core/`, `game/` y `server/`) y comandos, con la decisión 0026 (2026-12-28).

### 9. Skills y agentes — En curso
- [x] De gestión: `estado`, `fase`, `spec`, `decision`, `bitacora`, `cierre`.
- [x] De desarrollo y revisión: `implementar`, `revision-arquitectura`, `revision-seguridad`.
- [x] `revision-seguridad` y `spec` ajustadas a las decisiones 0015 a 0017: OWASP GenAI LLM Top 10 2026, bases de datos y Ollama (2026-12-21).
- [x] Skill `coherencia`, y `decision`, `bitacora` y `cierre` adaptadas a la decisión 0018 (2026-12-21).
- [x] `.claude/settings.json` con el hook `SessionStart` que carga `CONTINUIDAD.md` (decisión 0018, 2026-12-21).
- [x] Índice `.claude/skills/README.md`, con una línea por skill (2026-12-21).
- [x] `implementar`, `spec` (con sus plantillas) y `coherencia` adaptadas a la decisión 0020: TDD con IA y trazabilidad criterio → test (2026-12-23).
- [x] Autoría con el usuario de Git (decisión 0021): el hook `SessionStart` también muestra el usuario, y `bitacora`, `decision`, `cierre`, `spec`, `implementar`, `fase` y `coherencia` lo registran o lo comprueban (2026-12-23).
- [x] `spec` (con su plantilla `design.md`) y `revision-seguridad` adaptadas a la decisión 0022: sección "Contrato de la API (OpenAPI)" y qué comprobar de API5, API8 y API9 (2026-12-23).
- [x] `revision-seguridad`: qué comprobar del despliegue en A02 (decisión 0023, 2026-12-24).
- [x] Bucle de implementación (decisión 0024, 2026-12-28):
  - agentes `tester` (Sonnet), `generador` (Sonnet) y `evaluador` (Opus) en `.claude/agents/`;
  - `implementar` reescrita como especificador y director del bucle, con la plantilla de la ficha;
  - `spec` (y su plantilla `tasks.md`), `estado`, `coherencia`, `decision`, `revision-arquitectura`, `revision-seguridad` y la plantilla de `fase`, adaptadas a las decisiones 0024 y 0025.
- [x] Ramas por spec y panel de evaluación (decisiones 0030 y 0031, 2026-12-28), pedidos por el autor:
  - agentes nuevos `evaluador-arquitectura` (Sonnet), `evaluador-seguridad` (Opus), `verificador` (Opus) y `unificador` (Sonnet);
  - `evaluador` convertido en evaluador funcional, `tester` con el modo `REGRESIÓN` y `generador` que solo corrige hallazgos confirmados;
  - `implementar` reescrita (rama, panel, verificación, commits, panel final, unificador e integración), con la plantilla de la ficha;
  - `spec` (y su plantilla `tasks.md`), `coherencia`, `cierre`, `revision-arquitectura` y `revision-seguridad`, adaptadas.
- [x] (2026-12-29, spec 001; el verificador actuó tres veces y confirmó los tres hallazgos, así que aún no ha filtrado ningún falso positivo) Probar el bucle en la primera tarea con lógica (tarea 10), fuera del modo plan: que cada agente se lance con su modelo, que las instantáneas con `git write-tree` funcionen, que se respete la regla de no tocar los tests, que la rama, los commits y el push de `spec/*` funcionen y que el verificador filtre los falsos positivos. Medir cuántos agentes actúan por tarea (decisión 0031).
- [ ] Permisos para los comandos de calidad en `.claude/settings.json` (cuando exista la tarea 5).
- [x] Permisos de Git del bucle en `.claude/settings.json` (decisión 0030), confirmados por `rogermasias` el 2026-12-28: el merge, el push a `main`, el borrado de ramas y `git reset --hard` piden permiso siempre; el push forzado y `--no-verify` están prohibidos; y el push de las ramas `spec/*` no pregunta. Reglas para Bash y para PowerShell, probadas una a una (`docs/entorno/git-y-github.md`).

### 10. Esqueleto andante — En curso
Dos specs, en orden y con una sola abierta a la vez (decisión 0033, que sustituye en parte a la 0008):
- [x] Spec `specs/001-pantalla-de-carga/`: al arrancar, el nombre del juego, una criatura en pixel art, elegida al azar de un catálogo en memoria (decisión 0035), que camina de lado a lado, y una barra de progreso; al terminar, el jugador continúa con una tecla. El título de la ventana es el nombre comercial, desde una sola constante de `presentation/` (decisión 0028).
  - [x] `requirements.md` (aprobado por `rogermasias` el 2026-12-28), `design.md` (con los riesgos aceptados de la decisión 0034) y `tasks.md` (15 tareas de implementación), aprobados por `rogermasias` el 2026-12-29.
  - [x] Cambio de la decisión 0035 (dibujos como datos y catálogo en memoria): spec actualizada y aprobada por `rogermasias` el 2026-12-29.
  - [x] El autor sube la spec a `main` (`f536548`).
  - [x] Las criaturas provisionales, dibujadas por Claude como datos (decisión 0035).
  - [x] Implementarla en la rama `spec/001-pantalla-de-carga` (2026-12-29).
  - [x] Integrada en `main` (`98503e3`, 2026-12-30), después de que el autor la probara y dijera "integra". Después de las tareas 4 y 5, con el panel de evaluación (decisiones 0030 y 0031). Ha sido la primera prueba real del bucle.
- [ ] Spec `specs/005-movimiento-en-cuadricula/`, después de la 004 (decisiones 0036, 0038 y 0040): después de la carga, el jugador mueve la criatura por una cuadrícula. Se implementa igual, en la rama `spec/005-movimiento-en-cuadricula`.
- [ ] En las dos, lógica en el dominio (`core/`) y en `application` (`game/`); render e input en `presentation`; unión en `main.py`. La lógica se hace con TDD (rojo → verde → refactor), con *fakes* de los puertos y el 100 % de cobertura en `core/` (decisiones 0020 y 0026). Es el primer ejemplo demostrable del ciclo, y se anota en la bitácora.

### Spec 002 `textos-multiidioma` — Hecho (2026-12-30)
Pedida por `rogermasias` el 2026-12-30, con la decisión 0036. El juego muestra sus textos en el idioma configurado.
- [x] `requirements.md`, `design.md` y `tasks.md`, aprobados el 2026-12-30, y decisión [0037](../../docs/decisiones/0037-fuente-y-recursos-en-el-paquete.md).
- [x] El autor sube la spec a `main` (`c0a07cf`).
- [x] Implementada en la rama `spec/002-textos-multiidioma` (2026-12-30): 5 tareas de código, trazabilidad de los 22 criterios y panel final sin hallazgos.
- [x] Probada a mano por `rogermasias`, en español e inglés, e integrada en `main` (`073c0f8`, 2026-12-30).

### Spec 003 `inicio-de-sesion` — Integrada en `main`
Pedida por `rogermasias` el 2026-12-30, con la decisión [0038](../../docs/decisiones/0038-inicio-de-sesion-local.md). El jugador entra en el juego con su correo y su contraseña, comprobados en local.
- [x] `requirements.md`, `design.md` y `tasks.md` (8 tareas de código), aprobados por `rogermasias` el 2026-12-30.
- [x] El autor sube la spec a `main` (`238166f`).
- [x] Implementarla en la rama `spec/003-inicio-de-sesion`; `argon2-cffi` se instala con la confirmación del autor. Hechas las 9 tareas de código (del 2026-12-30 al 2027-01-01), con `argon2-cffi` instalado tras la confirmación de `rogermasias`; la trazabilidad y el panel final, también hechos, con la tarea 12 (sin capturas de Pyxel en el inicio de sesión, decisión [0039](../../docs/decisiones/0039-capturas-de-pyxel-en-el-inicio-de-sesion.md)).
- [x] Unificador: lista para integrar (2027-01-01).
- [x] El autor la da por buena y pide integrarla (2027-01-01, `2011d01`).

### Spec 004 `toolbar` — Aprobada
Pedida por `rogermasias` el 2027-01-02, con la decisión [0040](../../docs/decisiones/0040-toolbar-como-spec-004.md). El inicio de sesión y «Próximamente» muestran arriba una barra con sus botones, a los que se llega con el ratón o con el teclado.
- [x] `requirements.md`, `design.md` y `tasks.md` (8 tareas de código), aprobados por `rogermasias` el 2027-01-02.
- [ ] El autor sube la spec a `main`.
- [ ] Implementarla en la rama `spec/004-toolbar`.
- [ ] Unificador, prueba a mano del autor e integrarla cuando diga "integra".

### 11. Cierre de la Fase 0 — Pendiente
- [ ] Cumplir todos los criterios de salida del [README](README.md#criterios-de-salida).
- [ ] Actualizar el estado en `plan/README.md`.
