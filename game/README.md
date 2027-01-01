# game — El juego (cliente Pyxel)

El juego, **Realmsmith**: un RPG por turnos en pixel art, hecho con Pyxel (decisión 0003). En el código, el paquete se llama `yunque`, el nombre interno (decisión 0028). Las reglas del juego no están aquí, sino en `core/` (decisión 0026).

**Estado:** implementadas las specs `001-pantalla-de-carga` (tarea 10), la primera parte del esqueleto andante, `002-textos-multiidioma`, con los textos en español e inglés y una fuente con tildes, y `003-inicio-de-sesion`, con una cuenta de desarrollo y la contraseña protegida con Argon2id. El diseño del juego tendrá su propia fase (decisión 0008).

## Capas, de dentro hacia fuera

| Capa | Qué contiene |
|---|---|
| `core/` (otro paquete) | El dominio: las reglas del juego |
| `application/` | Casos de uso y puertos (`typing.Protocol`). Solo depende de `core` |
| `infrastructure/` | Adaptadores que implementan los puertos: guardado, configuración, HTTP y, más adelante, la BD local SQLite (0017), la sesión con la API del servidor (0019) y la generación con IA con Genkit (0015 y 0016) |
| `presentation/` | Pyxel: escenas, input y render. Sin reglas de juego |
| `main.py` | El composition root: el único sitio que crea y conecta los adaptadores |

## Código reutilizable: una `shared/` por capa (decisión 0032)

| Carpeta | Qué contiene |
|---|---|
| `application/shared/` | Lo común a varios casos de uso: tipos de resultado, errores de aplicación y puertos que usan varios |
| `infrastructure/shared/` | Utilidades comunes de los adaptadores: resolución de rutas segura (contra path traversal), lectura de JSON validado contra un esquema… |
| `presentation/shared/` | Componentes de interfaz reutilizables, con Pyxel: botón, panel, menú, caja de texto, ventana de diálogo, cursor… |

- Va a `shared/` lo **genérico**: lo que no sabe quién lo usa (no importa escenas, casos de uso ni adaptadores concretos) y recibe por parámetros lo que cambia (textos, posiciones, colores, acciones).
- Lo que nace específico pasa a `shared/` cuando aparece su segundo uso, con un refactor y los tests en verde.
- Los módulos se llaman por lo que hacen (`walker.py`, `progress_bar.py`), nunca `utils.py`, `helpers.py` ni `common.py`.
- Las carpetas se crean cuando hay algo que poner.

Los dibujos de las criaturas no son ficheros de recursos: son datos, hoy en memoria (`infrastructure/builtin_creatures.py`) y más adelante en SQLite (decisión 0035).

## Reglas

- `pyxel` solo se importa en `presentation/` y en `main.py`.
- El nombre comercial (Realmsmith) vive en una sola constante de `presentation/`, nunca en nombres de paquetes, módulos ni identificadores (decisión 0028).
- No importa nada de `server/`: con el servidor solo habla por la API REST (decisión 0019).
- En cada capa, `shared/` no importa nada del resto de su capa: el resto de la capa usa `shared/`, y no al revés (decisión 0032).
- Lo comprueba import-linter (tarea 5).

## Estructura prevista

```
game/
├── pyproject.toml          ← miembro del workspace de uv; depende de core (tarea 4)
├── src/yunque/             ← paquete yunque (nombre interno, decisión 0028)
│   ├── application/
│   │   └── shared/         ← lo común a varios casos de uso (decisión 0032)
│   ├── infrastructure/
│   │   └── shared/         ← rutas seguras, JSON validado…
│   ├── presentation/
│   │   └── shared/         ← componentes de UI: botón, panel, menú…
│   └── main.py
└── tests/{unit,integration}/
```
