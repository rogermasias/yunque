---
name: revision-seguridad
description: Revisión de seguridad del TFM con OWASP Top 10 2025, OWASP API Security Top 10 2023 (cuando exista el backend) y OWASP GenAI LLM Top 10 2026 (cuando exista la generación con IA), apoyada en bandit, pip-audit y detect-secrets. Úsala después de implementar algo que toque ficheros, bases de datos, red, configuración, dependencias, autenticación o generación con IA, antes de cerrar una fase, o cuando el autor pregunte si algo es seguro.
argument-hint: [ruta o funcionalidad; por defecto, todo el proyecto]
---

# Revisión de seguridad

Skill de **solo lectura**: informa, no corrige.

En el bucle de `/implementar`, el subagente `evaluador-seguridad` aplica esta lista al diff de las vueltas en las que la ficha lo activa, y a la spec entera en el panel final (decisión 0031). Esta skill hace la revisión **completa** del proyecto: antes de cerrar una fase o cuando lo pida el autor.

Alcance: `$ARGUMENTS`. Si está vacío, todo el proyecto.

## 1. Herramientas

Ejecuta las herramientas que estén instaladas e incluye su resultado; si falta alguna, indícalo.
- `uv run bandit -r core/src game/src` (y `server/`, si tiene código): análisis estático (SAST).
- `uv run pip-audit`: dependencias con vulnerabilidades conocidas.
- `uv run detect-secrets scan`: secretos en el código.
- Comprueba también que `.env` está en `.gitignore` y que `.env.example` no contiene valores reales.

## 2. OWASP Top 10 2025 aplicado al proyecto

| Categoría | Qué revisar en este proyecto |
|---|---|
| A01 Broken Access Control | (backend) Cada partida, puntuación, perfil o mundo solo lo modifica su dueño. Solo un administrador aprueba mundos para el repositorio (decisión 0017). El cliente no decide permisos. |
| A02 Security Misconfiguration | Modo debug desactivado en las entregas. Configuración separada por entorno. Ningún valor por defecto inseguro. Las escenas con datos sensibles, privadas, sin los atajos de captura de Pyxel (decisión 0039). (Despliegue, decisión 0023) La base de datos no tiene acceso público, solo HTTPS, los secretos van en las variables del servicio y no en la imagen Docker, y hay límite de gasto y alertas en el proveedor. |
| A03 Software Supply Chain Failures | Dependencias fijadas en `uv.lock`, y `requirements-lock.txt` exportado con hashes y al día (decisión 0027). `pip-audit` limpio. Cada dependencia nueva, justificada. SBOM al desplegar. |
| A04 Cryptographic Failures | Nada de MD5 ni SHA-1 para seguridad. Contraseñas, solo con su hash: Argon2id, una sal por cuenta y, como mínimo, los parámetros de OWASP (decisión 0038). Las claves, fuera del código. |
| A05 Injection | Nada de `eval` ni `exec`. No se construyen consultas, comandos ni rutas concatenando texto del usuario: en SQLite y PostgreSQL, solo consultas parametrizadas (decisión 0017). Protección contra path traversal al cargar ficheros. |
| A06 Insecure Design | Antitrampas: el servidor valida los resultados. Límites a lo que puede enviar el cliente. Flujos de juego que no se pueden saltar. |
| A07 Authentication Failures | (inicio de sesión local, decisión 0038) El mismo mensaje y el mismo trabajo si falla el correo o la contraseña, espera después de varios fallos y ningún dato de la cuenta en logs, errores ni `repr`. (backend) Tokens con caducidad, límite de intentos y contraseñas robustas. |
| A08 Software or Data Integrity Failures | Nunca `pickle` ni `yaml.load` inseguro. Guardados en JSON validado contra un esquema. Detección de manipulación. Integridad de los assets y de los mundos descargados: el cliente los vuelve a validar (decisión 0017). |
| A09 Security Logging & Alerting Failures | Se registran los eventos relevantes sin datos sensibles. Trazabilidad de errores (Sentry, en una fase futura). |
| A10 Mishandling of Exceptional Conditions | Ninguna traza llega al jugador. Timeouts en las llamadas de red. Un fichero corrupto o un JSON inesperado no rompe el juego ni lo deja en un estado inseguro. |

## 3. OWASP API Security Top 10 2023 (solo si existe `server/`)

API1 BOLA · API2 Broken Authentication · API3 Broken Object Property Level Authorization · API4 Unrestricted Resource Consumption · API5 Broken Function Level Authorization · API6 Unrestricted Access to Sensitive Business Flows · API7 SSRF · API8 Security Misconfiguration · API9 Improper Inventory Management · API10 Unsafe Consumption of APIs.

Para el detalle y el checklist por endpoint, toma como referencia la skill `owasp-api-security` del módulo 10 del máster. Es material del curso, está fuera del repositorio: `../10.Seguridad/03.Owasp Top 10 API Security (2023)/Skill.zip`.

Los controles que se decidieron para cada riesgo están en la [decisión 0019](../../../docs/decisiones/0019-api-rest-publica.md). Comprueba en cada endpoint, como mínimo:
- que nuestro juego y las aplicaciones de terceros pasan por la misma autorización: no hay endpoints exclusivos del juego;
- que todo endpoint exige cuenta;
- que la autorización solo usa la identidad común (usuario, roles y ámbitos), sin depender del método de conexión;
- que los tokens personales nunca llevan ámbitos de administración;
- que el contrato OpenAPI del repositorio (`server/openapi.json`) coincide con las rutas reales y que hay un test que lo comprueba (API9, [decisión 0022](../../../docs/decisiones/0022-openapi-contrato-y-documentacion.md));
- que `/docs`, `/redoc` y `/openapi.json` no están disponibles fuera de desarrollo (API8, decisión 0022);
- que la documentación pública no incluye los endpoints de administración, y que estos siguen protegidos por la autorización: ocultarlos no es un control (API5, decisión 0022).

## 4. OWASP GenAI LLM Top 10 2026 (solo si existe la generación con IA)

Usa la numeración del máster (módulo 10.04). Los controles previstos para este proyecto están en la decisión `docs/decisiones/0016-byok-en-el-cliente.md`.

| Categoría | Qué revisar en este proyecto |
|---|---|
| LLM01 Prompt Injection | La petición del jugador entra como dato delimitado en la plantilla Dotprompt, con longitud máxima. La salida está restringida al esquema. |
| LLM02 Sensitive Information Disclosure | La clave del jugador (BYOK) solo está en el almacén de credenciales del sistema operativo: nunca en prompts, logs, telemetría, ficheros ni peticiones a nuestro servidor. |
| LLM03 Excessive Agency | El generador no tiene herramientas ni permisos; solo devuelve datos. |
| LLM04 Supply Chain | Genkit y sus plugins, fijados en `uv.lock` y auditados. Solo proveedores de una lista permitida. |
| LLM05 Data and Model Poisoning | Si algún día se entrena o ajusta un modelo, hay que controlar el origen de los datos. Hoy no aplica. |
| LLM06 Unbounded Consumption | Límite de tokens, timeout (también con Ollama, donde se consumen la CPU y la GPU del jugador), ningún bucle de reintentos y confirmación del jugador antes de generar. |
| LLM07 Misinformation | La validación de dominio descarta los valores incoherentes. |
| LLM08 Hidden Context Exposure | El prompt base no contiene secretos ni información interna. |
| LLM09 Vector and Embedding Weaknesses | Solo aplica si se añade RAG o embeddings. |
| LLM10 Improper Output Handling | Todo lo generado se valida (esquema y dominio) y se escapa antes de mostrarse o enviarse al servidor. El servidor lo revalida. |

## 5. Informe

| Severidad | Categoría | Ubicación | Evidencia | Corrección propuesta |
|---|---|---|---|---|
| Crítica · Alta · Media · Baja | p. ej. A08 | `fichero.py:línea` | … | … |

Cierra con:
- el veredicto;
- los riesgos aceptados (si el autor acepta alguno, regístralo con `/decision`);
- los requisitos de seguridad nuevos que conviene añadir a la spec afectada con `/spec` (`Tipo: Seguridad`).

Esta revisión es la etapa de **verificación** del SSDLC (ver `CLAUDE.md`, sección "Seguridad (SSDLC)").
