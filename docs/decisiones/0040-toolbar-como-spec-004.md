# 0040 — La toolbar es la spec 004, y la cuadrícula pasa a ser la 005

| | |
|---|---|
| **Estado** | Aceptada |
| **Fecha** | 2027-01-02 |
| **Tipo** | Alcance |
| **Fase** | Fase 0 – Cimientos |
| **Decidido por** | Autor: pidió la toolbar como siguiente spec, lo más pequeña posible, y eligió sus botones, dónde se ven y cómo se activan |
| **Usuario** | `rogermasias` |

## Contexto

El juego tendrá ajustes, datos del usuario y un modo online, y hace falta un sitio común desde el que llegar a ellos. El número 004 estaba reservado para el movimiento por la cuadrícula ([0038](0038-inicio-de-sesion-local.md)).

## Decisión

1. **La spec 004 es `toolbar`**: una barra arriba, común a las pantallas, en la que cada una elige con parámetros qué botones enseña. Empieza en el inicio de sesión y en «Próximamente».
2. **Tres botones: ajustes, usuario y modo online.** En esta spec no hacen nada, solo responden al ratón y al teclado. Cada uno tendrá su propia spec: la pantalla de ajustes, la del usuario (con el cambio de contraseña) y la elección entre jugar en línea o en local.
3. **Todo se puede hacer con el teclado**, además de con el ratón: una tecla de función por botón (F2, F3 y F4) y Tab con Intro.
4. **El movimiento por la cuadrícula pasa a ser `005-movimiento-en-cuadricula`.** Sigue siendo la segunda parte del esqueleto andante. Solo en esto, sustituye en parte a la 0038.

## Alternativas consideradas

| Alternativa | Por qué no |
|---|---|
| Hacer antes la cuadrícula | El autor prefiere tener primero la barra, que usarán casi todas las pantallas |
| La barra y la pantalla de ajustes juntas | Son dos cosas (0036) |
| Atajos con letras o con Alt | Las letras se escriben en los campos, y Alt choca con los atajos de Pyxel ([0039](0039-capturas-de-pyxel-en-el-inicio-de-sesion.md)) |
| Solo el ratón | El resto del juego se maneja con el teclado |

## Consecuencias

- **Positivas:** las pantallas nuevas solo tienen que elegir sus botones, y las tres formas de activarlos ya estarán probadas cuando hagan algo.
- **Negativas o riesgos:**
  - durante un tiempo hay botones que no hacen nada;
  - en algunos portátiles, las teclas de función necesitan Fn; queda Tab;
  - el modo online tendrá que encajar, en su spec, con la [0017](0017-dos-bases-de-datos.md) y la [0019](0019-api-rest-publica.md): hoy el juego siempre juega contra su base de datos local y solo se conecta para descargar, publicar o sincronizar. Si se quiere jugar conectado, hará falta una decisión nueva.

## Relacionado

[0019](0019-api-rest-publica.md) · [0033](0033-esqueleto-andante-pantalla-de-carga.md) · [0036](0036-specs-pequenas.md) · [0038](0038-inicio-de-sesion-local.md) · [specs/004-toolbar](../../specs/004-toolbar/requirements.md)
