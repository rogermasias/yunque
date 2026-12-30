# Ficha — pantalla-de-carga, tarea 17

**Spec:** `specs/001-pantalla-de-carga/` · **Tarea:** 17 de `tasks.md` · **Fecha:** 2026-12-29 · **Usuario:** `rogermasias`

## Objetivo

El composition root: que `python -m yunque` abra el juego y muestre la pantalla de carga.

## Criterios

- `pantalla-de-carga R1.1`: CUANDO el Jugador arranque el juego, EL Sistema DEBERÁ abrir una ventana con el título "Realmsmith" y mostrar la Pantalla_De_Carga.
- `pantalla-de-carga R4.4`: CUANDO el Jugador pulse Esc, en cualquier momento, EL Sistema DEBERÁ cerrar el juego.
- `pantalla-de-carga R7.1`: SI falla la preparación de la primera escena, con la ventana ya abierta, EL Sistema DEBERÁ mostrar un mensaje de error genérico, sin detalles técnicos, y registrar el detalle en el log.

## Capas y ficheros

| Fichero | Cambio |
|---|---|
| `game/src/yunque/main.py` | Nuevo |
| `game/src/yunque/__main__.py` | Nuevo: llama a `main()` |
| `game/tests/integration/test_main.py` (o `e2e/`) | Nuevo: tests de humo |

## Interfaz

```python
def main() -> None:
    """Open the window, wire the adapters and run the game."""
```

En este orden:
1. Configura `logging`: a la salida de errores, nivel `INFO`.
2. `pyxel.init(layout.SCREEN_WIDTH, layout.SCREEN_HEIGHT, title=texts.GAME_NAME, fps=layout.FPS, quit_key=pyxel.KEY_ESCAPE)`.
3. Dentro de un `try/except Exception`: crea `InMemoryCreatureCatalog([ANVIL])`, `SeededRandom()`, `MonotonicClock()`, `ChooseLoadingCreature(catalog, random, fallback=ANVIL)` y `LoadingScene(choose, clock, next_scene=ComingSoonScene)`. Si algo falla, `logger.exception` y la primera escena es `ErrorScene()`.
4. `App(escena, PyxelScreen(), read_input).run()`.

`__main__.py` solo llama a `main()` bajo `if __name__ == "__main__":`. Importar `yunque.main` no abre nada ni configura el log.

## Tests

| Criterio | Qué comprueba | Cómo |
|---|---|---|
| R1.1 | Título "Realmsmith", tamaño, fps y primera escena `LoadingScene` | `pyxel.init` y `pyxel.run` sustituidos con `monkeypatch` |
| R1.1 | Arranque real: `python -m yunque` llega a pintar la pantalla de carga con la criatura | Subproceso con Pyxel sin ventana (`headless=True`) y un número limitado de fotogramas, con `timeout` |
| R4.4 | `quit_key` es Esc | Igual que el primero |
| R7.1 | Falla la preparación: se muestra `ErrorScene`, sin detalles en pantalla, y el detalle va al log | Un adaptador sustituido por uno que lanza un texto marcador |

`pyxel.init` solo se puede llamar una vez por proceso, y los tests ya tienen uno (`headless_pyxel`): en el proceso de pytest no se puede llamar al real. Los subprocesos llevan siempre `timeout`. La configuración de `logging` no puede quedar cambiada para los demás tests.

## Fuera de alcance

- Fichero de log, argumentos de línea de comandos y configuración.

## Seguridad

A10: al Jugador, el mensaje genérico. `pyxel.init` queda fuera del `try`: sin ventana no hay dónde mostrar nada.

## Evaluación (decisión 0031)

| Especialista | ¿Actúa? | Por qué |
|---|---|---|
| `evaluador-arquitectura` | Sí | Composition root |
| `evaluador-seguridad` | Sí | Manejo de errores al arrancar |

## Registro del bucle

| Vuelta | Paso | Rol | Resultado | Hallazgos |
|---|---|---|---|---|
| 0 | Interfaz | generador | `main()` sin lógica y `__main__.py` | — |
| 0 | Rojo | tester | 12 de 13 tests fallan; el otro ya lo cumplía la interfaz | — |
| 0 | Verde | generador | 502 tests y quality gate en verde | — |
| 0 | Verificación | tester | 4 casos más, entre ellos el juego entero sin ventana; 506 en verde, cobertura del 100 % | Ninguno |
| 0 | Evaluación | evaluador | Criterios cumplidos | Ninguno |
| 0 | Evaluación | evaluador-arquitectura | 6 contratos cumplidos | Ninguno |
| 0 | Evaluación | evaluador-seguridad | A09 y A10 implementados | Ninguno |

**Veredictos del verificador:** no actuó, porque no hubo hallazgos. Vueltas de corrección: 0.

**Pendiente para el autor:** probar a mano, con ventana, que Esc cierra el juego (R4.4): los tests solo comprueban que se pide esa tecla.

**Commit de la tarea:** el de `feat:` de la tarea 17 en `spec/001-pantalla-de-carga`.
