# Ficha — textos-multiidioma, tarea 05

**Spec:** `specs/002-textos-multiidioma/` · **Tarea:** 5 de `tasks.md` · **Fecha:** 2026-12-30 · **Usuario:** `rogermasias`

## Objetivo

Que las pantallas pidan sus textos al `Translator`, con `es-ES` como idioma activo.

## Criterios

Texto literal de `requirements.md`:

- `textos-multiidioma R1.2`: MIENTRAS el juego esté abierto, EL Sistema DEBERÁ mostrar en el Idioma_Activo los textos de la pantalla de carga, de la pantalla provisional y de la pantalla de error.
- `textos-multiidioma R1.3`: CUANDO el Jugador arranque el juego, EL Sistema DEBERÁ usar como Idioma_Activo el fijado en el arranque, que en esta spec es `es-ES`.
- `textos-multiidioma R1.4`: EL Sistema DEBERÁ mostrar el nombre del juego, "Realmsmith", igual en todos los Idiomas.

## Capas y ficheros

| Capa | Fichero (en `game/src/yunque/`) | Nuevo o existente | Qué cambia |
|---|---|---|---|
| `presentation` | `scenes/loading_scene.py`, `scenes/coming_soon_scene.py`, `scenes/error_scene.py` | Existente | Reciben el `Translator` |
| `presentation` | `app.py` | Existente | Recibe la escena de error ya creada |
| `presentation` | `texts.py` | Existente | Solo queda `GAME_NAME` |
| — | `main.py` | Existente | `LANGUAGE` y las conexiones |
| tests | `game/tests/` | Existentes | Los adapta el tester |

## Interfaz

```python
class LoadingScene:
    def __init__(self, choose_creature, clock, next_scene, translator: Translator,
                 min_duration: float = 2.0, extra_steps: Sequence[LoadingStep] = ()) -> None: ...

class ComingSoonScene:
    def __init__(self, translator: Translator) -> None: ...

class ErrorScene:
    def __init__(self, translator: Translator) -> None: ...

class App:
    def __init__(self, first_scene: Scene, screen: Screen,
                 read_input: Callable[[], InputState], error_scene: Scene) -> None: ...

# main.py
LANGUAGE: Final = "es-ES"
def _first_scene(translator: Translator, error_scene: Scene) -> Scene: ...
```

- `App` cambia a `error_scene` tras un error y sabe que la está mostrando por identidad (`is`), no por el tipo. Ya no importa `ErrorScene`.
- `main` crea el `Translator(LANGUAGES, TRANSLATIONS, LANGUAGE)` y la escena de error antes de preparar la primera escena; si esta falla, devuelve esa misma escena de error.
- `next_scene` de `LoadingScene` sigue siendo una fábrica sin argumentos.
- El nombre del paso de carga es el texto de `LOADING_CREATURES`.
- `GAME_NAME` no se traduce.

## Tests

| Criterio | Tipo | Qué comprueba | Casos límite y de error |
|---|---|---|---|
| R1.2 | Unitario | Las tres pantallas (carga: paso y aviso de continuar; provisional; error) pintan sus textos en `es-ES` y en `en-US` | Error en `update` y en `draw`; fallo al preparar la primera escena |
| R1.3 | Integración | `main.LANGUAGE` es `es-ES` y el juego real pinta los textos en español, con "Próximamente" | — |
| R1.4 | Unitario | "Realmsmith" igual en los dos idiomas | Título de la ventana |

Los tests de la 001 que usan `texts.*`, "Muy pronto" o los constructores de antes se adaptan sin quitar comprobaciones.

## Fuera de alcance

- Menú o detección de idioma.

## Seguridad

Sin entradas externas: el idioma y los textos están en el código. La pantalla de error sigue sin detalles técnicos (001, requisito 7).

## Evaluación (decisión 0031)

| Especialista | ¿Actúa? | Por qué |
|---|---|---|
| `evaluador-arquitectura` | Sí | Composition root y dependencias de las escenas |
| `evaluador-seguridad` | No | Sin entradas externas, ficheros, red ni dependencias |

## Registro del bucle

| Vuelta | Paso | Rol | Resultado | Hallazgos |
|---|---|---|---|---|
| 1 | Rojo | `tester` | 105 tests fallan porque las escenas, `App` y `main.py` aún no usan el `Translator` | — |
| 1 | Verde | `generador` | 695 tests pasan, cobertura 100 %, sin tocar ningún test | — |
| 1 | Verificación | `tester` | Casos límite y de error ya cubiertos; no añade tests | Ninguno |
| 1 | Evaluación | `evaluador` | Sin tests debilitados: solo se relaja `isascii()`, que "Próximamente" exige | Ninguno |
| 1 | Evaluación | `evaluador-arquitectura` | `lint-imports`: 6 contratos cumplidos | Ninguno |

**Vueltas de corrección: 0.**
