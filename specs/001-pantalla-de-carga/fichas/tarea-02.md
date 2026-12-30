# Ficha — pantalla-de-carga, tarea 02

**Spec:** `specs/001-pantalla-de-carga/` · **Tarea:** 2 de `tasks.md` · **Fecha:** 2026-12-29 · **Usuario:** `rogermasias`

## Objetivo

1. Crear `choose`, la elección al azar genérica del dominio, en el primer `shared/` del proyecto.
2. Proteger las reglas de `core`: que su `shared/` no importe nada del resto de `core` (decisión 0032) y que `core` no use librerías externas (decisión 0026). Lo segundo corrige un fallo de la tarea 5 de la Fase 0: el contrato de import-linter solo prohíbe `yunque` y `pyxel`. `rogermasias` aprobó arreglarlo aquí el 2026-12-29.

## Criterios

Texto literal de `requirements.md`:

- `pantalla-de-carga R3.1`: CUANDO se ejecute el Paso_De_Carga de las criaturas, EL Sistema DEBERÁ elegir al azar una Criatura del Catálogo_De_Criaturas, con la misma probabilidad para todas.
- `pantalla-de-carga R3.3`: SI el Catálogo_De_Criaturas tiene una sola Criatura, EL Sistema DEBERÁ elegir esa.

`choose` es genérica: no sabe qué elige. La misma probabilidad la da la función `pick_index` que se le inyecta; `choose` solo tiene que devolver el elemento de ese índice, sin sesgo propio.

## Capas y ficheros

| Capa | Fichero | Nuevo o existente | Qué cambia |
|---|---|---|---|
| `domain` | `core/src/yunque_core/shared/__init__.py` | Nuevo | Paquete, solo con su docstring |
| `domain` | `core/src/yunque_core/shared/random_choice.py` | Nuevo | `choose` |
| tests | `core/tests/shared/test_random_choice.py` | Nuevo | Tests unitarios |
| tests | `core/tests/test_dependencies.py` | Nuevo | `core` solo importa la biblioteca estándar y a sí mismo |
| tests | `core/tests/test_core_isolation.py` | Nuevo (lo añadió el tester en la verificación) | `core` no declara dependencias y `shared/` no toma nada del resto de `core` |
| configuración | `pyproject.toml` (raíz) | Existente | Contrato de `shared/` y nombre real del contrato de `core`. Lo hace el especificador |

## Interfaz

```python
def choose[T](items: Sequence[T], pick_index: Callable[[int], int]) -> T:
    """Return the item at the index given by pick_index(len(items))."""
```

- `pick_index(n)` recibe el número de elementos y devuelve un entero de `0` a `n - 1`. Se llama una sola vez.
- Si `items` está vacío, `ValueError`, sin llamar a `pick_index`.
- Si el índice es menor que `0` o mayor o igual que `n`, `ValueError`. Un índice negativo no puede contar desde el final.
- No importa `random` ni ningún otro módulo de azar.

## Tests

| Criterio | Tipo | Qué comprueba | Casos límite y de error |
|---|---|---|---|
| R3.1 | Unitario | Devuelve el elemento del índice que da `pick_index`, y le pasa `len(items)` | Primer índice y último; listas y tuplas; una sola llamada |
| R3.1 | Unitario | Todos los elementos se pueden elegir, sin sesgo propio | Recorrer los índices `0` a `n - 1` devuelve cada elemento una vez |
| R3.3 | Unitario | Con un solo elemento, devuelve ese | — |
| R3.1 | Unitario | Errores | Secuencia vacía (sin llamar a `pick_index`), índice `-1` e índice `n` |
| decisión 0026 | Unitario | Ningún fichero de `core/src` importa algo que no sea la biblioteca estándar (`sys.stdlib_module_names`) o `yunque_core` | La comprobación, aplicada a un código de prueba con `import requests` y `from pyxel import btn`, los detecta; acepta `import re`, `from dataclasses import dataclass` y los imports relativos |

Cada test cita su criterio (o su decisión) en el docstring. Cobertura del 100 % de `random_choice.py`, en líneas y ramas.

El test de dependencias se apoya en `ast`, no ejecuta los módulos, y vive entero en el fichero de tests. Con el `core` actual pasa: su rojo se ve en el caso de prueba, no en el código real.

## Fuera de alcance

- El puerto `RandomSource` y el caso de uso (tarea 4) y `SeededRandom` (tarea 9).
- Prohibir `random` o `datetime.now()` en `core` (regla de `CLAUDE.md`, sin test automático de momento).

## Seguridad

`choose` no recibe datos externos ni tiene uso de seguridad. Sin dependencias, sin E/S.

## Evaluación (decisión 0031)

| Especialista | ¿Actúa? | Por qué |
|---|---|---|
| `evaluador-arquitectura` | Sí | Crea un módulo y el primer `shared/`, y cambia los contratos de capas |
| `evaluador-seguridad` | No | Sin entradas externas, ficheros, red ni dependencias |

## Registro del bucle

| Vuelta | Paso | Rol | Resultado | Hallazgos |
|---|---|---|---|---|
| 0 | Interfaz | generador | Firma sin lógica | — |
| 0 | Rojo | tester | 14 tests fallan por `NotImplementedError`; el de dependencias pasa y detecta los imports prohibidos en código de prueba | El contrato de `shared/` enumeraba un solo módulo: corregido con `yunque_core.*` por el especificador |
| 0 | Verde y refactor | generador | Tests y quality gate en verde | — |
| 0 | Verificación | tester | 13 casos más; 105 tests en verde, cobertura del 100 % | T1 y T2, menores |
| 0 | Evaluación | evaluador | Sin bloqueantes ni importantes; 4 mutaciones de `choose`, todas detectadas | F1 y F2, menores |
| 0 | Evaluación | evaluador-arquitectura | Sin bloqueantes ni importantes | A1 (corregido aquí) y A2, menores |

**Veredictos del verificador:**

El verificador no actuó: no hubo hallazgos bloqueantes ni importantes. Vueltas de corrección: 0.

**Comprobado por el especificador:** un fichero de prueba en `shared/` que importa `yunque_core.creature` rompe el contrato nuevo.

**Pendiente para el autor:**
- **T1 y F1 (menor):** el contrato de `shared/` no detecta un nombre definido en `yunque_core/__init__.py`; lo cubre `test_core_isolation.py`. Su docstring dice "re-exported" donde sería más exacto "definido".
- **T2 (menor, fuera de spec):** el escaneo de imports no ve los imports dinámicos (`__import__`, `importlib`).
- **A2 y F2 (menor):** los dos tests de aislamiento recorren el `ast` de forma parecida. Comprueban reglas distintas; se unirían si se tocan.
- **Para la tarea 17:** el plan de tests de `design.md` nombra `test_choose_returns_item_at_index_given_by_pick_index`, y el test se llama `test_returns_the_item_at_the_picked_index`.
- **Regla sin test:** `core` sin `random`, `datetime.now()` ni E/S sigue dependiendo de la revisión.

**Commit de la tarea:** el de `feat:` de la tarea 2 en `spec/001-pantalla-de-carga`.
