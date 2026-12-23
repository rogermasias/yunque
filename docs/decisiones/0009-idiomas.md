# 0009 — Código en inglés, documentación en español

| | |
|---|---|
| **Estado** | Aceptada |
| **Fecha** | 2026-12-17 |
| **Tipo** | Proceso |
| **Fase** | Fase 0 – Cimientos |
| **Decidido por** | Propuesta de la IA · confirmada por el autor (2026-12-17) |
| **Usuario** | `rogermasias` |

## Contexto

El máster y la memoria del TFM son en español, pero el código convive con librerías, documentación técnica y herramientas en inglés.

## Decisión

- **En inglés:** el código, los identificadores, los docstrings y los mensajes de log.
- **En español:** el plan, las specs, las decisiones, la bitácora, la documentación y la descripción de los commits.
- Los textos que ve el jugador se definirán en la fase de diseño del juego.

## Alternativas consideradas

| Alternativa | Por qué no |
|---|---|
| Todo en español | Mezclaría español con APIs en inglés (`def atacar(self) -> None` junto a `pyxel.btn`). |
| Todo en inglés | La memoria y la defensa son en español; el plan y las decisiones deben leerse fácilmente en el tribunal. |

## Consecuencias

- **Positivas:** el código sigue la convención habitual del sector y la documentación es cómoda para el autor y el tribunal.
- **Negativas o riesgos:** en el glosario de las specs habrá que relacionar los términos del dominio en español con su nombre en el código.

## Relacionado

[0012](0012-sdd-spec-anchored.md)
