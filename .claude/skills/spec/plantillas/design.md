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
