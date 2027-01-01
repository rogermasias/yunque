# Ficha — inicio-de-sesion, tarea 08

**Spec:** `specs/003-inicio-de-sesion/` · **Tarea:** 08 de `tasks.md` · **Fecha:** 2027-01-01 · **Usuario:** `rogermasias`

## Objetivo

Conectar el inicio de sesión en el juego: carga → inicio de sesión → pantalla provisional, con la cuenta de desarrollo creada desde las variables de entorno. Y explicar cómo arrancar.

## Criterios

Texto literal de `requirements.md`:

- `inicio-de-sesion R1.1`: CUANDO el Jugador continúe después de la carga, EL Sistema DEBERÁ mostrar la Pantalla_De_Inicio_De_Sesión.
- `inicio-de-sesion R1.2`: CUANDO el Jugador envíe un Correo y una Contraseña que correspondan a una Cuenta, EL Sistema DEBERÁ pasar a la pantalla provisional.
- `inicio-de-sesion R1.6`: EL Sistema DEBERÁ comprobar los datos sin usar la red.
- `inicio-de-sesion R4.1`: CUANDO arranque el juego, EL Sistema DEBERÁ crear la Cuenta_De_Desarrollo con `YUNQUE_DEV_EMAIL` y `YUNQUE_DEV_PASSWORD`.

Con el juego ya conectado, se comprueban también de punta a punta: R4.2 y R4.3 (sin variables, el juego se abre, avisa en pantalla y en el log y no deja pasar) y R5.3 (ni correo, ni contraseña, ni hash en la salida del juego).

## Capas y ficheros

| Capa | Fichero | Nuevo o existente | Qué cambia |
|---|---|---|---|
| composition root | `game/src/yunque/main.py` | Existente | Las conexiones |
| tests | `game/tests/integration/test_main.py` y, si hace falta, ficheros de integración nuevos | — | Ver "Tests" |
| documentación | `README.md`, `docs/entorno/sin-uv.md`, `.env.example` | Existentes | Cómo arrancar (lo escribe el especificador) |

## Interfaz

Sin módulos ni símbolos nuevos: `main` y `_first_scene` siguen como están por fuera.

En `_first_scene`, dentro del mismo `try` que ya existe (un fallo al preparar enseña el error genérico):

- `Argon2PasswordHasher()`;
- `development_credentials(os.environ, hasher)`;
- `InMemoryCredentialStore` con esa credencial, o vacío;
- **un solo** `LogIn`, con **un solo** `AttemptLimiter(MonotonicClock())`, por ejecución: la espera no puede reiniciarse al construir otra escena;
- `LoadingScene(..., next_scene=lambda: LogInScene(log_in, translator, next_scene=lambda: ComingSoonScene(translator)), ...)`.

El juego no lee el fichero `.env`: las variables las carga uv (`--env-file .env`) o la terminal.

## Tests

| Criterio | Tipo | Qué comprueba | Casos límite y de error |
|---|---|---|---|
| R1.1 | Integración | El juego real, sin ventana: tras la carga aparece el inicio de sesión | En `es-ES` y `en-US` |
| R1.2, R4.1 | Integración | Con las variables definidas, se escriben los datos (`pyxel.set_input_text`), se pulsa Tab e Intro y se llega a la pantalla provisional | Datos erróneos no pasan |
| R1.6 | Seguridad | Se entra con la red bloqueada (`socket`) | — |
| R4.2, R4.3 | Integración | Sin variables, `no_account` y el aviso en el log; no se pasa | Variables de entorno del equipo: cada test fija las suyas o las quita, nunca depende de las que haya |
| R5.3 | Seguridad | Ni el correo, ni la contraseña, ni el hash en la salida estándar ni en la de errores | — |
| Un solo límite | Integración | 5 fallos en el juego real enseñan la espera | — |
| Errores | Integración | Un fallo al preparar el hash, la cuenta o el `LogIn` enseña el error genérico (pantalla-de-carga R7.1), sin el detalle en pantalla | — |

**Tests existentes de las specs 001 y 002** (`test_main.py`) que esperan "Próximamente" justo después de la carga: se adaptan porque ahora está el inicio de sesión en medio, con aprobación del autor en `design.md`. **No se les quita ninguna comprobación**: lo que comprobaban de la pantalla provisional se sigue comprobando, después de entrar.

Los datos de los tests: correos `@example.com` y contraseñas inventadas, escritos de forma que detect-secrets no los tome por secretos, sin `pragma` ni cambios en `.secrets.baseline`.

## Fuera de alcance

- La nota sobre la Escena_Siguiente en la spec 001 (tarea 10).

## Seguridad

Es donde se conectan las variables de entorno con la comprobación. Controles: ninguna contraseña en el código (A02), un solo limitador (A07), nada sensible en el log (A09) y un fallo al preparar no deja entrar (A10).

## Evaluación (decisión 0031)

| Especialista | ¿Actúa? | Por qué |
|---|---|---|
| `evaluador-arquitectura` | Sí | Composition root |
| `evaluador-seguridad` | Sí | Configuración, usuarios y contraseñas |

## Registro del bucle

| Vuelta | Paso | Rol | Resultado | Hallazgos |
|---|---|---|---|---|
| 0 | Rojo | `tester` | 24 tests fallan porque `main.py` no conecta el inicio de sesión. Sin paso de interfaz | — |
| 0 | Verde | `generador` | `main.py` conectado, con un helper privado, `_build_log_in`; 1140 tests | — |
| 0 | Verificación | `tester` | 3 tests más; 1143 en verde, quality gate en verde | T1, T2 |
| 0 | Panel | `evaluador`, `evaluador-arquitectura`, `evaluador-seguridad` | Sin hallazgos nuevos | A1 (igual que T1) |
| 1 | Corrección | especificador | Las instrucciones de arranque (`README.md`, `.env.example`, `sin-uv.md`) | — |
| 1 | Revisión | `verificador` | T1 y T2 corregidos | Ninguno |

**Veredictos del verificador:**

| Id | Veredicto | Evidencia | Qué se hizo |
|---|---|---|---|
| T1 (y A1) | Confirmado (importante) | Sin `.env`, `uv run --env-file .env` termina con error; el README decía que el juego se abría | Texto corregido |
| T2 | Confirmado (importante) | Una contraseña con apóstrofo hace que uv no lea la línea y la muestre en la terminal | Avisado en los tres documentos |

**Pendiente para el autor:**

- Como aprobaste en el diseño, cuatro tests de las specs 001 y 002 pasan ahora por el inicio de sesión. No pierden comprobaciones; en dos de ellos, la pantalla provisional se mira en 11 fotogramas en vez de 16.
- Probar a mano el arranque sin uv, que la cabecera de `sin-uv.md` da todavía por no probado (tarea 11).
- La sección «Comandos» de `CLAUDE.md` sigue con la orden sin `--env-file .env` (tarea 10).
- Menor: un `.env` guardado como UTF-8 con BOM no lo lee uv, y el juego avisa de que no hay cuenta.

**Commit de la tarea:** `feat: inicio de sesión conectado al juego`
