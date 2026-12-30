# Documento de requisitos — Textos multiidioma

| | |
|---|---|
| **Fase** | Fase 0 – Cimientos |
| **Estado** | Borrador |
| **Fecha** | 2026-12-30 |
| **Aprobado por** | — |

## Introducción

El juego muestra sus textos en el idioma configurado. Cada texto tiene un identificador, el mismo en todos los idiomas, y una traducción por idioma. El juego pide un texto por su identificador y recibe el del idioma activo.

Es una spec pequeña a propósito ([decisión 0036](../../docs/decisiones/0036-specs-pequenas.md)): solo cambia de dónde salen los textos que ya existen.

**Fuera de alcance:** un menú para cambiar de idioma, detectar el del sistema, guardar la preferencia, una fuente con tildes, los nombres de las criaturas, los textos con valores variables o plurales, y SQLite.

## Actores

### Jugador

Lee los textos del juego en el Idioma_Activo.

### Autor del contenido

Añade textos e idiomas, y fija el Idioma_Activo. Hoy es el autor del proyecto.

## Glosario

- **Idioma**: una lengua a la que se traduce el juego, con su código (`es-ES`, `en`).
- **Idioma_Activo**: el Idioma en el que se muestra el juego. Es un valor fijo en el arranque.
- **Idioma_Por_Defecto**: el que se usa cuando falta algo en el Idioma_Activo: `es-ES`.
- **Identificador_De_Texto**: el nombre que identifica un texto, descriptivo e igual en todos los Idiomas (por ejemplo, `loading_creatures`).
- **Traducción**: un Idioma, un Identificador_De_Texto y el texto que se muestra.
- **Catálogo_De_Textos**: todas las Traducciones. Hoy vive en memoria, definido en el código, como las criaturas ([decisión 0035](../../docs/decisiones/0035-dibujos-de-criaturas-como-datos.md)).

Textos de esta spec:

| Identificador_De_Texto | `es-ES` (sin cambios) | `en` (propuesta) |
|---|---|---|
| `loading_creatures` | Cargando criaturas | Loading creatures |
| `press_to_continue` | Pulsa Intro para continuar | Press Enter to continue |
| `coming_soon` | Muy pronto | Coming soon |
| `unexpected_error` | Ha ocurrido un error. Pulsa Esc para salir. | Something went wrong. Press Esc to quit. |

## Puntos de duda o ambigüedades

### 1. Código del inglés

**Descripción:** `es-ES` lleva región. El inglés puede llevarla o no.

**Impacto:** el glosario y el Catálogo_De_Textos.

**Opciones a considerar:**
- (propuesta) `en`, sin región, porque los textos valen para cualquier inglés.
- `en-US` o `en-GB`.

### 2. Qué pasa si falta una Traducción

**Descripción:** un texto existe en español, pero no en el Idioma_Activo.

**Impacto:** el requisito 3.

**Opciones a considerar:**
- (propuesta) Mostrar el español y anotarlo en el log. Si tampoco existe en español, mostrar el identificador. Pedir un texto nunca falla, así que la pantalla de error siempre se puede mostrar.
- Tratarlo como un error y mostrar la pantalla de error.

### 3. Letras que la fuente no dibuja

**Descripción:** la fuente de Pyxel no tiene tildes, eñes, `¿` ni `¡`: esas letras salen en blanco (comprobado con la versión 3.0.8).

**Impacto:** el requisito 2 y los idiomas que se pueden añadir.

**Opciones a considerar:**
- (propuesta) Seguir sin esas letras y que un test rechace las Traducciones que las lleven. Una fuente con tildes sería otra spec.
- Añadir la fuente ahora. La spec crece: elegirla, comprobar su licencia y recalcular el centrado.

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

1. EL Catálogo_De_Textos DEBERÁ tener, en cada Idioma, una Traducción no vacía de cada Identificador_De_Texto.
2. EL Catálogo_De_Textos DEBERÁ contener solo caracteres que la fuente del juego dibuja.
3. EL Catálogo_De_Textos DEBERÁ contener solo textos que caben en el ancho de la pantalla.

### Requisito 3: Seguir funcionando si falta algo

**Tipo:** Funcional

**Historia de usuario:** Como Jugador, quiero que el juego siga funcionando aunque falte una traducción.

#### Criterios de aceptación

1. SI falta una Traducción en el Idioma_Activo, EL Sistema DEBERÁ mostrar la del Idioma_Por_Defecto.
2. SI falta también en el Idioma_Por_Defecto, EL Sistema DEBERÁ mostrar el Identificador_De_Texto.
3. SI el Idioma_Activo no está en el Catálogo_De_Textos, EL Sistema DEBERÁ usar el Idioma_Por_Defecto.
4. CUANDO el Sistema use una alternativa de los criterios 1 a 3, EL Sistema DEBERÁ registrarlo en el log una sola vez por caso, con el Idioma y el Identificador_De_Texto que faltan.

**Seguridad:** no hay requisitos propios. Los textos y el Idioma_Activo están en el código; no intervienen ficheros, red ni datos del Jugador. Si más adelante el idioma o los textos llegan de fuera, habrá que validarlos.

## Decisiones

Tomadas por `rogermasias` el 2026-12-30:
- Cada Traducción tiene Idioma, identificador y texto, y el juego pide el texto con los dos primeros.
- El Identificador_De_Texto es un nombre descriptivo, no un número: se entiende al leer el código y es más difícil confundir un texto con otro.
- El Idioma_Activo es un valor fijo en el arranque. El menú o la detección del idioma serían otra spec.
