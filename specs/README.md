# Specs del proyecto

Índice de todas las specs SDD del proyecto, con su estado (decisión 0025). Aquí se ve qué specs se han hecho y cuáles no.

## Cómo se organizan

Cada spec tiene su propia carpeta: `specs/NNN-<funcionalidad>/`.
- `requirements.md`: QUÉ debe hacer, con criterios EARS.
- `design.md`: CÓMO se construye, incluida la seguridad (SSDLC).
- `tasks.md`: los PASOS, con TDD.
- `fichas/tarea-NN.md`: la ficha de cada tarea, que escribe el especificador antes de implementarla en bucle (decisión 0024).

Reglas:
- La spec se crea con `/spec`, en modo plan, y se implementa con `/implementar`.
- La spec aprobada se sube a `main`. Su implementación va en su propia rama, `spec/NNN-<funcionalidad>`, y solo llega a `main` cuando el autor dice "integra" (decisión 0030). Solo hay una spec en curso a la vez.
- El número sigue el orden de creación y no se reutiliza.
- Los tests y los commits citan el nombre, no el número: `<funcionalidad> R<n>.<m>`.

## Estados

| Estado | Significado |
|---|---|
| `Borrador` | Se está escribiendo |
| `Aprobada` | El autor ha aprobado sus tres ficheros |
| `En curso` | Se está implementando |
| `Implementada` | Todas sus tareas están hechas y cada criterio tiene su test |
| `Aplazada` | No se hace ahora. El resumen indica el motivo |
| `Descartada` | No se hará. El resumen indica el motivo, y la carpeta no se borra |

## Índice

| Nº | Spec | Fase | Estado | Usuario | Resumen |
|---|---|---|---|---|---|
| 001 | [pantalla-de-carga](001-pantalla-de-carga/requirements.md) | Fase 0 | Implementada | `rogermasias` | Primera parte del esqueleto andante (tarea 10; decisión 0033): al arrancar, el nombre del juego, una criatura en pixel art, elegida al azar de un catálogo validado, que camina de lado a lado, y una barra de progreso; al terminar, el jugador continúa con una tecla. Cambiada el 2026-12-29 por la decisión 0035 (dibujos píxel a píxel como datos, con el catálogo en memoria y, más adelante, en SQLite): `requirements.md`, `design.md` y `tasks.md`, aprobados con el cambio el 2026-12-29. Implementada el 2026-12-29 en la rama `spec/001-pantalla-de-carga`, pendiente de la prueba manual del autor y de integrar en `main` |

La segunda parte del esqueleto andante, `002-movimiento-en-cuadricula`, se escribirá cuando la 001 esté integrada (decisión 0033).
