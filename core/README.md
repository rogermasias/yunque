# core — Reglas del juego

Paquete compartido con las **reglas del juego**: la capa `domain` de la Clean Architecture (decisiones 0004 y 0026). Lo usan el juego (`game/`) y el servidor (`server/`), para que los dos apliquen exactamente las mismas reglas.

**Estado:** solo existe esta carpeta. El código y su `pyproject.toml` llegan con la tarea 4 (uv) y con el esqueleto andante (tarea 10).

## Qué contiene

- Entidades, value objects inmutables (`@dataclass(frozen=True)`) y reglas del juego.
- La validación según esas reglas de lo que llega de fuera:
  - los mundos, al descargarlos en el cliente y al publicarlos en el servidor (decisión 0017);
  - el contenido generado con IA (decisión 0016);
  - las partidas, para evitar trampas.

## Reglas

- **Python puro:** sin dependencias externas, sin Pyxel, sin FastAPI y sin E/S (ni ficheros, ni red, ni base de datos).
- Sin `datetime.now()` ni `random` directos: el reloj y la aleatoriedad se inyectan, con semilla, para que todo sea reproducible y testeable.
- No importa nada de `game/` ni de `server/`. Lo comprueba import-linter (tarea 5).
- Cobertura del 100 % (decisión 0020).

## Estructura prevista

```
core/
├── pyproject.toml        ← miembro del workspace de uv (tarea 4)
├── src/yunque_core/      ← paquete yunque_core (nombre interno, decisión 0028)
└── tests/                ← tests unitarios
```
