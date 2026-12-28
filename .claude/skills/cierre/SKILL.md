---
name: cierre
description: Cierra la sesión de trabajo del TFM y deja un punto de continuidad para la siguiente. Actualiza tareas.md y las specs, comprueba las decisiones, registra la bitácora y actualiza CONTINUIDAD.md. Úsala cuando el autor diga que termina la sesión ("cerramos", "lo dejamos aquí", "hasta mañana", "la sesión se va a cerrar") o cuando se haya completado un bloque de trabajo importante.
---

# Cierre de sesión

Objetivo: que la próxima sesión, sin memoria de esta, pueda retomar el trabajo solo con `CLAUDE.md` y [CONTINUIDAD.md](../../../CONTINUIDAD.md).

## Pasos

1. **Plan:** actualiza los estados en el `tareas.md` de la fase actual (con la columna "Usuario") y, si hay specs, en sus `tasks.md` y `requirements.md`.
2. **Decisiones:** comprueba que todas las decisiones de la sesión están en `docs/decisiones/` y en el resumen `DECISIONES.md`. Si falta alguna, regístrala con `/decision`.
3. **Bitácora:** completa la entrada del día con `/bitacora`, sin olvidar las correcciones del autor. Si los bloques se fueron registrando durante la sesión, aquí solo se remata.
4. **`CONTINUIDAD.md`:**
   - **Reescribe** (no acumules) estas secciones para que reflejen el estado actual: "Última actualización" (fecha y número de sesión), "Dónde estamos", "Siguiente paso recomendado" y "Pendiente de respuesta del autor".
   - **Añade** a "Cómo trabaja el autor", "Contexto que no está en otros ficheros" y "Lecciones de sesiones anteriores" solo lo nuevo y relevante (preferencias, rutas, herramientas instaladas, errores que no hay que repetir). Quita lo que haya quedado obsoleto.
   - **Añade una fila** al "Historial de sesiones", con el usuario de Git que muestra el hook (solo el nombre, nunca el email; decisión 0021) y el enlace a la entrada de la bitácora.
   - Si hay una rama `spec/*` abierta (decisión 0030), indica en "Dónde estamos" cuál es, en qué tarea se quedó el bucle y si está pendiente de que el autor diga "integra".
   - Escribe para un lector sin contexto: rutas concretas, nada de "lo de antes".
5. **Preferencias:** si el autor ha expresado una preferencia permanente, añádela también a las "Reglas estables" de `CLAUDE.md`, que siempre se carga, y no solo a `CONTINUIDAD.md`.
6. **Coherencia:** ejecuta `/coherencia` y corrige lo que salga.
7. **Resumen al autor:** qué queda guardado, cuál es el siguiente paso y la frase para retomar: *"Continuamos con el TFM"*.

No hagas commits salvo que el autor lo pida. La única excepción son los commits del bucle de `/implementar` en la rama de la spec (decisión 0030).
