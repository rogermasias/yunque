# 0038 — Inicio de sesión local, con Argon2id y una cuenta de desarrollo

| | |
|---|---|
| **Estado** | Sustituida en parte por [0040](0040-toolbar-como-spec-004.md) |
| **Fecha** | 2026-12-30 |
| **Tipo** | Seguridad |
| **Fase** | Fase 0 – Cimientos |
| **Decidido por** | Autor: pidió el inicio de sesión como spec 003 y eligió la cuenta de desarrollo, Argon2id y que sea obligatorio |
| **Usuario** | `rogermasias` |

## Contexto

El autor quiere que el jugador entre con su correo y su contraseña, comprobados en su equipo, y que la contraseña esté muy bien protegida. Las cuentas viven en memoria hasta que llegue SQLite ([0017](0017-dos-bases-de-datos.md)), así que se pierden al cerrar el juego: hace falta una cuenta con la que entrar en cada arranque, sin dejar una contraseña en el repositorio.

## Decisión

1. **La contraseña no se guarda ni se cifra: se guarda su hash**, calculado con **Argon2id** y una sal aleatoria por cuenta. Los parámetros, como mínimo, los de OWASP. La función va detrás de un puerto y sus parámetros, dentro de cada hash, para poder cambiarlos.
2. **Dependencia nueva: `argon2-cffi`** (licencia MIT, 0 €), solo en `infrastructure/`. Se instala, con la confirmación del autor, al implementar la spec.
3. **Las cuentas, en memoria y detrás de un puerto.** SQLite será otro adaptador.
4. **Una cuenta de desarrollo**, que sale de las variables de entorno `YUNQUE_DEV_EMAIL` y `YUNQUE_DEV_PASSWORD`. Crear cuentas será otra spec.
5. **El inicio de sesión es obligatorio** y no necesita red.
6. **No es la cuenta del servidor.** Las de la API ([0006](0006-backend-fastapi.md) y [0019](0019-api-rest-publica.md)) se diseñan en su fase, y el hash local nunca se envía.
7. **La spec 003 es `inicio-de-sesion`** y el movimiento por la cuadrícula pasa a ser `004-movimiento-en-cuadricula`. Solo en esto, sustituye en parte a la [0036](0036-specs-pequenas.md).

**Riesgos que se aceptan:**
- El inicio de sesión separa jugadores, pero no protege frente a quien controla el equipo o modifica el código.
- La espera después de varios fallos se reinicia al cerrar el juego.
- Python no permite borrar con garantía una contraseña de la memoria.

## Alternativas consideradas

| Alternativa | Por qué no |
|---|---|
| Cifrar la contraseña | Lo cifrado se puede descifrar: quien consiga la clave las tiene todas |
| scrypt, de la biblioteca estándar | Es seguro y evita la dependencia, pero OWASP lo recomienda solo cuando no se puede usar Argon2id |
| Una cuenta fija en el código | Deja una contraseña conocida en el repositorio |
| Crear cuentas en la misma spec | Son dos cosas (0036), y sin SQLite habría que crear la cuenta en cada arranque |
| Poder entrar sin cuenta | Obliga a definir qué cambia para quien entra así, y eso es diseño del juego |

## Consecuencias

- **Positivas:** las contraseñas quedan protegidas desde el primer día, y pasar a SQLite no toca ni las reglas ni la pantalla.
- **Negativas o riesgos:** una dependencia más que vigilar, con una parte compilada. Quien descargue el proyecto tiene que definir las dos variables para pasar del inicio de sesión: se explicará en el README.

## Relacionado

[0004](0004-clean-architecture.md) · [0006](0006-backend-fastapi.md) · [0013](0013-ssdlc.md) · [0017](0017-dos-bases-de-datos.md) · [0019](0019-api-rest-publica.md) · [0027](0027-plan-de-salida-de-uv.md) · [0036](0036-specs-pequenas.md) · [specs/003-inicio-de-sesion](../../specs/003-inicio-de-sesion/requirements.md)
