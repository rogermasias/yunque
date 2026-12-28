# Tareas — <Funcionalidad>

Diseño: [design.md](design.md) · Estados: `Pendiente` · `En curso` · `Hecho` · **Aprobado por:** `<usuario de Git>` (AAAA-MM-DD)

Cada tarea se implementa en bucle con `/implementar` (decisión 0024), en la rama `spec/NNN-<funcionalidad>` (decisión 0030). Su ficha está en `fichas/tarea-NN.md`.

- [ ] 1. <Tarea> (cubre R1.1, R1.2) · ficha: `fichas/tarea-01.md`
  - [ ] Ficha (especificador), con los especialistas que actúan
  - [ ] Test que falla (marcar solo después de verlo fallar por el motivo correcto)
  - [ ] Implementación mínima (verde)
  - [ ] Refactor y quality gate
  - [ ] Verificación (tester) y evaluación (panel) sin hallazgos confirmados pendientes · vueltas de corrección: 0
  - [ ] Commit en la rama
- [ ] 2. …
- [ ] N-2. Trazabilidad: cada criterio de `requirements.md` aparece en al menos un test
- [ ] N-1. Panel final sobre la spec entera (decisión 0031) y documentación al día
- [ ] N. Unificador: lista de integración en verde e informe al autor. El merge, cuando el autor diga "integra" (decisión 0030)
