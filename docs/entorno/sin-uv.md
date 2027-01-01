# Instalar y ejecutar el proyecto sin uv (plan de salida)

El proyecto usa **uv** por facilidad ([decisión 0005](../decisiones/0005-uv-monorepo.md)), pero no depende de él: también se instala y se ejecuta solo con las herramientas estándar de Python, `venv` y `pip` ([decisión 0027](../decisiones/0027-plan-de-salida-de-uv.md)).

> **Estado:** probado a mano el 2026-12-29 (tarea 4), en un entorno limpio: la instalación, los tests, ruff, mypy, import-linter y bandit funcionan sin uv. Arrancar el juego (`python -m yunque`, spec 001) todavía no se ha probado sin uv. Desde la tarea 6, el CI comprobará estos pasos en cada cambio. Si algo no funciona tal como está escrito aquí, se corrige este documento.

## Cuándo se usa

- Para instalar el proyecto en un equipo sin uv: el tribunal, otro ordenador o una imagen Docker.
- Si hubiera que dejar uv: porque deja de mantenerse, cambia de licencia o tiene un fallo de seguridad sin corregir. Ver el apartado 4.

## Qué lo hace posible

- **`pyproject.toml` estándar:** pip lee los metadatos y las dependencias (`[project]`), y las secciones propias de uv (`[tool.uv.workspace]` y `[tool.uv.sources]`) las ignora.
- **`requirements-lock.txt`:** las versiones exactas y los hashes de todas las dependencias, en el formato estándar de pip. Lo exporta uv desde `uv.lock`, y está siempre al día (apartado 3).
- **Job "sin uv" en el CI:** comprueba en cada cambio que estos pasos funcionan.

## 1. Instalar sin uv

Solo hace falta **Python 3.12** y Git.

En Windows (PowerShell), desde la raíz del proyecto:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --require-hashes -r requirements-lock.txt
python -m pip install --no-deps -e ./core -e ./game
```

En Linux o macOS, solo cambian las dos primeras líneas:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

Por qué son dos instalaciones:

1. La primera instala las dependencias desde el lock, **comprobando el hash de cada paquete**. Así, nadie puede colar una versión manipulada (OWASP A03).
2. La segunda instala los paquetes del proyecto (`core` y `game`) en modo editable. pip no admite paquetes editables en el modo hash, y sus dependencias ya están instaladas, así que van aparte y con `--no-deps`.

Como con uv, la carpeta `.venv` no se sincroniza con Synology Drive ni se versiona.

### La cuenta de desarrollo

Sin uv no se lee el fichero `.env`: las dos variables se definen en la terminal antes de arrancar el juego, y solo duran mientras esa terminal siga abierta. La contraseña va entre comillas simples y no puede llevar apóstrofos (`'`).

En PowerShell:

```powershell
$env:YUNQUE_DEV_EMAIL = 'tu-correo@example.com'
$env:YUNQUE_DEV_PASSWORD = '<tu-contraseña>'
python -m yunque
```

En Linux o macOS:

```bash
export YUNQUE_DEV_EMAIL='tu-correo@example.com'
export YUNQUE_DEV_PASSWORD='<tu-contraseña>'
python -m yunque
```

La terminal puede guardar estos comandos en su historial: usa una contraseña inventada solo para desarrollo.

## 2. Comandos del día a día

Con el entorno activado:

| Con uv | Sin uv |
|---|---|
| `uv sync` | Las dos instalaciones del apartado 1 |
| `uv run --env-file .env --package yunque python -m yunque` | `python -m yunque`, con las variables definidas en la terminal |
| `uv run pytest --cov` | `python -m pytest --cov` |
| `uv run ruff check .` y `uv run ruff format --check .` | `ruff check .` y `ruff format --check .` |
| `uv run mypy` | `mypy` |
| `uv run lint-imports` | `lint-imports` |
| `uv run bandit -r core/src game/src` | `bandit -r core/src game/src` |
| `uv run pip-audit --skip-editable` | `pip-audit --skip-editable` |
| `uv run pre-commit run --all-files` | No hay equivalente: los hooks llaman a `uv run`. Sin uv, se ejecutan a mano los comandos de arriba |

## 3. Cómo se mantiene al día `requirements-lock.txt`

- **Nunca se edita a mano.** Lo genera uv desde `uv.lock`:

  ```bash
  uv export --frozen --all-packages --all-groups --no-emit-workspace --format requirements-txt -o requirements-lock.txt
  ```

  - `--all-packages`: las dependencias de todos los paquetes del workspace;
  - `--all-groups`: también las de desarrollo;
  - `--no-emit-workspace`: sin los propios paquetes del proyecto, que se instalan aparte;
  - los hashes se incluyen por defecto.

  Opciones comprobadas en la tarea 4, con uv 0.14.
- **Se regenera solo:** el hook `uv-export` del pre-commit lo vuelve a exportar cada vez que cambia `uv.lock`, y se versiona en el mismo commit.
- **Se comprueba en el CI:** el pre-commit también corre en el CI, así que un lock desfasado lo hace fallar. Además, el job "sin uv" instala el proyecto con los pasos del apartado 1 y pasa los tests.

## 4. Si hubiera que dejar uv del todo

1. **No hay prisa.** El uv instalado sigue funcionando, y sus versiones siguen publicadas en PyPI. El cambio se planifica con calma.
2. **Se registra una decisión nueva**, que sustituye en parte a la 0005: qué herramienta genera el lock a partir de entonces.
3. **Se instala con los pasos del apartado 1.** El lock estándar ya está en el repositorio, así que se puede seguir trabajando desde el primer día.
4. **Se elige la herramienta estándar para regenerar el lock** cuando cambien las dependencias. Hoy sería `pip-tools` (`pip-compile --generate-hashes`) o, cuando esté asentado, `pip lock`, que genera el formato estándar nuevo `pylock.toml` (PEP 751). Hay que comprobar que resuelve bien los paquetes locales (`game` depende de `core`).
5. **Se quita lo propio de uv:** `[tool.uv.workspace]` y `[tool.uv.sources]` de los `pyproject.toml`, `uv.lock` y el hook `uv-export`.
6. **Se cambian los comandos** de `CLAUDE.md`, de los agentes y de las skills (`uv run …` por los del apartado 2), y el job "sin uv" pasa a ser el principal del CI.
7. **Se comprueba la documentación** con `/coherencia` y se anota en la bitácora.

## Pendiente para fases futuras

- **Servidor (`server/`):** su imagen Docker necesitará un lock solo con sus dependencias, sin Pyxel. Se resolverá en su fase, con estas mismas reglas.
