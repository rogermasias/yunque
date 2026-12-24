# 0023 — Alojamiento del servidor: API REST y PostgreSQL juntos en Railway, con un VPS como plan B

| | |
|---|---|
| **Estado** | Aceptada |
| **Fecha** | 2026-12-24 |
| **Tipo** | Tecnología (con controles de seguridad) |
| **Fase** | Fase 0 – Cimientos (se planifica aquí; se implementa en la fase de despliegue) |
| **Decidido por** | Autor: alojar juntos la API y PostgreSQL, con el coste mínimo y lo más real posible. Eligió Railway, con un VPS como plan B, entre las opciones propuestas por la IA |
| **Usuario** | `rogermasias` |

## Contexto

Ya está decidido qué tendrá el servidor:
- una API REST con FastAPI, única puerta de entrada ([0019](0019-api-rest-publica.md));
- un repositorio de mundos en PostgreSQL, en un contenedor y accesible solo desde la API ([0017](0017-dos-bases-de-datos.md)).

Falta decidir **dónde se aloja**.

El autor propuso primero Supabase para PostgreSQL. Era viable usándolo solo como PostgreSQL alojado, pero tenía dos inconvenientes:
- la API necesitaría otro proveedor;
- la base de datos quedaría accesible por Internet.

Por eso, el autor pidió pensar el alojamiento de las dos piezas juntas, con dos condiciones:
- **coste mínimo**, porque es un TFM y no hay presupuesto para el despliegue;
- **lo más real posible**: un despliegue como el de un producto de verdad, no una demo improvisada.

## Decisión

1. **La API y PostgreSQL, juntos:** el mismo proveedor y la misma red privada.
   - La base de datos no tiene acceso público: solo se conecta la API. Así se mantiene el control de la 0017.
2. **Proveedor preferente: Railway.**
   - Un proyecto con dos servicios: la API, construida a partir de su `Dockerfile`, y PostgreSQL, en un contenedor con su volumen de datos.
   - Plan Free (0 $ con 5 $ de crédito al mes) o Hobby (5 $ al mes con 5 $ de uso incluidos), según el consumo real. Una API pequeña y PostgreSQL rondan los 4 o 5 $ de uso al mes.
3. **Plan B: un VPS en la UE con Docker Compose**, que ejecuta la API, PostgreSQL y un proxy HTTPS. Cuesta unos 5 a 7 € al mes. Se usa si Railway sube de precio o cambia sus condiciones, o si hace falta más control.
4. **Portabilidad.**
   - La API se empaqueta como imagen Docker y la configuración va en variables de entorno. Cambiar de proveedor no toca el código.
   - En local y en el CI se usa `docker compose` con PostgreSQL. El CI no depende de Railway.
5. **Coste mínimo.**
   - Se despliega solo cuando haya algo que enseñar: al final de la fase del backend, para la demo y para la defensa. El resto del tiempo, todo funciona en local, sin coste.
   - Se configuran un límite de gasto y alertas en el proveedor.
   - El precio y la región se confirman al abrir la fase de despliegue, porque las condiciones de estos servicios cambian a menudo.
6. **Lo más real posible:**
   - HTTPS, con el subdominio del proveedor o con un dominio propio (opcional, unos 10 € al año);
   - despliegue automático desde GitHub Actions al integrar en `main`, después del quality gate;
   - copias de seguridad programadas de PostgreSQL, comprobando que se pueden restaurar. Si el plan no las incluye, un `pg_dump` programado;
   - monitorización con Sentry, en su plan gratuito;
   - región en la UE, porque hay cuentas de usuario, es decir, datos personales;
   - servicio siempre encendido durante la demo.

### Seguridad (OWASP)

| Riesgo | Control |
|---|---|
| A02 Security Misconfiguration · API8 Security Misconfiguration | La base de datos no tiene acceso público: si la plantilla del proveedor trae un acceso externo, se desactiva. Solo HTTPS. El modo debug está apagado, y `/docs`, `/redoc` y `/openapi.json` solo existen en desarrollo ([0022](0022-openapi-contrato-y-documentacion.md)). |
| A02 Security Misconfiguration (secretos) | Las credenciales y claves van en las variables del servicio del proveedor, y las del CI en los secretos de GitHub. Nunca en el repositorio ni dentro de la imagen Docker. |
| A03 Software Supply Chain Failures | Imagen base oficial con la versión fijada, dependencias de `uv.lock` y `pip-audit` en el CI antes de desplegar. |
| A09 Security Logging & Alerting Failures | Logs del proveedor y Sentry, sin datos sensibles. Alertas de gasto. |
| API4 Unrestricted Resource Consumption | Además del rate limiting de la 0019, el límite de gasto del proveedor es el último freno ante un consumo descontrolado. |
| Integridad y disponibilidad de los datos | Copias de seguridad programadas y restauración probada antes de la demo. |

## Alternativas consideradas

| Alternativa | Por qué no |
|---|---|
| Supabase (u otro PostgreSQL alojado) con la API en otro proveedor | Dos proveedores y la base de datos accesible por Internet. El plan gratuito pausa el proyecto tras una semana sin actividad, y habría que desactivar su API de datos para que nadie se salte nuestra API. |
| Plan gratuito de Render | El servicio web se duerme tras 15 minutos sin tráfico, y PostgreSQL gratuito caduca a los 30 días. |
| Oracle Cloud Always Free | Cuesta 0 €, pero en 2026 redujo sus límites sin avisar, recupera las máquinas que considera inactivas y pide tarjeta. Demasiado arriesgado para la demo. |
| VPS como opción principal | Coste fijo bajo y control total, pero el mantenimiento y la seguridad del servidor recaen en el autor. Queda como plan B. |
| Una nube grande (por ejemplo, Cloud Run y Cloud SQL) | Más compleja, y la base de datos gestionada se paga desde el primer día. |
| Desplegar desde el principio | Se pagaría durante meses sin nada que enseñar. |

## Consecuencias

- **Positivas:**
  - coste de 0 a 5 $ al mes, y solo durante los meses de demo y defensa;
  - poco mantenimiento: el proveedor gestiona el servidor, HTTPS y los despliegues;
  - despliegue realista: HTTPS, despliegue automático, red privada, copias de seguridad y monitorización;
  - portable: la imagen Docker funciona igual en Railway, en un VPS o en local;
  - se mantienen los controles de la 0017: PostgreSQL en un contenedor, sin acceso público.
- **Negativas o riesgos:**
  - se depende de las condiciones de un proveedor, que cambian a menudo (Railway cambió su plan gratuito en diciembre de 2026). Se mitiga con la portabilidad y el plan B;
  - el plan Free limita cada servicio a 0,5 GB de memoria;
  - el coste es variable y depende del uso, por eso hace falta el límite de gasto;
  - puede que haya que montar las copias de seguridad a mano.

## Relacionado

[0005](0005-uv-monorepo.md) · [0006](0006-backend-fastapi.md) · [0013](0013-ssdlc.md) · [0017](0017-dos-bases-de-datos.md) · [0019](0019-api-rest-publica.md) · [0022](0022-openapi-contrato-y-documentacion.md)

Fuentes sobre precios y condiciones (consultadas el 2026-12-24):
- [planes de Railway](https://docs.railway.com/reference/pricing/plans);
- [plan gratuito de Render](https://render.com/docs/free);
- [pausa de los proyectos gratuitos de Supabase](https://supabase.com/kb/faqs/platform/free-project-pausing);
- [reducción del plan gratuito de Oracle Cloud](https://infoq.com/news/2026/07/oracle-cloud-free-tier-limits/);
- [precios de Hetzner Cloud en 2026](https://www.bitdoze.com/hetzner-cloud-cost-optimized-plans/).

Se implementa en la fase de despliegue.
