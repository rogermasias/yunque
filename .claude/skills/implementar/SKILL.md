---
name: implementar
description: Implementa una spec SDD del TFM (specs/NNN-<funcionalidad>/) en bucle y en su propia rama, spec/NNN-<funcionalidad> (decisiones 0024, 0030 y 0031). El agente principal hace de especificador y escribe la ficha de cada tarea; el tester escribe los tests en rojo, el generador (Sonnet) escribe el código y un panel de evaluadores revisa, con un verificador que confirma cada hallazgo antes de corregirlo. Un commit por tarea en la rama; al final, el panel completo y el unificador, y el merge a main solo cuando el autor dice "integra". Úsala cuando el autor pida implementar, programar o desarrollar algo del plan, o cuando indique una spec o un número de tarea.
argument-hint: <funcionalidad, número de spec o número de tarea>
---

# Implementar en bucle

Objetivo: `$ARGUMENTS`

Tú eres el **especificador** y diriges el bucle (decisiones 0024, 0030 y 0031).
- Los subagentes de `.claude/agents/` (`tester`, `generador`, `evaluador`, `evaluador-arquitectura`, `evaluador-seguridad`, `verificador` y `unificador`) no ven la conversación ni hablan entre sí. Les pasas todo lo que necesitan y les reenvías sus informes literalmente.
- Tú no escribes código de producción ni tests.
- Tú haces los commits del bucle, **solo en la rama de la spec**. Los subagentes nunca hacen commits.

## 1. Antes de empezar

- **Localiza la spec** en `specs/`, por nombre o por número, con su índice `specs/README.md`. Lee `requirements.md`, `design.md` y `tasks.md`.
- **Si te dan un número de tarea de la fase**, léela en el `tareas.md` de la fase actual:
  - si es de infraestructura y no tiene lógica (configurar herramientas), no usa el bucle: hazla directamente, con la confirmación del autor si instala algo;
  - si tiene lógica, como el esqueleto andante, necesita una spec pequeña: propón crearla con `/spec`.
- **Sin spec no hay código de producto.** Si `requirements.md`, `design.md` o `tasks.md` no están en `Aprobado`, pide al autor que los apruebe.
- **El bucle se ejecuta fuera del modo plan.** Si está activo, pide al autor que lo cambie. No llames a ExitPlanMode.
- Revisa en `DECISIONES.md` qué decisiones afectan a lo que vas a hacer.
- **La rama (decisión 0030):**
  1. Solo puede haber una spec abierta a la vez: si `git branch --list 'spec/*'` muestra otra rama sin integrar, detente y pregunta al autor.
  2. Si la rama de esta spec ya existe, se está retomando: cámbiate a ella (`git switch spec/NNN-<funcionalidad>`) y sigue por la primera tarea sin marcar.
  3. Si no existe:
     - comprueba que estás en `main` y que no hay cambios sin commit (`git status --porcelain`, sin salida);
     - comprueba que la spec aprobada ya está en un commit de `main` (`git log -1 --oneline -- specs/NNN-<funcionalidad>/`). Si no, pide al autor que haga ese commit y propónle el mensaje: los commits de `main` los hace él;
     - si existe el remoto, comprueba con `git fetch origin` y `git status -sb` que `main` no va por detrás de `origin/main`. Si va por detrás, pregunta al autor;
     - crea la rama: `git switch -c spec/NNN-<funcionalidad>`.
- Pon la spec en `En curso` en `specs/README.md` y anota la rama abierta en "Dónde estamos" de `CONTINUIDAD.md`. Esos cambios entran en el commit de la primera tarea.

## 2. Instantáneas: solo el último cambio

Antes y después de cada llamada a un subagente, guarda una instantánea del árbol de trabajo, sin commits. Usa Git Bash, desde la raíz:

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
- **Evaluación por riesgo (decisión 0031):** en la sección "Evaluación" de la ficha, marca qué especialistas actúan y por qué. El `evaluador` funcional actúa siempre.
  - `evaluador-arquitectura`, si la tarea crea módulos, puertos o adaptadores, o cruza capas o el composition root;
  - `evaluador-seguridad`, si toca entradas externas, ficheros, red, configuración, persistencia, usuarios, dependencias o IA;
  - en caso de duda, actívalo.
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

### 3.6 Evaluación (panel)

- Lanza **en paralelo** (varias llamadas a Agent en un mismo mensaje) el `evaluador` y los especialistas que marque la ficha.
- A cada uno le pasas:
  - la ficha;
  - el diff de toda la tarea, desde la instantánea anterior a la interfaz (o al rojo, si no hubo interfaz);
  - los informes del generador y del tester de esta vuelta.
- Si el evaluador funcional recomienda activar a un especialista que la ficha no tenía, lánzalo también y anótalo en la ficha.

### 3.7 Verificación de los hallazgos (verificador)

- Si el tester o los evaluadores han devuelto hallazgos **bloqueantes o importantes**, pásaselos literalmente al `verificador`, con su Id, junto con la ficha y el diff. Si no hay ninguno, no lo lances.
- Según su veredicto:
  - **`CONFIRMADO` que se demuestra con un test:** pasa a la regresión (3.8). Si viene de un test del tester que ya falla, ese test es su prueba: pasa directamente a la corrección (3.9);
  - **`CONFIRMADO` que no se demuestra con un test** (estructura, diseño o nombres): pasa directamente a la corrección (3.9);
  - **`CONFIRMADO` y `FUERA DE SPEC`:** detente y pregunta al autor. Primero se corrige la spec;
  - **`PLAUSIBLE`:** anótalo en la ficha y enséñaselo al autor al cerrar la tarea;
  - **`DESCARTADO`:** anótalo en la ficha, con el motivo.
- Los hallazgos **menores** no pasan por el verificador: anótalos en la ficha y propónselos al autor al cerrar la tarea.

### 3.8 Regresión (tester, modo `REGRESIÓN`)

- Pásale los hallazgos confirmados que se demuestran con un test, con la evidencia del verificador.
- Comprueba con `--name-status` que solo ha tocado ficheros de tests, y ejecuta tú los tests nuevos: tienen que **fallar por el motivo del bug**.
- Si el tester no consigue reproducir un hallazgo, pasa a `PLAUSIBLE` y se anota para el autor.

### 3.9 Corrección (generador, modo `CORRECCIÓN`)

- Pásale los hallazgos confirmados, literales, y las rutas de sus tests de regresión.
- Aplica la regla de oro del paso 3.4: restaura cualquier test modificado o borrado.
- Después, el tester (`VERIFICACIÓN`) y los mismos evaluadores de la vuelta revisan **solo el diff de la corrección** y los hallazgos que corrige. Si hay hallazgos nuevos, vuelven al verificador.
- **Máximo 3 vueltas de corrección** por tarea. Solo cuentan las que corrigen hallazgos confirmados. Si sigue habiendo hallazgos confirmados, detente y pregunta al autor (con AskUserQuestion, si las opciones son cerradas).
- Si cualquier subagente devuelve `BLOQUEADO`, detente y pregunta al autor. Si la spec está mal o es ambigua, primero se corrige la spec.

### 3.10 Cerrar la tarea y hacer su commit

- La tarea está hecha cuando no quedan hallazgos confirmados sin corregir y pytest y el quality gate están en verde.
- Completa el "Registro del bucle" de la ficha: las vueltas, los agentes que actuaron y los hallazgos confirmados, plausibles y descartados.
- Marca la tarea en `tasks.md`.
- **Commit de la tarea (decisión 0030):**
  1. Comprueba que estás en la rama de la spec (`git branch --show-current`). **Nunca hagas un commit en `main`.**
  2. Revisa con `git status` que no entra nada que se deba ignorar, y haz `git add -A`.
  3. `git commit` con Conventional Commits en español: `feat:`, `fix:`, `test:` o `refactor:`, según la tarea. En el cuerpo, `Refs: <funcionalidad> R<n>.<m>` y `Tarea NN de specs/NNN-<funcionalidad>/tasks.md`. **Sin la línea `Co-Authored-By`.**
  4. El pre-commit se ejecuta siempre. **Nunca uses `--no-verify`.** Si el pre-commit falla, la tarea no está hecha: vuelve al bucle.
  5. Sube la rama, sin preguntar: `git push -u origin spec/NNN-<funcionalidad>`. **Nunca uses `--force`.**

### Mensajes a los subagentes

- Lánzalos con la herramienta Agent y `subagent_type` igual al nombre del agente. No cambies su modelo.
- Los evaluadores de una misma vuelta, en paralelo. El verificador, después de ellos.
- Cada mensaje es autosuficiente:
  - el modo, si el agente tiene varios;
  - la ruta de la ficha;
  - el diff de la vuelta, o las rutas de los tests en rojo;
  - si es una corrección o una verificación, los hallazgos literales, con su Id;
  - el recordatorio: "revisa solo este cambio".

## 4. Quality gate

- Ejecuta los comandos de la sección "Comandos" de `CLAUDE.md`: pytest con cobertura, ruff, mypy, lint-imports, bandit y pip-audit.
- Si alguna herramienta aún no existe, dilo y ejecuta las que haya.
- No marques nada como `Hecho` con el quality gate en rojo.

## 5. Cerrar la spec

1. **Trazabilidad criterio → test** (decisión 0020): comprueba con Grep que cada criterio `R<n>.<m>` de `requirements.md` aparece en el docstring de al menos un test. Si falta alguno, vuelve al bucle con una tarea nueva.
2. **Panel final (decisión 0031):**
   - lanza en paralelo el `evaluador`, el `evaluador-arquitectura` y el `evaluador-seguridad`, con el diff de toda la rama contra `main` (`git diff main...HEAD`) y la ruta de la spec;
   - después, el `verificador` con sus hallazgos bloqueantes e importantes;
   - los confirmados vuelven al bucle como una corrección (regresión, corrección y commit), con el mismo límite de tres vueltas.

   El panel final sustituye a `/revision-arquitectura` y `/revision-seguridad` al terminar una spec. Esas skills siguen revisando el proyecto entero antes de cerrar una fase.
3. **Documentación**, en la rama:
   - `requirements.md` en `Implementado`, y la spec en `Implementada` en `specs/README.md`;
   - el `tareas.md` de la fase: el estado y la columna **Usuario**, con el usuario de Git que muestra el hook (decisión 0021);
   - la bitácora del día: por cada tarea, qué falló en rojo, qué agentes actuaron, los hallazgos confirmados, plausibles y descartados, las correcciones y el número de vueltas;
   - "Dónde estamos" de `CONTINUIDAD.md`: la spec, implementada en su rama y pendiente de integrar;
   - si se ha tomado una decisión importante, regístrala con `/decision`.

   Haz el commit (`docs: …`) y súbelo, como en el paso 3.10.
4. **Unificador (decisión 0030):** lánzalo con la rama, la ruta de la spec y el resultado del panel final. Si devuelve `NO LISTO`, corrige lo que diga, con el bucle si es código y tú mismo si es documentación, y vuelve a lanzarlo.
5. **Informe al autor:**
   - qué se ha hecho y qué tests se han añadido;
   - las vueltas de cada tarea y los hallazgos confirmados, plausibles y descartados;
   - el informe del unificador y el mensaje del merge;
   - si existe el CI, pídele que confirme en GitHub que la rama está en verde.

   Pregúntale si integra. **No hagas nada más hasta que responda.**

## 6. Integrar: solo cuando el autor diga "integra"

1. `git switch main` y `git merge --no-ff spec/NNN-<funcionalidad>`, con el mensaje que propuso el unificador y sin la línea `Co-Authored-By`.
2. Si hay conflictos, `git merge --abort` y pregunta al autor. **Nunca resuelvas tú los conflictos del código.**
3. Ejecuta los tests en `main` (`uv run pytest`).
4. El push de `main`, solo si el autor lo pide.
5. Borrar la rama, en local (`git branch -d`) y en GitHub (`git push origin --delete`), solo con la confirmación del autor.
6. Actualiza "Dónde estamos" de `CONTINUIDAD.md` (ya no hay rama abierta) y la bitácora. Esos cambios, ya en `main`, los sube el autor con su commit, como el resto de la documentación.

## Si el bucle se para

La rama se queda como está y la spec sigue `En curso`. El autor decide si se sigue, si se corrige la spec o si se descarta. Si se descarta, la spec pasa a `Descartada` o `Aplazada` en `specs/README.md`, y la rama solo se borra si él lo confirma.
