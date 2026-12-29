# Documento de requisitos — Pantalla de carga

| | |
|---|---|
| **Fase** | Fase 0 – Cimientos (tarea 10, primera parte del esqueleto andante) |
| **Estado** | Aprobado |
| **Fecha** | 2026-12-28 |
| **Aprobado por** | `rogermasias` (2026-12-28) |

## Introducción

La pantalla de carga es lo primero que ve el jugador al abrir Realmsmith. Mientras el juego carga, muestra el nombre del juego, una criatura en pixel art que camina de lado a lado y una barra con el progreso. Cuando termina, el jugador pulsa una tecla para continuar.

Es la primera parte del esqueleto andante de la tarea 10 ([decisión 0033](../../docs/decisiones/0033-esqueleto-andante-pantalla-de-carga.md)): una funcionalidad pequeña que atraviesa todas las capas y todas las herramientas de calidad, y que se queda en el juego. La segunda parte, mover la criatura por una cuadrícula, será la spec `002-movimiento-en-cuadricula`.

La criatura es solo una imagen con un nombre. No tiene estadísticas ni comportamiento de juego, porque el diseño del juego tiene su propia fase ([decisión 0008](../../docs/decisiones/0008-diseno-del-juego-aplazado.md)). Hoy el catálogo tiene una sola criatura; cuando existan los monstruos del mundo, la pantalla podrá elegir uno al azar entre ellos sin cambiar el código.

## Actores

### Jugador

Abre el juego, ve la pantalla de carga y pulsa una tecla para continuar, o Esc para salir.

### Autor del contenido

Añade criaturas: las dibuja en los recursos gráficos del juego y las da de alta en el fichero JSON del catálogo. Hoy es el autor del proyecto.

## Glosario

- **Pantalla_De_Carga**: la escena que se muestra al arrancar, mientras dura la Carga y hasta que el Jugador continúa.
- **Carga**: la ejecución, en orden, de los Pasos_De_Carga.
- **Paso_De_Carga**: una unidad de trabajo de la Carga, con un nombre que ve el Jugador (por ejemplo, "Cargando criaturas"). En esta spec solo hay uno: cargar el Catálogo_De_Criaturas y elegir la Criatura_Elegida. La spec 002 añadirá el suyo.
- **Progreso**: el porcentaje de la Carga que muestra la Barra_De_Progreso, de 0 a 100.
- **Duración_Mínima**: el tiempo mínimo que se muestra la Pantalla_De_Carga, aunque la Carga termine antes, para que se pueda ver: 2 segundos.
- **Barra_De_Progreso**: el componente que dibuja el Progreso.
- **Criatura**: una imagen en pixel art con un identificador y un nombre. No tiene estadísticas ni comportamiento de juego.
- **Catálogo_De_Criaturas**: la lista de Criaturas entre las que se elige. Está en un fichero JSON de la carpeta de recursos del juego.
- **Criatura_Por_Defecto**: la Criatura que se usa cuando el Catálogo_De_Criaturas no se puede usar. Está definida en el código y dibujada en los Recursos_Gráficos.
- **Criatura_Elegida**: la Criatura que se muestra en la Pantalla_De_Carga.
- **Semilla**: el valor inicial de la aleatoriedad. Con la misma Semilla y el mismo catálogo, la elección es la misma.
- **Fotograma_De_Animación**: cada una de las imágenes de una Criatura que se alternan al caminar. Una Criatura tiene uno o dos.
- **Zona_De_Paseo**: la franja horizontal de la pantalla por la que camina la Criatura_Elegida.
- **Recursos_Gráficos**: el fichero `.pyxres` del juego.
- **Banco_De_Imágenes**: cada una de las imágenes de 256 × 256 píxeles de los Recursos_Gráficos, donde están dibujadas las Criaturas.
- **Escena_Siguiente**: la escena a la que se pasa al continuar. En esta spec es una escena provisional, que avisa de que viene más y se cierra con Esc. La spec 002 la sustituye por la cuadrícula.

## Puntos de duda o ambigüedades

### 1. Qué hay después de la Pantalla_De_Carga en esta spec

**Descripción:** la cuadrícula llega con la spec 002. Hasta entonces no hay Escena_Siguiente.

**Impacto:** el requisito 4 y la prueba manual del final.

**Opciones a considerar:**
- (propuesta) Una Escena_Siguiente provisional, con el texto "Próximamente" y Esc para salir. La spec 002 la sustituye por la cuadrícula.
- Cerrar el juego al continuar.

### 2. Teclas para continuar

**Descripción:** con qué teclas continúa el Jugador cuando la Carga ha terminado.

**Impacto:** el requisito 4 y el texto del aviso.

**Opciones a considerar:**
- (propuesta) Intro y Espacio. El mando, más adelante.
- Cualquier tecla.

### 3. Duración_Mínima

**Descripción:** hoy la Carga es casi instantánea. Sin un tiempo mínimo, la pantalla apenas se vería.

**Impacto:** el requisito 2.

**Opciones a considerar:**
- (propuesta) 2 segundos.
- Otro valor.
- Sin Duración_Mínima.

### 4. Idioma de los textos

**Descripción:** los textos que ve el Jugador ("Cargando criaturas", "Pulsa Intro para continuar"…).

**Impacto:** los requisitos 1 y 4.

**Opciones a considerar:**
- (propuesta) En español, todos juntos en un solo módulo de `presentation/`, para poder traducirlos después sin buscarlos por el código.
- En inglés.

### 5. Tamaño de las criaturas

**Descripción:** a más píxeles, más detalle. Los límites son el tamaño de los Bancos_De_Imágenes (256 × 256), la paleta de 16 colores de Pyxel y el tamaño de la ventana, que se decide en `design.md`.

**Impacto:** el dibujo de la Criatura_Por_Defecto, la validación del catálogo (requisito 6) y la Zona_De_Paseo.

**Opciones a considerar:**
- (propuesta) La Criatura_Por_Defecto, de 32 × 32 píxeles. El catálogo admite criaturas de 16 a 64 píxeles de lado, en múltiplos de 8, así que cada monstruo futuro puede tener su tamaño.
- Todas de 16 × 16, el tamaño clásico de una casilla.
- Todas de 64 × 64, con más detalle, pero ocupan mucho en una ventana pequeña.

### 6. Límites del Catálogo_De_Criaturas

**Descripción:** límites que protegen al juego de un fichero dañado o enorme.

**Impacto:** el requisito 6.

**Opciones a considerar:**
- (propuesta) Como máximo 64 KB y 100 criaturas. Identificador de 1 a 32 caracteres (`a-z`, `0-9`, `_` y `-`), único. Nombre de 1 a 24 caracteres imprimibles. Uno o dos Fotogramas_De_Animación, del tamaño del punto 5, dentro de un Banco_De_Imágenes.
- Otros límites.

### 7. Qué hacer si una sola criatura del catálogo no es válida

**Descripción:** el catálogo puede tener criaturas válidas y otras que no.

**Impacto:** el requisito 6.

**Opciones a considerar:**
- (propuesta) Descartar el catálogo entero, usar la Criatura_Por_Defecto y registrar el motivo en el log. Así el error se ve enseguida y nunca se usa un fichero a medias.
- Saltar solo las criaturas no válidas.

### 8. De dónde sale la Semilla

**Descripción:** la elección tiene que ser al azar en el juego y reproducible en los tests.

**Impacto:** el requisito 3.

**Opciones a considerar:**
- (propuesta) En el juego, una Semilla distinta en cada arranque, que da el sistema operativo; en los tests, una fija. Sin opción de configuración, porque hoy nadie la necesita.
- Una Semilla configurable.

## Requisitos

### Requisito 1: Mostrar la Pantalla_De_Carga al arrancar

**Tipo:** Funcional

**Historia de usuario:** Como Jugador, quiero ver una pantalla de carga al abrir el juego, para saber que está arrancando.

#### Criterios de aceptación

1. CUANDO el Jugador arranque el juego, EL Sistema DEBERÁ abrir una ventana con el título "Realmsmith" y mostrar la Pantalla_De_Carga.
2. MIENTRAS se muestre la Pantalla_De_Carga, EL Sistema DEBERÁ mostrar el nombre del juego y la Barra_De_Progreso.
3. MIENTRAS la Carga no haya terminado, EL Sistema DEBERÁ mostrar el nombre del Paso_De_Carga en curso.
4. MIENTRAS haya una Criatura_Elegida, EL Sistema DEBERÁ mostrarla en la Zona_De_Paseo.

### Requisito 2: Progreso de la Carga

**Tipo:** Funcional

**Historia de usuario:** Como Jugador, quiero ver cuánto falta, para saber que el juego no se ha quedado colgado.

#### Criterios de aceptación

1. EL Sistema DEBERÁ ejecutar los Pasos_De_Carga uno detrás de otro, en el orden definido, y como mucho uno por cada fotograma de pantalla.
2. EL Sistema DEBERÁ calcular el Progreso como el menor de dos valores: la fracción de Pasos_De_Carga terminados y la fracción de la Duración_Mínima transcurrida, de 0 a 100.
3. CUANDO se hayan terminado todos los Pasos_De_Carga y haya transcurrido la Duración_Mínima, EL Sistema DEBERÁ dar la Carga por terminada, con el Progreso a 100.
4. SI el reloj devuelve un instante anterior al de la lectura previa, EL Sistema DEBERÁ mantener el Progreso que ya mostraba, para que nunca disminuya.
5. SI no hay ningún Paso_De_Carga, EL Sistema DEBERÁ calcular el Progreso solo con el tiempo transcurrido.

### Requisito 3: Elegir la criatura

**Tipo:** Funcional

**Historia de usuario:** Como Jugador, quiero ver criaturas distintas en la pantalla de carga, para que no sea siempre igual.

#### Criterios de aceptación

1. CUANDO se ejecute el Paso_De_Carga de las criaturas, EL Sistema DEBERÁ elegir al azar una Criatura del Catálogo_De_Criaturas, con la misma probabilidad para todas.
2. CUANDO se use la misma Semilla con el mismo Catálogo_De_Criaturas, EL Sistema DEBERÁ elegir la misma Criatura.
3. SI el Catálogo_De_Criaturas tiene una sola Criatura, EL Sistema DEBERÁ elegir esa.
4. SI el Catálogo_De_Criaturas no se puede usar (requisito 6), EL Sistema DEBERÁ elegir la Criatura_Por_Defecto.

### Requisito 4: Continuar y salir

**Tipo:** Funcional

**Historia de usuario:** Como Jugador, quiero decidir cuándo continuar, para entrar cuando esté listo.

#### Criterios de aceptación

1. CUANDO la Carga haya terminado, EL Sistema DEBERÁ mostrar el aviso "Pulsa Intro para continuar" en lugar del nombre del Paso_De_Carga.
2. CUANDO el Jugador pulse Intro o Espacio con la Carga terminada, EL Sistema DEBERÁ pasar a la Escena_Siguiente.
3. SI el Jugador pulsa Intro o Espacio antes de que termine la Carga, EL Sistema DEBERÁ ignorarlo.
4. CUANDO el Jugador pulse Esc, en cualquier momento, EL Sistema DEBERÁ cerrar el juego.

### Requisito 5: La criatura camina

**Tipo:** Funcional

**Historia de usuario:** Como Jugador, quiero ver moverse a la criatura, para que la espera sea más amena.

#### Criterios de aceptación

1. MIENTRAS se muestre la Criatura_Elegida, EL Sistema DEBERÁ desplazarla en horizontal, a velocidad constante y sin salir de la Zona_De_Paseo.
2. CUANDO la Criatura_Elegida llegue a un extremo de la Zona_De_Paseo, EL Sistema DEBERÁ cambiar su sentido y dibujarla mirando hacia donde camina.
3. MIENTRAS la Criatura_Elegida camine, EL Sistema DEBERÁ alternar sus dos Fotogramas_De_Animación a un ritmo constante.
4. SI la Criatura_Elegida solo tiene un Fotograma_De_Animación, EL Sistema DEBERÁ mostrar siempre ese.

### Requisito 6: Catálogo de criaturas validado

**Tipo:** Seguridad

**Historia de usuario:** Como Autor del contenido, quiero añadir criaturas editando un fichero, y como Jugador, quiero que un fichero dañado no rompa el juego.

#### Criterios de aceptación

1. EL Sistema DEBERÁ leer el Catálogo_De_Criaturas de un fichero JSON de la carpeta de recursos del juego y validarlo contra su esquema antes de usar ninguna Criatura.
2. SI el fichero no existe, no es JSON válido, no cumple el esquema o supera los límites de tamaño, de número de criaturas o de longitud de los textos, EL Sistema DEBERÁ descartarlo entero y usar la Criatura_Por_Defecto.
3. SI dos Criaturas tienen el mismo identificador, o algún Fotograma_De_Animación tiene un tamaño no admitido o queda fuera de su Banco_De_Imágenes, EL Sistema DEBERÁ descartar el catálogo entero y usar la Criatura_Por_Defecto.
4. SI la ruta del catálogo apunta fuera de la carpeta de recursos del juego, EL Sistema DEBERÁ rechazarla sin abrir el fichero.
5. CUANDO el Sistema descarte el catálogo, EL Sistema DEBERÁ registrar el motivo en el log, sin el contenido del fichero, y seguir con la Pantalla_De_Carga sin mostrar el error al Jugador.

### Requisito 7: Errores sin detalles para el Jugador

**Tipo:** Seguridad

**Historia de usuario:** Como Jugador, quiero un mensaje claro si algo falla, sin datos técnicos que no entiendo.

#### Criterios de aceptación

1. SI los Recursos_Gráficos no se pueden cargar, EL Sistema DEBERÁ mostrar un mensaje de error genérico, sin detalles técnicos, y registrar el detalle en el log.
2. SI se produce cualquier otro error inesperado, EL Sistema DEBERÁ mostrar el mismo mensaje genérico, sin la traza, y registrar el detalle en el log.

## Decisiones

Tomadas por `rogermasias` el 2026-12-28 ([decisión 0033](../../docs/decisiones/0033-esqueleto-andante-pantalla-de-carga.md)):
- El esqueleto andante de la tarea 10 se divide en dos specs: esta, `pantalla-de-carga`, y después `002-movimiento-en-cuadricula`, cuando esta esté integrada.
- La pantalla muestra la criatura caminando y una barra de progreso; al terminar, el Jugador continúa con una tecla.
- La criatura es solo una imagen con un nombre (decisión 0008).
- La elección al azar entra ya, con un catálogo de una sola criatura.
- La Criatura_Por_Defecto la dibuja Claude: es provisional, en pixel art y con la paleta de Pyxel, y el autor la puede sustituir sin tocar el código.

Puntos de duda, resueltos por `rogermasias` el 2026-12-28, que aceptó todas las propuestas:
1. Después de la Pantalla_De_Carga, una Escena_Siguiente provisional, que avisa de que viene más y se cierra con Esc. La spec 002 la sustituye por la cuadrícula.
2. Se continúa con Intro o Espacio. El mando, más adelante.
3. Duración_Mínima de 2 segundos.
4. Textos en español, todos juntos en un solo módulo de `presentation/`.
5. La Criatura_Por_Defecto, de 32 × 32 píxeles. El catálogo admite criaturas de 16 a 64 píxeles de lado, en múltiplos de 8.
6. Catálogo de 64 KB y 100 criaturas como máximo. Identificador de 1 a 32 caracteres (`a-z`, `0-9`, `_` y `-`), único. Nombre de 1 a 24 caracteres imprimibles. Uno o dos Fotogramas_De_Animación, del tamaño del punto 5, dentro de un Banco_De_Imágenes.
7. Si una criatura no es válida, se descarta el catálogo entero y se usa la Criatura_Por_Defecto.
8. En el juego, una Semilla distinta en cada arranque, que da el sistema operativo; en los tests, una fija. Sin opción de configuración.
