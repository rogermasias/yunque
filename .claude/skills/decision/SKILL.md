---
name: decision
description: Registra una decisión importante del proyecto TFM en docs/decisiones/ (formato ADR) y actualiza el resumen DECISIONES.md. Úsala SIEMPRE que se tome, proponga, cambie o descarte una decisión de tecnología, arquitectura, alcance, procedimiento de trabajo o seguridad, aunque el autor no lo pida expresamente.
argument-hint: <título de la decisión>
---

# Registrar una decisión

Decisión: `$ARGUMENTS`

El registro de decisiones es **vivo**: cada decisión se registra en la misma sesión en que se toma. Tiene dos partes:
- `DECISIONES.md` (raíz): el resumen de todas las decisiones;
- `docs/decisiones/NNNN-<slug>.md`: el detalle de cada una.

## ¿Merece registro?

Sí, si cumple alguna de estas condiciones:
- cambia la tecnología, una dependencia o la estructura del proyecto;
- afecta a la arquitectura o a cómo se organiza el código;
- cambia el alcance del TFM o del juego;
- cambia el procedimiento de trabajo (plan, skills, flujo, convenciones);
- afecta a la seguridad o supone aceptar un riesgo;
- es difícil o caro de revertir.

Los detalles pequeños (el nombre de una variable, un color) no se registran.

## Pasos

1. Lee el resumen `DECISIONES.md` (en la raíz) y comprueba que la nueva decisión no contradice ninguna ya aceptada. Si la contradice, es una **sustitución** (ver el paso 5).
2. Calcula el siguiente número (`NNNN`, cuatro dígitos).
3. Crea `docs/decisiones/NNNN-<slug>.md` a partir de [plantilla.md](plantilla.md). En la fila **Usuario**, pon el usuario de Git que muestra el hook al empezar la sesión (o `git config user.name`): quien toma o confirma la decisión. Solo el nombre de usuario, nunca el email (decisión 0021).
4. **Estado:**
   - `Aceptada`: la ha tomado o confirmado el autor.
   - `Propuesta`: la propone la IA. Pasa a `Aceptada` cuando el autor la confirme.
   - `Rechazada`: se ha descartado. También se registra, porque el porqué de no hacer algo es útil.
5. **Una decisión aceptada nunca se reescribe.** Si cambia, crea una nueva que la sustituya y, en la antigua, cambia solo el estado a `Sustituida por NNNN`. Si la nueva solo cambia una parte y el resto sigue vigente, el estado de la antigua pasa a `Sustituida en parte por NNNN (<qué parte>)`, y la nueva explica qué cambia (así se hizo con la 0007 y la 0025).
6. Actualiza el **resumen** de `DECISIONES.md` (en la raíz):
   - añade la fila en la tabla de su tipo (Tecnología, Arquitectura, Alcance, Proceso, Seguridad o Calidad; crea la tabla si no existe), en orden numérico, con el enlace `docs/decisiones/NNNN-<slug>.md` y el resumen en una o dos frases: **qué se decide y por qué**;
   - si cambia de estado, actualiza su icono y la lista "Pendiente de confirmar por el autor".
7. Si afecta a una fase, enlázala en la sección "Decisiones relacionadas" del README de esa fase y, si procede, en su tabla "Decisiones tomadas".
8. **Propaga el cambio** siguiendo la **matriz de propagación** de `CLAUDE.md`. Según a qué afecte la decisión, eso incluye:
   - el Stack, la arquitectura, el mapa de carpetas o las reglas de seguridad de `CLAUDE.md`;
   - el roadmap de `plan/README.md`;
   - `tareas.md`;
   - las skills afectadas (por ejemplo, `revision-seguridad` o `spec`);
   - `CONTINUIDAD.md`: "Dónde estamos" y, si es de una fase futura, "Ideas ya decididas para fases futuras".

   No esperes a que el autor lo pida.
9. **Bitácora:** si con esta decisión se cierra un bloque de trabajo, añade o actualiza su sección en la entrada de la bitácora del día (`/bitacora`).
10. **Comprueba** con `/coherencia` y corrige lo que salga antes de dar la decisión por registrada.
