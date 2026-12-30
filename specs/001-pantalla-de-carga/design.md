# Diseño — Pantalla de carga

Requisitos: [requirements.md](requirements.md) · **Estado:** Aprobado · **Aprobado por:** `rogermasias` (2026-12-29, con el cambio de la [decisión 0035](../../docs/decisiones/0035-dibujos-de-criaturas-como-datos.md))

## Resumen técnico

Al arrancar, `main.py` abre la ventana de Pyxel y lanza la Pantalla_De_Carga. La Carga ejecuta un Paso_De_Carga por fotograma; en esta spec, uno solo, que pide el catálogo y elige una criatura al azar. El catálogo vive en memoria: cada criatura está definida en el código, con su dibujo como filas de texto, y la pantalla lo pinta píxel a píxel. No se lee ningún fichero del juego. La pantalla dibuja el nombre del juego, la criatura caminando y la Barra_De_Progreso, y al terminar espera a que el Jugador pulse Intro o Espacio para pasar a una escena provisional.

Casi toda la lógica se puede probar sin abrir una ventana: el dominio y `application` no conocen Pyxel, y las escenas dibujan sobre un puerto, `Screen`, que en los tests es un doble que anota lo que se dibuja.

## Diseño por capas

Rutas relativas a `core/src/yunque_core/` y a `game/src/yunque/`. Lo genérico va en la `shared/` de su capa ([decisión 0032](../../docs/decisiones/0032-carpetas-shared-por-capa.md)).

| Capa | Módulo | Elementos |
|---|---|---|
| domain | `creature.py` | `Creature` (value object): `creature_id` (1 a 32 caracteres de `a-z`, `0-9`, `_` y `-`) y `name` (1 a 24 caracteres, `str.isprintable()`), los dos de tipo `str` exacto. Si no se cumplen, `InvalidCreatureError`, con el campo y nunca su valor |
| domain | `pixel_sprite.py` | `PixelSprite` (value object): `width` y `height` (de 16 a 64, múltiplos de 8) y `frames`, una tupla de 1 o 2 fotogramas; cada uno, una tupla de `height` filas de `width` caracteres de `.0123456789abcdef`, con al menos un píxel distinto de `.`. Si no se cumplen, `InvalidPixelSpriteError`, con el campo (por ejemplo, `frames[1][3]`), nunca su valor |
| domain | `shared/random_choice.py` | `choose(items, pick_index)`: devuelve `items[pick_index(len(items))]`. `pick_index` es la aleatoriedad inyectada, una función que recibe `n` y devuelve un entero de `0` a `n - 1`. `ValueError` si `items` está vacío o el índice se sale del rango |
| application | `creature_catalog.py` | `CatalogEntry`: `creature` (`Creature`) y `sprite` (`PixelSprite`). `CatalogUnavailableError`, con el motivo, e `InvalidCatalogError`, con el campo que falla. Puerto `CreatureCatalogSource` (`Protocol`): `load() -> Sequence[CatalogEntry]` |
| application | `choose_loading_creature.py` | Caso de uso `ChooseLoadingCreature(source, random_source, fallback)`. `execute()` carga el catálogo y elige con `choose`; si el catálogo no está disponible, devuelve `fallback`, la Criatura_Por_Defecto |
| application | `shared/clock.py` | Puerto `Clock`: `now() -> float`, segundos de un reloj monótono |
| application | `shared/random_source.py` | Puerto `RandomSource`: `randrange(n) -> int` |
| application | `shared/loading.py` | `LoadingStep` (value object): `name` y `run`. `Loading(steps, min_duration, clock)`: `update()` ejecuta como mucho un paso; `progress` (0 a 100), `finished` y `current_step_name` |
| infrastructure | `in_memory_creature_catalog.py` | `InMemoryCreatureCatalog(entries)`, que implementa `CreatureCatalogSource`. Rechaza los identificadores repetidos al crearse, con `InvalidCatalogError`, y un catálogo vacío lo da por no disponible. Más adelante, un adaptador de SQLite implementará el mismo puerto |
| infrastructure | `builtin_creatures.py` | Las criaturas que trae el juego, con sus dibujos: `ANVIL`, el pequeño yunque vivo (32 × 32, dos fotogramas, mirando a la derecha). Es el contenido del catálogo y la Criatura_Por_Defecto |
| infrastructure | `monotonic_clock.py` · `seeded_random.py` | `MonotonicClock` (`time.monotonic`). `SeededRandom(seed=None)`: `random.Random` con la Semilla dada o, si no se da, con una nueva del sistema operativo (`secrets.randbits(64)`) |
| presentation | `texts.py` | Todos los textos que ve el Jugador, y `GAME_NAME = "Realmsmith"`, la única constante con el nombre comercial ([decisión 0028](../../docs/decisiones/0028-nombre-del-juego.md)). Desde la spec [002](../002-textos-multiidioma/design.md), solo `GAME_NAME` |
| presentation | `layout.py` | Tamaño de la ventana, fps, posiciones y colores |
| presentation | `shared/screen.py` | Puerto `Screen` (`clear`, `text`, `rect`, `rectb` y `sprite(x, y, sprite, frame, flipped)`) y `PyxelScreen`, que lo implementa con Pyxel. La primera vez que pinta un fotograma crea una `pyxel.Image` con sus píxeles y la guarda; `.` se pinta con el color 17 de la paleta, que añade y usa como transparente. `flipped` voltea la imagen con un ancho negativo |
| presentation | `shared/scene.py` · `shared/input.py` | `Scene` (`Protocol`): `update(input) -> Scene \| None` y `draw(screen)`. `InputState(confirm)` y `read_input()`, que lee Intro y Espacio con `pyxel.btnp` |
| presentation | `shared/walker.py` | `Walker(left, right, speed, frame_count, ticks_per_frame)`: `update()`, `x`, `facing_left` y `frame`. Sin Pyxel |
| presentation | `shared/progress_bar.py` · `shared/text_layout.py` | `draw_progress_bar(screen, …, percent)` y `filled_width(width, percent)`. `centered_x(text, area_width)`, con los 4 píxeles de ancho de la fuente integrada. La spec [002](../002-textos-multiidioma/design.md) lo cambia: recibe el ancho ya medido |
| presentation | `scenes/loading_scene.py` | `LoadingScene(choose_creature, clock, next_scene, min_duration=2.0, extra_steps=())`: crea el Paso_De_Carga de las criaturas y, si hay criatura, su `Walker`. Pasa a `next_scene()` cuando la Carga ha terminado y `input.confirm` |
| presentation | `scenes/coming_soon_scene.py` · `scenes/error_scene.py` | La Escena_Siguiente provisional y la del error genérico |
| presentation | `app.py` | `App(first_scene, screen, read_input)`: cambia de escena y protege `update` y `draw`. Si salta una excepción, la registra con `logger.exception` y pasa a `ErrorScene` |
| — | `main.py` · `__main__.py` | Composition root: configura el log, abre la ventana, crea los adaptadores y las escenas, y llama a `App.run()`. Si algo de la preparación falla con la ventana abierta, arranca con `ErrorScene`. `python -m yunque` entra por `__main__.py` |

### Formato de un Dibujo

Cada fotograma tiene tantas filas como `height`, y cada fila, tantos caracteres como `width`: `.` es un píxel apagado y `0` a `f`, uno de los 16 colores de Pyxel. Los dos fotogramas son los pasos al caminar. Ejemplo de un trozo de un fotograma:

```python
(
    "......55555......",
    "....55dd66655....",
)
```

`PixelSprite` comprueba las reglas al construirse, así que valen igual para las criaturas del código y, más adelante, para las que salgan de SQLite, de la API o de la IA. El error indica el campo (por ejemplo, `frames[1][3]`), nunca su valor.

## Flujo

```mermaid
sequenceDiagram
    participant M as main.py
    participant A as App
    participant S as LoadingScene
    participant L as Loading
    participant U as ChooseLoadingCreature
    participant C as InMemoryCreatureCatalog
    M->>M: pyxel.init (título, 256×192, Esc)
    alt Falla la preparación
        M->>A: run(ErrorScene)
    else
        M->>A: run(LoadingScene)
    end
    loop Cada fotograma
        A->>S: update(input)
        S->>L: update()
        opt Primer fotograma: paso "Cargando criaturas"
            L->>U: execute()
            U->>C: load()
            C-->>U: entradas
            U-->>L: criatura elegida o Criatura_Por_Defecto
        end
        S->>S: Walker.update()
        alt Carga terminada y Intro o Espacio
            S-->>A: ComingSoonScene
        end
        A->>S: draw(screen)
    end
```

## Seguridad (SSDLC)

| Activo | Amenaza (categoría OWASP) | Control | Criterio o test |
|---|---|---|---|
| Estabilidad del juego | A06 Insecure Design: una criatura mal definida, hoy en el código y mañana llegada de fuera | Las reglas se comprueban en el dominio al construir `Creature` y `PixelSprite`, con límites de tamaño y de fotogramas | R6.1 a R6.4 |
| El log | A09 Security Logging & Alerting Failures: texto que falsee líneas del log | El error indica el campo, nunca el valor | R6.5 |
| El Jugador | A10 Mishandling of Exceptional Conditions: trazas y detalles técnicos en pantalla | `App` protege `update` y `draw`, y `main.py`, la preparación de la primera escena. Al Jugador, un mensaje genérico; el detalle, con `logger.exception` | R7.1, R7.2 |
| Dependencias | A03 Software Supply Chain Failures | Sin dependencias nuevas: Pyxel (licencia MIT, ya prevista) y la biblioteca estándar | `pip-audit` |

Esta spec ya no lee datos externos. La validación de lo que se lea de fuera (SQLite, la API o la IA) se diseñará con esa funcionalidad.

La aleatoriedad no tiene ningún uso de seguridad: `random.Random` basta. bandit avisará (B311). Se marca con `# nosec B311` y un comentario que lo explica.

**Riesgos aceptados:** ninguno nuevo. Los dos de la [decisión 0034](../../docs/decisiones/0034-riesgos-aceptados-pantalla-de-carga.md) dejan de aplicarse al no haber ficheros de criaturas ni carpeta `assets/` ([decisión 0035](../../docs/decisiones/0035-dibujos-de-criaturas-como-datos.md)).

## Plan de tests (TDD, decisión 0020)

Al menos un test por criterio, que lo cita en su docstring (`pantalla-de-carga R<n>.<m>`). Los dobles de prueba: `FakeClock` (un reloj que se mueve a mano), `FakeRandomSource` (devuelve los índices que se le dan), `FakeCatalogSource` (devuelve entradas o lanza `CatalogUnavailableError`) y `RecordingScreen` (anota lo que se dibuja). Los tests de humo abren Pyxel sin ventana (`headless=True`).

| Criterio | Test (un ejemplo; hay más) | Tipo | Doble de prueba |
|---|---|---|---|
| R1.1 | `test_main_opens_a_window_titled_realmsmith` · `test_python_m_yunque_paints_the_loading_screen_with_the_creature` | E2E (humo) | Pyxel sin ventana |
| R1.2 | `test_draws_name_bar_and_step_before_the_first_update` · `test_the_bar_shows_the_progress_of_the_loading` | unitario | `RecordingScreen` |
| R1.3 | `test_shows_the_name_of_each_step_in_turn` | unitario | `RecordingScreen`, `FakeClock` |
| R1.4 | `test_draws_the_chosen_creature_standing_on_the_walking_line` · `test_pyxel_paints_every_pixel_of_the_anvil` | unitario e integración | `RecordingScreen`; Pyxel sin ventana |
| R2.1 | `test_each_update_runs_only_the_next_step_in_order` | unitario | `FakeClock` |
| R2.2 | `test_progress_follows_the_steps_when_they_are_behind_the_time` · `test_progress_follows_the_time_when_it_is_behind_the_steps` | unitario | `FakeClock` |
| R2.3 | `test_finished_exactly_at_the_minimum_duration` | unitario | `FakeClock` |
| R2.4 | `test_progress_does_not_decrease_when_the_clock_goes_back` | unitario | `FakeClock` |
| R2.5 | `test_without_steps_progress_depends_only_on_time` | unitario | `FakeClock` |
| R3.1 | `test_returns_the_entry_at_the_random_index` · `test_covers_every_index_without_leaving_the_range` | unitario e integración | `FakeRandomSource`; `SeededRandom` real |
| R3.2 | `test_same_seed_chooses_the_same_creature` | integración | `SeededRandom` real |
| R3.3 | `test_returns_the_only_entry_of_the_catalog` | unitario | `FakeCatalogSource` |
| R3.4 | `test_returns_the_fallback_when_the_catalog_is_unavailable` · `test_an_empty_catalog_ends_in_the_default_creature` | unitario e integración | `FakeCatalogSource` |
| R4.1 | `test_shows_the_prompt_instead_of_the_step_name_when_loaded` | unitario | `RecordingScreen`, `FakeClock` |
| R4.2 | `test_confirm_after_loading_goes_to_the_next_scene` · `test_pressing_a_confirm_key_confirms` | unitario e integración | `FakeClock`; Pyxel sin ventana |
| R4.3 | `test_confirm_before_the_minimum_duration_is_ignored` · `test_confirm_with_pending_steps_is_ignored` | unitario | `FakeClock` |
| R4.4 | `test_escape_is_the_key_that_quits` | E2E (humo) y prueba manual | Pyxel sin ventana |
| R5.1 | `test_speed_is_constant_between_the_ends` · `test_never_leaves_the_walking_area` | unitario | — |
| R5.2 | `test_turns_around_on_reaching_each_end_exactly` · `test_the_creature_is_flipped_when_it_turns_around` | unitario | `RecordingScreen` |
| R5.3 | `test_alternates_both_frames_at_a_constant_rate` | unitario | — |
| R5.4 | `test_single_frame_is_always_shown` | unitario | — |
| R6.1 | `test_replacing_a_field_validates_the_drawing_again` · `test_accepts_admitted_sizes` | unitario (dominio) | — |
| R6.2 | `test_rejects_identifier_outside_length_limits` · `test_rejects_name_outside_length_limits` · `test_rejects_value_that_is_not_an_exact_str` | seguridad (negativo) | — |
| R6.3 | `test_rejects_sizes_that_are_not_admitted` · `test_rejects_forbidden_characters` · `test_rejects_a_frame_without_painted_pixels` | seguridad (negativo) | — |
| R6.4 | `test_rejects_a_repeated_identifier_naming_the_field` | seguridad (negativo) | — |
| R6.5 | `test_error_message_names_the_failing_field` · `test_error_message_names_the_field_and_not_the_value` | seguridad (negativo) | — |
| R7.1 | `test_a_failure_preparing_the_first_scene_shows_the_generic_error` | E2E (humo) | Pyxel sin ventana, `caplog` |
| R7.2 | `test_an_error_shows_the_generic_message_without_its_detail` · `test_an_unexpected_error_while_playing_shows_the_generic_error` | unitario y E2E (humo) | escena que lanza, `RecordingScreen`, `caplog` |

Las reglas de `Creature` y de `PixelSprite`, y `choose`, tienen tests unitarios con los valores justo en el límite y justo fuera (0, 1, 24, 25…). Así el dominio llega al 100 % de cobertura. El pintado de `PyxelScreen` se prueba sin ventana, leyendo los píxeles de la pantalla (también el negro, la transparencia y el volteo).

## Decisiones de diseño

- **Ventana de 256 × 192 píxeles, a 30 fps**, con el escalado automático de Pyxel. La criatura de 32 × 32 camina por la franja de `x = 24` a `x = 200` y deja sitio para el texto. Todo está en `layout.py`, así que se puede cambiar sin tocar las escenas.
- **Textos sin tildes ni eñes, de momento** (confirmado por `rogermasias` el 2026-12-29). La fuente integrada de Pyxel (de 4 × 6 píxeles) no las tiene (comprobado). La escena provisional dice "Muy pronto" (en lugar de "Próximamente"), y el error, "Ha ocurrido un error. Pulsa Esc para salir.". `pyxel.Font` admite fuentes BDF, OTF y TTF, pero sería un recurso de terceros, con su licencia, y se decidiría aparte.
  - La spec [002](../002-textos-multiidioma/design.md) cambia esto: añade una fuente con tildes (decisión 0037) y los textos pasan a sus traducciones.
- **El nombre de la criatura no se muestra en pantalla.** Ningún criterio lo pide. Se guarda como dato, para cuando lo necesite otra spec, y el identificador de la Criatura_Elegida se registra en el log en nivel `INFO`.
- **El Dibujo es del dominio** ([decisión 0035](../../docs/decisiones/0035-dibujos-de-criaturas-como-datos.md)): `PixelSprite` vive en `core/`, en Python puro, para que el servidor valide los dibujos con las mismas reglas que el juego. No lleva estadísticas ni comportamiento, que son de la fase de diseño. Pintarlo es cosa de `presentation`.
- **El catálogo, en memoria** (decisión 0035). El puerto `CreatureCatalogSource` ya permite cambiarlo por SQLite sin tocar los casos de uso ni las escenas. No se adelanta nada más: ni añadir criaturas en ejecución ni el esquema de la base de datos.
- **Las escenas dibujan sobre el puerto `Screen`.** Así, lo que se ve en pantalla se prueba sin ventana. Solo `PyxelScreen`, `input.py`, `app.py` y `main.py` importan Pyxel.
- **El log va a la salida de errores**, con `logging`, configurado en `main.py`. Un fichero de log, con su ruta y su rotación, llegará en otra spec.
- **La criatura de hoy** es el yunque vivo, y es también la Criatura_Por_Defecto, que solo se usará cuando un catálogo pueda fallar o estar vacío.
- **Transparencia.** Los 16 colores son de la criatura; el transparente es un color 17 que `PyxelScreen` añade a la paleta (`pyxel.colors.append`), comprobado con Pyxel 3.0.8.
- **La Carga empieza a contar en su primer `update()`**, no al crearla, para no sumar el tiempo de abrir la ventana. El Progreso es un entero, redondeado hacia abajo, y solo llega a 100 cuando la Carga ha terminado.
- **El paseo:** 1 píxel por fotograma, y cambio de fotograma de animación cada 8 fotogramas de pantalla.
- **La Semilla** se registra en el log en nivel `DEBUG`, para poder repetir una elección si hiciera falta.
