# Documento de requisitos — Toolbar

| | |
|---|---|
| **Fase** | Fase 0 – Cimientos |
| **Estado** | Aprobado |
| **Fecha** | 2027-01-02 |
| **Aprobado por** | `rogermasias` (2027-01-02) |

## Introducción

El inicio de sesión y «Próximamente» muestran arriba una barra con sus botones, a los que se llega con el ratón o con el teclado.

La barra acabará en casi todas las pantallas, y cada una elige qué botones enseña. En esta spec los botones todavía no hacen nada: solo se iluminan al activarlos. Lo que hará cada uno llegará en su propia spec ([decisión 0040](../../docs/decisiones/0040-toolbar-como-spec-004.md)).

**Fuera de alcance:** la pantalla de ajustes, la del usuario (con el cambio de contraseña), jugar en línea o en local, usar el ratón en los campos del inicio de sesión, recorrer los botones hacia atrás (Mayús+Tab), cambiar los atajos y la barra en la pantalla de carga y en la de error.

## Actores

### Jugador

Ve la barra y activa sus botones con el ratón o con el teclado.

### Desarrollador

Decide qué botones enseña cada pantalla y con qué aspecto. Hoy es el autor del proyecto.

## Glosario

- **Toolbar**: la barra de lado a lado, en la parte de arriba de la pantalla, con los Botones alineados a la derecha.
- **Botón**: un elemento de la Toolbar, con un Icono, un Atajo y una Etiqueta. Puede ser visible u oculto.
- **Botón_De_Ajustes**, **Botón_De_Usuario** y **Botón_De_Modo_Online**: los tres Botones de esta spec. El último es un interruptor: tiene dos estados, activado y desactivado.
- **Icono**: el dibujo del Botón, de 16 × 16 píxeles.
- **Atajo**: la tecla de función que activa el Botón.
- **Etiqueta**: el texto del Botón, en el Idioma_Activo (spec [002](../002-textos-multiidioma/requirements.md)).
- **Puntero**: la flecha que sigue al ratón dentro de la ventana.
- **Botón_Señalado**: el Botón que está debajo del Puntero.
- **Botón_Marcado**: el Botón al que se ha llegado con Tab.
- **Activar**: pulsar un Botón, con cualquiera de las tres formas: clic, Atajo o Intro.
- **Destello**: el cambio de aspecto de un Botón durante medio segundo, al Activarlo.
- **Pantalla_De_Inicio_De_Sesión**, **Campo_Activo**, **Intento_Fallido** y **Atajos_De_Captura**: los de la spec [003](../003-inicio-de-sesion/requirements.md).
- **Pantalla_Provisional**: la que dice «Próximamente», después de entrar.

Botones de cada pantalla:

| Botón | Atajo | Pantalla_De_Inicio_De_Sesión | Pantalla_Provisional |
|---|---|---|---|
| Botón_De_Ajustes | F2 | visible | visible |
| Botón_De_Usuario | F3 | oculto | visible |
| Botón_De_Modo_Online | F4 | oculto | visible |

Textos nuevos:

| Identificador_De_Texto | `es-ES` | `en-US` |
|---|---|---|
| `toolbar_settings` | Ajustes | Settings |
| `toolbar_user` | Usuario | User |
| `toolbar_online` | Online | Online |

## Puntos de duda o ambigüedades

Todos están resueltos en "Decisiones".

### 1. Cómo se distinguen señalar, marcar y activar

**Descripción:** si las tres cosas iluminan el Botón igual, no se ve cuál activará Intro ni si la pulsación ha tenido efecto.

**Impacto:** los requisitos 3, 4 y 5.

**Opciones a considerar:**
- (propuesta) Tres aspectos: fondo más claro en el Botón_Señalado, borde amarillo en el Botón_Marcado (el mismo que el Campo_Activo) y otro color de fondo en el Destello.
- Un solo resalte para todo.

### 2. Estado del Botón_De_Modo_Online

**Descripción:** es un interruptor, pero todavía no hay nada en línea que encender.

**Impacto:** los requisitos 1 y 2.

**Opciones a considerar:**
- (propuesta) Se ve desactivado, porque hoy siempre se juega en local. Su aspecto de activado queda hecho y probado, aunque ninguna pantalla lo use.
- Hacer solo el aspecto de desactivado.

### 3. Dónde se ve el Puntero

**Descripción:** hoy el juego no enseña ningún puntero.

**Impacto:** el requisito 3.

**Opciones a considerar:**
- (propuesta) Solo en las pantallas con Toolbar. En la de carga no hay nada que pulsar.
- En todo el juego.

### 4. Orden de los Botones

**Descripción:** cada pantalla enseña un número distinto de Botones.

**Impacto:** los requisitos 1 y 4.

**Opciones a considerar:**
- (propuesta) Ajustes, siempre en el extremo derecho, y los demás hacia la izquierda: usuario y modo online. Así no cambia de sitio de una pantalla a otra, y los Atajos y Tab siguen ese mismo orden.
- De izquierda a derecha. Ajustes se movería cada vez que una pantalla tuviera más Botones.

### 5. Qué tecla activa el Botón_Marcado

**Descripción:** en la pantalla de carga sirven Intro y Espacio; en el inicio de sesión, Espacio escribe.

**Impacto:** el requisito 4.

**Opciones a considerar:**
- (propuesta) Solo Intro, en todas las pantallas.
- También Espacio.

### 6. Los Iconos

**Descripción:** hacen falta tres dibujos y el del Puntero.

**Impacto:** el requisito 1.

**Opciones a considerar:**
- (propuesta) Originales y provisionales, dibujados por Claude y guardados como datos, igual que las criaturas ([decisión 0035](../../docs/decisiones/0035-dibujos-de-criaturas-como-datos.md)): un engranaje, una persona y un globo terráqueo, que apagado se ve en gris.
- Que los dibuje el autor.

### 7. Cambios en lo que ya está integrado

**Descripción:** hoy Tab alterna entre los dos campos del inicio de sesión (`inicio-de-sesion R2.3`), y un test de la spec 002 fija la lista completa de textos.

**Impacto:** la spec 003 y `test_translator.py`.

**Opciones a considerar:**
- (propuesta) Aprobar con esta spec los dos cambios:
  - `inicio-de-sesion R2.3` pasa a decir: «CUANDO el Jugador pulse Tab, EL Sistema DEBERÁ pasar al siguiente elemento y señalar cuál es: del Correo a la Contraseña y, de ella, a los Botones visibles de la Toolbar, si los hay, antes de volver al Correo». Sus tests siguen valiendo, porque prueban la pantalla sin Toolbar;
  - a la lista del test se le añaden los tres textos, sin quitar ni cambiar nada más.
- Dejar Tab solo para los campos. En el inicio de sesión no se llegaría a la Toolbar con Tab.

## Requisitos

### Requisito 1: Ver la Toolbar

**Tipo:** Funcional

**Historia de usuario:** Como Jugador, quiero tener siempre a mano los mismos botones en el mismo sitio, para no buscarlos en cada pantalla.

#### Criterios de aceptación

1. MIENTRAS se muestre la Pantalla_De_Inicio_De_Sesión, EL Sistema DEBERÁ mostrar la Toolbar solo con el Botón_De_Ajustes.
2. MIENTRAS se muestre la Pantalla_Provisional, EL Sistema DEBERÁ mostrar la Toolbar con los tres Botones, de derecha a izquierda: ajustes, usuario y modo online.
3. EL Sistema DEBERÁ mostrar de cada Botón visible su Icono y, a la derecha, su Atajo, sin la Etiqueta.
4. EL Sistema DEBERÁ mostrar el Botón_De_Modo_Online desactivado.
5. EL Sistema DEBERÁ dejar sin tapar los demás elementos de la pantalla.
6. MIENTRAS se muestre la pantalla de carga o la de error, EL Sistema DEBERÁ no mostrar la Toolbar.

### Requisito 2: Configurar la Toolbar

**Tipo:** Funcional

**Historia de usuario:** Como Desarrollador, quiero decidir con parámetros qué enseña la barra, para usarla en cualquier pantalla sin cambiarla por dentro.

#### Criterios de aceptación

1. DONDE un Botón esté configurado como oculto, EL Sistema DEBERÁ no mostrarlo ni dejar su hueco.
2. DONDE la Toolbar esté configurada para enseñar las Etiquetas, EL Sistema DEBERÁ mostrar la de cada Botón visible, en el Idioma_Activo, entre el Icono y el Atajo.
3. DONDE la Toolbar esté configurada para no enseñar los Atajos, EL Sistema DEBERÁ no mostrarlos, y los Atajos DEBERÁN seguir funcionando.
4. DONDE el Botón_De_Modo_Online esté configurado como activado, EL Sistema DEBERÁ mostrarlo con un aspecto distinto del de desactivado.
5. DONDE se enseñen los tres Botones con su Etiqueta y su Atajo, en cualquiera de los idiomas, EL Sistema DEBERÁ mostrarlos enteros dentro de la ventana y sin que se pisen.
6. DONDE todos los Botones estén ocultos, EL Sistema DEBERÁ mostrar la barra vacía.

### Requisito 3: Usar el ratón

**Tipo:** Funcional

**Historia de usuario:** Como Jugador, quiero señalar un botón y hacer clic, como en cualquier programa.

#### Criterios de aceptación

1. MIENTRAS el ratón esté dentro de la ventana en una pantalla con Toolbar, EL Sistema DEBERÁ mostrar el Puntero en su posición, por encima de todo lo demás.
2. SI el ratón está fuera de la ventana, EL Sistema DEBERÁ no mostrar el Puntero ni resaltar ningún Botón_Señalado.
3. MIENTRAS haya un Botón_Señalado, EL Sistema DEBERÁ resaltar su fondo, y solo el suyo.
4. CUANDO el Jugador haga clic con el botón izquierdo en un Botón visible, EL Sistema DEBERÁ Activarlo.
5. SI el Jugador hace clic fuera de los Botones, EL Sistema DEBERÁ no Activar ninguno.
6. CUANDO el Jugador mueva el ratón o haga clic, EL Sistema DEBERÁ conservar el Campo_Activo y el Botón_Marcado que hubiera.

### Requisito 4: Usar el teclado

**Tipo:** Funcional

**Historia de usuario:** Como Jugador, quiero llegar a los botones sin soltar el teclado, porque el resto del juego se maneja así.

#### Criterios de aceptación

1. CUANDO el Jugador pulse el Atajo de un Botón visible, EL Sistema DEBERÁ Activarlo, también mientras escribe en un campo.
2. SI el Jugador pulsa el Atajo de un Botón oculto, EL Sistema DEBERÁ no hacer nada.
3. CUANDO el Jugador pulse Tab en la Pantalla_Provisional, EL Sistema DEBERÁ marcar el siguiente Botón visible: la primera vez, el de ajustes; después, usuario, modo online y otra vez ajustes.
4. CUANDO el Jugador pulse Tab en la Pantalla_De_Inicio_De_Sesión, EL Sistema DEBERÁ pasar del Correo a la Contraseña, de ella al Botón_De_Ajustes y de él al Correo.
5. MIENTRAS haya un Botón_Marcado, EL Sistema DEBERÁ señalarlo con un borde, y solo a él: ningún campo DEBERÁ aparecer como Campo_Activo.
6. CUANDO el Jugador pulse Intro con un Botón_Marcado, EL Sistema DEBERÁ Activarlo y dejarlo marcado.
7. SI el Jugador pulsa Intro en la Pantalla_Provisional sin ningún Botón_Marcado, EL Sistema DEBERÁ no hacer nada.

### Requisito 5: Activar un Botón

**Tipo:** Funcional

**Historia de usuario:** Como Jugador, quiero ver que el botón ha respondido, aunque todavía no haga nada.

#### Criterios de aceptación

1. CUANDO se Active un Botón, EL Sistema DEBERÁ mostrar su Destello durante medio segundo, con el mismo aspecto sea cual sea la forma de Activarlo.
2. CUANDO se Active un Botón, EL Sistema DEBERÁ seguir en la misma pantalla y no cambiar nada más, tampoco el estado del Botón_De_Modo_Online.
3. SI se Activa un Botón durante su propio Destello, EL Sistema DEBERÁ empezar a contar otra vez el medio segundo.
4. SI se Activa otro Botón durante un Destello, EL Sistema DEBERÁ mostrar solo el Destello del último.
5. MIENTRAS el Jugador mantenga pulsado el ratón, el Atajo o Intro, EL Sistema DEBERÁ contarlo como una sola vez.

### Requisito 6: No debilitar el inicio de sesión

**Tipo:** Seguridad

**Historia de usuario:** Como Jugador, quiero que la barra no afecte a mi contraseña, para entrar con la misma seguridad que antes.

#### Criterios de aceptación

1. MIENTRAS haya un Botón_Marcado en la Pantalla_De_Inicio_De_Sesión, EL Sistema DEBERÁ no cambiar los campos con lo que el Jugador escriba o borre.
2. CUANDO el Jugador pulse Intro con un Botón_Marcado en la Pantalla_De_Inicio_De_Sesión, EL Sistema DEBERÁ no comprobar los datos, no contar un Intento_Fallido y conservar lo escrito en los campos.
3. CUANDO se Active un Botón con el ratón o con su Atajo en la Pantalla_De_Inicio_De_Sesión, EL Sistema DEBERÁ no enviar los datos ni cambiar los campos.
4. MIENTRAS se muestre la Pantalla_De_Inicio_De_Sesión con la Toolbar, EL Sistema DEBERÁ seguir anulando los Atajos_De_Captura, como en `inicio-de-sesion R5.6`.

## Decisiones

Tomadas por `rogermasias` el 2027-01-02:
- La Toolbar es la spec 004, y el movimiento por la cuadrícula pasa a ser la 005 ([decisión 0040](../../docs/decisiones/0040-toolbar-como-spec-004.md)).
- Una barra de lado a lado, arriba, en el inicio de sesión y en la Pantalla_Provisional. Más adelante, en las demás pantallas.
- Cada pantalla elige con parámetros qué Botones enseña, y si se ven las Etiquetas (hoy, no) y los Atajos (hoy, sí).
- Ajustes, en las dos pantallas; usuario y modo online, solo en la Pantalla_Provisional. El modo online es un interruptor, sin casilla de marcar.
- F2, F3 y F4, y además Tab con Intro. El clic, el Atajo e Intro hacen lo mismo: un Destello.

Puntos de duda, con las siete propuestas aceptadas por `rogermasias` el 2027-01-02:
1. Tres aspectos: fondo claro al señalar, borde amarillo al marcar y Destello al Activar.
2. El modo online se ve desactivado; su aspecto de activado queda hecho y probado.
3. El Puntero, solo en las pantallas con Toolbar.
4. Ajustes, siempre en el extremo derecho, y los demás hacia la izquierda.
5. Solo Intro Activa el Botón_Marcado.
6. Iconos originales y provisionales, dibujados por Claude como datos.
7. Cambian `inicio-de-sesion R2.3` y la lista de textos de los tests de la spec 002, a la que solo se añade.
