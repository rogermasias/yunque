# 0026 — Reglas del juego en un paquete compartido: `core/`, `game/` y `server/`

| | |
|---|---|
| **Estado** | Aceptada |
| **Fecha** | 2026-12-28 |
| **Tipo** | Arquitectura |
| **Fase** | Fase 0 – Cimientos (tarea 4) |
| **Decidido por** | Autor: pidió crear ya dos carpetas, una para el juego y otra para el webservice, y preguntó si había una idea mejor. Entre las opciones de la IA eligió tres carpetas (`core/`, `game/` y `server/`), solo con un README por ahora, y mantener el nombre `server/` |
| **Usuario** | `rogermasias` |

## Contexto

- La [0005](0005-uv-monorepo.md) fijó un monorepo con un workspace de uv: `game/` (el juego) y `server/` (el backend).
- La [0004](0004-clean-architecture.md) organizó el cliente en cuatro capas, con `domain/` dentro, y ya preveía que el backend reutilizara las reglas del juego.

El servidor va a necesitar esas reglas:
- para validar los mundos que se publican ([0017](0017-dos-bases-de-datos.md));
- para revalidar el contenido generado con IA ([0016](0016-byok-en-el-cliente.md));
- para comprobar las partidas y evitar trampas ([0006](0006-backend-fastapi.md)).

Si las reglas viven dentro de `game/`, el servidor tiene que depender del juego entero, Pyxel incluido. Eso tiene tres problemas:
- la imagen Docker del servidor ([0023](0023-alojamiento-del-servidor.md)) es más pesada;
- hay más dependencias que auditar (OWASP A03, cadena de suministro);
- el servidor queda acoplado al cliente.

## Decisión

1. **Tres paquetes en el workspace de uv:**

   | Carpeta | Paquete (provisional) | Qué contiene | Depende de |
   |---|---|---|---|
   | `core/` | `tfm_rpg_core` | La capa `domain`: entidades, value objects y reglas del juego, incluida la validación según esas reglas | Nada: Python puro |
   | `game/` | `tfm_rpg` | El cliente: `application`, `infrastructure`, `presentation` (Pyxel) y `main.py` | `core` |
   | `server/` | `tfm_rpg_server` | El backend FastAPI, con sus propias capas (fase futura) | `core` |

2. **La regla de dependencias se amplía:**
   - `core` no importa nada de `game` ni de `server`, ni librerías externas;
   - `game` y `server` no se importan entre sí: se hablan solo por la API REST ([0019](0019-api-rest-publica.md));
   - `pyxel` solo está en `game/` (en `presentation/` y `main.py`). El servidor nunca lo instala;
   - import-linter lo comprueba (tarea 5).
3. **Solo se comparte el dominio.** Cada programa tiene sus propios casos de uso, adaptadores y presentación, porque los del juego y los del servidor son distintos. Si más adelante hace falta compartir algo más, por ejemplo el esquema de un mundo, se decide entonces.
4. **Cobertura:** el 100 % que la [0020](0020-tdd-con-ia.md) exige al dominio se aplica a `core/`.
5. **Ahora solo se crean las carpetas**, cada una con un `README.md`: qué contiene, sus capas, de qué depende y su estado.
   - El código y los `pyproject.toml` llegan con la tarea 4, que necesita instalar uv.
   - `server/` se queda así hasta que se abra su fase: no se adelanta trabajo.
6. **Nombres:** el webservice sigue llamándose `server/`, como en las decisiones 0005, 0019, 0022 y 0023. Los nombres de los paquetes son provisionales hasta que el juego tenga nombre.
7. **Relación con las decisiones anteriores:**
   - **sustituye en parte a la [0004](0004-clean-architecture.md)**: la capa `domain` pasa del cliente a `core/`. Las cuatro capas y la regla de dependencias siguen igual;
   - **amplía la [0005](0005-uv-monorepo.md)**: el workspace tiene un tercer miembro.

## Alternativas consideradas

| Alternativa | Por qué no |
|---|---|
| Dos carpetas, con el dominio dentro de `game/` | El servidor tendría que depender del juego e instalar Pyxel: imagen más pesada, más dependencias que auditar y acoplamiento con el cliente. |
| Extraer `core/` cuando llegue el servidor | Habría que mover ficheros, imports, contratos y tests con el código ya escrito. Ahora no hay código, así que separarlo no cuesta nada. |
| Compartir también `application` | Los casos de uso del juego y los del servidor son distintos. Compartirlos los acoplaría. |
| `core` en un repositorio aparte, como paquete publicado | Más gestión. La 0005 ya eligió un monorepo precisamente para compartir las reglas. |
| Llamar `api/` o `webservice/` a la carpeta del servidor | Habría que cambiar el nombre en todas las decisiones y documentos que ya dicen `server/`. |
| Crear también las subcarpetas de las capas, vacías | La estructura real la crea la tarea 4 con uv. Unas carpetas vacías no aportan nada. |

## Consecuencias

- **Positivas:**
  - el servidor no instala Pyxel: imagen más ligera y menos dependencias que auditar;
  - el cliente y el servidor aplican las mismas reglas, así que la validación antitrampas es real;
  - la pureza del dominio la garantiza el propio paquete, que no tiene dependencias, además de import-linter;
  - los tests del dominio son rápidos y no necesitan nada más.
- **Negativas o riesgos:**
  - tres `pyproject.toml` y un contrato más de import-linter;
  - los nombres provisionales habrá que cambiarlos cuando el juego tenga nombre;
  - la documentación que situaba el dominio dentro del cliente se actualiza.

## Relacionado

[0004](0004-clean-architecture.md) · [0005](0005-uv-monorepo.md) · [0006](0006-backend-fastapi.md) · [0016](0016-byok-en-el-cliente.md) · [0017](0017-dos-bases-de-datos.md) · [0019](0019-api-rest-publica.md) · [0020](0020-tdd-con-ia.md) · [0023](0023-alojamiento-del-servidor.md) · `core/README.md`, `game/README.md` y `server/README.md` · `CLAUDE.md` ("Arquitectura" y "Mapa de carpetas") · skill `revision-arquitectura`
