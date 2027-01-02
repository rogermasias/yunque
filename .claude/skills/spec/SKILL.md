---
name: spec
description: Crea o actualiza la spec SDD de una funcionalidad del TFM: Spec-Driven Development con enfoque spec-anchored y formato Kiro, como en el máster. Genera requirements.md con criterios EARS, design.md con su sección de seguridad (SSDLC) y tasks.md. Úsala antes de implementar cualquier funcionalidad nueva, cuando el autor describa algo que el juego o el sistema debe hacer, cuando cambie el comportamiento de algo ya especificado, o cuando /implementar no encuentre la spec.
argument-hint: <funcionalidad> [requirements | design | tasks]
model: opus
effort: high
---

# Spec de una funcionalidad (SDD)

Funcionalidad: `$ARGUMENTS`

Método: **SDD spec-anchored**. La spec es la fuente de verdad durante toda la vida de la funcionalidad: se escribe antes que el código y se actualiza cada vez que cambia el comportamiento. El formato es el que enseña el máster (estilo Kiro, como en el ejemplo QuickReserve).

## Ubicación (decisión 0025)

Cada spec vive en su propia carpeta, en la raíz del proyecto: `specs/NNN-<funcionalidad>/`.
- `NNN` tiene tres dígitos y es el siguiente número libre del índice `specs/README.md`. Nunca se reutiliza.
- El nombre de la funcionalidad, en minúsculas y con guiones, es el que citan los tests y los commits (`<funcionalidad> R<n>.<m>`).

Tiene tres ficheros, más las fichas que añade `/implementar`:

| Fichero | Responde a | Plantilla |
|---|---|---|
| `requirements.md` | QUÉ debe hacer | [plantillas/requirements.md](plantillas/requirements.md) |
| `design.md` | CÓMO se construye, incluida la seguridad (SSDLC) | [plantillas/design.md](plantillas/design.md) |
| `tasks.md` | PASOS para implementarlo | [plantillas/tasks.md](plantillas/tasks.md) |
| `fichas/tarea-NN.md` | La orden de trabajo de cada tarea | La escribe el especificador con `/implementar` (decisión 0024) |

**Índice `specs/README.md`:**
- al crear la carpeta, añade su fila, en estado `Borrador`;
- cuando el autor apruebe los tres ficheros, pásala a `Aprobada`;
- si el autor aplaza o descarta una spec, cambia su estado a `Aplazada` o `Descartada` y anota el motivo en el resumen. La carpeta no se borra.

Los requisitos transversales, que afectan a todo el proyecto, van en `plan/00-global/requirements.md`, con el mismo formato.

La spec se escribe **en modo plan**. Su implementación, con `/implementar`, ya fuera del modo plan.

## Flujo con puntos de aprobación

Las tres etapas van **en orden**, y el autor aprueba cada una antes de pasar a la siguiente. Si el argumento indica una etapa concreta, trabaja solo esa.

Cuando el autor apruebe un fichero, cambia su estado a `Aprobado` y rellena **Aprobado por** con el usuario de Git que muestra el hook (o `git config user.name`) y la fecha. Solo el nombre de usuario, nunca el email (decisión 0021).

### 1. `requirements.md`

- Introducción, actores y glosario. En el glosario, los términos del dominio van como `Nombre_Compuesto`, igual que en el ejemplo del máster.
- **Puntos de duda o ambigüedades**: todo lo que no esté claro, con su impacto y las opciones posibles. **No inventes, pregunta.** Marca como "(propuesta)" lo que propongas tú.
- Requisitos numerados. Cada uno lleva una historia de usuario y criterios de aceptación en formato **EARS**:
  - siempre: `EL <Sistema> DEBERÁ <respuesta>`
  - evento: `CUANDO <evento>, EL <Sistema> DEBERÁ <respuesta>`
  - estado: `MIENTRAS <estado>, EL <Sistema> DEBERÁ <respuesta>`
  - error o condición: `SI <condición>, EL <Sistema> DEBERÁ <respuesta>`
  - opcional: `DONDE <característica>, EL <Sistema> DEBERÁ <respuesta>`
- Cada criterio debe poder comprobarse con un test. Incluye criterios de error y de límite.
- Añade **requisitos de seguridad** (`Tipo: Seguridad`) siempre que intervengan datos, ficheros, red o usuarios. Es la etapa de requisitos del SSDLC.
- Cuando el autor resuelva un punto de duda, anota la respuesta en la sección "Decisiones" de la spec. Si es una decisión importante, regístrala también con `/decision`.

### 2. `design.md`

- Diseño por capas, respetando la regla de dependencias de `CLAUDE.md`.
- **Seguridad (SSDLC)**: activos, amenazas, controles y riesgos aceptados. Las amenazas se clasifican con la categoría OWASP que aplica:
  - siempre, OWASP Top 10 2025;
  - si interviene el backend o la API, OWASP API Security Top 10 2023;
  - si interviene la generación con IA, OWASP GenAI LLM Top 10 2026, con la numeración del máster.

  Antes de proponer controles, revisa las decisiones de seguridad que ya existen en `DECISIONES.md`, por ejemplo 0016 (BYOK), 0017 (bases de datos), 0019 (API REST, con su tabla de controles para API1 a API10), 0022 (contrato OpenAPI) y 0038 (contraseñas e inicio de sesión local).
- **Contrato de la API (decisión 0022)**: si la funcionalidad toca la API del servidor, rellena la sección "Contrato de la API (OpenAPI)" de la plantilla con el borrador: endpoints, esquemas, errores, ámbitos y límites. Antes de pedir la aprobación, revísalo en busca de riesgos de API1, API3, API4 y API5. Cuando exista el código, la fuente de verdad pasa a ser `server/openapi.json`.
- Plan de tests (decisión 0020): a cada criterio `R<n>.<m>` le corresponde al menos un test, con su tipo según la pirámide: unitario (`domain`/`application`, con *fakes* de los puertos), integración (`infrastructure`), E2E (solo para flujos críticos) o seguridad (tests negativos).

### 3. `tasks.md`

- Checklist ordenada de pasos pequeños. Cada tarea indica los criterios que cubre (por ejemplo, `R1.2`) y empieza por el test (TDD).
- Las tareas tienen que ser pequeñas: cada una es una vuelta del bucle de `/implementar` (decisión 0024), con un commit propio en la rama de la spec (decisión 0030), y el tester y el panel de evaluación solo revisan su cambio (decisión 0031).
- Añade la spec al `tareas.md` de la fase, con una fila "Spec NNN `<funcionalidad>`" que enlace a su carpeta en `specs/`.
- Cuando el autor apruebe los tres ficheros, propónle el mensaje del commit de la spec: va en `main` y lo hace él. `/implementar` crea la rama `spec/NNN-<funcionalidad>` a partir de ese commit (decisión 0030).

## Spec-anchored: mantener la spec viva

- Si un cambio altera el comportamiento, **primero se actualiza la spec** y después el código.
- **Una sola capacidad por spec (decisión 0036):** tiene que poder contarse en una frase, probarse a mano e integrarse por sí sola. Si no, propón al autor dividirla antes de escribir `requirements.md`. Lo que no sea imprescindible va a "Fuera de alcance".
- Ajusta el tamaño de la spec al de la funcionalidad: un cambio pequeño puede ser una línea más en el `tasks.md` de una spec que ya existe. Así se evita el exceso de documentación, que es el riesgo que señala el máster.
- Los tests y los commits citan los criterios así: `<funcionalidad> R<n>.<m>` (requisito n, criterio m).
- No entres en el diseño del juego mientras su fase no esté abierta.
