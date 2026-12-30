# 0034 — Riesgos aceptados de la pantalla de carga: ficheros del juego modificables y recursos junto al código

| | |
|---|---|
| **Estado** | Sustituida en parte por 0035 |
| **Fecha** | 2026-12-29 |
| **Tipo** | Seguridad |
| **Fase** | Fase 0 – Cimientos (tarea 10, spec 001) |
| **Decidido por** | Propuesta de la IA en el `design.md` de la spec 001. El autor preguntó qué riesgos eran, se los explicó la IA y los aceptó al aprobar el diseño |
| **Usuario** | `rogermasias` |

## Contexto

La spec [`001-pantalla-de-carga`](../../specs/001-pantalla-de-carga/design.md) es la primera que lee ficheros: el catálogo de criaturas (`game/assets/creatures.json`) y los recursos gráficos (`game/assets/yunque.pyxres`). Su diseño aplica los controles de seguridad de la Fase 0:
- el catálogo se valida entero, con un parser estricto y con límites;
- las rutas no pueden salir de la carpeta de recursos;
- sin `pickle` ni `eval`;
- los errores no llegan al jugador.

Quedan dos riesgos que el diseño no elimina, y que deben quedar registrados, con su porqué, para que el panel de evaluación y `/revision-seguridad` no los traten como fallos ([0013](0013-ssdlc.md) y [0031](0031-panel-de-evaluacion.md)).

## Decisión

Se aceptan dos riesgos:

1. **El jugador puede modificar los ficheros de su copia del juego** (el catálogo y los dibujos).
   - Lo que sí se controla: un fichero dañado o malicioso no rompe el juego. Se descarta entero y se usa la criatura por defecto.
   - Lo que no se controla: que el jugador los cambie a propósito. En un juego local de un solo jugador, solo se afecta a sí mismo, y el requisito 6 de la spec quiere justo eso, que el autor del contenido añada criaturas editando un fichero.
   - Deja de ser aceptable cuando haya servidor y ranking. Entonces, el servidor no se fía del cliente, como ya dicen las reglas de seguridad de `CLAUDE.md`.
2. **La carpeta `assets/` se busca a partir del código fuente** (de `game/src/yunque/` a `game/assets/`).
   - Funciona en desarrollo, con `uv run`.
   - Si el juego se empaqueta (navegador o ejecutable), la ruta puede cambiar. Entonces, el juego muestra el error genérico (requisito 7.1) y no se rompe.
   - Se revisa cuando se aborde el empaquetado. La solución estándar es meter los recursos dentro del paquete y leerlos con `importlib.resources`, de la biblioteca estándar.

Además, se marca con `# nosec B311` el aviso de bandit por usar `random`, con un comentario que lo justifica: el azar solo elige qué criatura se dibuja y no protege nada.

## Alternativas consideradas

| Alternativa | Por qué no |
|---|---|
| Firmar o comprobar con un hash el catálogo y los recursos | Mucho trabajo y poco beneficio en un juego local: quien puede editar los ficheros también puede editar la firma o el código. Además, impediría añadir criaturas editando un fichero. |
| Meter ya `assets/` dentro del paquete (`game/src/yunque/assets/`) y leerlo con `importlib.resources` | Cambia la estructura de carpetas documentada (`CLAUDE.md` y el README de `game/`) para un problema que hoy no existe. Se decide con el empaquetado, cuando se sepa cómo se distribuye el juego. |
| Usar `secrets` en lugar de `random` para que bandit no avise | `secrets` no admite semilla, así que la elección no sería reproducible en los tests (requisito 3.2). |

## Consecuencias

- **Positivas:**
  - los evaluadores saben qué no es un fallo, y los falsos positivos no gastan vueltas del bucle;
  - el autor del contenido puede añadir criaturas sin tocar el código;
  - el porqué queda escrito para cuando lleguen el servidor y el empaquetado.
- **Negativas o riesgos:**
  - cuando se empaquete el juego, habrá que mover los recursos o cambiar cómo se encuentran;
  - cuando exista el servidor, nada de lo que venga de estos ficheros se tendrá en cuenta para el ranking sin validarlo allí.

## Relacionado

[0013](0013-ssdlc.md) · [0031](0031-panel-de-evaluacion.md) · [0033](0033-esqueleto-andante-pantalla-de-carga.md) · [specs/001-pantalla-de-carga](../../specs/001-pantalla-de-carga/design.md) · tarea 10 de la Fase 0
