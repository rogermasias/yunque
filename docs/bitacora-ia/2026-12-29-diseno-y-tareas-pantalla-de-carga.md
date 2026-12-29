# Sesión 2026-12-29 — Diseño, tareas e implementación de la pantalla de carga

**Fase:** Fase 0 – Cimientos · **Tareas / specs:** tarea 10 (esqueleto andante), spec `001-pantalla-de-carga`, y tarea 7 (decisiones y bitácora) · **Usuarios:** `rogermasias`

## Objetivo de la sesión

Terminar la spec `001-pantalla-de-carga`: aprobar el `design.md` que se escribió al final de la sesión 5 y escribir `tasks.md`, para que la spec quede lista para subirla a `main` e implementarla en bucle cuando estén hechas las tareas 4 y 5.

## Qué se pidió a la IA

- **Bloque 1**, pedido por `rogermasias`: seguir con la aprobación de `design.md`. La sesión 5 había pasado de la medianoche, y el autor eligió abrir una sesión nueva, con su entrada en la bitácora.

## Qué hizo la IA

### Bloque 6: panel final de la spec

Pedido por `rogermasias` (terminar la spec en bucle). Los tres evaluadores revisaron la rama entera contra `main`. Arquitectura, tres menores; seguridad, sin hallazgos; el funcional, probando además 23 mutaciones (todas detectadas por los tests), encontró **F1**: `Creature` no comprobaba los tipos. Era un menor de la tarea 1 que se había dejado al parser del catálogo, y la decisión 0035 eliminó ese parser: **un pendiente delegado en otra tarea se quedó sin dueño al cambiar la spec**. El verificador lo confirmó, el tester escribió el test de regresión (10 casos en rojo), el generador lo corrigió y la revisión de la corrección salió limpia. Una vuelta.

### Bloque 5: resto del bucle (tareas 2 a 18)

| Tareas | Qué | Hallazgos | Vueltas |
|---|---|---|---|
| 2 | `choose` en `core/shared/` | Menores | 0 |
| 3 a 13 | `application`, `infrastructure` y `presentation` | Tarea 3: un hueco en los tests (importante, confirmado con mutaciones). Tarea 7: un `ValueError` con una ruta con carácter nulo, encontrado por el tester. Tarea 13: fallo persistente de lectura del teclado (confirmado, fuera de spec y menor; el autor decidió dejarlo y anotarlo) | 1 en la tarea 3 y 1 en la 7 |
| 14 a 17 | Dibujo como datos, pintado, catálogo en memoria con el yunque y `main.py` | Ninguno | 0 |
| 18 | Trazabilidad: los 28 criterios tienen test | Citas desfasadas, actualizadas | 0 |

Cada tarea de código empezó con sus tests en rojo (`NotImplementedError`) y acabó con un commit en la rama; el detalle está en las fichas. El cambio de la decisión 0035 retiró el código y 395 tests del catálogo en fichero, incluido lo hecho en las tareas 6 a 8. Termina con 516 tests y cobertura del 100 %.

### Bloque 4: los dibujos de las criaturas pasan a ser datos

Pedido por `rogermasias`. Después de las tareas 1 a 13 en bucle, y con la 14 a medias, el autor paró el trabajo y preguntó si cada criatura podría tener su propio dibujo, guardado píxel a píxel, para poder crear otras dinámicamente. La IA dio su opinión y recomendó decidirlo antes de seguir, porque cambiaba el formato del catálogo. El autor eligió cambiarlo ya, con la decisión y la spec por delante del código. Se registró la [0035](../decisiones/0035-dibujos-de-criaturas-como-datos.md) y se cambiaron `requirements.md`, `design.md` y `tasks.md`, pendientes de aprobación. La IA había propuesto un fichero por criatura y lo anotó como aceptado sin que el autor lo confirmara. El autor no quiso ficheros sueltos: eligió guardar en base de datos como destino y, de momento, el catálogo en memoria. Se corrigió la 0035, que aún no estaba en ningún commit. El autor aprobó la spec cambiada y el borrado de lo que dejó a medias la antigua tarea 14.

### Bloque 3: primera tarea en bucle

Pedido por `rogermasias`. Se abrió la rama `spec/001-pantalla-de-carga` y se implementó la tarea 1 (`Creature`): interfaz, 37 tests en rojo, código mínimo, verificación del tester (19 casos más) y panel de tres evaluadores, sin hallazgos bloqueantes ni importantes y sin vueltas de corrección. Actuaron 7 llamadas a subagentes y no hizo falta el verificador. Quedan dos menores (nombres invisibles que se aceptan; los tipos del JSON, para la tarea 8) y un punto débil del contrato de import-linter de `core`, visto por el evaluador de arquitectura.

### Bloque 2: tareas 4 y 5

Pedido por `rogermasias`, que autorizó instalar uv y las dependencias. La IA instaló uv 0.14, creó el workspace (`core/` y `game/`) y configuró ruff, mypy strict, pytest con cobertura, import-linter, bandit, pip-audit, detect-secrets y el pre-commit. Probó que el quality gate pasa, que un `import pyxel` en `application` y una clave falsa se rechazan, y que la instalación sin uv funciona. Dos hallazgos: import-linter no admite un contrato sobre una carpeta que no existe, así que el de `shared/` se añadirá cuando se cree cada una; y los hooks locales necesitan uv, lo que se anotó en `docs/entorno/sin-uv.md`.

### Bloque 1: diseño y tareas de la spec

- **Pidió la aprobación de `design.md`**, junto con dos preguntas: cómo escribir los textos mientras no se sepa si la fuente de Pyxel tiene tildes, y dónde registrar el trabajo de hoy. El autor eligió los textos **sin tildes** ("Muy pronto") y una **sesión nueva**.
- **Explicó los dos riesgos aceptados**, porque el autor preguntó cuáles eran antes de aprobar:
  - el jugador puede modificar el catálogo y los dibujos de su copia del juego. El juego los valida y no se rompe, pero no lo impide, porque en local solo se afecta a sí mismo y así se añaden criaturas sin tocar el código. Deja de valer con el servidor y el ranking;
  - la carpeta `assets/` se busca a partir del código fuente. Vale en desarrollo, y el empaquetado lo revisará en su fase. Ofreció también la alternativa de quitar este riesgo ya, metiendo los recursos dentro del paquete y leyéndolos con `importlib.resources`, a cambio de cambiar la estructura documentada.
- **El autor aprobó `design.md`** con los dos riesgos. La IA lo marcó como aprobado, anotó la decisión de los textos y **registró la decisión 0034** (Seguridad), que propagó a `DECISIONES.md`, al plan y a `CONTINUIDAD.md`.
- **Añadió la fila de la sesión 5** al historial de `CONTINUIDAD.md`, que se había quedado sin `/cierre` al pasar la medianoche.
- **Escribió `tasks.md`** en borrador: 15 tareas de implementación, cada una con su ficha, su vuelta del bucle y su commit en la rama, más la trazabilidad, el panel final y el unificador.
  - Van de dentro hacia fuera: el dominio, `application`, `infrastructure`, `presentation`, los recursos y, al final, el composition root. Así cada tarea solo usa lo que ya está probado.
  - Cada tarea indica los criterios que cubre y propone qué especialistas del panel actúan según su riesgo; la ficha lo confirma.
  - La prueba manual del autor va en el último paso, antes de decir "integra".
- **El autor aprobó `tasks.md`**, y con él la spec entera, que pasa a `Aprobada` en `specs/README.md`, el plan, `CLAUDE.md` y `CONTINUIDAD.md`. La IA le preparó el mensaje del commit para subirla a `main`, sin coautor.

## Decisiones tomadas

- [0035 — Los dibujos de las criaturas son datos](../decisiones/0035-dibujos-de-criaturas-como-datos.md). Aceptada.
- [0034 — Riesgos aceptados de la pantalla de carga: ficheros del juego modificables y recursos junto al código](../decisiones/0034-riesgos-aceptados-pantalla-de-carga.md). Aceptada.

## Correcciones del autor

- **Un riesgo no se acepta sin entenderlo.** La pregunta de aprobación resumía los riesgos en una línea, y el autor preguntó cuáles eran antes de aprobar. La IA los explicó con lo que sí se controla, lo que no, por qué se acepta y cuándo deja de valer, y añadió una opción para eliminar el segundo.

## Ficheros creados o modificados

- Nuevos:
  - `docs/decisiones/0034-riesgos-aceptados-pantalla-de-carga.md`;
  - `specs/001-pantalla-de-carga/tasks.md`, aprobado;
  - esta entrada.
- `specs/001-pantalla-de-carga/design.md`: aprobado, con el enlace a la 0034 y la decisión de los textos.
- `specs/README.md` (la spec 001, `Aprobada`), `CLAUDE.md`, `DECISIONES.md`, `plan/fase-00-cimientos/README.md` y `plan/fase-00-cimientos/tareas.md`.
- `CONTINUIDAD.md` y `docs/bitacora-ia/README.md`.

## Aprendizajes y prompts útiles

- **Un riesgo aceptado se explica en cuatro partes:** qué se controla, qué no, por qué se acepta y cuándo deja de valer. Con eso, el autor puede decidir, y el panel de evaluación sabe qué no tiene que señalar como fallo.
- **Ordenar las tareas de dentro hacia fuera** hace que cada vuelta del bucle use solo piezas ya probadas, y que el tester pueda trabajar con *fakes* de los puertos desde la primera tarea de `application`.

## Siguiente paso

- El autor prueba el juego en la rama (también que Esc lo cierra y que el yunque mira hacia donde camina) y, si le parece bien, dice "integra".
- Después, la spec `002-movimiento-en-cuadricula`.
