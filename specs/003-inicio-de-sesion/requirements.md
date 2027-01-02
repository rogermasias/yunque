# Documento de requisitos — Inicio de sesión

| | |
|---|---|
| **Fase** | Fase 0 – Cimientos |
| **Estado** | Implementado |
| **Fecha** | 2026-12-30 |
| **Aprobado por** | `rogermasias` (2026-12-30; R5.6 y R5.7, el 2027-01-01; cambio de R2.3, el 2027-01-02) |

## Introducción

El jugador entra en el juego con su correo y su contraseña. Los datos se comprueban en su equipo, sin red.

Las cuentas viven en memoria, como las criaturas y los textos. Más adelante estarán en SQLite, sin cambiar la pantalla ni las reglas. Como en memoria se pierden al cerrar, la cuenta con la que se entra es de desarrollo y se crea en cada arranque ([decisión 0038](../../docs/decisiones/0038-inicio-de-sesion-local.md)).

**Fuera de alcance:** crear cuentas, cambiar o recuperar la contraseña, recordar la sesión, cerrarla, SQLite, la cuenta del servidor (decisiones 0006 y 0019), pegar desde el portapapeles y usar el ratón.

## Actores

### Jugador

Escribe su correo y su contraseña para entrar.

### Desarrollador

Define la Cuenta_De_Desarrollo en su equipo. Hoy es el autor del proyecto.

## Glosario

- **Usuario**: quien juega. Tiene un identificador propio, que no cambia, y un Correo.
- **Correo**: la dirección con la que se identifica el Usuario, ya normalizada (sin espacios alrededor y en minúsculas).
- **Contraseña**: el secreto que escribe el Jugador. Nunca se guarda.
- **Hash_De_Contraseña**: el resultado de aplicar a la Contraseña una función lenta y sin vuelta atrás, Argon2id, con una sal aleatoria. Permite comprobar la Contraseña, pero no recuperarla. No es cifrado, porque lo cifrado se puede descifrar.
- **Cuenta**: un Usuario y su Hash_De_Contraseña.
- **Cuenta_De_Desarrollo**: la única Cuenta de esta spec. Sale de las variables de entorno `YUNQUE_DEV_EMAIL` y `YUNQUE_DEV_PASSWORD`.
- **Pantalla_De_Inicio_De_Sesión**: la pantalla con los campos de Correo y Contraseña.
- **Campo_Activo**: el campo en el que se escribe.
- **Intento_Fallido**: un envío con los dos campos rellenos cuyos datos no corresponden a ninguna Cuenta.
- **Espera**: el tiempo durante el que no se comprueban datos, después de varios Intentos_Fallidos.
- **Atajos_De_Captura**: los atajos propios de Pyxel que guardan en el escritorio una imagen (Alt+1) o un vídeo de los últimos segundos (Alt+3). En un teclado español, AltGr cuenta como Alt.

Textos nuevos (spec [002](../002-textos-multiidioma/requirements.md)):

| Identificador_De_Texto | `es-ES` | `en-US` |
|---|---|---|
| `log_in_title` | Iniciar sesión | Log in |
| `email_label` | Correo | Email |
| `password_label` | Contraseña | Password |
| `log_in_help` | Tab cambia de campo. Intro entra. | Tab switches field. Enter logs in. |
| `credentials_required` | Escribe el correo y la contraseña | Enter your email and password |
| `wrong_credentials` | Correo o contraseña incorrectos | Wrong email or password |
| `too_many_attempts` | Demasiados intentos. Segundos de espera: | Too many attempts. Seconds to wait: |
| `no_account` | No hay ninguna cuenta configurada | No account is set up |

## Puntos de duda o ambigüedades

Todos están resueltos en "Decisiones".

### 1. Qué pasa si falta la Cuenta_De_Desarrollo

**Descripción:** quien descargue el proyecto no tendrá las variables de entorno.

**Impacto:** el requisito 4.

**Opciones a considerar:**
- (propuesta) El juego se abre y la pantalla avisa de que no hay ninguna cuenta configurada. El log dice qué variable falta o no es válida, sin su valor, y el README explica cómo ponerla.
- No abrir el juego.
- Entrar sin cuenta. Contradice que el inicio de sesión sea obligatorio.

### 2. Cuándo se espera después de fallar

**Descripción:** sin límite, se pueden probar contraseñas sin parar.

**Impacto:** el requisito 6.

**Opciones a considerar:**
- (propuesta) A los 5 Intentos_Fallidos seguidos, una Espera de 30 segundos. Cada fallo posterior la duplica, hasta 5 minutos.
- Una Espera fija de 30 segundos cada 5 fallos.
- Cerrar el juego.

### 3. Ver la contraseña mientras se escribe

**Descripción:** con asteriscos es más fácil equivocarse.

**Impacto:** el requisito 2.

**Opciones a considerar:**
- (propuesta) Siempre oculta en esta spec. Enseñarla con una tecla sería un cambio pequeño más adelante.
- Una tecla para enseñarla.

### 4. Longitud mínima de la contraseña

**Descripción:** el inicio de sesión solo compara; quien elige la contraseña es quien crea la cuenta.

**Impacto:** el requisito 4.

**Opciones a considerar:**
- (propuesta) Sin mínimo aquí. La regla irá en la spec de crear cuentas.
- Exigir ya un mínimo a la Cuenta_De_Desarrollo.

### 5. Tamaño de la spec

**Descripción:** el juego todavía no sabe leer texto del teclado. Hace falta un campo de texto, que servirá también para otras pantallas.

**Impacto:** el requisito 2 y el número de tareas.

**Opciones a considerar:**
- (propuesta) Dejarlo aquí: sin él no hay inicio de sesión que probar, y sin inicio de sesión el campo no se usa en ningún sitio.
- Una spec previa, solo con el campo de texto.

## Requisitos

### Requisito 1: Entrar en el juego

**Tipo:** Funcional

**Historia de usuario:** Como Jugador, quiero entrar con mi correo y mi contraseña, para jugar con mi cuenta.

#### Criterios de aceptación

1. CUANDO el Jugador continúe después de la carga, EL Sistema DEBERÁ mostrar la Pantalla_De_Inicio_De_Sesión.
2. CUANDO el Jugador envíe un Correo y una Contraseña que correspondan a una Cuenta, EL Sistema DEBERÁ pasar a la pantalla provisional.
3. SI los datos enviados no corresponden a ninguna Cuenta, EL Sistema DEBERÁ seguir en la Pantalla_De_Inicio_De_Sesión y mostrar `wrong_credentials`.
4. SI el Jugador envía con algún campo vacío, EL Sistema DEBERÁ mostrar `credentials_required`, sin contarlo como Intento_Fallido.
5. MIENTRAS el Jugador no haya entrado, EL Sistema DEBERÁ impedir el paso a la pantalla provisional.
6. EL Sistema DEBERÁ comprobar los datos sin usar la red.
7. MIENTRAS se muestre la Pantalla_De_Inicio_De_Sesión, EL Sistema DEBERÁ mostrar sus textos en el Idioma_Activo.

### Requisito 2: Escribir los datos

**Tipo:** Funcional

**Historia de usuario:** Como Jugador, quiero rellenar los campos con el teclado, para no necesitar nada más.

#### Criterios de aceptación

1. CUANDO se abra la Pantalla_De_Inicio_De_Sesión, EL Sistema DEBERÁ poner el campo del Correo como Campo_Activo.
2. CUANDO el Jugador escriba, EL Sistema DEBERÁ añadir los caracteres al final del Campo_Activo, incluidos el espacio, `@`, las tildes y la `ñ`.
3. CUANDO el Jugador pulse Tab, EL Sistema DEBERÁ pasar al siguiente elemento y señalar cuál es: del Correo a la Contraseña y, de ella, a los Botones visibles de la Toolbar (spec [004](../004-toolbar/requirements.md)), si los hay, antes de volver al Correo.
4. CUANDO el Jugador pulse Retroceso, EL Sistema DEBERÁ borrar el último carácter del Campo_Activo, y seguir borrando mientras la tecla siga pulsada.
5. CUANDO el Jugador pulse Intro, EL Sistema DEBERÁ enviar los datos desde cualquiera de los dos campos.
6. EL Sistema DEBERÁ mostrar la Contraseña como un asterisco por carácter.
7. SI un campo ha llegado a su máximo (254 caracteres el Correo y 128 la Contraseña), EL Sistema DEBERÁ no añadir más.
8. SI el texto no cabe en el campo, EL Sistema DEBERÁ mostrar su parte final.

### Requisito 3: Identificar al Usuario

**Tipo:** Funcional

**Historia de usuario:** Como Jugador, quiero que se me reconozca aunque escriba el correo con mayúsculas, para no fallar por un detalle.

#### Criterios de aceptación

1. EL Sistema DEBERÁ normalizar el Correo: quitar los espacios de alrededor y pasarlo a minúsculas.
2. SI un Correo no tiene la forma `parte@dominio`, tiene espacios dentro o pasa de 254 caracteres, EL Sistema DEBERÁ rechazarlo.
3. SI el Jugador envía un Correo que no es válido, EL Sistema DEBERÁ responder como en el criterio 3 del requisito 1.
4. EL Sistema DEBERÁ dar a cada Usuario un identificador que no dependa de su Correo.
5. SI dos Cuentas tienen el mismo Correo normalizado, EL Sistema DEBERÁ rechazar el conjunto de Cuentas.

### Requisito 4: Preparar la Cuenta_De_Desarrollo

**Tipo:** Funcional

**Historia de usuario:** Como Desarrollador, quiero definir la cuenta en mi equipo, para no tener contraseñas en el repositorio.

#### Criterios de aceptación

1. CUANDO arranque el juego, EL Sistema DEBERÁ crear la Cuenta_De_Desarrollo con `YUNQUE_DEV_EMAIL` y `YUNQUE_DEV_PASSWORD`.
2. SI falta alguna de las dos variables, está vacía, el Correo no es válido o la Contraseña pasa de 128 caracteres, EL Sistema DEBERÁ abrirse sin ninguna Cuenta y registrar en el log qué variable falla, sin su valor.
3. MIENTRAS no haya ninguna Cuenta, EL Sistema DEBERÁ mostrar `no_account` en la Pantalla_De_Inicio_De_Sesión.
4. EL Repositorio DEBERÁ incluir un `.env.example` con el nombre de las dos variables y sin valores, y excluir `.env`.

### Requisito 5: Proteger la Contraseña

**Tipo:** Seguridad

**Historia de usuario:** Como Jugador, quiero que nadie pueda saber mi contraseña, ni siquiera viendo lo que guarda el juego.

#### Criterios de aceptación

1. EL Sistema DEBERÁ guardar de la Contraseña solo su Hash_De_Contraseña, calculado con Argon2id y una sal aleatoria distinta en cada Cuenta.
2. EL Sistema DEBERÁ calcular el Hash_De_Contraseña con unos parámetros iguales o superiores al mínimo de OWASP: 19 MiB de memoria, 2 pasadas y 1 hilo.
3. EL Sistema DEBERÁ no escribir nunca la Contraseña, el Hash_De_Contraseña ni el Correo en el log ni en los mensajes de error.
4. CUANDO se comprueben unos datos, EL Sistema DEBERÁ vaciar el campo de la Contraseña, sean correctos o no.
5. SI un Hash_De_Contraseña está dañado o no se puede comprobar, EL Sistema DEBERÁ denegar la entrada y registrarlo en el log, sin su valor.
6. MIENTRAS se muestre la Pantalla_De_Inicio_De_Sesión, EL Sistema DEBERÁ anular los Atajos_De_Captura, salvo si AltGr o Alt y el número llegan en el mismo fotograma ([decisión 0039](../../docs/decisiones/0039-capturas-de-pyxel-en-el-inicio-de-sesion.md)).
7. CUANDO el Jugador salga de la Pantalla_De_Inicio_De_Sesión, EL Sistema DEBERÁ no conservar imágenes de ella en la grabación de pantalla.

### Requisito 6: Dificultar que se adivine una Cuenta

**Tipo:** Seguridad

**Historia de usuario:** Como Jugador, quiero que no se pueda entrar en mi cuenta a base de probar.

#### Criterios de aceptación

1. EL Sistema DEBERÁ mostrar el mismo mensaje cuando el Correo no existe y cuando la Contraseña no es correcta.
2. SI el Correo no existe o no es válido, EL Sistema DEBERÁ hacer igualmente una comprobación con Argon2id y los mismos parámetros, para que el tiempo de respuesta no revele qué Correos existen.
3. CUANDO haya 5 Intentos_Fallidos seguidos, con cualquier Correo, EL Sistema DEBERÁ iniciar una Espera de 30 segundos.
4. CUANDO haya otro Intento_Fallido después de una Espera, EL Sistema DEBERÁ iniciar otra del doble de duración, hasta un máximo de 5 minutos.
5. MIENTRAS dure la Espera, EL Sistema DEBERÁ no comprobar ningún dato y mostrar `too_many_attempts` con los segundos que faltan.
6. CUANDO el Jugador entre, EL Sistema DEBERÁ poner a cero los Intentos_Fallidos y la duración de la Espera.

## Decisiones

Tomadas por `rogermasias` el 2026-12-30 ([decisión 0038](../../docs/decisiones/0038-inicio-de-sesion-local.md)):
- Se entra con correo y contraseña, comprobados en local, y las cuentas viven en memoria.
- La Cuenta_De_Desarrollo sale de variables de entorno. Crear cuentas será otra spec.
- La Contraseña se protege con Argon2id.
- El inicio de sesión es obligatorio.

Puntos de duda, con las cinco propuestas aceptadas por `rogermasias` el 2026-12-30:
1. Sin Cuenta_De_Desarrollo, el juego se abre y avisa. El log dice qué variable falla, sin su valor.
2. A los 5 fallos seguidos, 30 segundos de Espera; cada fallo posterior la duplica, hasta 5 minutos.
3. La Contraseña siempre está oculta.
4. Sin longitud mínima aquí; irá en la spec de crear cuentas.
5. El campo de texto se hace en esta spec.

Añadido por `rogermasias` el 2027-01-01, tras el panel final ([decisión 0039](../../docs/decisiones/0039-capturas-de-pyxel-en-el-inicio-de-sesion.md)): los Atajos_De_Captura se anulan solo en el inicio de sesión (R5.6 y R5.7), sin prohibir caracteres, y se acepta el caso del mismo fotograma.

Cambiado por `rogermasias` el 2027-01-02, con la spec [004](../004-toolbar/requirements.md): Tab pasa también por los Botones de la Toolbar (R2.3). Se implementa en esa spec.
