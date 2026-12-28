# 0027 — Plan de salida de uv: el proyecto también se instala con pip

| | |
|---|---|
| **Estado** | Aceptada |
| **Fecha** | 2026-12-28 |
| **Tipo** | Tecnología |
| **Fase** | Fase 0 – Cimientos (tareas 4, 5 y 6) |
| **Decidido por** | Autor (pidió el plan de salida) · Propuesta de la IA (las reglas y el nivel de protección), confirmada por el autor (2026-12-28) |
| **Usuario** | `rogermasias` |

## Contexto

- La [0005](0005-uv-monorepo.md) eligió uv por facilidad: gestiona Python, los entornos y las dependencias, con un lock reproducible y un workspace para varios paquetes (`core/`, `game/` y `server/`, decisión [0026](0026-paquete-core-compartido.md)).
- uv no es la herramienta estándar de Python. La estándar es `venv` + `pip`, que vienen con Python. uv es de una empresa privada, es joven, y su lock (`uv.lock`) tiene un formato propio.
- El autor no quiere depender tanto de una herramienta que no es estándar, aunque la mantiene por facilidad. Pide dejar documentados los pasos para seguir sin uv.
- El riesgo no es inmediato: si uv dejara de mantenerse, la versión instalada seguiría funcionando y las versiones publicadas seguirían en PyPI. Pero el proyecto durará meses, y cualquiera (también el tribunal) debe poder instalarlo con las herramientas estándar.

## Decisión

Se mantiene uv (0005), con un **plan de salida** que se puede usar en cualquier momento y que se comprueba en cada cambio:

1. **`pyproject.toml` estándar.** Todo lo que pip sabe leer va en el formato estándar:
   - los metadatos y las dependencias, en `[project]` (PEP 621);
   - las dependencias de desarrollo, en `[dependency-groups]` (PEP 735), no en secciones propias de uv;
   - el sistema de empaquetado, `hatchling` (de PyPA, independiente de uv), no `uv_build`.

   Lo único propio de uv son `[tool.uv.workspace]` y `[tool.uv.sources]`, que pip ignora, y `uv.lock`.
2. **Lock estándar siempre al día.** Junto a `uv.lock` se versiona `requirements-lock.txt`: lo exporta uv, con las versiones exactas y los hashes de todas las dependencias (las de los paquetes y las de desarrollo). Lo regenera un hook de pre-commit cada vez que cambia `uv.lock`, y nunca se edita a mano. pip lo instala en modo hash (`--require-hashes`), así que la protección de la cadena de suministro es la misma con uv o sin él.
3. **Prueba en el CI.** Un job del CI instala el proyecto sin uv (`venv`, `pip install --require-hashes -r requirements-lock.txt` y los paquetes locales en modo editable) y pasa los tests. Si los pasos dejan de funcionar, el CI falla.
4. **Los pasos, documentados** en [docs/entorno/sin-uv.md](../entorno/sin-uv.md): cómo instalar y ejecutar sin uv, el equivalente de cada comando y qué hacer si hubiera que dejar uv del todo. Es un documento vivo, que se ajusta cuando cambian el workspace o las herramientas; esta decisión solo fija las reglas.
5. **Dejar uv del todo** sería una decisión nueva, que sustituiría en parte a la 0005.

## Alternativas consideradas

| Alternativa | Por qué no |
|---|---|
| Cambiar ya a `venv` + `pip` (con `pip-tools` para el lock) | Más herramientas y más pasos a mano para un workspace de tres paquetes. El autor prefiere la facilidad de uv. |
| Solo documentar los pasos | El documento se puede quedar desfasado sin que nadie se entere. |
| Documentar y probar a mano en momentos clave (tarea 4 y cierre de la fase) | Más sencillo, pero el lock estándar no existiría hasta el día en que hiciera falta, y entre una prueba y otra los pasos se pueden romper. |
| El formato estándar nuevo, `pylock.toml` (PEP 751), en lugar de `requirements-lock.txt` | Es el estándar del futuro, pero su soporte en las herramientas todavía es reciente. Un `requirements.txt` con hashes lo entiende cualquier versión de pip. Se revisará cuando esté asentado. |

## Consecuencias

- **Positivas:**
  - el proyecto se instala hoy con las herramientas estándar, también sin tener uv;
  - dejar uv sería un cambio pequeño y ya probado;
  - los hashes y `pip-audit` protegen igual con uv o sin él (OWASP A03).
- **Negativas o riesgos:**
  - un fichero más en el repositorio, `requirements-lock.txt`, que nunca se edita a mano;
  - un hook más en el pre-commit (`uv-export`, del repositorio oficial de uv) y un job más en el CI, de unos minutos por ejecución, dentro de los minutos gratuitos de GitHub Actions. Coste: 0 €;
  - `hatchling` y el hook se confirman al instalarlos, con las tareas 4 y 5;
  - cuando entre `server/`, su imagen Docker necesitará un lock solo con sus dependencias, sin Pyxel. Se resolverá en su fase.

## Relacionado

[0005](0005-uv-monorepo.md) · [0013](0013-ssdlc.md) · [0023](0023-alojamiento-del-servidor.md) · [0026](0026-paquete-core-compartido.md) · [docs/entorno/sin-uv.md](../entorno/sin-uv.md) · tareas 4, 5 y 6 de la Fase 0
