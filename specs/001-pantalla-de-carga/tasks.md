# Tareas — Pantalla de carga

Diseño: [design.md](design.md) · Estados: `Pendiente` · `En curso` · `Hecho` · **Estado:** Aprobado · **Aprobado por:** `rogermasias` (2026-12-29, con el cambio de la [decisión 0035](../../docs/decisiones/0035-dibujos-de-criaturas-como-datos.md))

Cada tarea se implementa en bucle con `/implementar` (decisión 0024), en la rama `spec/001-pantalla-de-carga` (decisión 0030). Su ficha está en `fichas/tarea-NN.md`.

**Antes de empezar:**
- las tareas 4 (uv y workspace) y 5 (herramientas de calidad) de la Fase 0 están hechas;
- la spec está aprobada y subida a `main`;
- el bucle se ejecuta fuera del modo plan.

**Orden:** de dentro hacia fuera. Primero el dominio, después `application`, `infrastructure` y `presentation`, y al final los recursos y el composition root. Así cada tarea solo usa lo que ya existe y está probado.

**Cambio del 2026-12-29 (decisión 0035):** las tareas 1 a 13 se hicieron con los dibujos en `.pyxres` y el catálogo en un fichero JSON. Las tareas 14 a 17 lo cambian por un catálogo en memoria y sustituyen a las antiguas 14 y 15. Lo hecho en las tareas 6, 7 y 8 se retira en la 16. Se añade antes de quitar, para que cada commit deje los tests en verde.

**Panel de cada tarea** (decisión 0031): el `evaluador` funcional actúa siempre. Los especialistas que se indican son una propuesta; la ficha lo confirma.

- [x] 1. `Creature` e `InvalidCreatureError`, en `core/src/yunque_core/creature.py` (cubre R6.2 y R6.3: los límites del identificador y del nombre) · ficha: `fichas/tarea-01.md` · panel: funcional y seguridad
  - [x] Ficha (especificador), con los especialistas que actúan: [tarea-01.md](fichas/tarea-01.md)
  - [x] Test que falla (marcar solo después de verlo fallar por el motivo correcto)
  - [x] Implementación mínima (verde)
  - [x] Refactor y quality gate
  - [x] Verificación (tester) y evaluación (panel) sin hallazgos confirmados pendientes · vueltas de corrección: 0
  - [x] Commit en la rama
- [x] 2. `choose`, la elección al azar genérica, en `core/src/yunque_core/shared/random_choice.py` (cubre R3.1 y R3.3) · ficha: `fichas/tarea-02.md` · panel: funcional y arquitectura (primer `shared/`)
  - [x] Ficha (especificador), con los especialistas que actúan: [tarea-02.md](fichas/tarea-02.md)
  - [x] Test que falla (marcar solo después de verlo fallar por el motivo correcto)
  - [x] Implementación mínima (verde)
  - [x] Refactor y quality gate
  - [x] Verificación (tester) y evaluación (panel) sin hallazgos confirmados pendientes · vueltas de corrección: 0
  - [x] Commit en la rama
- [x] 3. `SpriteFrames`, `CatalogEntry`, `CatalogUnavailableError` y el puerto `CreatureCatalogSource`, en `game/src/yunque/application/creature_catalog.py` (cubre R6.3: tamaños admitidos y fotogramas dentro del Banco_De_Imágenes) · ficha: `fichas/tarea-03.md` · panel: funcional, arquitectura y seguridad
  - [x] Ficha (especificador), con los especialistas que actúan: [tarea-03.md](fichas/tarea-03.md)
  - [x] Test que falla (marcar solo después de verlo fallar por el motivo correcto)
  - [x] Implementación mínima (verde)
  - [x] Refactor y quality gate
  - [x] Verificación (tester) y evaluación (panel) sin hallazgos confirmados pendientes · vueltas de corrección: 1
  - [x] Commit en la rama
- [x] 4. Caso de uso `ChooseLoadingCreature` y puerto `RandomSource` (`application/choose_loading_creature.py` y `application/shared/random_source.py`), con *fakes* del catálogo y del azar (cubre R3.1, R3.3 y R3.4) · ficha: `fichas/tarea-04.md` · panel: funcional y arquitectura
  - [x] Ficha (especificador), con los especialistas que actúan: [tarea-04.md](fichas/tarea-04.md)
  - [x] Test que falla (marcar solo después de verlo fallar por el motivo correcto)
  - [x] Implementación mínima (verde)
  - [x] Refactor y quality gate
  - [x] Verificación (tester) y evaluación (panel) sin hallazgos confirmados pendientes · vueltas de corrección: 0
  - [x] Commit en la rama
- [x] 5. La Carga: `LoadingStep`, `Loading` y el puerto `Clock` (`application/shared/loading.py` y `application/shared/clock.py`), con un reloj falso (cubre R2.1, R2.2, R2.3, R2.4 y R2.5) · ficha: `fichas/tarea-05.md` · panel: funcional y arquitectura
  - [x] Ficha (especificador), con los especialistas que actúan: [tarea-05.md](fichas/tarea-05.md)
  - [x] Test que falla (marcar solo después de verlo fallar por el motivo correcto)
  - [x] Implementación mínima (verde)
  - [x] Refactor y quality gate
  - [x] Verificación (tester) y evaluación (panel) sin hallazgos confirmados pendientes · vueltas de corrección: 0
  - [x] Commit en la rama
- [x] 6. Rutas seguras: `resolve_inside` y `UnsafePathError`, en `infrastructure/shared/safe_paths.py` (cubre R6.4) · ficha: `fichas/tarea-06.md` · panel: funcional, arquitectura y seguridad
  - [x] Ficha (especificador), con los especialistas que actúan: [tarea-06.md](fichas/tarea-06.md)
  - [x] Test que falla (marcar solo después de verlo fallar por el motivo correcto)
  - [x] Implementación mínima (verde)
  - [x] Refactor y quality gate
  - [x] Verificación (tester) y evaluación (panel) sin hallazgos confirmados pendientes · vueltas de corrección: 0
  - [x] Commit en la rama
- [x] 7. Lectura de JSON con límites: `read_json` y `JsonFileError`, en `infrastructure/shared/json_files.py` (cubre R6.2: tamaño, JSON no válido, `NaN`, claves duplicadas, codificación y anidación) · ficha: `fichas/tarea-07.md` · panel: funcional, arquitectura y seguridad
  - [x] Ficha (especificador), con los especialistas que actúan: [tarea-07.md](fichas/tarea-07.md)
  - [x] Test que falla (marcar solo después de verlo fallar por el motivo correcto)
  - [x] Implementación mínima (verde)
  - [x] Refactor y quality gate
  - [x] Verificación (tester) y evaluación (panel) sin hallazgos confirmados pendientes · vueltas de corrección: 1
  - [x] Commit en la rama
- [x] 8. Catálogo de criaturas: `JsonCreatureCatalog` (`infrastructure/json_creature_catalog.py`), con el parser estricto y el log sin contenido, y `game_assets.py`, con la carpeta de recursos y `DEFAULT_CREATURE` (cubre R6.1, R6.2, R6.3, R6.4 y R6.5) · ficha: `fichas/tarea-08.md` · panel: funcional, arquitectura y seguridad
  - [x] Ficha (especificador), con los especialistas que actúan: [tarea-08.md](fichas/tarea-08.md)
  - [x] Test que falla (marcar solo después de verlo fallar por el motivo correcto)
  - [x] Implementación mínima (verde)
  - [x] Refactor y quality gate
  - [x] Verificación (tester) y evaluación (panel) sin hallazgos confirmados pendientes · vueltas de corrección: 0
  - [x] Commit en la rama
- [x] 9. Reloj y azar reales: `MonotonicClock` y `SeededRandom` (`infrastructure/monotonic_clock.py` y `infrastructure/seeded_random.py`), con el `# nosec B311` justificado (cubre R3.1 y R3.2) · ficha: `fichas/tarea-09.md` · panel: funcional, arquitectura y seguridad
  - [x] Ficha (especificador), con los especialistas que actúan: [tarea-09.md](fichas/tarea-09.md)
  - [x] Test que falla (marcar solo después de verlo fallar por el motivo correcto)
  - [x] Implementación mínima (verde)
  - [x] Refactor y quality gate
  - [x] Verificación (tester) y evaluación (panel) sin hallazgos confirmados pendientes · vueltas de corrección: 0
  - [x] Commit en la rama
- [x] 10. El paseo de la criatura: `Walker`, en `presentation/shared/walker.py`, sin Pyxel (cubre R5.1, R5.2, R5.3 y R5.4) · ficha: `fichas/tarea-10.md` · panel: funcional y arquitectura
  - [x] Ficha (especificador), con los especialistas que actúan: [tarea-10.md](fichas/tarea-10.md)
  - [x] Test que falla (marcar solo después de verlo fallar por el motivo correcto)
  - [x] Implementación mínima (verde)
  - [x] Refactor y quality gate
  - [x] Verificación (tester) y evaluación (panel) sin hallazgos confirmados pendientes · vueltas de corrección: 0
  - [x] Commit en la rama
- [x] 11. Componentes de pantalla en `presentation/shared/`: el puerto `Screen` y `PyxelScreen`, `Scene`, `InputState` y `read_input`, la barra de progreso y el texto centrado, con `RecordingScreen` en los tests (cubre R1.2: la Barra_De_Progreso) · ficha: `fichas/tarea-11.md` · panel: funcional y arquitectura
  - [x] Ficha (especificador), con los especialistas que actúan: [tarea-11.md](fichas/tarea-11.md)
  - [x] Test que falla (marcar solo después de verlo fallar por el motivo correcto)
  - [x] Implementación mínima (verde)
  - [x] Refactor y quality gate
  - [x] Verificación (tester) y evaluación (panel) sin hallazgos confirmados pendientes · vueltas de corrección: 0
  - [x] Commit en la rama
- [x] 12. `LoadingScene`, con `texts.py` (los textos y `GAME_NAME`) y `layout.py` (cubre R1.2, R1.3, R1.4, R4.1, R4.2 y R4.3) · ficha: `fichas/tarea-12.md` · panel: funcional y arquitectura
  - [x] Ficha (especificador), con los especialistas que actúan: [tarea-12.md](fichas/tarea-12.md)
  - [x] Test que falla (marcar solo después de verlo fallar por el motivo correcto)
  - [x] Implementación mínima (verde)
  - [x] Refactor y quality gate
  - [x] Verificación (tester) y evaluación (panel) sin hallazgos confirmados pendientes · vueltas de corrección: 0
  - [x] Commit en la rama
- [x] 13. `ComingSoonScene`, `ErrorScene` y `App`, que cambia de escena y protege `update` y `draw` (cubre R4.2 y R7.2) · ficha: `fichas/tarea-13.md` · panel: funcional, arquitectura y seguridad
  - [x] Ficha (especificador), con los especialistas que actúan: [tarea-13.md](fichas/tarea-13.md)
  - [x] Test que falla (marcar solo después de verlo fallar por el motivo correcto)
  - [x] Implementación mínima (verde)
  - [x] Refactor y quality gate
  - [x] Verificación (tester) y evaluación (panel) sin hallazgos confirmados pendientes · vueltas de corrección: 0
  - [x] Commit en la rama
- [x] 14. El Dibujo en el dominio: `PixelSprite` e `InvalidPixelSpriteError`, en `core/src/yunque_core/pixel_sprite.py`. Solo añade (cubre R6.1, R6.3 y R6.5) · ficha: `fichas/tarea-14.md` · panel: funcional y seguridad
  - [x] Ficha (especificador), con los especialistas que actúan: [tarea-14.md](fichas/tarea-14.md)
  - [x] Test que falla (marcar solo después de verlo fallar por el motivo correcto)
  - [x] Implementación mínima (verde)
  - [x] Refactor y quality gate
  - [x] Verificación (tester) y evaluación (panel) sin hallazgos confirmados pendientes · vueltas de corrección: 0
  - [x] Commit en la rama
- [x] 15. Pintar un Dibujo: un método nuevo de `Screen`, `PyxelScreen` y `RecordingScreen` para pintar un fotograma de un `PixelSprite`, con el negro, la transparencia y el volteo, sin quitar todavía el anterior (cubre R1.4 y R5.2) · ficha: `fichas/tarea-15.md` · panel: funcional y arquitectura
  - [x] Ficha (especificador), con los especialistas que actúan: [tarea-15.md](fichas/tarea-15.md)
  - [x] Test que falla (marcar solo después de verlo fallar por el motivo correcto)
  - [x] Implementación mínima (verde)
  - [x] Refactor y quality gate
  - [x] Verificación (tester) y evaluación (panel) sin hallazgos confirmados pendientes · vueltas de corrección: 0
  - [x] Commit en la rama
- [x] 16. El catálogo en memoria: `CatalogEntry` con `PixelSprite`, `InMemoryCreatureCatalog`, `builtin_creatures.py` con el yunque y `LoadingScene` pintando con el método nuevo. Se quitan `SpriteFrames`, el método anterior de `Screen`, el catálogo en fichero, `game_assets.py`, `safe_paths.py` y `json_files.py`, con sus tests y su contrato de import-linter. Los tests cambian porque ha cambiado la spec (cubre R1.4, R3.4, R5.2 y R6.4) · ficha: `fichas/tarea-16.md` · panel: funcional, arquitectura y seguridad
  - [x] Ficha (especificador), con los especialistas que actúan: [tarea-16.md](fichas/tarea-16.md)
  - [x] Test que falla (marcar solo después de verlo fallar por el motivo correcto)
  - [x] Implementación mínima (verde)
  - [x] Refactor y quality gate
  - [x] Verificación (tester) y evaluación (panel) sin hallazgos confirmados pendientes · vueltas de corrección: 0
  - [x] Commit en la rama
- [x] 17. Composition root: `main.py` y `__main__.py` (log, ventana, adaptadores y escenas), con tests de humo de Pyxel sin ventana (cubre R1.1, R4.4 y R7.1) · ficha: `fichas/tarea-17.md` · panel: funcional, arquitectura y seguridad
  - [x] Ficha (especificador), con los especialistas que actúan: [tarea-17.md](fichas/tarea-17.md)
  - [x] Test que falla (marcar solo después de verlo fallar por el motivo correcto)
  - [x] Implementación mínima (verde)
  - [x] Refactor y quality gate
  - [x] Verificación (tester) y evaluación (panel) sin hallazgos confirmados pendientes · vueltas de corrección: 0
  - [x] Commit en la rama
- [x] 18. Trazabilidad: cada criterio de `requirements.md` (de R1.1 a R7.2) aparece en el docstring de al menos un test
- [x] 19. Panel final sobre la spec entera (decisión 0031) y documentación al día (esta spec, `specs/README.md`, el plan, la bitácora y `CONTINUIDAD.md`)
  - Panel final: un hallazgo confirmado (F1, `Creature` no comprobaba los tipos), corregido en una vuelta; lo demás, menores anotados. Registro en [tarea-01.md](fichas/tarea-01.md)
- [x] 20. Unificador: lista de integración en verde e informe al autor, que prueba el juego a mano (`uv run --package yunque python -m yunque`). El merge, cuando el autor diga "integra" (decisión 0030)
