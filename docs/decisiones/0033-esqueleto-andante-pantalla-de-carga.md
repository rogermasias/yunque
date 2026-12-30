# 0033 — Esqueleto andante: pantalla de carga con una criatura y movimiento por la cuadrícula

| | |
|---|---|
| **Estado** | Sustituida en parte por 0035 y 0036 |
| **Fecha** | 2026-12-28 |
| **Tipo** | Alcance |
| **Fase** | Fase 0 – Cimientos (tarea 10) |
| **Decidido por** | Autor: propuso que el esqueleto andante fuera una pantalla de carga con una criatura en pixel art, elegida al azar entre los monstruos del mundo, y que después el jugador la moviera por una cuadrícula. Eligió entre las opciones de la IA |
| **Usuario** | `rogermasias` |

## Contexto

La tarea 10 de la Fase 0 es el esqueleto andante: la funcionalidad más pequeña que atraviesa todas las capas y todas las herramientas de calidad, y la primera prueba real del bucle de `/implementar` ([0024](0024-implementacion-en-bucle.md), [0030](0030-ramas-por-spec-e-integracion.md) y [0031](0031-panel-de-evaluacion.md)). La [0008](0008-diseno-del-juego-aplazado.md) lo describía como "un sprite que se mueve por una cuadrícula": una demostración técnica que después se tiraría.

El autor quiere que el esqueleto sea algo que se quede en el juego: una pantalla de carga que muestre una criatura en pixel art, que en el futuro se elija al azar entre los monstruos del mundo, seguida del movimiento por la cuadrícula.

La restricción es la misma de la 0008: el diseño del juego (qué es un monstruo, qué contiene un mundo, el combate…) tiene su propia fase y no se adelanta.

## Decisión

1. **El esqueleto andante son dos specs**, en este orden y con una sola abierta a la vez (0030):
   - `001-pantalla-de-carga`: al arrancar, el nombre del juego, una criatura que camina de lado a lado y una barra de progreso. Al terminar, el jugador continúa con una tecla;
   - `002-movimiento-en-cuadricula`: después de la carga, el jugador mueve la criatura por una cuadrícula. Se escribe cuando la 001 esté integrada, con lo aprendido en su bucle.
2. **La criatura es solo una imagen con un identificador y un nombre.** No tiene estadísticas ni comportamiento de juego. Lo demás llega con la fase de diseño.
3. **La elección al azar entra ya**: la criatura se elige de un catálogo en JSON, validado, con la aleatoriedad inyectada y con semilla, como manda la regla del dominio. Hoy el catálogo tiene una sola criatura; añadir más solo es añadir datos.
4. **La criatura por defecto la dibuja Claude**: es provisional, en pixel art y con la paleta de Pyxel. Es un recurso del proyecto, con todos los derechos reservados como los demás ([0029](0029-repositorio-licencia-e-identidad.md)), y el autor la puede sustituir sin tocar el código. Su tamaño se decide en la spec.
5. **Idea para la fase de diseño, que no se implementa ahora:** que la pantalla de carga elija entre los monstruos del mundo, incluidos, cuando existan, los descargados o generados con IA, que se validarán como cualquier contenido externo ([0016](0016-byok-en-el-cliente.md) y [0017](0017-dos-bases-de-datos.md)).
6. Esta decisión **sustituye en parte a la 0008**: solo cambia lo que construye la Fase 0 (antes, "un sprite que se mueve por una cuadrícula"). El resto de la 0008 sigue vigente: el diseño del juego tiene su propia fase y la IA no lo adelanta.

## Alternativas consideradas

| Alternativa | Por qué no |
|---|---|
| Solo el sprite que se mueve por una cuadrícula (la 0008) | Es una demostración que se tira. La pantalla de carga hace lo mismo, deja algo útil y ejercita más piezas: el azar inyectado, el JSON validado y los componentes de `presentation/shared/` ([0032](0032-carpetas-shared-por-capa.md)). |
| Solo la pantalla de carga, sin movimiento | No probaría el camino de la entrada del jugador a un caso de uso. El autor quiso las dos partes. |
| Las dos partes en una sola spec | Una spec más grande para la primera prueba del bucle, y un nombre que no describiría las dos cosas. Con dos, el bucle se prueba dos veces. |
| La elección al azar más adelante | Habría que tocar el código para añadirla. Hacerla ya, con una sola criatura, prueba pronto la regla de la aleatoriedad inyectada. |
| Que el autor dibuje la criatura antes de empezar, o usar una gratuita (CC0) | Lo primero retrasaría la spec; lo segundo obliga a comprobar y anotar la licencia, y el recurso no sería del proyecto. Una provisional de Claude no bloquea nada y se sustituye después. |

## Consecuencias

- **Positivas:**
  - el esqueleto andante se queda en el juego;
  - prueba más piezas que el sprite solo: el dominio con azar inyectado, un adaptador que valida un JSON (con tests negativos de seguridad), los componentes compartidos de la interfaz y el composition root;
  - el bucle se prueba dos veces, y lo aprendido en la 001 se aplica a la 002.
- **Negativas o riesgos:**
  - más trabajo que el sprite solo;
  - hoy la carga es casi instantánea, así que la pantalla necesita una duración mínima para que se vea;
  - la criatura roza el diseño del juego. Se mantiene en lo mínimo (imagen y nombre) para no adelantar la fase de diseño.

## Relacionado

[0008](0008-diseno-del-juego-aplazado.md) · [0024](0024-implementacion-en-bucle.md) · [0030](0030-ramas-por-spec-e-integracion.md) · [0031](0031-panel-de-evaluacion.md) · [0032](0032-carpetas-shared-por-capa.md) · [specs/001-pantalla-de-carga](../../specs/001-pantalla-de-carga/requirements.md) · tarea 10 de la Fase 0
