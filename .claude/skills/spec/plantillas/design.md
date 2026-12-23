# Diseño — <Funcionalidad>

Requisitos: [requirements.md](requirements.md) · **Estado:** Borrador · Aprobado · **Aprobado por:** `<usuario de Git>` (AAAA-MM-DD)

## Resumen técnico

<Qué se va a construir, en dos o tres frases.>

## Diseño por capas

| Capa | Elementos nuevos o modificados |
|---|---|
| domain | entidades, value objects, reglas |
| application | casos de uso, puertos (`Protocol`) |
| infrastructure | adaptadores |
| presentation | escenas, input, render |

## Flujo

<Secuencia principal. Puede ser un diagrama Mermaid.>

## Contrato de la API (OpenAPI, decisión 0022)

<Solo si la funcionalidad toca la API del servidor; si no, borra esta sección.>

Borrador del contrato, que se aprueba con este diseño. Cuando exista el código, la fuente de verdad será `server/openapi.json`, y aquí solo quedarán las decisiones de diseño del contrato con un enlace a ese fichero.

| Método y ruta | Ámbito o rol | Petición | Respuesta | Errores | Límites |
|---|---|---|---|---|---|
| `GET /api/v1/…` | … | esquema | esquema | 401, 403, 404… | paginación, tamaño máximo |

Antes de aprobarlo, la IA lo revisa en busca de riesgos de API1, API3, API4 y API5.

## Seguridad (SSDLC)

| Activo | Amenaza (categoría OWASP) | Control | Criterio o test |
|---|---|---|---|
| … | … | … | R…  |

**Riesgos aceptados:** <ninguno, o cuáles y por qué (registrarlos con /decision)>

## Plan de tests (TDD, decisión 0020)

Al menos un test por criterio. Tipos: unitario (`domain`/`application`, con *fakes* de los puertos) · integración (`infrastructure`) · E2E (solo para flujos críticos) · seguridad (tests negativos).

| Criterio | Test | Tipo | Doble de prueba |
|---|---|---|---|
| R1.1 | `test_…` | unitario | fake de `<Puerto>` |

## Decisiones de diseño

- …
