---
name: implementar
description: Implementa una funcionalidad o una tarea del plan del TFM a partir de su spec SDD (requirements.md, design.md y tasks.md): TDD, código por capas, quality gate y actualización del plan. Úsala cuando el autor pida implementar, programar o desarrollar algo del plan, o cuando indique una funcionalidad con spec o un número de tarea.
argument-hint: <funcionalidad o número de tarea>
---

# Implementar

Objetivo: `$ARGUMENTS`

## 1. Localizar el origen

- Si es una **funcionalidad**, busca su spec en `plan/**/specs/<funcionalidad>/` y lee `requirements.md`, `design.md` y `tasks.md`.
- Si es un **número de tarea**, léela en el `tareas.md` de la fase actual. Las tareas de infraestructura de la Fase 0 no necesitan spec.
- Si es código de producto y no tiene spec, **detente** y propón crearla con `/spec`. Sin spec no hay código de producto.
- Si `requirements.md` o `design.md` están en `Borrador`, pide al autor que los apruebe antes de seguir.
- Revisa en `DECISIONES.md` qué decisiones afectan a lo que vas a hacer.

## 2. TDD con IA, tarea a tarea (siguiendo `tasks.md` en orden; decisión 0020)

1. **Rojo:**
   - Escribe los tests a partir de los criterios EARS que cubre la tarea, y añade casos límite y de error. Cada test cita su criterio en el docstring (`"""guardado-partida R2.1: …"""`).
   - Elige el tipo de test según la pirámide de la 0020:
     - unitario en `domain`/`application`, con *fakes* en memoria de los puertos (mejor que mocks);
     - integración en `infrastructure` (`tmp_path`, SQLite en memoria, HTTP falso);
     - tests negativos de seguridad cuando haya datos, ficheros, red o usuarios.
   - Ejecútalos y comprueba que **fallan por el motivo correcto**, no por un error de importación o de sintaxis.
   - Solo entonces marca "Test que falla" en `tasks.md`.
2. **Verde:**
   - Escribe el código mínimo para que pasen, respetando las capas de `CLAUDE.md`: dominio puro, puertos en `application` y Pyxel solo en `presentation`.
   - Si ayuda, usa *fake it till you make it* (un valor fijo) y deja que la triangulación (más casos) obligue a generalizar.
3. **Refactor:**
   - Limpia el código sin cambiar su comportamiento, con los tests en verde: sin números mágicos y con una complejidad baja (C901 ≤ 10).
4. Marca la tarea en `tasks.md`.

**Regla de oro:** nunca modifiques, borres, saltes (`skip`, `xfail`) ni debilites un test para que pase. Si un test parece incorrecto, la spec está mal o incompleta: detente y sigue la regla *spec-anchored* de abajo.

Esto también se aplica al código sin spec (tareas de infraestructura con lógica, como el esqueleto andante): ni una línea de producción sin un test que la exija.

**Spec-anchored:** si al implementar descubres que la spec está mal o incompleta, **detente**. Propón el cambio en la spec, confírmalo con el autor, actualízala y solo entonces sigue con el código.

## 3. Quality gate

Ejecuta los comandos de la sección "Comandos" de `CLAUDE.md`: pytest con cobertura, ruff, mypy, lint-imports, bandit y pip-audit. Si alguna herramienta aún no existe, dilo y ejecuta las que haya. No marques nada como `Hecho` con el quality gate en rojo.

## 4. Cerrar

- **Trazabilidad criterio → test** (decisión 0020): comprueba con Grep que cada criterio `R<n>.<m>` de `requirements.md` aparece en el docstring de al menos un test. Si falta alguno, vuelve al paso 2.
- Cuando todas las tareas estén hechas, pon `requirements.md` en estado `Implementado` y actualiza el `tareas.md` de la fase: el estado y la columna **Usuario**, con el usuario de Git que muestra el hook (decisión 0021).
- Anota en la bitácora del día el ciclo de TDD que se ha seguido: qué tests fallaron primero y por qué, y qué los hizo pasar.
- Si se ha tomado una decisión importante, regístrala con `/decision`.
- Si el cambio afecta de forma relevante a las capas o a la seguridad, propón `/revision-arquitectura` o `/revision-seguridad`.
- Propón el mensaje de commit: Conventional Commits, en español, con `Refs: <funcionalidad> R<n>.<m>` o con el número de tarea. **No hagas el commit** salvo que el autor lo pida.
- Resume qué se ha hecho, qué tests se han añadido, el resultado del quality gate y el siguiente paso.
