# 0001 — Llevar un registro vivo de decisiones

| | |
|---|---|
| **Estado** | Aceptada |
| **Fecha** | 2026-12-17 |
| **Tipo** | Proceso |
| **Fase** | Fase 0 – Cimientos |
| **Decidido por** | Autor |
| **Usuario** | `rogermasias` |

## Contexto

El TFM va a ser un proyecto grande, desarrollado durante meses con ayuda de la IA. El máster insiste en documentar el porqué de las decisiones (ADR, módulo de Calidad: Documentación con IA). Sin un registro, las decisiones se pierden en las conversaciones y la IA puede contradecirlas en sesiones posteriores.

## Decisión

Las decisiones importantes del proyecto se registran en `docs/decisiones/`, en formato ADR y con un índice. Es un registro vivo:
- se actualiza en la misma sesión en que se toma cada decisión, con la skill `/decision`;
- `CLAUDE.md` obliga a consultarlo y a mantenerlo.

## Alternativas consideradas

| Alternativa | Por qué no |
|---|---|
| No registrar las decisiones | Se pierden, y la memoria del TFM no puede justificarlas. |
| Anotarlas solo en `CLAUDE.md` | Lo haría crecer sin control y mezclaría reglas con historia. |
| ADRs solo de arquitectura (`docs/adr/`) | Se queda corto: el autor quiere registrar todas las decisiones importantes, también las de alcance y proceso. |

## Consecuencias

- **Positivas:**
  - trazabilidad completa del porqué;
  - material directo para la memoria y la defensa;
  - la IA tiene contexto estable entre sesiones.
- **Negativas o riesgos:** exige disciplina para registrar cada decisión. Se mitiga con la skill `/decision` y la regla de `CLAUDE.md`.

## Relacionado

`CLAUDE.md` (sección "Registro de decisiones") · skill `decision`.
