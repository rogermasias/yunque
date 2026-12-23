# 0022 — OpenAPI como contrato y documentación de la API REST

| | |
|---|---|
| **Estado** | Aceptada |
| **Fecha** | 2026-12-23 |
| **Tipo** | Arquitectura (con controles de seguridad) |
| **Fase** | Fase 0 – Cimientos (se planifica aquí; se implementa en la fase del backend) |
| **Decidido por** | Autor: añadir OpenAPI para definir y documentar la API. Eligió, entre las opciones propuestas por la IA, el borrador en la spec y después la generación desde el código, Swagger solo en desarrollo con documentación estática pública, y no añadir oasdiff ni Schemathesis |
| **Usuario** | `rogermasias` |

## Contexto

La [0019](0019-api-rest-publica.md) define una API REST pública (FastAPI, `/api/v1`) abierta a otras aplicaciones. En su punto 6 ya fija tres cosas:
- la especificación OpenAPI que genera FastAPI se versiona en el repositorio;
- el CI comprueba que coincide con las rutas reales;
- la documentación interactiva (Swagger) solo se sirve en desarrollo.

Falta decidir **cómo se trabaja con ese contrato**: cuándo se escribe, cuál es la fuente de verdad, cómo se documenta para terceros y cómo se comprueba.

Qué dice el máster:
- **08.Calidad, "Documentación con IA"** (`02.APIs-y-componentes.pdf`): OpenAPI y Swagger como fuente única de verdad. La mejor práctica es **generar la spec desde el código**, para que nunca se desincronice. Hay que documentar el endpoint, la autenticación, los esquemas de petición y respuesta, los errores, ejemplos y los límites.
- **11.05, "Proyecto backend API con OpenAPI"**: el diseño va primero. Hay un documento de diseño y un `openapi.yaml` escrito a mano como contrato, antes del código.
- **10.03, OWASP API Security Top 10 2023**: API9 pide un inventario documentado con OpenAPI.
- **10.06, "Seguridad en el uso de APIs"**: la IA puede revisar los contratos OpenAPI para encontrar riesgos ocultos.

FastAPI genera OpenAPI 3.1 a partir de las rutas y de los modelos Pydantic, y sirve Swagger UI (`/docs`), ReDoc (`/redoc`) y `/openapi.json` sin dependencias nuevas. Los tres se pueden desactivar.

## Decisión

1. **Primero, un borrador del contrato en la spec** (diseño primero, como en 11.05).
   - El `design.md` de cada funcionalidad del backend tiene una sección "Contrato de la API (OpenAPI)" con:
     - los endpoints y sus métodos;
     - los esquemas de petición y respuesta;
     - los errores;
     - la autenticación y los ámbitos;
     - la paginación y los límites;
     - ejemplos.
   - El autor lo aprueba con el resto del `design.md`.
   - Antes de aprobarlo, la IA lo revisa en busca de riesgos de API1, API3, API4 y API5 (como en 10.06).
2. **Después, la fuente de verdad es el código** (como en 08.Calidad).
   - FastAPI genera la spec a partir de las rutas y de los modelos Pydantic.
   - La spec completa se exporta a `server/openapi.json` y se versiona.
   - Un **test de pytest** compara la spec generada con la del repositorio y falla si no coinciden. Es un test de integración más de la [0020](0020-tdd-con-ia.md): se ejecuta en el pre-push y en el CI, y no necesita dependencias nuevas.
   - Para cambiar el contrato, se regenera el fichero, y el cambio aparece en el diff del commit para que lo revise el autor.
   - Cuando existe el código, la sección del `design.md` se queda con las decisiones de diseño del contrato y enlaza a `server/openapi.json`. Así no hay dos copias que mantener.
3. **Cambios que rompen la API.**
   - Los detecta la revisión humana del diff de `server/openapi.json`, sin herramientas nuevas.
   - Un cambio que rompe la API (quitar un campo, hacer obligatorio un parámetro, cambiar un tipo) no entra en `/api/v1`: va a una versión nueva, y la anterior tiene fecha de retirada ([0019](0019-api-rest-publica.md)).
   - Los endpoints que se van a retirar se marcan como `deprecated` en el contrato.
4. **Documentación.**
   - **En desarrollo:** Swagger UI y ReDoc, servidos por FastAPI.
   - **Fuera de desarrollo:** `/docs`, `/redoc` y `/openapi.json` están desactivados. Un test lo comprueba.
   - **Para terceros:** una página estática de ReDoc, de solo lectura y sin "Try it out", generada a partir de la **spec pública**. Cómo se genera y dónde se publica se decide en la fase del backend.
   - La **spec pública** no incluye los endpoints de administración. La **spec completa**, con ellos, sigue en el repositorio como inventario (API9).
   - Ocultar los endpoints de administración **no es un control de seguridad**: siguen protegidos por la autorización (API5).

### Seguridad (OWASP API Security Top 10 2023)

Complementa la tabla de la [0019](0019-api-rest-publica.md):

| Riesgo | Control |
|---|---|
| API3 Broken Object Property Level Authorization (BOPLA) | Cada endpoint tiene sus esquemas de entrada y de salida explícitos en el contrato, y los campos desconocidos se rechazan. La IA revisa el borrador para que no se exponga ningún campo interno ni se acepte del cliente ningún campo del servidor. |
| API4 Unrestricted Resource Consumption | La paginación, los tamaños máximos y los límites constan en el contrato, y Pydantic los aplica. |
| API5 Broken Function Level Authorization (BFLA) | La documentación pública no incluye la administración, pero eso no protege nada: la autorización sigue siendo la de la 0019, con sus tests de la matriz rol × endpoint × método. |
| API8 Security Misconfiguration | `/docs`, `/redoc` y `/openapi.json` solo existen en desarrollo, y un test lo comprueba. La documentación pública es estática y no permite hacer peticiones. |
| API9 Improper Inventory Management | La spec completa, también con la administración, se versiona en el repositorio, y un test comprueba en el CI que coincide con el código. Los endpoints que se van a retirar están marcados como `deprecated`. |

## Alternativas consideradas

| Alternativa | Por qué no |
|---|---|
| Solo un `openapi.yaml` escrito a mano, como en 11.05 | Habría dos fuentes de verdad, el fichero y el código, y acabarían desincronizándose. El máster (08.Calidad) recomienda generar la spec desde el código. Del 11.05 se toma el borrador en el diseño. |
| Solo generar la spec desde el código, sin borrador | El contrato no se revisaría antes de programar, y se saltaría el paso de diseño del SDD ([0012](0012-sdd-spec-anchored.md)). |
| Swagger UI público en producción | Más superficie expuesta, y "Try it out" lanza peticiones reales contra producción. La 0019 ya lo limita a desarrollo. |
| oasdiff, para detectar los cambios que rompen la API | No está en el material del máster y solo aporta algo cuando hay terceros usando la API. El test de pytest y la revisión del diff ya hacen visible cualquier cambio. Además, su soporte de OpenAPI 3.1 está en beta. Si hiciera falta, se decidiría al abrir la fase del backend, con una decisión nueva. |
| Schemathesis, para generar peticiones automáticas desde la spec | No está en el material del máster y sería una dependencia nueva. Lo esencial ya lo cubren los tests TDD de cada criterio ([0020](0020-tdd-con-ia.md)) y los tests de autorización de la 0019. Su soporte de OpenAPI 3.1 parece estable desde la versión 4, así que se podría reconsiderar en la fase del backend, con una decisión nueva. |
| Generar SDK para terceros a partir de la spec | Fuera del alcance del TFM. Los terceros pueden generarlos ellos mismos a partir de la documentación pública. |

## Consecuencias

- **Positivas:**
  - una sola fuente de verdad: la documentación nunca se desincroniza del código;
  - el contrato se diseña y se revisa antes de programar, dentro del SDD;
  - inventario completo y comprobado, para API9;
  - sin dependencias nuevas: FastAPI ya incluye OpenAPI, Swagger UI y ReDoc;
  - alineado con el máster (08.Calidad, 10.03, 10.06 y 11.05).
- **Negativas o riesgos:**
  - durante la implementación, el borrador y el código pueden diferir. Se resuelve porque, cuando existe el código, la referencia es la spec generada;
  - los cambios que rompen la API dependen de la revisión humana del diff, y se podría escapar alguno. Se mitiga con diffs pequeños y con la regla de la versión nueva;
  - falta elegir cómo se genera y se publica la página estática de ReDoc. Se decide en la fase del backend.

## Relacionado

[0012](0012-sdd-spec-anchored.md) · [0013](0013-ssdlc.md) · [0019](0019-api-rest-publica.md) · [0020](0020-tdd-con-ia.md)

Material del máster:
- `../08.Calidad/06.Documentación con IA/02.APIs-y-componentes.pdf`;
- `../11.Desarrollo potenciado por IA/05.Proyecto backend API con OpenAPI, Express y PostgreSQL/01.invoices-api.zip` (`docs/0001-api-design.md` y `openapi.yaml`);
- `../10.Seguridad/03.Owasp Top 10 API Security (2023)/` (API9);
- `../10.Seguridad/06.Prácticas de codificación segura/03.Seguridad-en-el-uso-de-APIs.pdf`.

Fuentes sobre las herramientas descartadas (consultadas el 2026-12-23):
- [oasdiff](https://github.com/TuFin/oasdiff): el soporte de OpenAPI 3.1 consta como beta;
- [guía de migración de Schemathesis a la versión 4](https://schemathesis.readthedocs.io/en/latest/migration/): se quita la opción `--experimental` y se estabilizan esas funciones.

Se implementa con la fase del backend.
