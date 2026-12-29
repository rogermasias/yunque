# 0035. Los dibujos de las criaturas son datos: en memoria ahora y en SQLite después

| | |
|---|---|
| **Estado** | Aceptada |
| **Fecha** | 2026-12-29 |
| **Tipo** | Arquitectura |
| **Fase** | Fase 0 – Cimientos (spec 001) |
| **Decidido por** | Autor |
| **Usuario** | `rogermasias` |

## Contexto

La spec `001-pantalla-de-carga` dibujaba las criaturas en los Recursos_Gráficos de Pyxel (`yunque.pyxres`), y un catálogo JSON decía dónde estaba cada una. Con la spec a medio implementar, el autor planteó que cada criatura tuviera su propio dibujo, guardado píxel a píxel (encendido o no, y de qué color), para poder conservarlo y crear criaturas nuevas dinámicamente. La IA propuso un fichero JSON por criatura, y el autor no quiso ficheros sueltos.

## Decisión

1. **El dibujo de una criatura es un dato del juego**: filas de texto con un carácter por píxel. `.` es un píxel apagado (transparente) y `0` a `f` es uno de los 16 colores de Pyxel.
2. **Ahora, el catálogo vive en memoria**: las criaturas se definen en el código y no hay ficheros de criaturas, ni JSON ni `.pyxres`.
3. **Después, se guardarán en SQLite** (la base de datos local de la decisión 0017). Será otro adaptador del mismo puerto del catálogo, así que el resto del juego no cambia. Llega con la fase que la necesite.
4. **Se cambia ahora**, dentro de la spec 001: primero la decisión y la spec, y después el código.

## Alternativas consideradas

| Alternativa | Por qué no |
|---|---|
| Seguir con `.pyxres` | Es binario: no se puede generar ni guardar desde el juego, la API o una IA sin Pyxel, y sus bancos limitan cuántas criaturas caben |
| Un fichero JSON por criatura | El autor no quiere ficheros sueltos, y su validación se habría escrito para quedar sustituida por la base de datos |
| SQLite ya en esta spec | Adelanta la persistencia, con su esquema y sus riesgos, a una pantalla que todavía no crea ni guarda criaturas |
| Hacer el cambio en una spec posterior | Habría que terminar un formato que se iba a tirar |

## Consecuencias

**Positivas**
- Se podrán crear criaturas dinámicamente y guardarlas: el mismo texto sirve para SQLite, PostgreSQL y la API.
- Las reglas del dibujo se validan en el dominio, vengan de donde vengan los datos.
- La spec 001 queda más pequeña: sin lectura de ficheros.

**Negativas o riesgos**
- Hasta que llegue SQLite, lo que se cree se pierde al cerrar, y añadir una criatura a mano es tocar el código.
- Se retira lo hecho para leer ficheros (rutas seguras, lectura de JSON y catálogo en fichero), con sus tests. Queda en el historial de Git.
- La spec pierde los controles de path traversal y de JSON malicioso. Volverán con las partidas guardadas y la base de datos.
- Coste: 0 €.

## Relacionado

- Sustituye en parte a la [0033](0033-esqueleto-andante-pantalla-de-carga.md): el catálogo ya no es un fichero JSON.
- Sustituye en parte a la [0034](0034-riesgos-aceptados-pantalla-de-carga.md): sin ficheros de criaturas ni carpeta `assets/`, sus dos riesgos dejan de aplicarse. El aviso de bandit por `random` sigue justificado.
- [0017](0017-dos-bases-de-datos.md) (SQLite en local) y [spec 001](../../specs/001-pantalla-de-carga/requirements.md).
