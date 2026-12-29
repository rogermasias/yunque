# Ficha — pantalla-de-carga, tarea 07

**Spec:** `specs/001-pantalla-de-carga/` · **Tarea:** 7 de `tasks.md` · **Fecha:** 2026-12-29 · **Usuario:** `rogermasias`

## Objetivo

Crear `read_json`, que lee un fichero JSON con un límite de tamaño y rechaza todo lo que no sea JSON estricto.

## Criterios

Texto literal de `requirements.md`. Esta tarea cubre la parte de leer el fichero:

- `pantalla-de-carga R6.2`: SI el fichero no existe, no es JSON válido, no cumple el esquema o supera los límites de tamaño, de número de criaturas o de longitud de los textos, EL Sistema DEBERÁ descartarlo entero y usar la Criatura_Por_Defecto.

## Capas y ficheros

| Capa | Fichero | Nuevo o existente | Qué cambia |
|---|---|---|---|
| `infrastructure` | `game/src/yunque/infrastructure/shared/json_files.py` | Nuevo | `read_json` y `JsonFileError` |
| tests | `game/tests/integration/test_json_files.py` | Nuevo | Tests con ficheros en `tmp_path` |

## Interfaz

```python
class JsonFileError(Exception):
    """A JSON file cannot be read. The message gives the reason."""


def read_json(path: Path, max_bytes: int) -> object:
    """Return the value of the JSON file at ``path``, of at most ``max_bytes`` bytes."""
```

Reglas:
- Lee como mucho `max_bytes + 1` bytes; si hay más de `max_bytes`, se rechaza sin interpretarlo.
- Decodifica en UTF-8; admite la marca BOM.
- Rechaza las claves duplicadas (en cualquier nivel), `NaN`, `Infinity`, `-Infinity` y los números que desbordan a infinito (`1e999`).
- Cualquier fallo es `JsonFileError`: no existe, es una carpeta, no se puede leer, no es UTF-8, no es JSON, anidación excesiva (`RecursionError`), entero con demasiadas cifras.
- El motivo es un texto fijo por regla: **no incluye el contenido del fichero ni la ruta** (ni nombres de clave).
- Solo la biblioteca estándar; nunca `eval`, `pickle` ni `yaml`.

## Tests

| Criterio | Tipo | Qué comprueba | Casos límite y de error |
|---|---|---|---|
| R6.2 | Integración | Un fichero válido devuelve su valor | Con y sin BOM; texto con tildes; objeto, lista y número |
| R6.2 | Seguridad (negativo) | Tamaño | Justo `max_bytes` se admite; `max_bytes + 1` no; uno muy grande no se lee entero (comprobar cuántos bytes se piden) |
| R6.2 | Seguridad (negativo) | No existe o no se puede leer | Fichero inexistente y carpeta |
| R6.2 | Seguridad (negativo) | No es JSON estricto | Vacío, roto, basura al final, coma sobrante, comentarios, Latin-1, UTF-16 |
| R6.2 | Seguridad (negativo) | `NaN`, `Infinity`, `-Infinity`, `1e999`, entero enorme, claves duplicadas anidadas, anidación muy profunda | — |
| R6.2 (R6.5) | Seguridad (negativo) | El motivo no incluye contenido ni ruta | Con un texto marcador en el contenido, en la clave duplicada y en el nombre del fichero |

Cada test cita su criterio en el docstring. Cobertura del 100 % de `json_files.py`.

## Fuera de alcance

- El esquema del catálogo y el log (tarea 8). Las rutas seguras ya están (tarea 6).

## Seguridad

Controles de `design.md`: A08 (integridad de los datos) y A06/A10 (disponibilidad). Sin dependencias.

## Evaluación (decisión 0031)

| Especialista | ¿Actúa? | Por qué |
|---|---|---|
| `evaluador-arquitectura` | Sí | Crea un módulo (la tarea proponía funcional y seguridad) |
| `evaluador-seguridad` | Sí | Lee una entrada externa |

## Registro del bucle

| Vuelta | Paso | Rol | Resultado | Hallazgos |
|---|---|---|---|---|
| 0 | Interfaz | generador | Firma sin lógica | — |
| 0 | Rojo | tester | 71 tests fallan por `NotImplementedError` | — |
| 0 | Verde y refactor | generador | Tests y quality gate en verde | — |
| 0 | Verificación | tester | Un test en rojo: una ruta con carácter nulo lanzaba `ValueError`; 20.000 entradas aleatorias sin escapes; peor caso de 64 KB, 18 ms y 1,9 MB | F1 menor, F2 y F3 menores fuera de spec |
| 1 | Corrección | generador | `ValueError` al abrir pasa a `JsonFileError`; 365 tests en verde | — |
| 1 | Evaluación | evaluador | Sobre el código corregido | Un menor en la claridad de un test |
| 1 | Evaluación | evaluador-arquitectura | — | Ninguno |
| 1 | Evaluación | evaluador-seguridad | — | Ninguno |

**Veredictos del verificador:**

El verificador no actuó. F1 era menor, pero incumplía una regla de la ficha y su test dejaba el quality gate en rojo: el test en rojo es la prueba, y se corrigió antes del panel, para que este revisara el código definitivo. Vueltas de corrección: 1.

**Pendiente para el autor:**
- **F2 (menor, fuera de spec):** `read_json` acepta sustitutos UTF-16 sueltos (`"\ud800"`), que no se pueden escribir en UTF-8.
- **F3 (menor, fuera de spec):** un `max_bytes` absurdo lanza otras excepciones; el límite lo fija el código.
- **Menor en los tests:** `test_returns_the_value_of_a_valid_file` usa `None` como centinela.

**Para la tarea 8:** comprobar que un sustituto suelto en un nombre rechaza el catálogo; un fichero con solo `null` devuelve `None` y no es "sin fichero".

**Commit de la tarea:** el de `feat:` de la tarea 7 en `spec/001-pantalla-de-carga`.
