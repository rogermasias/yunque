# 0019 — API REST pública en el servidor, con OWASP API Security Top 10 2023

| | |
|---|---|
| **Estado** | Aceptada |
| **Fecha** | 2026-12-23 |
| **Tipo** | Arquitectura (con controles de seguridad) |
| **Fase** | Fase 0 – Cimientos (se planifica aquí; se implementa en la fase del backend) |
| **Decidido por** | Autor: la idea, abrirla a otras aplicaciones, que todo exija cuenta y que el juego tenga un método de conexión propio y fácil de cambiar · la autenticación de terceros, elegida por el autor entre las opciones propuestas por la IA |
| **Usuario** | `rogermasias` |

## Contexto

El proyecto tiene dos partes:
- **el cliente**, donde está el juego, que funciona totalmente sin conexión ([0017](0017-dos-bases-de-datos.md));
- **el servidor**, donde está el repositorio de datos: cuentas, mundos, ranking y partidas en la nube ([0006](0006-backend-fastapi.md), [0017](0017-dos-bases-de-datos.md)).

La 0017 ya dice que el cliente nunca accede a la base de datos remota y que todo pasa por la API, pero no define cómo es esa API.

El autor quiere:
- una **API de tipo REST** en el servidor;
- que el cliente **se conecte y se desconecte**: se conecta para descargar los mundos disponibles y otros datos, pero nunca juega conectado en remoto;
- que **otras aplicaciones** también puedan conectarse a la API;
- que la API siga el estándar **OWASP API Security Top 10 2023**, como lo enseña el máster (módulo 10.03).

## Decisión

1. **Una única API REST en el servidor (FastAPI).**
   - Es la única puerta de entrada al servidor y al repositorio de mundos.
   - Usa JSON, no guarda estado entre peticiones y está versionada en la ruta (`/api/v1/…`).
2. **El cliente se conecta y se desconecta (offline-first).**
   - El juego nunca depende del servidor para jugar.
   - Solo se conecta cuando el jugador lo pide (descargar mundos, publicar, sincronizar), con peticiones sueltas y sin conexiones permanentes: ni WebSockets ni sondeo periódico.
   - Lo descargado se guarda en la base de datos local SQLite y se vuelve a validar ([0017](0017-dos-bases-de-datos.md)).
3. **Abierta a otras aplicaciones, con las mismas reglas.**
   - Nuestro juego y las aplicaciones de terceros usan los mismos endpoints y la misma autorización.
   - No hay endpoints privados para el juego: el servidor no puede distinguir de forma fiable nuestro cliente de otro, así que la seguridad nunca depende de quién llama (el cliente nunca es de confianza).
4. **Todo exige cuenta**, también consultar el catálogo y descargar mundos. Así, los límites y las cuotas son por usuario.
5. **Autenticación: dos métodos de conexión y una sola identidad.**
   - **Aplicaciones de terceros: tokens personales.**
     - El usuario los crea desde su cuenta, con ámbitos (*scopes*): por ejemplo, leer el catálogo, descargar o publicar.
     - Caducan y se pueden revocar. La aplicación nunca ve la contraseña del usuario.
     - Nunca pueden llevar ámbitos de administración.
     - El servidor los guarda con hash, como las contraseñas, y solo los muestra una vez, al crearlos.
   - **Nuestro juego: un método de conexión propio, distinto del de los terceros.**
     - Se basa en tokens de acceso de vida corta (JWT) con renovación rotada.
     - **El método concreto queda abierto** y se decidirá en la spec de la fase del backend, como punto de duda. Candidatos:
       - OAuth 2.0 Authorization Code con PKCE a través del navegador del sistema (RFC 8252), que es la recomendación para aplicaciones nativas;
       - Device Authorization Grant (RFC 8628);
       - un inicio de sesión propio con usuario y contraseña. Es lo más sencillo, pero la práctica actual de seguridad de OAuth (RFC 9700, 2025) desaconseja el flujo de contraseña, y el borrador de OAuth 2.1 lo elimina.
     - Las contraseñas solo existen en el servidor, con un hash robusto (argon2 o bcrypt).
   - **Fácil de cambiar si los estándares lo requieren** (petición del autor). Los dos lados aíslan la autenticación detrás de una abstracción:
     - **Servidor:** cada método de conexión es un componente intercambiable (una dependencia o estrategia de FastAPI) que solo produce una **identidad común**: usuario, roles y ámbitos. La autorización trabaja solo con esa identidad, sin saber cómo se obtuvo. Añadir o cambiar un método no toca los endpoints ni las reglas de autorización.
     - **Cliente:** un puerto en `application/` (por ejemplo, `ServerSession`) con su adaptador en `infrastructure/` ([0004](0004-clean-architecture.md)). Cambiar de método es cambiar el adaptador que se conecta en `main.py`.
     - Los tokens del jugador se guardan en el almacén de credenciales del sistema operativo, como la clave BYOK ([0016](0016-byok-en-el-cliente.md)), nunca en ficheros ni en logs.
6. **Contrato e inventario de la API.**
   - La especificación OpenAPI que genera FastAPI se guarda y se versiona en el repositorio.
   - El CI comprueba que las rutas reales coinciden con ella.
   - Las versiones antiguas tienen fecha de retirada.
   - Hay documentación para los desarrolladores de terceros. La documentación interactiva (Swagger) solo se sirve en desarrollo.
7. **Recursos, de forma orientativa** (el detalle va en la spec):
   - cuentas y sesión;
   - tokens personales;
   - catálogo y descarga de mundos;
   - publicación y gestión de los mundos propios;
   - moderación, solo para administradores y con un prefijo separado;
   - lo que ya prevé la 0006: ranking y partidas en la nube.

   Qué contiene un mundo sigue siendo diseño del juego, aplazado ([0008](0008-diseno-del-juego-aplazado.md)).
8. **Norma de seguridad:**
   - cada endpoint cumple OWASP API Security Top 10 2023 (módulo 10.03 del máster), además de OWASP Top 10 2025;
   - antes de dar un endpoint por terminado, se pasa el checklist por endpoint de la skill `owasp-api-security` del máster.

### Seguridad (OWASP API Security Top 10 2023)

| Riesgo | Control |
|---|---|
| API1 Broken Object Level Authorization (BOLA) | El dueño de un objeto se toma siempre de la identidad del token, nunca de un ID que envíe el cliente. Las consultas se filtran por dueño, con una política centralizada. Hay tests del tipo "el usuario A contra los objetos del usuario B", para cada endpoint con ID y cada método. |
| API2 Broken Authentication | Librerías estándar, sin autenticación hecha a mano. El servidor fija el algoritmo de los tokens y comprueba firma, emisor, audiencia y caducidad. Tokens de acceso cortos, renovación rotada con detección de reutilización, y revocación. Límite de intentos en el inicio de sesión, con el mismo error para un usuario que no existe y para una contraseña incorrecta. Tokens personales con hash, caducidad y revocación. |
| API3 Broken Object Property Level Authorization (BOPLA) | Esquemas Pydantic explícitos de entrada y de salida para cada endpoint; nunca se devuelve la entidad interna. Se rechazan los campos desconocidos. Los campos del servidor (dueño, estado de moderación, rol, fechas) nunca se aceptan del cliente. |
| API4 Unrestricted Resource Consumption | Rate limiting y cuotas por usuario y por token. Paginación obligatoria, con un tamaño máximo. Tamaño máximo del cuerpo de la petición y de cada mundo. Timeouts. |
| API5 Broken Function Level Authorization (BFLA) | Se deniega por defecto. La autorización es declarativa y centralizada, por rol y por ámbito. La administración va en un prefijo separado, y los tokens personales nunca llevan ámbitos de administración. Hay tests de la matriz rol × endpoint × método. |
| API6 Unrestricted Access to Sensitive Business Flows | Los flujos sensibles son el registro, la publicación de mundos y las descargas masivas. Tienen límites por usuario y por periodo. La publicación pasa por la moderación ([0017](0017-dos-bases-de-datos.md)). |
| API7 Server-Side Request Forgery (SSRF) | El servidor no descarga URLs que le envíe el cliente: los mundos se suben como contenido, nunca como enlace. Si algún día hiciera falta, sería con una lista blanca de destinos. |
| API8 Security Misconfiguration | Solo HTTPS. CORS con lista blanca de orígenes, o desactivado si no hay clientes web. Solo se aceptan los métodos y tipos de contenido esperados. Cabeceras de seguridad. Errores sin trazas ni versiones, y el modo debug apagado fuera de desarrollo. Los secretos, en el `.env` del servidor. |
| API9 Improper Inventory Management | OpenAPI versionado en el repositorio y comprobado en el CI. Versión en la ruta (`/api/v1`) y retirada de las versiones antiguas. Ningún endpoint de prueba en producción. |
| API10 Unsafe Consumption of APIs | De momento, el servidor no consume APIs de terceros: la IA va en el cliente ([0016](0016-byok-en-el-cliente.md)). En sentido contrario, el cliente trata las respuestas de nuestra API como no fiables y las vuelve a validar ([0017](0017-dos-bases-de-datos.md)). |

## Alternativas consideradas

| Alternativa | Por qué no |
|---|---|
| API solo para nuestro juego | El autor quiere que otras aplicaciones puedan conectarse. Además, una API "privada" no se protege por ocultación (API5 y API9). |
| Endpoints exclusivos para nuestro juego | El servidor no puede verificar de forma fiable qué cliente llama. Las reglas deben ser las mismas para todos. |
| Catálogo y descarga públicos, sin cuenta | Menos fricción para jugar, pero el autor prefiere que todo exija cuenta, para controlar mejor el consumo y los flujos (API4 y API6). |
| Solo JWT con usuario y contraseña para todos | Las aplicaciones de terceros verían la contraseña del usuario. |
| OAuth2 completo, con un servidor de autorización para terceros | Es el estándar, pero tiene demasiado alcance para el TFM. Gracias a la abstracción, se puede añadir más adelante como otro método de conexión. |
| GraphQL o gRPC | El autor pidió REST, que es lo que cubre el temario (FastAPI y OWASP API). GraphQL añade el riesgo de consultas costosas (API4). |
| Conexión permanente con el servidor (WebSockets) | Contradice el offline-first y el modelo de conectar y desconectar. |

## Consecuencias

- **Positivas:**
  - es el núcleo OWASP del TFM: los diez riesgos de OWASP API Security Top 10 2023 tienen superficie real y controles concretos;
  - la abstracción de la autenticación es un buen ejemplo de Clean Architecture y del principio abierto/cerrado para la defensa: se cambia el método sin tocar el resto;
  - otras aplicaciones pueden construir herramientas sobre los mundos, como editores o webs de catálogo.
- **Negativas o riesgos:**
  - más superficie expuesta;
  - hay que gestionar los tokens personales: creación, ámbitos, caducidad y revocación;
  - documentación y versionado pensados para terceros;
  - el método de conexión del juego queda pendiente. El riesgo es bajo, porque está aislado detrás de la abstracción.

## Relacionado

[0004](0004-clean-architecture.md) · [0006](0006-backend-fastapi.md) · [0008](0008-diseno-del-juego-aplazado.md) · [0013](0013-ssdlc.md) · [0016](0016-byok-en-el-cliente.md) · [0017](0017-dos-bases-de-datos.md)

Material del máster: `../10.Seguridad/03.Owasp Top 10 API Security (2023)/` (apuntes y skill `owasp-api-security`).

Fuentes sobre los estándares de OAuth (consultadas el 2026-12-23):
- [RFC 9700, Best Current Practice for OAuth 2.0 Security](https://www.rfc-editor.org/rfc/rfc9700.html) (enero de 2025), sección 2.4: el flujo de contraseña (*resource owner password credentials*);
- [OAuth 2.1, borrador del IETF](https://datatracker.ietf.org/doc/draft-ietf-oauth-v2-1/): sigue siendo un borrador; elimina el flujo de contraseña y exige PKCE.

Se implementa con la fase del backend.
