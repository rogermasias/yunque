# 0017 — Dos bases de datos: local para jugar y repositorio remoto de mundos autorizados

| | |
|---|---|
| **Estado** | Aceptada |
| **Fecha** | 2026-12-21 |
| **Tipo** | Arquitectura |
| **Fase** | Fase 0 – Cimientos (se planifica aquí; se implementa en fases futuras) |
| **Decidido por** | Autor (la idea, el juego siempre en local y la moderación) · tecnología elegida por el autor entre las opciones propuestas por la IA |
| **Usuario** | `rogermasias` |

## Contexto

El juego tendrá mundos descargables: oficiales y generados con IA ([0015](0015-generacion-con-ia-genkit.md)). El backend ([0006](0006-backend-fastapi.md)) ya prevé cuentas, ranking y partidas en la nube.

El autor quiere:
- que **el juego se juegue siempre en local**, con los mundos descargados en el equipo del jugador;
- que exista un **repositorio central** con todos los mundos **autorizados**, del que los jugadores descargan.

## Decisión

1. **Base de datos local: SQLite.**
   - Usa `sqlite3`, de la librería estándar de Python: no añade dependencias.
   - Está en el equipo del jugador y guarda los mundos descargados y los generados en local.
   - **El juego siempre juega contra ella (offline-first).** Sin conexión se puede jugar con todo lo descargado.
   - En la arquitectura, el acceso pasa por un puerto (por ejemplo, `WorldRepository`) en `application/` y un adaptador SQLite en `infrastructure/`. El dominio no sabe que existe SQLite ([0004](0004-clean-architecture.md)).
   - El fichero de la base de datos vive en la carpeta de datos del usuario, con la ruta controlada (protección contra path traversal).
2. **Base de datos remota, el repositorio de mundos: PostgreSQL en Docker.**
   - Solo accede a ella el backend FastAPI.
   - **El cliente nunca se conecta a la base de datos ni conoce sus credenciales**, que están solo en el `.env` del servidor. Todo pasa por la API.
3. **Ciclo de vida de un mundo:**
   1. Se crea o se genera en local y se guarda en la base de datos local.
   2. El jugador lo **publica**: lo sube por la API, autenticado.
   3. El servidor lo **valida automáticamente** con el esquema y las mismas reglas del dominio que el cliente.
   4. Queda **pendiente de moderación**.
   5. Un **administrador** lo aprueba o lo rechaza.
   6. Si se aprueba, aparece en el **catálogo** del repositorio.
   7. Los jugadores lo **descargan** a su base de datos local, y el cliente **lo vuelve a validar** al recibirlo: tampoco se fía de la red.
4. **Versionado:** cada mundo lleva un `schema_version`, y hay migraciones tanto en la base de datos local como en la remota.
5. **Qué contiene un mundo** (zonas, monstruos, objetos…) es diseño del juego y sigue aplazado ([0008](0008-diseno-del-juego-aplazado.md)). Esta decisión solo fija cómo se guardan y se distribuyen los mundos.

### Seguridad (OWASP)

| Riesgo | Control |
|---|---|
| A05 Injection | Solo consultas parametrizadas, tanto en SQLite como en PostgreSQL. |
| A01 Broken Access Control · API5 Broken Function Level Authorization | Roles de jugador y de administrador. Solo un administrador aprueba o rechaza mundos. |
| API1 BOLA | Un jugador solo puede modificar o retirar sus propios mundos. |
| API4 Unrestricted Resource Consumption | Rate limiting y tamaño máximo al publicar. |
| A08 Software or Data Integrity Failures | Descarga por HTTPS con un hash del servidor para comprobar la integridad, y revalidación en el cliente. |
| A02 Security Misconfiguration | Las credenciales de PostgreSQL, solo en el `.env` del servidor. La base de datos no se expone fuera de la red de Docker. |
| LLM10 Improper Output Handling | El contenido generado con IA pasa por la misma validación y moderación ([0016](0016-byok-en-el-cliente.md)). |

## Alternativas consideradas

| Alternativa | Por qué no |
|---|---|
| Jugar siempre online contra la base de datos remota | Necesita conexión para jugar y carga el servidor con cada partida. |
| Ficheros JSON en local en lugar de SQLite | Sin consultas ni transacciones, y escalan mal con muchos mundos. |
| SQLite también en el servidor | Gestiona peor la concurrencia de muchos usuarios a la vez. |
| Publicar sin moderación, solo con validación automática | Se podría colar contenido inapropiado, sobre todo el generado con IA. |
| Solo mundos oficiales, sin subidas de los jugadores | Mínima superficie de ataque, pero pierde la funcionalidad social y la generación compartida. |
| Que el cliente acceda directamente a la base de datos remota | Expondría las credenciales de la base de datos en el cliente. |

## Consecuencias

- **Positivas:**
  - se puede jugar sin conexión;
  - separación clara entre cliente y servidor;
  - mucho material para la defensa: OWASP API (BOLA, autorización por funciones, consumo de recursos), roles y moderación.
- **Negativas o riesgos:**
  - hay que sincronizar el catálogo con la base de datos local;
  - migraciones en dos bases de datos;
  - un flujo de moderación con endpoints de administrador;
  - una dependencia más en el servidor (el driver de PostgreSQL), que se elegirá en la spec.

## Relacionado

[0004](0004-clean-architecture.md) · [0006](0006-backend-fastapi.md) · [0008](0008-diseno-del-juego-aplazado.md) · [0013](0013-ssdlc.md) · [0015](0015-generacion-con-ia-genkit.md) · [0016](0016-byok-en-el-cliente.md)

La base de datos local llegará con los mundos, después del concepto del juego. La remota llegará con la fase del backend.
