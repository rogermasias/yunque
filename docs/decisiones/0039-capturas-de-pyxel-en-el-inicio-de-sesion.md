# 0039 — Capturas de Pyxel: protegidas las pantallas con datos sensibles

| | |
|---|---|
| **Estado** | Aceptada |
| **Fecha** | 2027-01-01 |
| **Tipo** | Seguridad |
| **Fase** | Fase 0 – Cimientos |
| **Decidido por** | Autor: quiso conservar las capturas de Pyxel y aprobó protegerlas solo en el inicio de sesión, con el riesgo que queda |
| **Usuario** | `rogermasias` |

## Contexto

Pyxel trae atajos propios: Alt+1 guarda una captura de la pantalla en el escritorio y Alt+3, un GIF de los últimos 10 segundos. En Windows toma AltGr por Alt, así que en un teclado español escribir `|` (AltGr+1) o `#` (AltGr+3) en el inicio de sesión guarda, sin avisar, una imagen con el correo a la vista y la longitud de la contraseña. No hay forma de desactivar los atajos. El panel final de la spec 003 lo reprodujo.

## Decisión

1. **Una escena con datos sensibles se declara privada.** Mientras está activa, en cada fotograma y antes de procesar la entrada, el juego suelta la tecla Alt y descarta la grabación de pantalla.
2. Hoy es privada la pantalla de inicio de sesión. Lo serán las que muestren datos de una cuenta, como la de crearla.
3. **Las capturas se conservan en el resto del juego** y no se prohíbe ningún carácter en las contraseñas.

**Riesgos que se aceptan:**
- Si AltGr y el número llegan en el mismo fotograma (unos 33 ms, o más si el juego se detiene un momento), Pyxel guarda una imagen antes de que actúe nuestro código.
- Las capturas del sistema operativo quedan fuera del control del juego.
- Durante esas pantallas dejan de funcionar casi siempre los demás atajos de Pyxel con Alt.

## Alternativas consideradas

| Alternativa | Por qué no |
|---|---|
| Prohibir `#` y `\|` en las contraseñas | No evita la captura: Pyxel actúa al pulsar, antes de que el juego vea el carácter. Además, el correo puede llevarlos, otros teclados dan otros caracteres y las contraseñas no deben tener reglas de composición |
| No grabar nunca (`capture_sec=0`) | Quita el GIF en todo el juego y no evita la captura PNG |
| Aceptar el riesgo sin cambios | El fichero con el correo aparece sin que nadie lo pida, al escribir una contraseña normal |

## Consecuencias

- **Positivas:** las contraseñas pueden llevar cualquier carácter y el juego conserva las capturas.
- **Negativas o riesgos:** cada pantalla nueva con datos sensibles tiene que declararse privada. Los atajos reales no se pueden probar sin ventana: se prueban a mano.

## Relacionado

[0003](0003-pyxel-motor-de-juego.md) · [0013](0013-ssdlc.md) · [0038](0038-inicio-de-sesion-local.md) · [specs/003-inicio-de-sesion](../../specs/003-inicio-de-sesion/requirements.md)
