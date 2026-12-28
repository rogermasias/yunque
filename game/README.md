# game — El juego (cliente Pyxel)

El juego, **Realmsmith**: un RPG por turnos en pixel art, hecho con Pyxel (decisión 0003). En el código, el paquete se llama `yunque`, el nombre interno (decisión 0028). Las reglas del juego no están aquí, sino en `core/` (decisión 0026).

**Estado:** solo existe esta carpeta. El código y su `pyproject.toml` llegan con la tarea 4 (uv) y con el esqueleto andante (tarea 10). El diseño del juego tendrá su propia fase (decisión 0008).

## Capas, de dentro hacia fuera

| Capa | Qué contiene |
|---|---|
| `core/` (otro paquete) | El dominio: las reglas del juego |
| `application/` | Casos de uso y puertos (`typing.Protocol`). Solo depende de `core` |
| `infrastructure/` | Adaptadores que implementan los puertos: guardado, configuración, HTTP y, más adelante, la BD local SQLite (0017), la sesión con la API del servidor (0019) y la generación con IA con Genkit (0015 y 0016) |
| `presentation/` | Pyxel: escenas, input y render. Sin reglas de juego |
| `main.py` | El composition root: el único sitio que crea y conecta los adaptadores |

## Reglas

- `pyxel` solo se importa en `presentation/` y en `main.py`.
- El nombre comercial (Realmsmith) vive en una sola constante de `presentation/`, nunca en nombres de paquetes, módulos ni identificadores (decisión 0028).
- No importa nada de `server/`: con el servidor solo habla por la API REST (decisión 0019).
- Lo comprueba import-linter (tarea 5).

## Estructura prevista

```
game/
├── pyproject.toml          ← miembro del workspace de uv; depende de core (tarea 4)
├── src/yunque/             ← paquete yunque (nombre interno, decisión 0028)
│   ├── application/
│   ├── infrastructure/
│   ├── presentation/
│   └── main.py
├── assets/                 ← recursos de Pyxel (.pyxres): sprites, mapas y sonido
└── tests/{unit,integration}/
```
