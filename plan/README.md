# Plan del TFM

Plan de trabajo del Trabajo Final de Máster (Máster de Desarrollo con IA, BIG School): un **videojuego pixel art, un RPG por turnos**, hecho en **Python + Pyxel**, con un backend **FastAPI** en fases futuras. Se llama **Realmsmith**; en el código, `yunque` (decisión 0028).

> **Fase actual: Fase 0 – Cimientos** (en curso desde el 2026-12-17)

## Cómo funciona el plan

- El proyecto avanza por **fases abiertas**: se crean cuando hacen falta, sin una lista cerrada desde el principio.
- Cada fase tiene su propia carpeta: `fase-NN-nombre/` (dos dígitos: `fase-00`, `fase-01`, …).
- Dentro de cada fase:
  - `README.md`: objetivo, alcance, decisiones, criterios de salida y estado.
  - `tareas.md`: checklist de tareas con su estado, con una fila por cada spec de la fase.
- Las specs no van dentro de las fases: viven todas juntas en la carpeta `specs/` de la raíz (ver abajo).
- Una fase se cierra cuando cumple sus criterios de salida. Entonces se actualiza la tabla de abajo.

### Estados

`Pendiente` · `En curso` · `Hecho` · `Descartado`

### Specs (SDD spec-anchored, formato del máster)

Cada funcionalidad tiene su spec en su propia carpeta, `specs/NNN-<funcionalidad>/`, en la raíz del proyecto (decisión 0025). El índice [specs/README.md](../specs/README.md) lleva el estado de cada spec: `Borrador`, `Aprobada`, `En curso`, `Implementada`, `Aplazada` o `Descartada`. Así se ve qué specs se han hecho y cuáles no.

La spec se crea con `/spec`, en modo plan, y el autor aprueba cada fichero antes de pasar al siguiente:

| Fichero | Responde a | Contenido |
|---|---|---|
| `requirements.md` | QUÉ | Actores, glosario, puntos de duda y requisitos (historia de usuario + criterios **EARS**: "CUANDO…, EL Sistema DEBERÁ…") |
| `design.md` | CÓMO | Capas, puertos, flujo, plan de tests, **seguridad (SSDLC)** y, en el backend, el **contrato de la API** (OpenAPI, decisión 0022) |
| `tasks.md` | PASOS | Checklist de implementación con TDD |
| `fichas/tarea-NN.md` | ORDEN DE TRABAJO | La ficha de cada tarea, que escribe el especificador antes de implementarla (decisión 0024) |

La spec se mantiene viva: si cambia el comportamiento, primero se actualiza la spec y después el código.

**Referencias:** `<funcionalidad> R<n>.<m>` es el requisito n, criterio m. Por ejemplo, `guardado-partida R2.1`. Los tests y los commits citan esa referencia.

Los requisitos transversales, que afectan a todo el proyecto, están en `00-global/requirements.md` y se citan como `global R<n>.<m>`.

### Tests (TDD con IA, ligado al SDD)

El TDD tiene el mismo peso que la spec (decisión 0020). La spec dice **qué** debe hacer el sistema, y los tests **demuestran** que lo hace:

- **Ciclo rojo → verde → refactor.** El test se escribe antes que el código y se ve fallar por el motivo correcto. Después se escribe el código mínimo y, por último, se refactoriza con los tests en verde. También se aplica al código sin spec.
- **Cada criterio EARS tiene al menos un test** que lo cita (`<funcionalidad> R<n>.<m>`). Al cerrar una funcionalidad se comprueba que no falta ninguno.
- **Pirámide de tests:** unitarios en `domain` y `application`, con *fakes* de los puertos; integración en `infrastructure`; pocos E2E, para los flujos críticos; y tests negativos de seguridad.
- **Cobertura:** 80 % de líneas y ramas, y 100 % en el dominio (`core/`, decisión 0026).
- **Quality gates:** el pre-commit ejecuta lint, tipos, secretos y tests unitarios; el pre-push y el CI, la suite completa.
- **Con IA:** la IA propone los tests a partir de los criterios y el autor los revisa. Nunca se modifica ni se debilita un test para que pase: si está mal, primero se corrige la spec.

### Implementación en bucle

`/implementar` implementa cada spec tarea a tarea, en bucle (decisión 0024) y en su propia rama, `spec/NNN-<funcionalidad>` (decisión 0030):

1. **Ficha:** el agente principal hace de especificador y escribe la ficha de la tarea. En ella decide, por el riesgo de la tarea, qué evaluadores especialistas actúan.
2. **Rojo:** el `tester` (Sonnet) escribe los tests y los ve fallar.
3. **Verde y refactor:** el `generador` (Sonnet) escribe el código mínimo y lo limpia, sin tocar los tests.
4. **Verificación:** el `tester` ejecuta la suite entera y busca casos límite y negativos del cambio.
5. **Evaluación (decisión 0031):** el panel revisa el cambio contra la ficha y la spec. El `evaluador` funcional (Opus) actúa siempre; el `evaluador-arquitectura` (Sonnet) y el `evaluador-seguridad` (Opus), si la ficha los activa.
6. **Verificación de los hallazgos:** el `verificador` (Opus) intenta refutar cada hallazgo y lo da por confirmado, plausible o descartado, con evidencia.
7. **Correcciones:** solo los hallazgos confirmados vuelven al generador. Si se pueden demostrar con un test, primero el `tester` escribe un test de regresión en rojo. Después, solo se revisa esa corrección. Como máximo, tres vueltas por tarea; después, decide el autor.
8. **Commit:** Claude hace un commit de la tarea, solo en la rama de la spec, y la sube a GitHub.

Al terminar todas las tareas, el panel completo revisa la spec entera, y el `unificador` (Sonnet) comprueba la lista de integración y prepara un informe. **El merge a `main` solo se hace cuando el autor dice "integra".**

El bucle se ejecuta fuera del modo plan. Los subagentes nunca hacen commits, y solo hay una rama de spec abierta a la vez.

### Decisiones

Las decisiones importantes del proyecto se resumen en [DECISIONES.md](../DECISIONES.md). El detalle de cada una está en `docs/decisiones/`.

## Fases

| Fase | Nombre | Estado | Carpeta |
|---|---|---|---|
| 0 | Cimientos | En curso | [fase-00-cimientos](fase-00-cimientos/README.md) |

## Roadmap orientativo (fases futuras, sin fijar)

Son ideas, no compromisos. Cada una se convertirá en una fase cuando llegue su momento.

- Concepto del juego: GDD del RPG por turnos. Al definir los monstruos, la pantalla de carga de la Fase 0 podrá elegir al azar entre ellos (decisión 0033).
- MVP jugable offline con guardado local y BD local SQLite con los mundos (offline-first, decisión 0017).
- Generación de contenido con IA en tiempo real: mundos, monstruos y más, con Genkit y la IA del propio jugador (BYOK) u Ollama en local, cubriendo OWASP GenAI LLM Top 10 2026. Va después del concepto del juego (decisiones 0015 y 0016).
- Backend con FastAPI: cuentas, JWT, ranking, partidas en la nube y **repositorio de mundos** en PostgreSQL, con validación automática, moderación de un administrador y descarga al cliente (decisión 0017).
  - Todo a través de una **API REST pública y versionada** (`/api/v1`), abierta a otras aplicaciones con las mismas reglas y con cuenta obligatoria (decisión 0019).
  - El servidor valida con las mismas reglas del juego que el cliente, las del paquete compartido `core/`, sin instalar Pyxel (decisión 0026).
  - El cliente se conecta y se desconecta.
  - Terceros con tokens personales; el juego, con un método de conexión propio que se decide en la spec y que se puede cambiar.
  - Contrato **OpenAPI** (decisión 0022): primero, un borrador en la spec; después, generado desde el código y comprobado con un test. Swagger solo en desarrollo y, para terceros, documentación estática.
  - Seguridad: OWASP API Security Top 10 2023.
- Integración online y validación antitrampas en servidor.
- Auditoría de seguridad: modelo de amenazas, OWASP, SAST/SCA.
- Calidad y despliegue: Sentry, Docker, cloud, build web.
  - Alojamiento del servidor (decisión 0023): la API y PostgreSQL juntos en **Railway**, en una red privada y con la base de datos sin acceso público, y un VPS en la UE como plan B.
  - Coste mínimo: desarrollo en local con `docker compose` y despliegue solo para la demo y la defensa, con límite de gasto.
  - Despliegue realista: HTTPS, despliegue automático desde GitHub Actions, copias de seguridad y Sentry.
- Memoria y defensa del TFM.
