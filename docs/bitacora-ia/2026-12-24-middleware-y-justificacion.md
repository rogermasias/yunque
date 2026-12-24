# Sesión 2026-12-24 — Middleware en Python, justificación de las decisiones y alojamiento del servidor

**Fase:** Fase 0 – Cimientos · **Tareas:** 2 (completar `plan/`), 7 (decisiones y bitácora), 8 (`CLAUDE.md`) y 9 (skills) de `plan/fase-00-cimientos/tareas.md` · **Usuarios:** `rogermasias`

## Objetivo de la sesión

Resolver dudas del autor sobre la API del backend, ajustar cómo se justifican los registros del proyecto y decidir dónde se alojará el servidor.

## Qué se pidió a la IA

- **Bloque 1**, pedido por `rogermasias`: saber si en Python se puede crear un middleware.
- **Bloque 2**, pedido por `rogermasias`: que cada decisión se justifique por sí misma. El material de referencia se sigue revisando, pero los registros no lo citan como motivo.
- **Bloque 3**, pedido por `rogermasias`: la opinión de la IA sobre usar Supabase para alojar el PostgreSQL de la [0017](../decisiones/0017-dos-bases-de-datos.md). Después, el autor amplió la pregunta: pensar dónde se aloja el servidor completo, la API REST y PostgreSQL, con el coste mínimo, porque es un TFM, y lo más real posible.

## Qué hizo la IA

- **Bloque 1, middleware.**
  - Explicó que sí: en FastAPI, un middleware es una función que recibe la petición y llama a `call_next`, y puede actuar antes y después del endpoint. FastAPI ya trae algunos (CORS, hosts permitidos, redirección a HTTPS, compresión).
  - Relacionó la idea con los controles ya decididos en la [0019](../decisiones/0019-api-rest-publica.md) que, en la práctica, serían middleware: cabeceras de seguridad, CORS, hosts permitidos, tamaño máximo de la petición, límite de peticiones y un log con ID de petición, sin datos sensibles.
  - Explicó qué no iría en un middleware: la autenticación y la autorización, que en FastAPI encajan mejor como dependencias a nivel de router. Así fallan cerradas (un endpoint nuevo queda protegido por defecto), aparecen en el contrato OpenAPI ([0022](../decisiones/0022-openapi-contrato-y-documentacion.md)) y se sustituyen por fakes en los tests ([0020](../decisiones/0020-tdd-con-ia.md)).
  - Propuso registrarlo como decisión. El autor preguntó qué aportaba. La IA respondió que poco: la 0019 ya recoge los controles y que la autenticación va en dependencias, y el resto es detalle de implementación para la spec del backend. El autor lo dejó como duda, sin registrar nada.
- **Bloque 2, justificación de las decisiones.**
  - Preguntó el alcance, con opciones:
    - qué hacer con lo ya escrito;
    - dónde dejar las rutas al material de referencia;
    - qué hacer con uno de los documentos previstos en la tarea 2.
  - Según lo que eligió el autor:
    - lo escrito antes de hoy no se toca;
    - las rutas al material de referencia pasan a la memoria del asistente, fuera del repositorio, y se quitan de `CONTINUIDAD.md`;
    - la tarea 2 se queda con la visión y los requisitos transversales.
  - Añadió la preferencia a "Reglas estables" de `CLAUDE.md`, a "Cómo trabaja el autor" de `CONTINUIDAD.md` y a la memoria del asistente.
- **Bloque 3, alojamiento del servidor.**
  - **Interpretó la petición.** El autor dijo "subagent"; la IA entendió que se refería a Supabase y lo dijo explícitamente, para que pudiera corregirlo.
  - **Buscó en la web** el estado actual de Supabase: el plan gratuito, la pausa por inactividad, la opción de desactivar su API de datos y el alojamiento propio con Docker.
  - **Dio su opinión:** es viable, pero solo como PostgreSQL alojado. Su API de datos y su sistema de cuentas se saltarían nuestra API (0017 y 0019). Además, la API necesitaría otro proveedor y la base de datos quedaría accesible por Internet.
  - Cuando el autor pidió pensar en la API y PostgreSQL juntos, **propuso unos requisitos** para cualquier opción:
    - la misma red privada;
    - la base de datos sin acceso público;
    - una imagen Docker portable;
    - siempre encendido para la demo;
    - región en la UE;
    - límite de gasto.
  - **Comparó opciones:** Railway, un VPS con Docker Compose, Supabase o Neon por separado, el plan gratuito de Render, Oracle Cloud Always Free y una nube grande.
  - Cuando el autor pidió el coste mínimo, **comprobó los precios actuales**:
    - el plan Free de Railway pasó a 5 $ de crédito al mes en diciembre de 2026;
    - Hetzner subió precios dos veces en 2026;
    - Oracle redujo su plan gratuito sin avisar;
    - el PostgreSQL gratuito de Render caduca a los 30 días.
  - **Propuso pagar solo cuando haga falta:** desarrollo en local con `docker compose` y despliegue solo para la demo y la defensa.
  - **Registró la decisión 0023** y la propagó siguiendo la matriz. También añadió una regla estable de coste mínimo, pero realista.

## Decisiones tomadas

- [0023 — Alojamiento del servidor: API REST y PostgreSQL juntos en Railway, con un VPS como plan B](../decisiones/0023-alojamiento-del-servidor.md). Aceptada. El autor eligió, entre las opciones propuestas por la IA:
  - **juntos:** la API y PostgreSQL en el mismo proveedor y la misma red privada, con la base de datos sin acceso público;
  - **Railway como opción preferente** (de 0 a 5 $ al mes) y **un VPS en la UE como plan B** (de 5 a 7 € al mes);
  - **coste mínimo, pero lo más real posible:** despliegue solo para la demo y la defensa, con HTTPS, despliegue automático, copias de seguridad, Sentry y límite de gasto.
- **Preferencias permanentes del autor:**
  - cada decisión se justifica por sí misma, y ningún registro cita el material de referencia como motivo;
  - coste mínimo, pero realista: ante cualquier servicio externo, se indica el coste mensual.

  Las dos están en "Reglas estables" de `CLAUDE.md`.

## Correcciones del autor

- **Registrar por registrar.** La IA recomendó registrar los middlewares como decisión. El autor preguntó qué aportaba. Al explicarlo, la propia IA vio que casi todo estaba ya en la 0019 y cambió la recomendación por una nota. El autor prefirió no registrar nada.
- **Del proveedor al conjunto.** La IA analizó Supabase solo para la base de datos. El autor amplió el enfoque: la API y PostgreSQL se tienen que pensar juntos. Así salió el requisito principal de la 0023, la misma red privada.
- **El coste como condición.** La primera recomendación (Railway, con un VPS como plan B) no detallaba los costes. El autor pidió tenerlos en cuenta: no puede gastar mucho, pero quiere un despliegue realista. La IA comprobó los precios y propuso desplegar solo cuando haga falta.

## Ficheros creados o modificados

- Nuevos: esta entrada y `docs/decisiones/0023-alojamiento-del-servidor.md`.
- `CLAUDE.md`: "Reglas estables" (justificación y coste), Stack y reglas de seguridad del despliegue.
- `DECISIONES.md`: fila en Tecnología.
- `CONTINUIDAD.md`: "Dónde estamos", "Siguiente paso recomendado", "Ideas ya decididas para fases futuras", "Cómo trabaja el autor" y "Contexto que no está en otros ficheros".
- `plan/README.md` (roadmap), `plan/fase-00-cimientos/README.md` y `plan/fase-00-cimientos/tareas.md`: la tarea 2 y la 0023.
- `.claude/skills/revision-seguridad/SKILL.md`: qué comprobar del despliegue en A02.
- `docs/bitacora-ia/README.md`.

## Aprendizajes y prompts útiles

- **"¿Qué nos aportaría?"** es una buena pregunta antes de registrar algo. No toda duda es una decisión: el detalle de implementación de algo ya decidido va a la spec de su fase.
- **Middleware o dependencia.** Lo transversal (cabeceras, CORS, límites, logs) va en middleware. Lo que depende del endpoint (autenticación y autorización) va en dependencias del router, que fallan cerradas.
- **Lo que vende un proveedor puede chocar con la arquitectura.** Supabase es más que PostgreSQL: su API de datos y sus cuentas se saltarían nuestra API. Antes de adoptar un servicio, hay que ver qué partes se usan y cuáles se desactivan.
- **Pagar solo cuando hay algo que enseñar.** Con una imagen Docker portable y `docker compose` en local, el coste de despliegue se limita a los meses de demo y defensa, y el proveedor se puede elegir en ese momento.
- **Los precios y los planes gratuitos cambian.** Varios proveedores cambiaron sus condiciones en 2026. Por eso la decisión fija los requisitos y deja la confirmación del precio para cuando se despliegue.

## Siguiente paso

Seguir con la Fase 0: la tarea 2 (`plan/00-global/`, con la visión y los requisitos transversales), la tarea 7 (arquitectura) o nuevas ideas del autor.
