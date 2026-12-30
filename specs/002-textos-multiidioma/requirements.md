# Documento de requisitos — Textos multiidioma

| | |
|---|---|
| **Fase** | Fase 0 – Cimientos |
| **Estado** | Implementado |
| **Fecha** | 2026-12-30 |
| **Aprobado por** | `rogermasias` (2026-12-30) |

## Introducción

El juego muestra sus textos en el idioma configurado. Cada texto tiene un identificador, el mismo en todos los idiomas, y una traducción por idioma. El juego pide un texto por su identificador y recibe el del idioma activo.

Para que esos textos se lean bien escritos, la spec añade además una fuente con tildes, eñes, `¿` y `¡`.

Es una spec pequeña a propósito ([decisión 0036](../../docs/decisiones/0036-specs-pequenas.md)): cambia de dónde salen los textos que ya existen y con qué letra se pintan.

**Fuera de alcance:** un menú para cambiar de idioma, detectar el del sistema, guardar la preferencia, comprobar que un código exista en la norma ISO, los nombres de las criaturas, los textos con valores variables o plurales, y SQLite.

## Actores

### Jugador

Lee los textos del juego en el Idioma_Activo.

### Autor del contenido

Añade textos e idiomas, y fija el Idioma_Activo. Hoy es el autor del proyecto.

## Glosario

- **Idioma**: una lengua a la que se traduce el juego, con su Código_De_Idioma y su nombre en esa misma lengua.
- **Código_De_Idioma**: idioma según la ISO 639-1 (dos letras minúsculas), un guion y país según la ISO 3166-1 alfa-2 (dos letras mayúsculas). Por ejemplo, `es-ES`.
- **Idioma_Activo**: el Idioma en el que se muestra el juego. Es un valor fijo en el arranque.
- **Idioma_Por_Defecto**: el Idioma que se usa cuando falta algo en el Idioma_Activo: `es-ES`.
- **Identificador_De_Texto**: el nombre que identifica un texto, descriptivo e igual en todos los Idiomas (por ejemplo, `loading_creatures`).
- **Traducción**: un Idioma, un Identificador_De_Texto y el texto que se muestra.
- **Catálogo_De_Textos**: todas las Traducciones. Hoy vive en memoria, definido en el código, como las criaturas ([decisión 0035](../../docs/decisiones/0035-dibujos-de-criaturas-como-datos.md)).
- **Fuente_Del_Juego**: la fuente con la que se pintan los textos.
- **Fuente_De_Reserva**: la fuente integrada de Pyxel, que no tiene tildes, eñes, `¿` ni `¡`.

Idiomas de esta spec:

| Código_De_Idioma | Nombre |
|---|---|
| `es-ES` | Español |
| `en-US` | English |

Textos de esta spec:

| Identificador_De_Texto | `es-ES` | `en-US` |
|---|---|---|
| `loading_creatures` | Cargando criaturas | Loading creatures |
| `press_to_continue` | Pulsa Intro para continuar | Press Enter to continue |
| `coming_soon` | Próximamente | Coming soon |
| `unexpected_error` | Ha ocurrido un error. Pulsa Esc para salir. | Something went wrong. Press Esc to quit. |

`coming_soon` cambia: hoy dice "Muy pronto" porque la fuente no tiene tildes.

## Puntos de duda o ambigüedades

Todos están resueltos en "Decisiones".

### 1. Código del idioma

**Descripción:** un código puede llevar solo el idioma o también el país.

**Impacto:** el glosario y el requisito 4.

**Opciones a considerar:**
- (propuesta) Idioma y país siempre (`es-ES`, `en-US`).
- Solo idioma (`es`, `en`).
- Idioma, con país opcional.

### 2. Qué pasa si falta una Traducción

**Descripción:** un texto existe en español, pero no en el Idioma_Activo.

**Impacto:** el requisito 3.

**Opciones a considerar:**
- (propuesta) Mostrar el español y anotarlo en el log. Si tampoco existe en español, mostrar el identificador. Pedir un texto nunca falla, así que la pantalla de error siempre se puede mostrar.
- Tratarlo como un error y mostrar la pantalla de error.

### 3. Letras que la Fuente_De_Reserva no dibuja

**Descripción:** la fuente integrada de Pyxel no tiene tildes, eñes, `¿` ni `¡`: esas letras salen en blanco (comprobado con la versión 3.0.8).

**Impacto:** los requisitos 2 y 5.

**Opciones a considerar:**
- (propuesta) Seguir sin esas letras y que un test rechace las Traducciones que las lleven. Una fuente con tildes sería otra spec.
- Añadir la fuente en esta spec.

## Requisitos

### Requisito 1: Mostrar los textos en el Idioma_Activo

**Tipo:** Funcional

**Historia de usuario:** Como Jugador, quiero ver el juego en el idioma configurado, para entenderlo.

#### Criterios de aceptación

1. CUANDO el juego necesite un texto, EL Sistema DEBERÁ obtenerlo con su Identificador_De_Texto y el Idioma_Activo.
2. MIENTRAS el juego esté abierto, EL Sistema DEBERÁ mostrar en el Idioma_Activo los textos de la pantalla de carga, de la pantalla provisional y de la pantalla de error.
3. CUANDO el Jugador arranque el juego, EL Sistema DEBERÁ usar como Idioma_Activo el fijado en el arranque, que en esta spec es `es-ES`.
4. EL Sistema DEBERÁ mostrar el nombre del juego, "Realmsmith", igual en todos los Idiomas.

### Requisito 2: Traducciones completas y legibles

**Tipo:** Funcional

**Historia de usuario:** Como Autor del contenido, quiero saber si a un idioma le falta algo o no se va a ver bien, para corregirlo antes de que lo vea el Jugador.

#### Criterios de aceptación

1. EL Catálogo_De_Textos DEBERÁ tener, en cada Idioma, exactamente una Traducción no vacía de cada Identificador_De_Texto.
2. EL Catálogo_De_Textos DEBERÁ contener solo caracteres que la Fuente_Del_Juego dibuja.
3. EL Catálogo_De_Textos DEBERÁ contener solo textos que caben en el ancho de la pantalla con la Fuente_Del_Juego.

### Requisito 3: Seguir funcionando si falta algo

**Tipo:** Funcional

**Historia de usuario:** Como Jugador, quiero que el juego siga funcionando aunque falte una traducción.

#### Criterios de aceptación

1. SI falta una Traducción en el Idioma_Activo, EL Sistema DEBERÁ mostrar la del Idioma_Por_Defecto.
2. SI falta también en el Idioma_Por_Defecto, EL Sistema DEBERÁ mostrar el Identificador_De_Texto.
3. SI el Idioma_Activo no es uno de los Idiomas del juego, EL Sistema DEBERÁ usar el Idioma_Por_Defecto.
4. CUANDO el Sistema use una alternativa de los criterios 1 a 3, EL Sistema DEBERÁ registrarlo en el log una sola vez por caso, con el Código_De_Idioma y, si lo que falta es un texto, su Identificador_De_Texto.

### Requisito 4: Gestionar los Idiomas

**Tipo:** Funcional

**Historia de usuario:** Como Autor del contenido, quiero tener los idiomas definidos en un solo sitio y ligados a sus traducciones, para añadir uno sin tocar las pantallas.

#### Criterios de aceptación

1. EL Sistema DEBERÁ mantener la lista de Idiomas del juego, cada uno con su Código_De_Idioma y su nombre, y con uno de ellos como Idioma_Por_Defecto.
2. SI un código no tiene la forma de un Código_De_Idioma, EL Sistema DEBERÁ rechazar el Idioma.
3. SI un Idioma no tiene nombre, EL Sistema DEBERÁ rechazarlo.
4. SI dos Idiomas tienen el mismo Código_De_Idioma, EL Sistema DEBERÁ rechazar la lista.
5. SI el Idioma_Por_Defecto no está en la lista, EL Sistema DEBERÁ rechazarla.
6. SI una Traducción es de un Idioma que no está en la lista, EL Sistema DEBERÁ rechazar el Catálogo_De_Textos.

### Requisito 5: Escribir bien los textos

**Tipo:** Funcional

**Historia de usuario:** Como Jugador, quiero leer los textos con sus tildes y signos, para leerlos como se escriben.

#### Criterios de aceptación

1. EL Sistema DEBERÁ pintar los textos con la Fuente_Del_Juego, que dibuja las vocales con tilde, la `ü`, la `ñ`, sus mayúsculas, `¿` y `¡`.
2. SI la Fuente_Del_Juego no se puede cargar, EL Sistema DEBERÁ seguir funcionando con la Fuente_De_Reserva y registrarlo en el log.
3. CUANDO el Sistema pinte un texto centrado, EL Sistema DEBERÁ centrarlo según el ancho de la fuente que esté usando.

### Requisito 6: Cargar la fuente con seguridad

**Tipo:** Seguridad

**Historia de usuario:** Como Jugador, quiero que el juego solo abra sus propios ficheros y no muestre datos de mi equipo.

#### Criterios de aceptación

1. EL Sistema DEBERÁ cargar la Fuente_Del_Juego solo desde una ruta fija dentro del propio juego, sin usar datos que vengan del Jugador.
2. CUANDO el Sistema registre que la fuente no se ha podido cargar, EL Sistema DEBERÁ indicar el nombre del fichero, sin su ruta en el equipo.

Los textos y el Idioma_Activo están en el código. Si más adelante llegan de fuera, habrá que validarlos.

## Decisiones

Tomadas por `rogermasias` el 2026-12-30:
- Cada Traducción tiene Idioma, identificador y texto, y el juego pide el texto con los dos primeros.
- El Identificador_De_Texto es un nombre descriptivo, no un número: se entiende al leer el código y es más difícil confundir un texto con otro.
- El Idioma_Activo es un valor fijo en el arranque. El menú o la detección del idioma serían otra spec.
- Los Idiomas se gestionan aparte, ligados a las Traducciones (requisito 4).
- Código_De_Idioma según la ISO, siempre con idioma y país. Solo se comprueba la forma: un código inventado con la forma correcta, como `xx-ZZ`, se acepta. El inglés es `en-US`.
- Si falta una Traducción, se muestra el español y se anota en el log.
- La fuente con tildes entra en esta spec, aunque con ella la spec haga dos cosas.
