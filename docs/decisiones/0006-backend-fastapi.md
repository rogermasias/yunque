# 0006 — Parte online con un backend FastAPI (en una fase futura)

| | |
|---|---|
| **Estado** | Aceptada |
| **Fecha** | 2026-12-17 |
| **Tipo** | Alcance |
| **Fase** | Fase 0 – Cimientos |
| **Decidido por** | Autor (elegido entre las opciones propuestas por la IA) |
| **Usuario** | `rogermasias` |

## Contexto

El TFM tiene que demostrar seguridad (OWASP), pero un juego solo para un jugador y sin conexión apenas tiene superficie de ataque, así que la parte de OWASP quedaría muy pobre.

## Decisión

El juego tendrá una parte online con un **backend FastAPI**: cuentas de usuario, ranking y partidas guardadas en la nube. Se construirá en una fase futura; en la Fase 0 solo se reserva su sitio (`server/`).

## Alternativas consideradas

| Alternativa | Por qué no |
|---|---|
| Backend + NPC con IA (LLM) | Añadiría OWASP LLM Top 10, pero aumenta mucho el alcance. Queda como posible ampliación. |
| Juego solo offline | Muestra muy poco de OWASP: solo seguridad local. |

## Consecuencias

- **Positivas:** cubre OWASP API Security Top 10 2023, autenticación con JWT, rate limiting, validación antitrampas en el servidor, Docker, despliegue en la nube y CI/CD.
- **Negativas o riesgos:** más trabajo, y hay que desplegar y mantener un servicio.

## Relacionado

[0004](0004-clean-architecture.md) · [0005](0005-uv-monorepo.md) · [0013](0013-ssdlc.md)
