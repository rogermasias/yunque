# Tareas — Toolbar

Diseño: [design.md](design.md) · Estados: `Pendiente` · `En curso` · `Hecho` · **Estado:** Aprobado · **Aprobado por:** `rogermasias` (2027-01-02)

Cada tarea se implementa en bucle con `/implementar` (decisión 0024), en la rama `spec/004-toolbar` (decisión 0030). Su ficha está en `fichas/tarea-NN.md`.

**Antes de empezar:** la spec está aprobada y subida a `main`, y el bucle se ejecuta fuera del modo plan.

**Orden:** primero la barra, después las pantallas y, al final, las conexiones. Cada commit deja los tests en verde. El juego no cambia a la vista hasta la tarea 8.

**Instalación:** ninguna.

**Tests de las specs 001, 002 y 003 que cambian:** `test_read_input.py` (tarea 1), `test_translator.py` y `test_builtin_translations.py` (tarea 5), y `test_main.py` (tarea 8). Solo se añade a lo esperado lo que aporta la barra, sin quitar ninguna comprobación (aprobado por `rogermasias` el 2027-01-02). Cualquier otro test que haya que cambiar se consulta antes.

**Nada escribe en el escritorio:** ni los tests ni las comprobaciones usan los atajos de captura de Pyxel sin interceptarlos.

**Panel de cada tarea** (decisión 0031): el `evaluador` funcional actúa siempre. Los especialistas que se indican son una propuesta; la ficha lo confirma.

- [x] 1. La entrada, en `shared/input.py`: `FunctionKey`, la posición del ratón, el clic y las teclas F2 a F4. Cambia `test_read_input.py` (cubre R3.2 y R5.5) · ficha: [fichas/tarea-01.md](fichas/tarea-01.md) · panel: funcional
  - [x] Ficha (especificador), con los especialistas que actúan
  - [x] Test que falla (marcar solo después de verlo fallar por el motivo correcto)
  - [x] Implementación mínima (verde)
  - [x] Refactor y quality gate
  - [x] Verificación (tester) y evaluación (panel) sin hallazgos confirmados pendientes · vueltas de corrección: 0
  - [x] Commit en la rama
- [x] 2. `Toolbar`, en `shared/toolbar.py`: `show`, las posiciones de los botones y el dibujo de la franja, los iconos, las etiquetas y las teclas. Un identificador que no existe da un error (cubre R1.3, R2.1, R2.2, R2.3 y R2.6) · ficha: [fichas/tarea-02.md](fichas/tarea-02.md) · panel: funcional y arquitectura
  - [x] Ficha (especificador), con los especialistas que actúan
  - [x] Test que falla (marcar solo después de verlo fallar por el motivo correcto)
  - [x] Implementación mínima (verde)
  - [x] Refactor y quality gate
  - [x] Verificación (tester) y evaluación (panel) sin hallazgos confirmados pendientes · vueltas de corrección: 1
  - [x] Commit en la rama
- [x] 3. `Toolbar`: el puntero, el botón señalado, el clic, las teclas y el destello. Quitar el destello en `show` (cubre R2.3, R3.1 a R3.5, R4.1, R4.2, R5.1, R5.3 y R5.4) · ficha: [fichas/tarea-03.md](fichas/tarea-03.md) · panel: funcional
  - [x] Ficha (especificador), con los especialistas que actúan
  - [x] Test que falla (marcar solo después de verlo fallar por el motivo correcto)
  - [x] Implementación mínima (verde)
  - [x] Refactor y quality gate
  - [x] Verificación (tester) y evaluación (panel) sin hallazgos confirmados pendientes · vueltas de corrección: 0
  - [x] Commit en la rama
- [x] 4. `Toolbar`: el botón marcado, con `mark_next`, `activate_marked` y el borde. Quitar la marca en `show` (cubre R4.3, R4.5 y R4.6) · ficha: [fichas/tarea-04.md](fichas/tarea-04.md) · panel: funcional
  - [x] Ficha (especificador), con los especialistas que actúan
  - [x] Test que falla (marcar solo después de verlo fallar por el motivo correcto)
  - [x] Implementación mínima (verde)
  - [x] Refactor y quality gate
  - [x] Verificación (tester) y evaluación (panel) sin hallazgos confirmados pendientes · vueltas de corrección: 0
  - [x] Commit en la rama
- [ ] 5. Los botones del juego: `icons.py`, `game_toolbar.py`, los colores en `layout.py` y los tres textos en los dos idiomas. Cambian `test_translator.py` y `test_builtin_translations.py` (cubre R1.4, R2.4 y R2.5) · ficha: `fichas/tarea-05.md` · panel: funcional y arquitectura
  - [ ] Ficha (especificador), con los especialistas que actúan
  - [ ] Test que falla (marcar solo después de verlo fallar por el motivo correcto)
  - [ ] Implementación mínima (verde)
  - [ ] Refactor y quality gate
  - [ ] Verificación (tester) y evaluación (panel) sin hallazgos confirmados pendientes · vueltas de corrección: 0
  - [ ] Commit en la rama
- [ ] 6. La barra en `ComingSoonScene`, con Tab e Intro (cubre R1.2, R1.5, R3.6, R4.3, R4.6, R4.7 y R5.2) · ficha: `fichas/tarea-06.md` · panel: funcional
  - [ ] Ficha (especificador), con los especialistas que actúan
  - [ ] Test que falla (marcar solo después de verlo fallar por el motivo correcto)
  - [ ] Implementación mínima (verde)
  - [ ] Refactor y quality gate
  - [ ] Verificación (tester) y evaluación (panel) sin hallazgos confirmados pendientes · vueltas de corrección: 0
  - [ ] Commit en la rama
- [ ] 7. La barra en `LogInScene`, con el recorrido de Tab por los campos y los botones (cubre R1.1, R1.5, R3.6, R4.4, R4.5, R5.2, R6.1, R6.2 y R6.3; `inicio-de-sesion R2.3`) · ficha: `fichas/tarea-07.md` · panel: funcional y seguridad
  - [ ] Ficha (especificador), con los especialistas que actúan
  - [ ] Test que falla (marcar solo después de verlo fallar por el motivo correcto)
  - [ ] Implementación mínima (verde)
  - [ ] Refactor y quality gate
  - [ ] Verificación (tester) y evaluación (panel) sin hallazgos confirmados pendientes · vueltas de corrección: 0
  - [ ] Commit en la rama
- [ ] 8. `main.py`: crear la única barra y pasarla a las dos pantallas. El juego completo, sin ventana. Cambia `test_main.py` (cubre R1.1, R1.2, R1.6, R3.1, R4.1 y R6.4) · ficha: `fichas/tarea-08.md` · panel: funcional, arquitectura y seguridad
  - [ ] Ficha (especificador), con los especialistas que actúan
  - [ ] Test que falla (marcar solo después de verlo fallar por el motivo correcto)
  - [ ] Implementación mínima (verde)
  - [ ] Refactor y quality gate
  - [ ] Verificación (tester) y evaluación (panel) sin hallazgos confirmados pendientes · vueltas de corrección: 0
  - [ ] Commit en la rama
- [ ] 9. Trazabilidad: cada criterio de `requirements.md` aparece en al menos un test
- [ ] 10. Panel final sobre la spec entera (decisión 0031) y documentación al día
- [ ] 11. Unificador: lista de integración en verde e informe al autor. El merge, cuando el autor diga "integra" (decisión 0030). Antes, el autor prueba a mano:
  - el aspecto de la barra y de los iconos en las dos pantallas, y que la carga no la tiene;
  - que el puntero sigue al ratón y desaparece al salir de la ventana;
  - el clic y F2, F3 y F4 (en un portátil, quizá con Fn), y que Pyxel no hace nada suyo con esas teclas;
  - Tab e Intro en las dos pantallas, y entrar igual que antes;
  - escribir con un botón marcado, y que los campos no cambian.
