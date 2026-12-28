# 0032 — Código reutilizable en una carpeta `shared/` por capa

| | |
|---|---|
| **Estado** | Aceptada |
| **Fecha** | 2026-12-28 |
| **Tipo** | Arquitectura |
| **Fase** | Fase 0 – Cimientos. Se aplica desde la primera spec con código (tarea 10) |
| **Decidido por** | Autor: pidió que todo lo reutilizable, de UI o de otros niveles, vaya en una carpeta `shared/`, para reutilizar componentes en varios puntos. Entre las opciones de la IA eligió una `shared/` por capa y que vaya a ella lo que es genérico |
| **Usuario** | `rogermasias` |

## Contexto

El juego va a necesitar piezas que se usan en muchos sitios: componentes de interfaz (botones, paneles, menús, cajas de texto), utilidades para leer ficheros de forma segura, tipos comunes del dominio… Si cada escena o cada caso de uso los escribe a su manera, se duplica código y cada copia evoluciona por su lado.

El autor quiere una carpeta `shared/` para todo lo reutilizable. Hay dos restricciones:
- **la regla de capas** ([0004](0004-clean-architecture.md) y [0026](0026-paquete-core-compartido.md)): Pyxel solo puede usarse en `presentation/` y en `main.py`; el dominio, en `core/`, es Python puro; y import-linter lo comprueba. Una sola carpeta con componentes de UI y utilidades sin Pyxel mezclaría capas, y el dominio y los casos de uso no podrían usarla;
- **el riesgo del cajón de sastre**: una carpeta compartida sin criterio se llena de código que no reutiliza nadie, o de código que depende de quien lo usa y no se puede reutilizar de verdad.

`core/` ya es el paquete que comparten el juego y el servidor, así que no hace falta otro paquete para eso.

## Decisión

1. **Una carpeta `shared/` dentro de cada capa**, que cumple las reglas de su capa:

   | Carpeta | Qué contiene | Ejemplos |
   |---|---|---|
   | `core/src/yunque_core/shared/` | Value objects y reglas comunes a varios módulos del dominio. Python puro | Coordenadas, identificadores, rangos de valores |
   | `game/src/yunque/application/shared/` | Piezas comunes a varios casos de uso | Tipos de resultado, errores de aplicación y puertos que usan varios casos de uso |
   | `game/src/yunque/infrastructure/shared/` | Utilidades comunes a varios adaptadores | Resolución de rutas segura (contra path traversal) y lectura de JSON validado contra un esquema |
   | `game/src/yunque/presentation/shared/` | Componentes de interfaz reutilizables, con Pyxel | Botón, panel, menú, caja de texto, ventana de diálogo, cursor y dibujo de cuadrículas |

   El servidor seguirá el mismo patrón cuando tenga código.
2. **Qué va a `shared/`: lo que es genérico**, es decir, lo que no sabe quién lo usa:
   - no importa nada de su capa que esté fuera de `shared/`: ni escenas, ni casos de uso concretos, ni adaptadores concretos;
   - se diseña para reutilizarse: recibe por parámetros lo que cambia de un uso a otro (textos, posiciones, colores o acciones);
   - si algo nació específico y aparece un segundo uso, se generaliza y se mueve a `shared/` en ese momento, con un refactor y los tests en verde.
3. **La dependencia va en un solo sentido**: el resto de la capa usa `shared/`, y `shared/` no usa el resto de la capa. Entre capas siguen las reglas de siempre; por ejemplo, `presentation/shared/` puede usar `application/` y `core/`, pero `core/.../shared/` no puede usar nada de fuera de `core/`.
4. **Nada de cajones de sastre**: los módulos se llaman por lo que hacen (`button.py`, `safe_paths.py`), nunca `utils.py`, `helpers.py`, `common.py` ni `misc.py`.
5. **Las carpetas se crean cuando hay algo que poner**, no vacías por adelantado (YAGNI).
6. **Tests:** lo compartido tiene sus propios tests, en la carpeta de tests de su capa. Lo de `core/.../shared/` está dentro del 100 % de cobertura del dominio ([0020](0020-tdd-con-ia.md)).
7. **Se comprueba con import-linter** (tarea 5): en cada capa, `shared/` no importa del resto de la capa, además de los contratos de capas que ya existen. El `evaluador-arquitectura` lo revisa en el bucle ([0031](0031-panel-de-evaluacion.md)).

Esta decisión no sustituye a ninguna: completa la [0004](0004-clean-architecture.md) y la [0026](0026-paquete-core-compartido.md) con una convención dentro de cada capa.

## Alternativas consideradas

| Alternativa | Por qué no |
|---|---|
| Una sola carpeta `game/src/yunque/shared/` | Mezcla los componentes de UI, con Pyxel, y las utilidades sin Pyxel. El dominio y los casos de uso no podrían usarla, y los contratos de capas se complicarían. |
| Un paquete `shared/` en el workspace, como `core/` | Solo tendría sentido con otro cliente con interfaz. Hoy `core/` ya comparte las reglas entre el juego y el servidor, y la UI solo la usa el juego. |
| Solo cuando algo se usa en dos sitios o más | Lo más estricto contra el código "por si acaso", pero obliga a duplicar primero lo que ya se sabe genérico, como un botón. Se mantiene para el código específico: pasa a `shared/` con su segundo uso. |
| Todo lo que pueda reutilizarse, desde el principio | Es fácil meter código que nunca se reutiliza o que depende de una escena concreta. |
| Módulos `utils.py` o `helpers.py` | Acaban mezclando cosas sin relación y no dicen qué contienen. |

## Consecuencias

- **Positivas:**
  - los componentes de UI y las utilidades se escriben una vez y se reutilizan en todas las escenas y casos de uso;
  - la regla de capas sigue intacta, y import-linter la comprueba;
  - quien busca algo reutilizable sabe dónde mirar: en la `shared/` de su capa;
  - lo compartido tiene sus propios tests, así que un cambio en un componente se detecta en todos sus usos.
- **Negativas o riesgos:**
  - hay que decidir, en cada caso, si algo es genérico. Lo decide el especificador en la ficha de la tarea, y el `evaluador-arquitectura` lo revisa;
  - un componente compartido con muchos usos es más difícil de cambiar: sus cambios afectan a todo el juego. Por eso tiene que ser pequeño y recibir por parámetros lo que cambia.

## Relacionado

[0004](0004-clean-architecture.md) · [0020](0020-tdd-con-ia.md) · [0026](0026-paquete-core-compartido.md) · [0031](0031-panel-de-evaluacion.md) · `CLAUDE.md` ("Arquitectura") · skill `revision-arquitectura` · tarea 5 (import-linter)
