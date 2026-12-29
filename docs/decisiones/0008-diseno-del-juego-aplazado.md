# 0008 — Diseño del juego (RPG por turnos) aplazado a su propia fase

| | |
|---|---|
| **Estado** | Sustituida en parte por 0033 (qué construye la Fase 0: el esqueleto andante pasa a ser la pantalla de carga y el movimiento por la cuadrícula) |
| **Fecha** | 2026-12-17 |
| **Tipo** | Alcance |
| **Fase** | Fase 0 – Cimientos |
| **Decidido por** | Autor |
| **Usuario** | `rogermasias` |

## Contexto

El autor tiene claro el género, un **RPG por turnos**, pero quiere pensar con calma el resto del diseño: historia, combate, personajes y progresión.

## Decisión

- El diseño del juego se hará en **su propia fase**, cuando el autor lo decida.
- Hasta entonces, la IA no adelanta ni propone diseño de juego.
- En la Fase 0 solo se construye un esqueleto andante genérico: un sprite que se mueve por una cuadrícula.

## Alternativas consideradas

| Alternativa | Por qué no |
|---|---|
| Diseñar el juego ya, en la Fase 0 | El autor quiere pensarlo bien antes; una base técnica sólida no depende del diseño. |

## Consecuencias

- **Positivas:** la base técnica se construye sin condicionar el diseño. Un RPG por turnos encaja muy bien con un dominio puro y testeable.
- **Negativas o riesgos:** algunas decisiones técnicas tendrán que revisarse cuando exista el diseño.

## Relacionado

[0004](0004-clean-architecture.md) · [0007](0007-plan-por-fases-abiertas.md)
