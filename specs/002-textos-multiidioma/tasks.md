# Tareas — Textos multiidioma

Diseño: [design.md](design.md) · Estados: `Pendiente` · `En curso` · `Hecho` · **Estado:** Aprobado · **Aprobado por:** `rogermasias` (2026-12-30)

Cada tarea se implementa en bucle con `/implementar` (decisión 0024), en la rama `spec/002-textos-multiidioma` (decisión 0030). Su ficha está en `fichas/tarea-NN.md`.

**Antes de empezar:** la spec está aprobada y subida a `main`, y el bucle se ejecuta fuera del modo plan.

**Orden:** de dentro hacia fuera. Cada commit deja los tests en verde.

**Tests de la spec 001:** en las tareas 4 y 5 cambian los que usan `CHAR_WIDTH`, `texts.*`, "Muy pronto" o los constructores de antes, porque cambia la spec. No se les quita ninguna comprobación.

**Panel de cada tarea** (decisión 0031): el `evaluador` funcional actúa siempre. Los especialistas que se indican son una propuesta; la ficha lo confirma.

- [x] 1. `Language` y `Languages`, en `application/languages.py`: la forma del código, el nombre, los códigos repetidos y el idioma por defecto (cubre R4.1 a R4.5) · ficha: `fichas/tarea-01.md` · panel: funcional
  - [x] Ficha (especificador), con los especialistas que actúan: [tarea-01.md](fichas/tarea-01.md)
  - [x] Test que falla (marcar solo después de verlo fallar por el motivo correcto)
  - [x] Implementación mínima (verde)
  - [x] Refactor y quality gate
  - [x] Verificación (tester) y evaluación (panel) sin hallazgos confirmados pendientes · vueltas de corrección: 0
  - [x] Commit en la rama
- [x] 2. `TextId`, `Translation` y `Translator`, en `application/translator.py`: idioma activo, alternativas, aviso único en el log y traducciones de un idioma ajeno (cubre R1.1, R3.1 a R3.4 y R4.6) · ficha: `fichas/tarea-02.md` · panel: funcional y arquitectura
  - [x] Ficha (especificador), con los especialistas que actúan: [tarea-02.md](fichas/tarea-02.md)
  - [x] Test que falla (marcar solo después de verlo fallar por el motivo correcto)
  - [x] Implementación mínima (verde)
  - [x] Refactor y quality gate
  - [x] Verificación (tester) y evaluación (panel) sin hallazgos confirmados pendientes · vueltas de corrección: 0
  - [x] Commit en la rama
- [x] 3. Los idiomas y las traducciones del juego, en `infrastructure/builtin_translations.py` (cubre R2.1 y R4.1) · ficha: `fichas/tarea-03.md` · panel: funcional
  - [x] Ficha (especificador), con los especialistas que actúan: [tarea-03.md](fichas/tarea-03.md)
  - [x] Test que falla (marcar solo después de verlo fallar por el motivo correcto)
  - [x] Implementación mínima (verde)
  - [x] Refactor y quality gate
  - [x] Verificación (tester) y evaluación (panel) sin hallazgos confirmados pendientes · vueltas de corrección: 0
  - [x] Commit en la rama
- [x] 4. La fuente: `PixelMplus10-Regular.ttf` y su licencia en `yunque/assets/fonts/`, `*.ttf binary` en `.gitattributes`, `Screen.text_width`, `PyxelScreen` con la ruta y su reserva, el centrado sin `CHAR_WIDTH`, `CENTER_Y` a 90 y `main.py` pasando la ruta (cubre R2.2, R2.3, R5.1 a R5.3, R6.1 y R6.2) · ficha: `fichas/tarea-04.md` · panel: funcional, arquitectura y seguridad
  - [x] Ficha (especificador), con los especialistas que actúan: [tarea-04.md](fichas/tarea-04.md)
  - [x] Test que falla (marcar solo después de verlo fallar por el motivo correcto)
  - [x] Implementación mínima (verde)
  - [x] Refactor y quality gate
  - [x] Verificación (tester) y evaluación (panel) sin hallazgos confirmados pendientes · vueltas de corrección: 1
  - [x] Commit en la rama
- [x] 5. Las escenas, `App` y `main.py` con el `Translator`: `LANGUAGE = "es-ES"`, la escena de error recibida y `texts.py` solo con `GAME_NAME` (cubre R1.2 a R1.4) · ficha: `fichas/tarea-05.md` · panel: funcional y arquitectura
  - [x] Ficha (especificador), con los especialistas que actúan: [tarea-05.md](fichas/tarea-05.md)
  - [x] Test que falla (marcar solo después de verlo fallar por el motivo correcto)
  - [x] Implementación mínima (verde)
  - [x] Refactor y quality gate
  - [x] Verificación (tester) y evaluación (panel) sin hallazgos confirmados pendientes · vueltas de corrección: 0
  - [x] Commit en la rama
- [x] 6. Trazabilidad: cada criterio de `requirements.md` (de R1.1 a R6.2) aparece en el docstring de al menos un test
- [x] 7. Panel final sobre la spec entera (decisión 0031) y documentación al día: esta spec, `specs/README.md`, la nota de la fuente en el `design.md` de la 001, la cita de la fuente en el `README.md`, el plan, la bitácora y `CONTINUIDAD.md`
- [ ] 8. Unificador: lista de integración en verde e informe al autor, que prueba el juego a mano (con `es-ES` y, cambiando `LANGUAGE`, con `en-US`). El merge, cuando el autor diga "integra" (decisión 0030)
