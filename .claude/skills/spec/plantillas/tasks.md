# Tareas — <Funcionalidad>

Diseño: [design.md](design.md) · Estados: `Pendiente` · `En curso` · `Hecho` · **Aprobado por:** `<usuario de Git>` (AAAA-MM-DD)

Cada tarea se implementa en bucle con `/implementar` (decisión 0024). Su ficha está en `fichas/tarea-NN.md`.

- [ ] 1. <Tarea> (cubre R1.1, R1.2) · ficha: `fichas/tarea-01.md`
  - [ ] Ficha (especificador)
  - [ ] Test que falla (marcar solo después de verlo fallar por el motivo correcto)
  - [ ] Implementación mínima (verde)
  - [ ] Refactor y quality gate
  - [ ] Verificación (tester) y evaluación (evaluador) sin hallazgos pendientes · vueltas de corrección: 0
- [ ] 2. …
- [ ] N-1. Trazabilidad: cada criterio de `requirements.md` aparece en al menos un test
- [ ] N. Revisiones: `/revision-arquitectura`, y `/revision-seguridad` si la funcionalidad toca datos, ficheros, red o usuarios
