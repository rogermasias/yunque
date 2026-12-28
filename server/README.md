# server — El webservice (fase futura)

El backend del juego, con FastAPI (decisión 0006). Su paquete se llamará `yunque_server` (decisión 0028). Contiene la API REST pública y el repositorio de mundos en PostgreSQL. Usa las reglas del juego de `core/` para validarlo todo en el servidor (decisión 0026).

**Estado:** solo existe esta carpeta. Se implementa en una fase futura, cuando el autor la abra; hasta entonces no se adelanta trabajo.

## Lo que ya está decidido

- **API REST pública y versionada** (`/api/v1`): es la única puerta de entrada al servidor, está abierta a otras aplicaciones con las mismas reglas y todo exige cuenta (decisión 0019).
- **Contrato OpenAPI** generado desde el código y versionado en `server/openapi.json`, con un test que comprueba que coincide (decisión 0022).
- **PostgreSQL**, solo accesible desde el backend, como repositorio de mundos autorizados, con validación automática y moderación (decisión 0017).
- **Alojamiento:** Railway, con la API y PostgreSQL en la misma red privada, y un VPS en la UE como plan B (decisión 0023). La imagen Docker lleva `core` y `server`, sin Pyxel (decisión 0026).
- **Seguridad:** OWASP API Security Top 10 2023.

## Reglas

- No importa nada de `game/` ni instala Pyxel.
- La autorización se decide en el servidor, solo con la identidad del usuario.
- El cliente nunca es de confianza: todo lo que llega se vuelve a validar con las reglas de `core/`.
