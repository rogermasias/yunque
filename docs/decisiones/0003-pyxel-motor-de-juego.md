# 0003 — Pyxel como motor del juego

| | |
|---|---|
| **Estado** | Aceptada |
| **Fecha** | 2026-12-17 |
| **Tipo** | Tecnología |
| **Fase** | Fase 0 – Cimientos |
| **Decidido por** | Autor (elegido entre las opciones propuestas por la IA) |
| **Usuario** | `rogermasias` |

## Contexto

El juego es pixel art y se hace en Python. Hace falta un framework 2D que facilite el pixel art, que se pueda enseñar fácilmente al tribunal y que no exija ser artista.

## Decisión

Se usa **Pyxel** como motor del cliente del juego.

## Alternativas consideradas

| Alternativa | Por qué no |
|---|---|
| Pygame-ce | Es más flexible y tiene más comunidad, pero exige más código repetitivo y editores externos (Aseprite, Tiled), y su exportación a web (pygbag) es más delicada. |
| Arcade | Es moderno y usa la GPU, pero es más pesado y tiene menos comunidad. |

## Consecuencias

- **Positivas:**
  - pensado para pixel art, con editor integrado de sprites, mapas, sonido y música;
  - API mínima;
  - exportación a navegador: el tribunal podrá jugar desde un enlace.
- **Negativas o riesgos:**
  - paleta limitada (16 colores por defecto) y resolución limitada;
  - su API es global (`pyxel.btn`, `pyxel.blt`…). Por eso queda aislado en la capa `presentation/` (ver [0004](0004-clean-architecture.md)).

## Relacionado

[0002](0002-python-3-12.md) · [0004](0004-clean-architecture.md)
