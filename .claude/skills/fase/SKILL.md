---
name: fase
description: Abre, actualiza o cierra una fase del plan del TFM en plan/. Solo se usa cuando el autor lo pide explícitamente con /fase.
argument-hint: nueva <nombre> | actualizar | cerrar
disable-model-invocation: true
---

# Gestión de fases

Las fases son **abiertas**: se crean cuando el autor lo decide, sin una lista cerrada. Solo el autor abre o cierra fases.

Argumentos: `$ARGUMENTS`

## `nueva <nombre>`

1. Lee `plan/README.md`. Si la fase actual no está cerrada, avísalo y pregunta si se abre la nueva igualmente (pueden convivir) o si antes se cierra la actual.
2. Calcula el siguiente número (`fase-NN`, dos dígitos) a partir de las carpetas que hay en `plan/`.
3. Crea `plan/fase-NN-<slug>/` con `README.md` y `tareas.md`, a partir de [plantillas/README.md](plantillas/README.md) y [plantillas/tareas.md](plantillas/tareas.md).
4. Pregunta al autor lo que falte: objetivo, alcance (y lo que queda fuera) y criterios de salida. No lo inventes; si propones algo, márcalo como propuesta.
5. Añade la fila a la tabla "Fases" de `plan/README.md`. Si pasa a ser la fase en curso, actualiza la línea "Fase actual".
6. Si la fase sale de una idea del roadmap orientativo, quítala del roadmap.
7. Si abrir la fase supone una decisión importante (alcance, tecnología…), regístrala con `/decision`.

## `actualizar`

Refleja en el README y en `tareas.md` de la fase actual lo que haya cambiado (tareas nuevas, estados, criterios de salida) y actualiza su estado en `plan/README.md`.

## `cerrar`

1. Comprueba uno a uno los **criterios de salida** de la fase. Los que se puedan verificar con comandos, verifícalos ejecutándolos.
2. Si falta alguno, lista lo que falta y pregunta si se completa, se pasa a otra fase o se descarta (con su motivo).
3. Si se cumplen todos, marca la fase como `Hecho` con la fecha en su README y en la tabla de `plan/README.md`, y actualiza "Fase actual".
4. Si no se han hecho, recomienda `/revision-arquitectura`, `/revision-seguridad` y `/bitacora`.
