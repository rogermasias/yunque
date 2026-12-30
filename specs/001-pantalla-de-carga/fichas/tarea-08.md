# Ficha — pantalla-de-carga, tarea 08

**Spec:** `specs/001-pantalla-de-carga/` · **Tarea:** 8 de `tasks.md` · **Fecha:** 2026-12-29 · **Usuario:** `rogermasias`

## Objetivo

Crear el adaptador que lee el Catálogo_De_Criaturas de un JSON y lo valida entero (`JsonCreatureCatalog`), y el módulo que sabe cómo están organizados los recursos (`game_assets.py`).

## Criterios

Texto literal de `requirements.md`:

- `pantalla-de-carga R6.1`: EL Sistema DEBERÁ leer el Catálogo_De_Criaturas de un fichero JSON de la carpeta de recursos del juego y validarlo contra su esquema antes de usar ninguna Criatura.
- `pantalla-de-carga R6.2`: SI el fichero no existe, no es JSON válido, no cumple el esquema o supera los límites de tamaño, de número de criaturas o de longitud de los textos, EL Sistema DEBERÁ descartarlo entero y usar la Criatura_Por_Defecto.
- `pantalla-de-carga R6.3`: SI dos Criaturas tienen el mismo identificador, o algún Fotograma_De_Animación tiene un tamaño no admitido o queda fuera de su Banco_De_Imágenes, EL Sistema DEBERÁ descartar el catálogo entero y usar la Criatura_Por_Defecto.
- `pantalla-de-carga R6.4`: SI la ruta del catálogo apunta fuera de la carpeta de recursos del juego, EL Sistema DEBERÁ rechazarla sin abrir el fichero.
- `pantalla-de-carga R6.5`: CUANDO el Sistema descarte el catálogo, EL Sistema DEBERÁ registrar el motivo en el log, sin el contenido del fichero, y seguir con la Pantalla_De_Carga sin mostrar el error al Jugador.

"Usar la Criatura_Por_Defecto" lo hace el caso de uso (tarea 4) cuando el adaptador lanza `CatalogUnavailableError`.

## Capas y ficheros

| Capa | Fichero | Nuevo o existente | Qué cambia |
|---|---|---|---|
| `infrastructure` | `game/src/yunque/infrastructure/game_assets.py` | Nuevo | Carpeta y nombres de los recursos, y `DEFAULT_CREATURE` |
| `infrastructure` | `game/src/yunque/infrastructure/json_creature_catalog.py` | Nuevo | `JsonCreatureCatalog` |
| tests | `game/tests/integration/test_json_creature_catalog.py` | Nuevo | Tests con ficheros en `tmp_path` |

## Interfaz

```python
# infrastructure/game_assets.py
ASSETS_DIR: Final[Path]              # game/assets, calculada desde este fichero
CATALOG_FILE: Final = "creatures.json"
RESOURCES_FILE: Final = "yunque.pyxres"
DEFAULT_CREATURE: Final[CatalogEntry]  # id "default", nombre "Default", banco 0, u 0, v 0, 32 x 32, 2 fotogramas


# infrastructure/json_creature_catalog.py
class JsonCreatureCatalog:                # implementa CreatureCatalogSource
    def __init__(self, assets_dir: Path) -> None: ...
    def load(self) -> Sequence[CatalogEntry]: ...
```

`load()`:
1. `resolve_inside(assets_dir, game_assets.CATALOG_FILE)` (se lee del módulo en cada llamada) y `read_json` sobre la ruta **que devuelve**, con un límite de 64 KB (65536 bytes).
2. Parser estricto. Formato (`design.md`):
   ```json
   {"version": 1, "creatures": [{"id": "default", "name": "Default",
     "sprite": {"bank": 0, "u": 0, "v": 0, "width": 32, "height": 32, "frames": 2}}]}
   ```
   - en los tres niveles, objetos con exactamente esas claves, ni más ni menos;
   - `version` es el entero 1, y todos los números son enteros: ni `true`, ni `1.0`, ni `1.5`, ni texto, ni `null`;
   - `id` y `name` son texto (se comprueba antes de construir `Creature`);
   - `creatures` es una lista de 1 a 100 elementos, con identificadores únicos;
   - cada criatura cumple `Creature` y `SpriteFrames` (`frames` es `frame_count`).
3. Cualquier fallo (`UnsafePathError`, `JsonFileError` o una regla) registra **una** línea `WARNING` con la regla y, si la hay, la ruta del campo (por ejemplo, `creatures[3].sprite.width`), y lanza `CatalogUnavailableError` con ese mismo motivo.
   - El motivo no incluye ningún valor ni nombre de clave sacado del fichero, ni la ruta del disco.
   - El log no lleva traza (`logger.exception` y `exc_info` incluirían la ruta de la causa).
   - Se rechaza el fichero entero a la primera regla que no se cumple.

## Tests

| Criterio | Tipo | Qué comprueba | Casos límite y de error |
|---|---|---|---|
| R6.1 | Integración | Un catálogo válido se carga, con sus criaturas en orden y sus fotogramas | 1 y 100 criaturas; con BOM |
| R6.2 | Seguridad (negativo) | Se descarta | Sin fichero, JSON roto, más de 64 KB, `null`, raíz que no es objeto, claves de más y de menos en cada nivel, `version` 2, `true` y `1.0` como números, decimal y `null` en los campos del sprite, `id` o `name` que no son texto, 0 y 101 criaturas, textos largos, nombre con sustituto suelto (`\\ud800`), `NaN`, clave duplicada, anidación profunda |
| R6.3 | Seguridad (negativo) | Identificadores repetidos, tamaños no admitidos y fotogramas fuera del banco | Un solo fallo en la última criatura descarta todo |
| R6.4 | Seguridad (negativo) | Una ruta que sale de la carpeta se rechaza sin abrir el fichero | Sustituyendo `game_assets.CATALOG_FILE` por `../fuera.json`, con un fichero válido fuera |
| R6.5 | Seguridad (negativo) | Una línea `WARNING` con el motivo y la ruta del campo, sin contenido, sin ruta del disco y sin traza | Con un texto marcador en valores, claves y nombre de carpeta; un catálogo válido no registra avisos |
| R6.3 | Unitario | `DEFAULT_CREATURE` es la de la ficha y `ASSETS_DIR` es `game/assets` | — |

Cada test cita su criterio en el docstring. Cobertura del 100 % de los ficheros nuevos.

## Fuera de alcance

- El fichero real `creatures.json` y los dibujos (tarea 14) y el composition root (tarea 15).
- Validar el JSON con una dependencia (`jsonschema`, `pydantic`): `design.md` lo descarta.

## Seguridad

Controles de `design.md`: A08 (parser estricto y fichero rechazado entero), A05 (ruta segura), A06/A10 (límites) y A09 (log sin contenido). Sin dependencias.

## Evaluación (decisión 0031)

| Especialista | ¿Actúa? | Por qué |
|---|---|---|
| `evaluador-arquitectura` | Sí | Adaptador de un puerto |
| `evaluador-seguridad` | Sí | Valida una entrada externa y escribe en el log |

## Registro del bucle

| Vuelta | Paso | Rol | Resultado | Hallazgos |
|---|---|---|---|---|
| 0 | Interfaz | `generador` | LISTO | — |
| 0 | Rojo | `tester` | 158 tests en rojo por `NotImplementedError`; 2 en verde | — |
| 0 | Verde y refactor | `generador` | LISTO: 525 tests en verde, cobertura 100 % y quality gate en verde | — |
| 0 | Verificación | `tester` | LISTO: añadió 18 casos; 543 tests en verde | Ninguno |
| 0 | Panel | `evaluador-arquitectura` y `evaluador-seguridad` | LISTO | Ninguno |
| 0 | Panel | `evaluador` | HALLAZGOS | F1 (menor) |

**Vueltas de corrección:** 0. Sin hallazgos bloqueantes ni importantes, no actuó el `verificador`.

### Pendiente para el autor

- **F1 (menor, sin verificar):** cuando un valor incumple una regla de `Creature` o de `SpriteFrames`, el motivo del log señala el objeto (`creatures[0].sprite`) y usa el nombre interno del campo (`frame_count`, `creature_id`) en lugar de la clave del JSON (`frames`, `id`). Se entiende y no incluye datos del fichero. Propuesta: aceptarlo así por ahora.
