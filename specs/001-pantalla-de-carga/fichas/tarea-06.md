# Ficha — pantalla-de-carga, tarea 06

**Spec:** `specs/001-pantalla-de-carga/` · **Tarea:** 6 de `tasks.md` · **Fecha:** 2026-12-29 · **Usuario:** `rogermasias`

## Objetivo

Crear `resolve_inside`, que convierte una ruta relativa en una ruta real dentro de una carpeta, o la rechaza sin abrir el fichero.

## Criterios

Texto literal de `requirements.md`:

- `pantalla-de-carga R6.4`: SI la ruta del catálogo apunta fuera de la carpeta de recursos del juego, EL Sistema DEBERÁ rechazarla sin abrir el fichero.

## Capas y ficheros

| Capa | Fichero | Nuevo o existente | Qué cambia |
|---|---|---|---|
| `infrastructure` | `game/src/yunque/infrastructure/shared/__init__.py` | Nuevo | Paquete, solo con su docstring |
| `infrastructure` | `game/src/yunque/infrastructure/shared/safe_paths.py` | Nuevo | `resolve_inside` y `UnsafePathError` |
| tests | `game/tests/integration/test_safe_paths.py` | Nuevo | Tests con ficheros en `tmp_path` |
| configuración | `pyproject.toml` (raíz) | Existente | Contrato: `infrastructure.shared` no importa el resto de `infrastructure`. Lo hace el especificador |

## Interfaz

```python
class UnsafePathError(Exception):
    """A path does not stay inside its base folder."""


def resolve_inside(base_dir: Path, relative: str) -> Path:
    """Return the resolved path of ``relative`` inside ``base_dir``."""
```

Reglas:
- Se rechaza, **antes de tocar el sistema de ficheros**, una ruta absoluta o con unidad o raíz, se mire como ruta de Windows o de POSIX (`/x`, `\x`, `C:\x`, `C:x`, `\\servidor\recurso`), y una ruta con el carácter nulo.
- El resto se resuelve con los enlaces (`Path.resolve`) y tiene que quedar **dentro** de `base_dir`, también resuelta. La propia carpeta no vale (`""`, `"."`, `"sub/.."`).
- Un nombre que solo empieza como la carpeta (`assets2` frente a `assets`) está fuera.
- No exige que el fichero exista y nunca lo abre.
- Cualquier error al resolver (`OSError`, `ValueError`, `RuntimeError`) es `UnsafePathError`.
- El mensaje dice qué regla falla y **no incluye la ruta recibida**.

## Tests

| Criterio | Tipo | Qué comprueba | Casos límite y de error |
|---|---|---|---|
| R6.4 | Integración | Ruta válida: devuelve la ruta resuelta | Fichero en la carpeta y en una subcarpeta; fichero que no existe; `sub/../fichero` que no sale |
| R6.4 | Seguridad (negativo) | Se rechaza lo que sale | `../x`, `sub/../../x`, la carpeta hermana `../assets2/x`, `""`, `"."`, `sub/..` |
| R6.4 | Seguridad (negativo) | Se rechazan las rutas absolutas y con unidad | Las de Windows y las de POSIX, en cualquier sistema; también una absoluta que apunta dentro de la carpeta |
| R6.4 | Seguridad (negativo) | Carácter nulo | — |
| R6.4 | Seguridad (negativo) | Un enlace que apunta fuera | Si el sistema no deja crear enlaces simbólicos (Windows sin permiso), el test se salta con su motivo; en Windows se puede probar también con una unión de directorios (`mklink /J`), que no pide permiso |
| R6.4 | Seguridad (negativo) | No abre el fichero | Con `open` sustituido por uno que falla |
| R6.4 | Seguridad (negativo) | El mensaje no incluye la ruta | Con un texto marcador |

Cada test cita su criterio en el docstring. Cobertura del 100 % de `safe_paths.py`.

## Fuera de alcance

- Leer el fichero y sus límites (tarea 7) y el catálogo (tarea 8).
- Nombres reservados de Windows (`NUL`, `CON`): la ruta que se pasa sale del código, no del jugador ni del fichero.

## Seguridad

Control de `design.md`: A05 Injection (path traversal). Sin dependencias.

## Evaluación (decisión 0031)

| Especialista | ¿Actúa? | Por qué |
|---|---|---|
| `evaluador-arquitectura` | Sí | Primer `shared/` de `infrastructure` y contrato nuevo (la tarea proponía funcional y seguridad) |
| `evaluador-seguridad` | Sí | Control contra path traversal |

## Registro del bucle

| Vuelta | Paso | Rol | Resultado | Hallazgos |
|---|---|---|---|---|
| 0 | Interfaz | generador | Firma sin lógica | — |
| 0 | Rojo | tester | 49 tests fallan por `NotImplementedError`; los de enlaces, con uniones de directorios (`mklink /J`) | — |
| 0 | Verde y refactor | generador | Tests y quality gate en verde | — |
| 0 | Verificación | tester | 5 casos más; 293 tests en verde, cobertura del 100 %; 212.179 combinaciones en Windows sin salir de la carpeta | H1 y H2, menores |
| 0 | Evaluación | evaluador | — | Ninguno |
| 0 | Evaluación | evaluador-arquitectura | — | Ninguno |
| 0 | Evaluación | evaluador-seguridad | — | S1 y S2, menores (los mismos que H1 y H2) |

**Veredictos del verificador:**

El verificador no actuó: no hubo hallazgos bloqueantes ni importantes. Vueltas de corrección: 0.

**Pendiente para el autor:**
- **H1 y S1 (menor, fuera de spec):** `resolve_inside` acepta los nombres de dispositivo de Windows (`NUL`) y los flujos `fichero:flujo`. Hoy la ruta sale del código. Hay que rechazarlos antes de usar la función con rutas del jugador, de un fichero o de la red (partidas, mundos).
- **Sin probar en Linux:** allí `..\x` es un nombre de fichero literal dentro de la carpeta, no una salida.

**Para la tarea 8:** registrar solo el texto del error, sin traza (`logger.exception` llevaría la ruta de la causa encadenada), y abrir la ruta que devuelve `resolve_inside`, no la original.

**Commit de la tarea:** el de `feat:` de la tarea 6 en `spec/001-pantalla-de-carga`.
