# 0012 — SDD spec-anchored en el formato del máster (estilo Kiro, EARS)

| | |
|---|---|
| **Estado** | Aceptada |
| **Fecha** | 2026-12-17 |
| **Tipo** | Proceso |
| **Fase** | Fase 0 – Cimientos |
| **Decidido por** | Autor (elegido entre las opciones propuestas por la IA) |
| **Usuario** | `rogermasias` |

## Contexto

Spec-Driven Development (SDD) es la metodología del módulo de Ingeniería de Software del máster. Da más control y reproducibilidad al desarrollo con IA que el "vibe coding". Los apuntes distinguen tres enfoques:
- *spec-first*;
- *spec-anchored*;
- *spec-as-source*.

Como herramienta, mencionan Kiro. El ejemplo del máster (QuickReserve) usa un `requirements.md` con actores, glosario, puntos de duda y criterios de aceptación en formato EARS.

## Decisión

Se adopta **SDD spec-anchored**, con el formato del máster:
- Cada funcionalidad tiene su carpeta `specs/<funcionalidad>/` con tres ficheros, que se escriben en este orden y con la aprobación del autor en cada paso:
  - `requirements.md`: actores, glosario, puntos de duda y requisitos con historia de usuario y criterios **EARS** ("CUANDO…, EL Sistema DEBERÁ…", "SI…, EL Sistema DEBERÁ…");
  - `design.md`: capas, puertos, flujo, plan de tests y seguridad (ver [0013](0013-ssdlc.md));
  - `tasks.md`: checklist de implementación con TDD.
- La spec acompaña al código toda su vida: si cambia el comportamiento, **primero se actualiza la spec**.
- Referencias para la trazabilidad: `<funcionalidad> R<n>.<m>` (requisito n, criterio m), citadas en los tests y en los commits.
- Herramientas: la skill `/spec` crea las specs y `/implementar` las ejecuta.

## Alternativas consideradas

| Alternativa | Por qué no |
|---|---|
| *Spec-first* | La spec se abandona tras generar el código. Es demasiado cascada para un proyecto largo que irá evolucionando. |
| *Spec-as-source* (el código se genera desde la spec, como en tessl) | Es demasiado experimental para defenderlo en un TFM, y se pierde el control sobre el código. |
| Formato anterior: un fichero por requisito con Dado/Cuando/Entonces | Es más granular, pero no coincide con lo que enseña el máster. |

## Consecuencias

- **Positivas:**
  - el tribunal reconoce la metodología del máster;
  - trazabilidad completa spec → test → commit;
  - la sección de puntos de duda obliga a preguntar en lugar de inventar.
- **Negativas o riesgos:** exceso de documentación, que es el riesgo que señala el propio máster. Se mitiga ajustando el tamaño de la spec al de la funcionalidad: un cambio pequeño es una línea en un `tasks.md` existente.

## Relacionado

[0011](0011-flujo-de-trabajo.md) · [0013](0013-ssdlc.md) · skills `spec` e `implementar` · `CLAUDE.md` (procedimiento, paso 3)
