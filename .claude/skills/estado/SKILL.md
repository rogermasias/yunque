---
name: estado
description: Resume el estado del plan del TFM: fase actual, tareas hechas y en curso, siguiente paso, bloqueos y decisiones pendientes. Úsala al empezar una sesión, cuando el autor pregunte "¿cómo vamos?", "¿qué toca ahora?" o "¿en qué punto estamos?", y antes de proponer el siguiente trabajo.
---

# Estado del proyecto

Skill de **solo lectura**: no modifica ningún fichero.

## Pasos

1. Lee `plan/README.md` y localiza la **fase actual** y la tabla de fases.
2. Lee el `README.md` y el `tareas.md` de la fase actual.
3. Lee el índice `specs/README.md` (decisión 0025). De cada spec de la fase actual y de las que estén `En curso`, lee el estado de `requirements.md` y `design.md` y cuántas tareas de su `tasks.md` están hechas. Menciona también las `Aplazadas`.
4. Lee `DECISIONES.md` y localiza las decisiones en estado **Propuesta** (pendientes de que el autor las confirme).
5. Si hay repositorio git, ejecuta `git log --oneline -10` para ver la actividad reciente.

## Formato de respuesta

```
**Fase actual:** <nombre>, <estado> (desde <fecha>)
**Progreso:** X de Y tareas hechas

- **Hecho recientemente:** …
- **En curso:** …
- **Siguiente paso recomendado:** <una tarea concreta, con su número o ID, y por qué>
- **Bloqueos:** … (o "ninguno")
- **Decisiones pendientes del autor:** decisiones en estado Propuesta y preguntas abiertas (o "ninguna")
```

Sé breve: una línea por punto. No propongas trabajo de fases futuras.
