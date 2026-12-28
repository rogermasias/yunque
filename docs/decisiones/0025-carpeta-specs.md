# 0025 — Specs en la carpeta `specs/`, una carpeta numerada por spec

| | |
|---|---|
| **Estado** | Aceptada |
| **Fecha** | 2026-12-28 |
| **Tipo** | Proceso |
| **Fase** | Fase 0 – Cimientos (tareas 2 y 9) |
| **Decidido por** | Autor: pidió una carpeta `specs/` en el proyecto, con cada spec muy separada, para controlar qué specs se hacen y cuáles no. Entre las opciones de la IA eligió carpetas numeradas, un fichero por ficha y sustituir en parte la 0007 |
| **Usuario** | `rogermasias` |

## Contexto

La [0007](0007-plan-por-fases-abiertas.md) puso las specs dentro de cada fase: `plan/fase-NN-nombre/specs/<funcionalidad>/`. Así:
- las specs quedan repartidas entre fases, y para ver todas hay que recorrer cada carpeta;
- una spec que todavía no tiene fase (porque se aplaza) no tiene sitio;
- no queda rastro de las specs que se descartan.

El autor quiere todas las specs juntas y bien separadas entre sí, para ver de un vistazo cuáles se han hecho y cuáles no. Además, el bucle de implementación ([0024](0024-implementacion-en-bucle.md)) añade una ficha por tarea, que también tiene que estar ordenada.

## Decisión

1. **Una carpeta `specs/` en la raíz del proyecto.**
   - Cada spec tiene su propia carpeta, `specs/NNN-<funcionalidad>/`. El número tiene tres dígitos, sigue el orden de creación y no se reutiliza.
   - Dentro van `requirements.md`, `design.md` y `tasks.md` ([0012](0012-sdd-spec-anchored.md)).
   - También va `fichas/tarea-NN.md`: la ficha de cada tarea, que escribe el especificador antes de implementarla ([0024](0024-implementacion-en-bucle.md)). `tasks.md` enlaza cada ficha.
2. **Un índice, `specs/README.md`**, con una fila por spec: número, nombre, fase, estado, usuario y resumen. Los estados son:
   - `Borrador`: se está escribiendo;
   - `Aprobada`: el autor ha aprobado sus tres ficheros;
   - `En curso`: se está implementando;
   - `Implementada`: todas sus tareas están hechas y cada criterio tiene su test;
   - `Aplazada`: no se hace ahora, y se indica el motivo;
   - `Descartada`: no se hará, y se indica el motivo.

   Las specs aplazadas o descartadas **no se borran**: el porqué de no hacer algo también sirve.
3. **Las referencias no cambian.** Los tests y los commits siguen citando el nombre (`<funcionalidad> R<n>.<m>`), no el número, que solo sirve para ordenar.
4. **Relación con las fases:**
   - cada spec indica su fase en el índice (o "—" si todavía no tiene);
   - el `tareas.md` de la fase tiene una fila "Spec NNN `<funcionalidad>`" que enlaza a su carpeta.
5. **Quién mantiene el índice:**
   - `/spec` crea la carpeta y la fila, y pasa la spec a `Aprobada`;
   - `/implementar` la pasa a `En curso` y a `Implementada`;
   - `/estado` lo lee;
   - `/coherencia` comprueba que cada carpeta tiene su fila y que los estados coinciden.
6. **Relación con las decisiones anteriores:**
   - **sustituye en parte a la [0007](0007-plan-por-fases-abiertas.md)**: solo cambia dónde viven las specs. Las fases abiertas, con su `README.md` y su `tareas.md` en `plan/`, siguen igual;
   - **concreta la [0012](0012-sdd-spec-anchored.md)**: los mismos tres ficheros, con la aprobación del autor en cada paso. Solo cambia la carpeta: se añade el número delante del nombre.

## Alternativas consideradas

| Alternativa | Por qué no |
|---|---|
| Las specs dentro de cada fase, como decía la 0007 | Quedan repartidas, no hay sitio para las aplazadas y no queda rastro de las descartadas. |
| `specs/<funcionalidad>/`, sin número | El orden y el estado solo se ven en el índice, no al abrir la carpeta. |
| Carpetas por estado (`pendientes/`, `en-curso/`, `hechas/`) | Cada cambio de estado mueve la carpeta: se rompen los enlaces y el historial de Git se complica. |
| La ficha dentro de `tasks.md` | `tasks.md` crece mucho y mezcla tareas. Con un fichero por ficha, cada una es justo lo que reciben los subagentes. |
| Sustituir la 0007 entera | Habría que repetir todo lo de las fases abiertas, que no cambia. |

## Consecuencias

- **Positivas:**
  - todas las specs y su estado se ven en un solo sitio;
  - queda constancia de lo que se aplaza o se descarta, y del porqué;
  - cada spec y cada ficha están separadas y se pueden enlazar desde el plan, las decisiones y la bitácora.
- **Negativas o riesgos:**
  - hay un índice más que mantener al día. `/coherencia` lo comprueba;
  - la fase ya no contiene sus specs: su `tareas.md` las enlaza;
  - cambian las rutas en las skills (`spec`, `implementar`, `estado`, `coherencia` y la plantilla de `fase`), en `CLAUDE.md` y en `plan/README.md`.

## Relacionado

[0007](0007-plan-por-fases-abiertas.md) · [0012](0012-sdd-spec-anchored.md) · [0020](0020-tdd-con-ia.md) · [0024](0024-implementacion-en-bucle.md) · `specs/README.md` · skills `spec`, `implementar`, `estado`, `coherencia` y `fase`
