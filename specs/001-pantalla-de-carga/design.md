# Diseño — Pantalla de carga

Requisitos: [requirements.md](requirements.md) · **Estado:** Aprobado · **Aprobado por:** `rogermasias` (2026-12-29)

## Resumen técnico

Al arrancar, `main.py` abre la ventana de Pyxel, carga los Recursos_Gráficos y lanza la Pantalla_De_Carga. La Carga ejecuta un Paso_De_Carga por fotograma; en esta spec, uno solo, que lee el catálogo JSON, lo valida y elige una criatura al azar. La pantalla dibuja el nombre del juego, la criatura caminando y la Barra_De_Progreso, y al terminar espera a que el Jugador pulse Intro o Espacio para pasar a una escena provisional.

Casi toda la lógica se puede probar sin abrir una ventana: el dominio y `application` no conocen Pyxel, y las escenas dibujan sobre un puerto, `Screen`, que en los tests es un doble que anota lo que se dibuja.

## Diseño por capas

Rutas relativas a `core/src/yunque_core/` y a `game/src/yunque/`. Lo genérico va en la `shared/` de su capa ([decisión 0032](../../docs/decisiones/0032-carpetas-shared-por-capa.md)).

| Capa | Módulo | Elementos |
|---|---|---|
| domain | `creature.py` | `Creature` (value object): `creature_id` (1 a 32 caracteres de `a-z`, `0-9`, `_` y `-`) y `name` (1 a 24 caracteres, `str.isprintable()`). Si no se cumplen, `InvalidCreatureError` |
| domain | `shared/random_choice.py` | `choose(items, pick_index)`: devuelve `items[pick_index(len(items))]`. `pick_index` es la aleatoriedad inyectada, una función que recibe `n` y devuelve un entero de `0` a `n - 1`. `ValueError` si `items` está vacío o el índice se sale del rango |
| application | `creature_catalog.py` | `SpriteFrames` (value object): `bank` (0 a 2), `u`, `v`, `width` y `height` (de 16 a 64, múltiplos de 8) y `frame_count` (1 o 2). Los fotogramas van seguidos en horizontal y tienen que caber en el Banco_De_Imágenes de 256 × 256. `CatalogEntry`: `creature` y `sprite`. `CatalogUnavailableError`, con el motivo. Puerto `CreatureCatalogSource` (`Protocol`): `load() -> Sequence[CatalogEntry]` |
| application | `choose_loading_creature.py` | Caso de uso `ChooseLoadingCreature(source, random_source, fallback)`. `execute()` carga el catálogo y elige con `choose`; si el catálogo no está disponible, devuelve `fallback`, la Criatura_Por_Defecto |
| application | `shared/clock.py` | Puerto `Clock`: `now() -> float`, segundos de un reloj monótono |
| application | `shared/random_source.py` | Puerto `RandomSource`: `randrange(n) -> int` |
| application | `shared/loading.py` | `LoadingStep` (value object): `name` y `run`. `Loading(steps, min_duration, clock)`: `update()` ejecuta como mucho un paso; `progress` (0 a 100), `finished` y `current_step_name` |
| infrastructure | `shared/safe_paths.py` | `resolve_inside(base_dir, relative)`: resuelve la ruta, también los enlaces, y exige que quede dentro de `base_dir`. Si no, `UnsafePathError`, sin abrir el fichero |
| infrastructure | `shared/json_files.py` | `read_json(path, max_bytes)`: lee como mucho `max_bytes + 1` bytes, decodifica en UTF-8 (admite la marca BOM) y rechaza las claves duplicadas, `NaN` e `Infinity`. Cualquier fallo, también la anidación excesiva (`RecursionError`), es `JsonFileError`, con el motivo |
| infrastructure | `json_creature_catalog.py` | `JsonCreatureCatalog(assets_dir)`, que implementa `CreatureCatalogSource`: ruta segura, `read_json` con 64 KB y un parser estricto (ver "Formato del catálogo"). Si algo falla, registra el motivo en el log y lanza `CatalogUnavailableError` |
| infrastructure | `game_assets.py` | La carpeta `game/assets/`, los nombres de sus ficheros y `DEFAULT_CREATURE`, la Criatura_Por_Defecto. Es el único módulo que conoce cómo están organizados los recursos |
| infrastructure | `monotonic_clock.py` · `seeded_random.py` | `MonotonicClock` (`time.monotonic`). `SeededRandom(seed=None)`: `random.Random` con la Semilla dada o, si no se da, con una nueva del sistema operativo (`secrets.randbits(64)`) |
| presentation | `texts.py` | Todos los textos que ve el Jugador, y `GAME_NAME = "Realmsmith"`, la única constante con el nombre comercial ([decisión 0028](../../docs/decisiones/0028-nombre-del-juego.md)) |
| presentation | `layout.py` | Tamaño de la ventana, fps, posiciones y colores |
| presentation | `shared/screen.py` | Puerto `Screen` (`clear`, `text`, `rect`, `rectb` y `sprite`) y `PyxelScreen`, que lo implementa con Pyxel. `sprite` voltea la imagen con un ancho negativo |
| presentation | `shared/scene.py` · `shared/input.py` | `Scene` (`Protocol`): `update(input) -> Scene \| None` y `draw(screen)`. `InputState(confirm)` y `read_input()`, que lee Intro y Espacio con `pyxel.btnp` |
| presentation | `shared/walker.py` | `Walker(left, right, speed, frame_count, ticks_per_frame)`: `update()`, `x`, `facing_left` y `frame`. Sin Pyxel |
| presentation | `shared/progress_bar.py` · `shared/text_layout.py` | `draw_progress_bar(screen, …, percent)` y `filled_width(width, percent)`. `centered_x(text, area_width)`, con los 4 píxeles de ancho de la fuente integrada |
| presentation | `scenes/loading_scene.py` | `LoadingScene(choose_creature, clock, next_scene, min_duration=2.0, extra_steps=())`: crea el Paso_De_Carga de las criaturas y, si hay criatura, su `Walker`. Pasa a `next_scene()` cuando la Carga ha terminado y `input.confirm` |
| presentation | `scenes/coming_soon_scene.py` · `scenes/error_scene.py` | La Escena_Siguiente provisional y la del error genérico |
| presentation | `app.py` | `App(first_scene, screen, read_input)`: cambia de escena y protege `update` y `draw`. Si salta una excepción, la registra con `logger.exception` y pasa a `ErrorScene` |
| — | `main.py` · `__main__.py` | Composition root: configura el log, abre la ventana, carga los recursos, crea los adaptadores y las escenas, y llama a `App.run()`. `python -m yunque` entra por `__main__.py` |

Recursos, en `game/assets/`:
- `yunque.pyxres`: los Recursos_Gráficos, con la Criatura_Por_Defecto en el banco 0;
- `creatures.json`: el Catálogo_De_Criaturas, hoy con una sola criatura, la de por defecto.

### Formato del catálogo

```json
{
  "version": 1,
  "creatures": [
    {
      "id": "default",
      "name": "Default",
      "sprite": {"bank": 0, "u": 0, "v": 0, "width": 32, "height": 32, "frames": 2}
    }
  ]
}
```

Reglas del parser, que rechaza el fichero entero a la primera que no se cumple:
- solo las claves de este ejemplo, ni más ni menos: una clave desconocida suele ser una errata;
- `version` vale 1, y los números son enteros: un `true` no cuenta como 1;
- entre 1 y 100 criaturas, con identificadores únicos;
- cada criatura cumple las reglas de `Creature` y de `SpriteFrames`.

El mensaje del log indica la regla y la ruta del campo (por ejemplo, `creatures[3].sprite.width`), nunca su valor.

## Flujo

```mermaid
sequenceDiagram
    participant M as main.py
    participant A as App
    participant S as LoadingScene
    participant L as Loading
    participant U as ChooseLoadingCreature
    participant C as JsonCreatureCatalog
    M->>M: pyxel.init (título, 256×192, Esc) y pyxel.load
    alt Los recursos no cargan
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
            C-->>U: entradas, o CatalogUnavailableError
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
| Estabilidad del juego frente al catálogo | A08 Software or Data Integrity Failures: un catálogo dañado o manipulado | Solo el módulo `json` de la biblioteca estándar, nunca `pickle`, `eval` ni `yaml`. Parser estricto (claves y tipos exactos y límites). Se descarta el fichero entero y se usa la Criatura_Por_Defecto | R6.1, R6.2, R6.3 |
| Ficheros del equipo del Jugador | A05 Injection (path traversal): una ruta que sale de `assets/` | `resolve_inside`: resuelve la ruta, también los enlaces, y rechaza las absolutas y las que salen de la carpeta, sin abrir el fichero | R6.4 |
| Disponibilidad del juego | A06 Insecure Design y A10 Mishandling of Exceptional Conditions: un fichero enorme, anidado sin fin, con `NaN`, con claves duplicadas o con otra codificación | Lee como mucho 64 KB + 1 byte. Captura `RecursionError` y `UnicodeDecodeError`. Rechaza `NaN`, `Infinity` y las claves duplicadas. Como mucho 100 criaturas | R6.2 |
| El log | A09 Security Logging & Alerting Failures: el contenido del fichero en el log, o texto que falsee líneas del log | El motivo indica la regla y la ruta del campo, nunca el valor. Los identificadores solo se registran después de validarlos | R6.5 |
| El Jugador | A10 Mishandling of Exceptional Conditions: trazas y detalles técnicos en pantalla | `App` protege `update` y `draw`, y `main.py`, la carga de los recursos. Al Jugador, un mensaje genérico; el detalle, con `logger.exception` | R7.1, R7.2 |
| Dependencias | A03 Software Supply Chain Failures | Sin dependencias nuevas: Pyxel (licencia MIT, ya prevista) y la biblioteca estándar | `pip-audit` |

La aleatoriedad no tiene ningún uso de seguridad: `random.Random` basta. bandit avisará (B311). Se marca con `# nosec B311` y un comentario que lo explica.

**Riesgos aceptados** ([decisión 0034](../../docs/decisiones/0034-riesgos-aceptados-pantalla-de-carga.md)):
- **El Jugador puede cambiar el catálogo y los recursos de su copia del juego.** En un juego local de un solo jugador, solo se afecta a sí mismo. Cuando haya servidor, el servidor no se fiará del cliente.
- **La carpeta `assets/` se calcula desde el código fuente** (`game/src/yunque/` → `game/assets/`). Vale para el desarrollo (`uv run`). Empaquetar el juego (web o ejecutable) lo revisará en su fase.

## Plan de tests (TDD, decisión 0020)

Al menos un test por criterio, que lo cita en su docstring (`pantalla-de-carga R<n>.<m>`). Los dobles de prueba: `FakeClock` (un reloj que se mueve a mano), `FakeRandomSource` (devuelve los índices que se le dan), `FakeCatalogSource` (devuelve entradas o lanza `CatalogUnavailableError`) y `RecordingScreen` (anota lo que se dibuja). Los tests de humo abren Pyxel sin ventana (`headless=True`).

| Criterio | Test | Tipo | Doble de prueba |
|---|---|---|---|
| R1.1 | `test_main_opens_window_titled_with_game_name_and_starts_on_loading_scene` | E2E (humo) | Pyxel sin ventana |
| R1.2 | `test_loading_scene_draws_game_name_and_progress_bar` | unitario | `RecordingScreen` |
| R1.3 | `test_loading_scene_shows_current_step_name_while_loading` | unitario | `RecordingScreen`, `FakeClock` |
| R1.4 | `test_creature_is_drawn_only_once_chosen` | unitario | `RecordingScreen` |
| R2.1 | `test_steps_run_in_order_at_most_one_per_update` | unitario | `FakeClock` |
| R2.2 | `test_progress_is_minimum_of_steps_and_time_fraction` (con varios casos) | unitario | `FakeClock` |
| R2.3 | `test_loading_finishes_when_all_steps_done_and_min_duration_elapsed` | unitario | `FakeClock` |
| R2.4 | `test_progress_never_decreases_when_clock_goes_back` | unitario | `FakeClock` |
| R2.5 | `test_progress_uses_only_time_without_steps` | unitario | `FakeClock` |
| R3.1 | `test_choose_returns_item_at_index_given_by_pick_index` y `test_seeded_random_covers_every_index` | unitario (dominio) e integración | `pick_index` falso |
| R3.2 | `test_same_seed_chooses_same_creature` | integración | `SeededRandom` real |
| R3.3 | `test_single_creature_catalog_always_chooses_it` | unitario | `FakeCatalogSource` |
| R3.4 | `test_unavailable_catalog_falls_back_to_default_creature` | unitario | `FakeCatalogSource` |
| R4.1 | `test_finished_loading_shows_press_to_continue` | unitario | `RecordingScreen`, `FakeClock` |
| R4.2 | `test_confirm_after_loading_goes_to_next_scene` | unitario | `FakeClock` |
| R4.3 | `test_confirm_before_loading_finishes_is_ignored` | unitario | `FakeClock` |
| R4.4 | `test_main_uses_escape_as_quit_key` | E2E (humo) | Pyxel sin ventana |
| R5.1 | `test_walker_moves_at_constant_speed_inside_zone` | unitario | — |
| R5.2 | `test_walker_turns_around_and_faces_direction_at_edges` | unitario | — |
| R5.3 | `test_walker_alternates_two_frames_at_constant_rhythm` | unitario | — |
| R5.4 | `test_walker_with_one_frame_always_shows_it` | unitario | — |
| R6.1 | `test_valid_catalog_file_is_loaded` | integración | fichero en `tmp_path` |
| R6.2 | `test_invalid_catalog_files_are_rejected` (sin fichero, JSON roto, claves de más o de menos, tipos, `true` como número, más de 64 KB, más de 100 criaturas, textos largos, `NaN`, claves duplicadas, anidación profunda) | seguridad (negativo) | ficheros en `tmp_path` |
| R6.3 | `test_catalog_with_duplicate_ids_or_bad_sprites_is_rejected` | seguridad (negativo) | ficheros en `tmp_path` |
| R6.4 | `test_paths_outside_assets_are_rejected_without_opening` (`../`, ruta absoluta y, si el sistema lo permite, un enlace) | seguridad (negativo) | `tmp_path` |
| R6.5 | `test_rejected_catalog_logs_reason_without_file_content` | seguridad (negativo) | `caplog`, fichero con un texto marcador |
| R7.1 | `test_missing_resources_show_generic_error_and_log_detail` | E2E (humo) | Pyxel sin ventana, `caplog` |
| R7.2 | `test_unexpected_error_in_scene_shows_generic_error_without_trace` | unitario | escena que lanza, `RecordingScreen`, `caplog` |

Las reglas de `Creature` y de `SpriteFrames`, y `choose`, tienen además sus propios tests unitarios, con los valores justo en el límite y justo fuera (0, 1, 24, 25…). Así el dominio llega al 100 % de cobertura.

## Decisiones de diseño

- **Ventana de 256 × 192 píxeles, a 30 fps**, con el escalado automático de Pyxel. La criatura de 32 × 32 camina por la franja de `x = 24` a `x = 200` y deja sitio para el texto. Todo está en `layout.py`, así que se puede cambiar sin tocar las escenas.
- **Textos sin tildes ni eñes, de momento** (confirmado por `rogermasias` el 2026-12-29). La documentación de Pyxel no dice qué caracteres trae su fuente integrada (de 4 × 6 píxeles). La escena provisional dice "Muy pronto" (en lugar de "Próximamente"), y el error, "Ha ocurrido un error. Pulsa Esc para salir." Se comprueba con la tarea 4; si la fuente no tiene tildes, `pyxel.Font` admite fuentes BDF, OTF y TTF, pero sería un recurso de terceros, con su licencia, y se decidiría aparte.
- **El nombre de la criatura no se muestra en pantalla.** Ningún criterio lo pide. Se guarda como dato, para cuando lo necesite otra spec, y el identificador de la Criatura_Elegida se registra en el log en nivel `INFO`.
- **El dominio, mínimo.** Una criatura de esta spec es solo un identificador y un nombre; dónde está dibujada (`SpriteFrames`) es cosa de los Recursos_Gráficos y vive en `application`, sin importar Pyxel. Así el dominio no se ata al formato de Pyxel antes de la fase de diseño.
- **Sin dependencias nuevas para validar el JSON.** Para un solo formato, pequeño, basta un parser estricto escrito a mano. Si aparecen más formatos (partidas, mundos), se valorará `jsonschema` o `pydantic` con su decisión.
- **Las escenas dibujan sobre el puerto `Screen`.** Así, lo que se ve en pantalla se prueba sin ventana. Solo `PyxelScreen`, `input.py`, `app.py` y `main.py` importan Pyxel.
- **El log va a la salida de errores**, con `logging`, configurado en `main.py`. Un fichero de log, con su ruta y su rotación, llegará en otra spec.
- **La Criatura_Por_Defecto** mide 32 × 32 y tiene dos fotogramas, en el banco 0, en `(0, 0)` y `(32, 0)`, mirando a la derecha. Un color de la paleta queda reservado como transparente. La dibuja un script de `game/tools/` que escribe sus píxeles con Pyxel sin ventana y guarda `yunque.pyxres`. El script se queda en el repositorio para poder regenerarla. El autor la puede sustituir con `pyxel edit`, en el mismo sitio, o añadir criaturas en `creatures.json`.
- **La Carga empieza a contar en su primer `update()`**, no al crearla, para no sumar el tiempo de abrir la ventana. El Progreso es un entero, redondeado hacia abajo, y solo llega a 100 cuando la Carga ha terminado.
- **El paseo:** 1 píxel por fotograma, y cambio de fotograma de animación cada 8 fotogramas de pantalla.
- **La Semilla** se registra en el log en nivel `DEBUG`, para poder repetir una elección si hiciera falta.
