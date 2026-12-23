---
name: bitacora
description: Registra la sesión de trabajo con IA en docs/bitacora-ia/ (qué se pidió, qué hizo la IA, qué se decidió y qué corrigió el autor) como material para la memoria del TFM. Úsala sin esperar a que te lo pidan al cerrar cada bloque de trabajo (una o varias decisiones, una tarea, una spec aprobada, un cambio de método), al final de la sesión o cuando el autor diga "apunta esto en la bitácora".
argument-hint: [tema de la sesión]
---

# Bitácora de desarrollo con IA

Tema: `$ARGUMENTS`

La bitácora es la evidencia, para la memoria del TFM, de **cómo se ha usado la IA** en el desarrollo. Tiene que ser honesta: también recoge lo que la IA hizo mal y el autor tuvo que corregir.

## Cuándo (automático)

La bitácora se escribe **por bloques, durante la sesión**, no solo al final:
- al cerrar cada bloque de trabajo: una o varias decisiones, una tarea, una spec aprobada o un cambio de método;
- al final de la sesión, con `/cierre`, que solo remata lo que falte.

No esperes a que el autor lo pida. En la sesión 2 la bitácora se quedó atrás y tuvo que pedirlo él.

## Pasos

1. El fichero es `docs/bitacora-ia/AAAA-MM-DD-<tema>.md` (crea la carpeta si no existe). **Una entrada por día:** si ya existe la del día, actualízala:
   - añade lo nuevo en cada sección;
   - ajusta el título y el tema si la sesión ha cambiado de rumbo;
   - mantén las correcciones del autor en orden.
2. Rellena [plantilla.md](plantilla.md) con lo ocurrido en la sesión. Sé concreto y breve; no copies conversaciones enteras.
   - **Autoría (decisión 0021):** el usuario es el que muestra el hook al empezar la sesión (o `git config user.name`). Ponlo en la cabecera, en "Usuarios", y en cada bloque de "Qué se pidió a la IA" ("pedido por `<usuario>`"). Solo el nombre de usuario, nunca el email.
3. Añade la fila al índice `docs/bitacora-ia/README.md`, o actualízala si ya existe la del día. Si el índice no existe, créalo:

   | Fecha | Tema | Fase | Usuario | Resumen |
   |---|---|---|---|---|

4. Comprueba que las decisiones de la sesión están en `docs/decisiones/` y que `tareas.md` está al día. Si falta algo, corrígelo siguiendo la matriz de propagación de `CLAUDE.md`.
5. Actualiza "Dónde estamos" y "Última actualización" de `CONTINUIDAD.md` para que reflejen el bloque que acaba de cerrarse.
