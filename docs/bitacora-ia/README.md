# Bitácora de desarrollo con IA

Registro de cada sesión de trabajo con IA: qué se pidió, qué hizo la IA, qué se decidió y qué corrigió el autor. Es material para la memoria del TFM.

Se crea con la skill `/bitacora`, o con `/cierre` al terminar la sesión. Cada entrada indica el usuario de Git que pidió el trabajo: solo el nombre, nunca el email (decisión 0021).

| Fecha | Tema | Fase | Usuario | Resumen |
|---|---|---|---|---|
| 2026-12-17 | [Arranque del TFM y Fase 0](2026-12-17-arranque-fase-0.md) | Fase 0 | `rogermasias` | Tecnología (Python, Pyxel, FastAPI), plan por fases, `CLAUDE.md`, 9 skills, decisiones 0001 a 0014, SDD del máster, SSDLC y punto de continuidad |
| 2026-12-21 | [Generación con IA, dos bases de datos y automatismos](2026-12-21-ia-generativa-y-bases-de-datos.md) | Fase 0 | `rogermasias` | Ideas del autor para fases futuras, registradas sin implementar: Genkit con BYOK u Ollama (0015, 0016), SQLite local y repositorio PostgreSQL con moderación (0017), y OWASP GenAI LLM Top 10 2026 en `CLAUDE.md` y en las skills. Automatismos de documentación (0018): `CLAUDE.md` reorganizado, hook `SessionStart`, bitácora por bloques y `/coherencia` |
| 2026-12-23 | [API REST pública, TDD al nivel del SDD, autoría, Git y OpenAPI](2026-12-23-api-rest-publica.md) | Fase 0 | `rogermasias` | Idea del autor para una fase futura, registrada sin implementar (0019): API REST abierta a terceros con las mismas reglas, todo con cuenta, tokens personales para terceros y un método de conexión del juego intercambiable, por decidir. Controles de OWASP API Security Top 10 2023. Revisión del TDD: estaba como práctica, pero no al nivel del SDD; se incluye con la 0020 (TDD con IA, ligado al SDD), alineada con 08.Calidad. Autoría con el usuario de Git en todos los registros (0021) y `git init` con la rama `main` y el primer commit del autor, sin remoto (tarea 3). Contrato OpenAPI de la API (0022): borrador en la spec, generado desde el código y comprobado con un test, sin dependencias nuevas |
