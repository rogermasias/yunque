# 0015 — Generación de contenido con IA en tiempo real, con Genkit y la IA del propio jugador

| | |
|---|---|
| **Estado** | Aceptada |
| **Fecha** | 2026-12-21 |
| **Tipo** | Alcance |
| **Fase** | Fase 0 – Cimientos (se planifica aquí; se implementa en una fase futura) |
| **Decidido por** | Autor (la idea, Genkit, el jugador en tiempo real y que use su propia IA) · Propuesta de la IA (encaje en la arquitectura y la seguridad) |
| **Usuario** | `rogermasias` |

## Contexto

El autor quiere que el juego genere mundos, monstruos y otros contenidos con IA. Para cada generación, un **prompt base preconfigurado** se combina con la **petición del jugador**. Además quiere:
- no depender de un modelo concreto;
- que el coste no recaiga en el proyecto.

La idea también amplía mucho lo que el TFM cubre del temario:
- IA generativa y prompting (módulo 05);
- modelos locales (módulo 06);
- LLMOps (módulo 09);
- OWASP GenAI LLM Top 10 2026 (módulo 10.04).

La decisión [0006](0006-backend-fastapi.md) dejaba la IA (un NPC con LLM) como posible ampliación. Esta decisión la retoma en otra forma: la generación de contenido.

## Decisión

- **El jugador puede pedir en partida, con sus palabras, que se genere contenido**: mundos, monstruos y otros elementos que se concretarán en el diseño del juego.
- **Se usa Genkit (Python)** para no depender de un proveedor. El jugador elige proveedor y modelo entre los soportados (por ejemplo, Google, Anthropic, OpenAI u Ollama en local).
- **El prompt base vive en ficheros Dotprompt** (`.prompt`), versionados en el repositorio. Contienen las instrucciones de sistema fijas y reciben la petición del jugador como variable. La salida es estructurada, con esquemas Pydantic.
- **BYOK (*Bring Your Own Key*)**: el jugador usa su propia cuenta y su clave del proveedor, y el coste va a su cuenta, no al proyecto. Con Ollama en local, el coste es cero.
- **Se implementa en una fase futura**, después de la fase de concepto del juego. Los esquemas de mundo y monstruo dependen del diseño ([0008](0008-diseno-del-juego-aplazado.md)).
- **Encaje con las decisiones aceptadas:**
  - Genkit solo aparece dentro de un adaptador de `infrastructure/`, detrás de un puerto `ContentGenerator` ([0004](0004-clean-architecture.md)). Así hay doble independencia: Genkit desacopla del modelo y el puerto desacopla de Genkit.
  - La seguridad se trabaja con **OWASP GenAI LLM Top 10 2026** en cada etapa ([0013](0013-ssdlc.md)). El detalle de cómo se protegen la clave y el contenido está en [0016](0016-byok-en-el-cliente.md).

## Alternativas consideradas

| Alternativa | Por qué no |
|---|---|
| LangChain (visto en el módulo 09 del máster) | Es válido y maduro, pero más complejo para este caso. Genkit ofrece prompts en ficheros (Dotprompt), salida tipada y herramientas de desarrollo (Developer UI, trazas, evaluaciones). Queda como alternativa si Genkit Python no madura: el puerto permite cambiarlo. |
| SDK directo de un único proveedor | Ata el juego a un modelo, y el autor quiere independencia. |
| IA pagada por el proyecto (con la clave en el servidor) | Los costes y el posible abuso correrían a cargo del proyecto, y harían falta cuotas y facturación. |
| Solo una herramienta del autor, sin IA en partida | Es más simple y segura, pero el autor quiere generación en tiempo real. |

## Consecuencias

- **Positivas:**
  - contenido variado y diferenciador;
  - independencia del modelo;
  - ningún coste de IA para el proyecto;
  - gran cobertura del temario (OWASP GenAI LLM, LLMOps, prompting).
- **Negativas o riesgos:**
  - **Genkit Python está en Beta/Preview.** Los SDK de JS/TS y Go ya son estables, y su roadmap prevé la versión 1.0 de Python en 2026. Puede haber cambios incompatibles. Se mitiga con el puerto, con la versión fijada en `uv.lock` y con una prueba técnica al empezar la fase.
  - La salida del modelo no es fiable: hay que validarla siempre (ver [0016](0016-byok-en-el-cliente.md)).
  - Gestionar la clave del jugador es delicado (ver [0016](0016-byok-en-el-cliente.md)).
  - La calidad del contenido variará según el modelo que elija el jugador.

## Relacionado

[0004](0004-clean-architecture.md) · [0006](0006-backend-fastapi.md) · [0008](0008-diseno-del-juego-aplazado.md) · [0013](0013-ssdlc.md) · [0016](0016-byok-en-el-cliente.md)

Fuentes consultadas el 2026-12-21:
- [Genkit en GitHub](https://github.com/genkit-ai/genkit)
- [Genkit roadmap](https://genkit.dev/docs/roadmap)
- [Dotprompt en Python](https://genkit.dev/docs/python/dotprompt/)
