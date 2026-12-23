# 0005 — uv y monorepo con workspace (`game/` + `server/`)

| | |
|---|---|
| **Estado** | Aceptada |
| **Fecha** | 2026-12-17 |
| **Tipo** | Tecnología |
| **Fase** | Fase 0 – Cimientos |
| **Decidido por** | Propuesta de la IA · confirmada por el autor (2026-12-17) |
| **Usuario** | `rogermasias` |

## Contexto

El proyecto tendrá dos programas con dependencias distintas: el juego (Pyxel) y, más adelante, el backend (FastAPI). Hace falta gestionar la versión de Python, los entornos y las dependencias de forma reproducible, con un lock file que ayude contra los fallos de la cadena de suministro (OWASP A03).

## Decisión

Se usa **uv** como gestor de Python, entornos y dependencias. El repositorio es un **monorepo** con un workspace de uv:
- `game/`: el juego, que se crea en la Fase 0;
- `server/`: el backend, que se crea en una fase futura.

El `uv.lock` se versiona.

## Alternativas consideradas

| Alternativa | Por qué no |
|---|---|
| pip + venv + requirements.txt | Es más manual y no tiene un lock completo de serie. |
| Poetry | Es más lento, y uv es hoy la opción más extendida. |
| Repositorios separados para el juego y el backend | Más gestión, y más difícil compartir las reglas del juego para la validación antitrampas. |

## Consecuencias

- **Positivas:** un solo comando para instalar (`uv sync`), lock reproducible y entornos rápidos.
- **Negativas o riesgos:**
  - hay que instalar uv, que no está en el equipo (se pedirá confirmación);
  - el `.venv` dentro de Synology Drive hay que excluirlo de la sincronización.

## Relacionado

[0002](0002-python-3-12.md) · [0006](0006-backend-fastapi.md)
