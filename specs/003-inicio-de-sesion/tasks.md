# Tareas — Inicio de sesión

Diseño: [design.md](design.md) · Estados: `Pendiente` · `En curso` · `Hecho` · **Estado:** Aprobado · **Aprobado por:** `rogermasias` (2026-12-30)

Cada tarea se implementa en bucle con `/implementar` (decisión 0024), en la rama `spec/003-inicio-de-sesion` (decisión 0030). Su ficha está en `fichas/tarea-NN.md`.

**Antes de empezar:** la spec está aprobada y subida a `main`, y el bucle se ejecuta fuera del modo plan.

**Orden:** de dentro hacia fuera. Cada commit deja los tests en verde. El juego no cambia a la vista hasta la tarea 8.

**Instalación:** la tarea 4 se detiene para que el autor confirme `argon2-cffi` 25.1.0 y sus tres dependencias, con sus licencias comprobadas.

**Tests de las specs 001 y 002:** en la tarea 8 cambian los que esperan la pantalla provisional justo después de la carga. No se les quita ninguna comprobación. En la tarea 6 cambian también los de `test_read_input.py` (001), que comparan la lectura entera del teclado: a lo esperado se suman los campos nuevos (aprobado por `rogermasias` el 2026-12-31). En la tarea 7, los de la 002 que fijan la lista de textos (`test_translator.py` y `test_builtin_translations.py`), y en lo que queda de la spec, cualquier otro que fije una lista que el diseño amplía: solo se añade a lo esperado (aprobado por `rogermasias` el 2026-12-31).

**Datos de los tests:** correos con el dominio reservado `example.com` y contraseñas inventadas, nunca las de una cuenta real.

**Panel de cada tarea** (decisión 0031): el `evaluador` funcional actúa siempre. Los especialistas que se indican son una propuesta; la ficha lo confirma.

- [x] 1. `EmailAddress` y `User`, en `core/`: normalizar y validar el correo, y el identificador propio (cubre R3.1, R3.2 y R3.4) · ficha: `fichas/tarea-01.md` · panel: funcional y seguridad
  - [x] Ficha (especificador), con los especialistas que actúan: [tarea-01.md](fichas/tarea-01.md)
  - [x] Test que falla (marcar solo después de verlo fallar por el motivo correcto)
  - [x] Implementación mínima (verde)
  - [x] Refactor y quality gate
  - [x] Verificación (tester) y evaluación (panel) sin hallazgos confirmados pendientes · vueltas de corrección: 0
  - [x] Commit en la rama
- [x] 2. `AttemptLimiter`, en `application/attempt_limiter.py`: los fallos seguidos, la espera que se duplica, su máximo y la vuelta a cero (cubre R6.3, R6.4 y R6.6) · ficha: `fichas/tarea-02.md` · panel: funcional y seguridad
  - [x] Ficha (especificador), con los especialistas que actúan: [tarea-02.md](fichas/tarea-02.md)
  - [x] Test que falla (marcar solo después de verlo fallar por el motivo correcto)
  - [x] Implementación mínima (verde)
  - [x] Refactor y quality gate
  - [x] Verificación (tester) y evaluación (panel) sin hallazgos confirmados pendientes · vueltas de corrección: 0
  - [x] Commit en la rama
- [x] 3. Los puertos `CredentialStore` y `PasswordHasher`, y el caso de uso `LogIn`: los cinco resultados, el hash de relleno y el log sin datos (cubre R1.4, R3.3, R5.3, R5.5, R6.1, R6.2 y R6.5) · ficha: `fichas/tarea-03.md` · panel: funcional, arquitectura y seguridad
  - [x] Ficha (especificador), con los especialistas que actúan: [tarea-03.md](fichas/tarea-03.md)
  - [x] Test que falla (marcar solo después de verlo fallar por el motivo correcto)
  - [x] Implementación mínima (verde)
  - [x] Refactor y quality gate
  - [x] Verificación (tester) y evaluación (panel) sin hallazgos confirmados pendientes · vueltas de corrección: 0
  - [x] Commit en la rama
- [x] 4. `Argon2PasswordHasher`: instalar `argon2-cffi`, los dos locks, el contrato de import-linter y medir que tarda menos de 0,5 segundos (cubre R5.1, R5.2, R5.3 y R5.5) · ficha: `fichas/tarea-04.md` · panel: funcional, arquitectura y seguridad
  - [x] Ficha (especificador), con los especialistas que actúan: [tarea-04.md](fichas/tarea-04.md)
  - [x] Test que falla (marcar solo después de verlo fallar por el motivo correcto)
  - [x] Implementación mínima (verde)
  - [x] Refactor y quality gate
  - [x] Verificación (tester) y evaluación (panel) sin hallazgos confirmados pendientes · vueltas de corrección: 1
  - [x] Commit en la rama
- [x] 5. `InMemoryCredentialStore`, la cuenta de desarrollo y `.env.example` (cubre R3.5, R4.1, R4.2, R4.4 y R5.3) · ficha: `fichas/tarea-05.md` · panel: funcional, arquitectura y seguridad
  - [x] Ficha (especificador), con los especialistas que actúan
  - [x] Test que falla (marcar solo después de verlo fallar por el motivo correcto)
  - [x] Implementación mínima (verde)
  - [x] Refactor y quality gate
  - [x] Verificación (tester) y evaluación (panel) sin hallazgos confirmados pendientes · vueltas de corrección: 1
  - [x] Commit en la rama
- [x] 6. El teclado y el campo de texto: `InputState` con texto, borrar, cambiar de campo y enviar, y `TextField` (cubre R2.2, R2.4, R2.6, R2.7 y R2.8) · ficha: `fichas/tarea-06.md` · panel: funcional, arquitectura y seguridad
  - [x] Ficha (especificador), con los especialistas que actúan
  - [x] Test que falla (marcar solo después de verlo fallar por el motivo correcto)
  - [x] Implementación mínima (verde)
  - [x] Refactor y quality gate
  - [x] Verificación (tester) y evaluación (panel) sin hallazgos confirmados pendientes · vueltas de corrección: 0
  - [x] Commit en la rama
- [x] 7. `LogInScene`, sus ocho textos en los dos idiomas y las posiciones en `layout.py` (cubre R1.3, R1.4, R1.5, R1.7, R2.1, R2.3, R2.5, R4.3, R5.4, R6.1 y R6.5) · ficha: `fichas/tarea-07.md` · panel: funcional, arquitectura y seguridad
  - [x] Ficha (especificador), con los especialistas que actúan
  - [x] Test que falla (marcar solo después de verlo fallar por el motivo correcto)
  - [x] Implementación mínima (verde)
  - [x] Refactor y quality gate
  - [x] Verificación (tester) y evaluación (panel) sin hallazgos confirmados pendientes · vueltas de corrección: 1
  - [x] Commit en la rama
- [x] 8. `main.py`: la escena entre la carga y la provisional, y las variables de entorno. Cómo arrancar, en el `README.md` y en `docs/entorno/sin-uv.md` (cubre R1.1, R1.2, R1.6 y R4.1) · ficha: `fichas/tarea-08.md` · panel: funcional, arquitectura y seguridad
  - [x] Ficha (especificador), con los especialistas que actúan
  - [x] Test que falla (marcar solo después de verlo fallar por el motivo correcto)
  - [x] Implementación mínima (verde)
  - [x] Refactor y quality gate
  - [x] Verificación (tester) y evaluación (panel) sin hallazgos confirmados pendientes · vueltas de corrección: 1
  - [x] Commit en la rama
- [x] 12. Escenas privadas: anular las capturas de Pyxel en el inicio de sesión (cubre R5.6 y R5.7) · ficha: `fichas/tarea-12.md` · panel: funcional, arquitectura y seguridad · añadida el 2027-01-01, tras el panel final ([decisión 0039](../../docs/decisiones/0039-capturas-de-pyxel-en-el-inicio-de-sesion.md)), y aprobada por `rogermasias`
  - [x] Ficha (especificador), con los especialistas que actúan
  - [x] Test que falla (marcar solo después de verlo fallar por el motivo correcto)
  - [x] Implementación mínima (verde)
  - [x] Refactor y quality gate
  - [x] Verificación (tester) y evaluación (panel) sin hallazgos confirmados pendientes · vueltas de corrección: 0
  - [x] Commit en la rama
- [ ] 9. Trazabilidad: cada criterio de `requirements.md` (de R1.1 a R6.6) aparece en el docstring de al menos un test
- [ ] 10. Panel final sobre la spec entera (decisión 0031) y documentación al día: esta spec, `specs/README.md`, la nota sobre la Escena_Siguiente en la 001, el plan, la bitácora y `CONTINUIDAD.md`
- [ ] 11. Unificador: lista de integración en verde e informe al autor. El merge, cuando el autor diga "integra" (decisión 0030). Antes, el autor prueba a mano:
  - entrar con la cuenta de desarrollo, escribiendo `@` con AltGr;
  - escribir tildes y `ñ`;
  - escribir `#` y `|` con AltGr y mirar que no aparecen ficheros en el escritorio; después de entrar, Alt+3, y que el GIF no enseña el inicio de sesión;
  - fallar 5 veces y ver la espera;
  - arrancar sin las variables y ver el aviso
