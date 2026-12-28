---
name: implementar
description: Implementa una spec SDD del TFM (specs/NNN-<funcionalidad>/) en bucle (decisión 0024). El agente principal hace de especificador y escribe la ficha de cada tarea; el tester escribe los tests en rojo, el generador (Sonnet) escribe el código y el evaluador (Opus) revisa. Los hallazgos vuelven al generador, y solo se revisa el último cambio. Termina con el quality gate y el plan al día. Úsala cuando el autor pida implementar, programar o desarrollar algo del plan, o cuando indique una spec o un número de tarea.
argument-hint: <funcionalidad, número de spec o número de tarea>
---

# Implementar en bucle

Objetivo: `$ARGUMENTS`

Tú eres el **especificador** y diriges el bucle (decisión 0024).
- Los subagentes `tester`, `generador` y `evaluador` (`.claude/agents/`) no ven la conversación ni hablan entre sí. Les pasas todo lo que necesitan y les reenvías sus informes literalmente.
- Tú no escribes código de producción ni tests.

## 1. Antes de empezar

- **Localiza la spec** en `specs/`, por nombre o por número, con su índice `specs/README.md`. Lee `requirements.md`, `design.md` y `tasks.md`.
- **Si te dan un número de tarea de la fase**, léela en el `tareas.md` de la fase actual:
  - si es de infraestructura y no tiene lógica (configurar herramientas), no usa el bucle: hazla directamente, con la confirmación del autor si instala algo;
  - si tiene lógica, como el esqueleto andante, necesita una spec pequeña: propón crearla con `/spec`.
- **Sin spec no hay código de producto.** Si `requirements.md`, `design.md` o `tasks.md` no están en `Aprobado`, pide al autor que los apruebe.
- **El bucle se ejecuta fuera del modo plan.** Si está activo, pide al autor que lo cambie. No llames a ExitPlanMode.
- Revisa en `DECISIONES.md` qué decisiones afectan a lo que vas a hacer.
- Pon la spec en `En curso` en `specs/README.md`.

## 2. Instantáneas: solo el último cambio

Antes y después de cada llamada a un subagente, guarda una instantánea del árbol de trabajo, sin commits ni ramas. Usa Git Bash, desde la raíz:

```bash
IDX="$(git rev-parse --absolute-git-dir)/indice-bucle"
GIT_INDEX_FILE="$IDX" git add -A && GIT_INDEX_FILE="$IDX" git write-tree
```

El comando imprime el identificador de la instantánea. Con dos instantáneas, `A` y `B`:
- el diff de la vuelta: `git diff A B`;
- los ficheros tocados: `git diff --name-status A B`;
- para restaurar un fichero: `git restore --source=A -- <ruta>`.

## 3. El bucle, tarea a tarea, en el orden de `tasks.md`

### 3.1 Ficha (tú)

- Crea `specs/NNN-<funcionalidad>/fichas/tarea-NN.md` a partir de [plantillas/ficha.md](plantillas/ficha.md), con la spec aprobada y el código que ya existe.
  - Los criterios, con su texto literal.
  - La interfaz, con las firmas y sus tipos.
  - Los tests, con sus casos límite y de error.
- Enlaza la ficha desde su tarea en `tasks.md` y marca "Ficha".
- Si la ficha necesita algo que la spec no cubre, detente y pregunta al autor. Primero se corrige la spec (*spec-anchored*) y después la ficha. Si no, sigue sin pedir aprobación.

### 3.2 Interfaz (generador, modo `INTERFAZ`)

Solo si la tarea crea módulos o símbolos nuevos. Así, el rojo fallará por el comportamiento y no por un error de importación (decisión 0020).

### 3.3 Rojo (tester, modo `ROJO`)

- Comprueba con `--name-status` que el tester solo ha tocado ficheros de tests. Si ha tocado otros, restáuralos y devuélveselo como hallazgo.
- Ejecuta tú los tests nuevos y confirma que fallan por el motivo correcto.
- Solo entonces, marca "Test que falla" en `tasks.md`.

### 3.4 Verde y refactor (generador, modo `VERDE`)

- Pásale la ficha y las rutas de los tests en rojo.
- **Regla de oro (decisión 0020):** si el diff modifica (`M`) o borra (`D`) un fichero de tests, restáuralo desde la instantánea y devuélveselo al generador como hallazgo bloqueante.
- Marca "Implementación mínima" y "Refactor" en `tasks.md`.

### 3.5 Verificación (tester, modo `VERIFICACIÓN`)

Pásale el diff del generador (interfaz, verde y refactor).

### 3.6 Evaluación (evaluador)

Pásale:
- el diff de toda la tarea, desde la instantánea anterior a la interfaz (o al rojo, si no hubo interfaz);
- los informes del generador y del tester de esta vuelta.

### 3.7 Correcciones

- Junta los hallazgos **bloqueantes e importantes** del tester y del evaluador, y pásaselos literalmente al generador (modo `CORRECCIÓN`).
- Después, lanza el tester (`VERIFICACIÓN`) y el evaluador, **solo con el diff de la corrección** y los hallazgos que corrige.
- **Máximo 3 vueltas de corrección** por tarea. Si sigue habiendo hallazgos, detente y pregunta al autor (con AskUserQuestion, si las opciones son cerradas).
- Anota los hallazgos **menores** en la ficha y propónselos al autor al cerrar la tarea.
- Si cualquier subagente devuelve `BLOQUEADO`, detente y pregunta al autor. Si la spec está mal o es ambigua, primero se corrige la spec.

### 3.8 Cerrar la tarea

- La tarea está hecha cuando el tester y el evaluador devuelven `LISTO` y pytest y el quality gate están en verde.
- Completa el "Registro del bucle" de la ficha: vueltas, resultados y hallazgos.
- Marca la tarea en `tasks.md`.

### Mensajes a los subagentes

- Lánzalos con la herramienta Agent y `subagent_type` igual a `tester`, `generador` o `evaluador`. No cambies su modelo.
- Cada mensaje es autosuficiente:
  - el modo;
  - la ruta de la ficha;
  - el diff de la vuelta, o las rutas de los tests en rojo;
  - si es una corrección, los hallazgos literales;
  - el recordatorio: "revisa solo este cambio".

## 4. Quality gate

- Ejecuta los comandos de la sección "Comandos" de `CLAUDE.md`: pytest con cobertura, ruff, mypy, lint-imports, bandit y pip-audit.
- Si alguna herramienta aún no existe, dilo y ejecuta las que haya.
- No marques nada como `Hecho` con el quality gate en rojo.

## 5. Cerrar la funcionalidad

- **Trazabilidad criterio → test** (decisión 0020): comprueba con Grep que cada criterio `R<n>.<m>` de `requirements.md` aparece en el docstring de al menos un test. Si falta alguno, vuelve al bucle con una tarea nueva.
- Cuando todas las tareas estén hechas:
  - pon `requirements.md` en `Implementado`;
  - pon la spec en `Implementada` en `specs/README.md`;
  - actualiza el `tareas.md` de la fase: el estado y la columna **Usuario**, con el usuario de Git que muestra el hook (decisión 0021).
- Si la funcionalidad es relevante, haz las revisiones completas: `/revision-arquitectura` y, si toca datos, ficheros, red o usuarios, `/revision-seguridad`.
- Anota en la bitácora del día, por cada tarea, qué falló en rojo, los hallazgos, las correcciones y el número de vueltas.
- Si se ha tomado una decisión importante, regístrala con `/decision`.
- Propón el mensaje de commit: Conventional Commits, en español, con `Refs: <funcionalidad> R<n>.<m>`. **No hagas el commit**, salvo que el autor lo pida.
- Resume qué se ha hecho, los tests añadidos, las vueltas de cada tarea, el resultado del quality gate y el siguiente paso.
