# 0004 — Clean Architecture en cuatro capas

| | |
|---|---|
| **Estado** | Sustituida en parte por [0026](0026-paquete-core-compartido.md) (la capa `domain` vive en `core/`) |
| **Fecha** | 2026-12-17 |
| **Tipo** | Arquitectura |
| **Fase** | Fase 0 – Cimientos |
| **Decidido por** | Autor (requisito del máster) · Propuesta de la IA (detalle de las capas) |
| **Usuario** | `rogermasias` |

## Contexto

El TFM tiene que demostrar Clean Architecture y SOLID. Los juegos suelen mezclar lógica, dibujo e input en el mismo bucle, y así el código no se puede testear.

## Decisión

El cliente se organiza en cuatro capas, más un composition root:
- `domain/`: reglas puras, sin Pyxel, sin E/S, y con el reloj y la aleatoriedad inyectados;
- `application/`: casos de uso y puertos (`typing.Protocol`);
- `infrastructure/`: adaptadores que implementan los puertos;
- `presentation/`: Pyxel;
- `main.py`: el composition root.

Las dependencias apuntan siempre hacia dentro. La regla se verifica automáticamente con **import-linter**.

## Alternativas consideradas

| Alternativa | Por qué no |
|---|---|
| Arquitectura monolítica típica de un juego (todo en el bucle) | Es rápida al principio, pero no se puede testear y no demuestra el temario. |
| ECS (Entity Component System) | Es potente para juegos en tiempo real, pero excesivo para un RPG por turnos y más difícil de justificar con el temario. |

## Consecuencias

- **Positivas:**
  - el dominio se testea sin Pyxel;
  - el motor se puede sustituir;
  - el backend podrá reutilizar las reglas del juego para validar partidas (antitrampas);
  - la arquitectura se verifica con un comando.
- **Negativas o riesgos:** más ficheros y más código de conexión que en un juego "rápido".

## Relacionado

[0003](0003-pyxel-motor-de-juego.md) · `CLAUDE.md` (sección "Arquitectura") · skill `revision-arquitectura`
