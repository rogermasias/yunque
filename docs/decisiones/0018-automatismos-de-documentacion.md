# 0018 — Automatismos para mantener la documentación al día sin que el autor lo pida

| | |
|---|---|
| **Estado** | Aceptada |
| **Fecha** | 2026-12-21 |
| **Tipo** | Proceso |
| **Fase** | Fase 0 – Cimientos |
| **Decidido por** | Autor (pidió que fuera "más automático, para no tenértelo que pedir" y eligió entre las opciones propuestas por la IA) |
| **Usuario** | `rogermasias` |

## Contexto

En la sesión 2 el autor tuvo que pedir varias cosas que el método ya debería hacer solo:
- **La bitácora se quedó atrás.** Solo se actualizaba con `/cierre`, y se tomaron tres decisiones sin registrarlas en ella.
- **Las preferencias del autor se perdieron tras el resumen automático de la conversación.** Solo estaban en `CONTINUIDAD.md`, que llegó resumido después de la compactación, mientras que `CLAUDE.md` se recarga siempre. La IA volvió a pedir la aprobación del plan (ExitPlanMode) tres veces, aunque el autor ya había dicho que no lo quería.
- **No estaba escrito qué ficheros se actualizan con cada cambio.** Por eso se quedaron atrás el Stack (sin OWASP GenAI), el rango de decisiones de la Fase 0 y la ruta del resumen en la memoria del asistente.
- **No había ninguna comprobación de coherencia.** El autor tuvo que pedir que se revisara si todo estaba al día.

## Decisión

1. **`CLAUDE.md` se reorganiza** con tres secciones nuevas:
   - **"Reglas estables"**: las preferencias permanentes del autor, entre ellas la del modo plan;
   - **"Automatismos"**: una tabla de "cuando pase X → haz Y sin que te lo pidan";
   - **"Matriz de propagación"**: qué ficheros se actualizan con cada tipo de cambio.
2. **Hook `SessionStart`** en `.claude/settings.json`, con el matcher `startup|resume|clear|compact`. Imprime `CONTINUIDAD.md` y Claude Code lo añade al contexto. Así el estado del proyecto se carga al empezar, al retomar, después de `/clear` y después de cada resumen automático, sin depender de que la IA se acuerde.
3. **La bitácora se escribe por bloques**, al cerrar cada bloque de trabajo: una o varias decisiones, una tarea, una spec aprobada o un cambio de método. Hay una entrada por día, que se va ampliando, y `/cierre` solo remata.
4. **Nueva skill `/coherencia`**, de solo lectura. Comprueba:
   - enlaces rotos;
   - rangos y estados de las decisiones;
   - tablas de skills;
   - estado de las tareas;
   - la sesión del día;
   - nombres canónicos;
   - la matriz de propagación.

   `/decision` y `/cierre` la ejecutan al terminar.
5. Se adaptan las skills `/decision` (propaga y comprueba), `/bitacora` (por bloques y sin esperar a que se la pidan) y `/cierre` (lleva las preferencias a `CLAUDE.md` y termina con `/coherencia`).

## Alternativas consideradas

| Alternativa | Por qué no |
|---|---|
| Solo instrucciones en `CLAUDE.md`, sin hook | Dependería de que la IA siga las reglas después de cada resumen automático, que es justo lo que falló. El hook lo ejecuta Claude Code, no la IA. |
| Bitácora solo al final, con `/cierre` | Si la sesión se corta o se compacta antes del cierre, se pierde detalle. Es lo que pasó en la sesión 2. |
| Comprobación de coherencia solo dentro de `/cierre` | Llegaría tarde. Como skill aparte, también la puede ejecutar el autor y la usa `/decision`. |
| Un hook `Stop` que bloquee si la bitácora no está al día | Es demasiado intrusivo y difícil de afinar: bloquearía respuestas en medio de una conversación. |

## Consecuencias

- **Positivas:**
  - el autor no tiene que pedir que se actualice la documentación;
  - el estado y las preferencias sobreviven a los resúmenes automáticos;
  - hay trazabilidad de qué se actualiza y por qué;
  - es un buen material para la memoria: un caso real de ingeniería de contexto para agentes (CLAUDE.md, skills y hooks), del módulo 07 del máster.
- **Negativas o riesgos:**
  - `CLAUDE.md` es algo más largo;
  - el hook depende de Git Bash (`cat`), que está instalado. Si fallara, `CLAUDE.md` indica que se lea `CONTINUIDAD.md` a mano;
  - `.claude/settings.json` se crea antes de la tarea 5: por ahora solo tiene el hook, y los permisos de calidad llegarán con esa tarea;
  - escribir la bitácora por bloques supone algo más de escritura durante la sesión.

## Relacionado

[0001](0001-registro-de-decisiones.md) · [0010](0010-skills-en-el-proyecto.md) · [0011](0011-flujo-de-trabajo.md) · [0014](0014-continuidad-entre-sesiones.md)
