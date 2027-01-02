# Diseño — Toolbar

Requisitos: [requirements.md](requirements.md) · **Estado:** Aprobado · **Aprobado por:** `rogermasias` (2027-01-02)

## Resumen técnico

**Hay una sola barra en todo el juego.** Se crea una vez, al arrancar, con sus tres botones, y las pantallas comparten la misma. Cada pantalla solo le dice con parámetros qué enseñar: qué botones, si se ve el texto y si se ve la tecla. Para añadirla a otra pantalla no hay que tocar la barra: la pantalla la recibe y elige sus botones.

La barra sabe qué botón está señalado, marcado o con destello, y se dibuja sola.

El juego aprende a leer el ratón y tres teclas de función. Todo está en `presentation/`: no cambian las reglas del juego ni hay dependencias nuevas.

## Diseño por capas

Rutas relativas a `game/src/yunque/`.

| Capa | Fichero | Contenido |
|---|---|---|
| application | `translator.py` | Tres `TextId` nuevos |
| infrastructure | `builtin_translations.py` | Sus textos, en los dos idiomas |
| presentation | `shared/input.py` | `FunctionKey`, y el ratón y las teclas de función en `InputState` |
| presentation | `shared/toolbar.py` (nuevo) | `ToolbarItem`, `ToolbarStyle` y `Toolbar` |
| presentation | `icons.py` (nuevo) | Los tres Iconos y el Puntero, como `PixelSprite` |
| presentation | `game_toolbar.py` (nuevo) | `ToolbarButton`, con los botones del juego, y `build_game_toolbar`, que crea la barra |
| presentation | `scenes/coming_soon_scene.py` y `scenes/log_in_scene.py` | Reciben la barra, le dicen qué enseñar, la actualizan y la dibujan |
| presentation | `layout.py` | Alto y colores de la barra |
| — | `main.py` | Crea la barra, una vez, y la pasa a las pantallas |

### Entrada (`shared/input.py`)

```python
class FunctionKey(StrEnum):
    F2 = "F2"
    F3 = "F3"
    F4 = "F4"

@dataclass(frozen=True)
class InputState:
    ...                                                # lo que ya tiene
    pointer: tuple[int, int] | None = None             # None fuera de la ventana
    click: bool = False                                # botón izquierdo
    function_keys: frozenset[FunctionKey] = frozenset()
```

- `click` y `function_keys` salen de `pyxel.btnp` sin repetición: mantener pulsado cuenta una vez.
- Pyxel da posiciones negativas o mayores que la ventana cuando el ratón está fuera. `read_input` las convierte en `None`.

Comprobado en Pyxel 3.0.8, sin ventana: F2 y el clic llegan una sola vez aunque se mantengan, y F2 no escribe ningún texto.

### La barra (`shared/toolbar.py`)

```python
@dataclass(frozen=True)
class ToolbarItem:
    item_id: str
    icon: PixelSprite
    label: str
    key: FunctionKey          # su valor, "F2", es lo que se enseña
    frame: int = 0            # qué fotograma del icono se dibuja

class Toolbar:
    def __init__(self, items: Sequence[ToolbarItem], style: ToolbarStyle,
                 pointer_icon: PixelSprite, text_width: Callable[[str], int]) -> None: ...
    def show(self, visible: Collection[str], show_text: bool = False,
             show_shortcut: bool = True) -> None: ...        # lo llama cada pantalla al abrirse
    has_marked: bool
    def update(self, input_state: InputState) -> None: ...   # ratón, teclas y destello
    def mark_next(self) -> bool: ...    # False al pasar del último: no queda ninguno marcado
    def activate_marked(self) -> None: ...
    def draw(self, screen: Screen) -> None: ...
```

- **`show` cambia lo que se ve**, sin crear otra barra. Calcula las posiciones con el ancho de los textos y deja fuera los botones ocultos: ni ocupan sitio, ni responden a su tecla, ni entran en el recorrido de Tab. También quita la marca y el destello, para que no pasen de una pantalla a otra. Un identificador que no existe da un error.
- **Orden.** Los botones se dan una vez, al crear la barra, empezando por el de la derecha. El orden es el mismo en todas las pantallas.
- **Un botón** mide, de izquierda a derecha: 2 píxeles de margen, el icono (16), la etiqueta y la tecla, si se enseñan, con 2 píxeles delante de cada una, y otros 2 de margen. Entre botones y hasta el borde de la ventana hay 2 más. El ratón tiene en cuenta el rectángulo entero del botón.
- **Destello.** Un contador de 15 fotogramas, medio segundo a los 30 por segundo del juego. Solo hay uno, así que activar otro botón sustituye al anterior.
- **Si en el mismo fotograma se activan varios,** gana el último en este orden: clic, tecla e Intro.
- **Dibujo:** la franja; en cada botón, su fondo (destello antes que señalado), el borde si está marcado, el icono y los textos; y, al final, el puntero. Las escenas dibujan la barra lo último, para que el puntero quede por encima de todo.

`ToolbarStyle` agrupa el ancho, el alto y los colores, como `TextFieldStyle`.

Ancho con todo a la vista, medido con la fuente del juego: 69, 69 y 64 píxeles en español, y 74, 54 y 64 en inglés. Con las separaciones, 208 como máximo, de los 256 de la ventana.

### Los botones del juego (`game_toolbar.py`)

```python
class ToolbarButton(StrEnum):
    SETTINGS = auto()
    USER = auto()
    ONLINE = auto()

def build_game_toolbar(translator: Translator, text_width: Callable[[str], int],
                       online_enabled: bool = False) -> Toolbar: ...
```

Así la usa cada pantalla al abrirse:

```python
toolbar.show({ToolbarButton.SETTINGS})                                            # inicio de sesión
toolbar.show({ToolbarButton.SETTINGS, ToolbarButton.USER, ToolbarButton.ONLINE})  # Próximamente
```

El icono del modo online tiene dos fotogramas: desactivado, en gris, y activado. `online_enabled` elige cuál se ve.

### Aspecto (`layout.py`)

La barra mide 18 píxeles de alto, y el título de las pantallas empieza en el 24.

| Elemento | Color de la paleta |
|---|---|
| Franja | 0, negro |
| Icono, texto y tecla | 7, blanco |
| Icono desactivado | 13, gris |
| Fondo del botón señalado | 5, azul |
| Fondo del destello | 3, verde azulado |
| Borde del botón marcado | 10, amarillo, el del Campo_Activo |

### Escenas

`LogInScene` y `ComingSoonScene` ganan un parámetro opcional, `toolbar`, y reciben las dos la misma. Cada una llama a `show` al abrirse, con sus botones. Sin barra, funcionan como hasta ahora.

- **`ComingSoonScene`:** Tab marca el siguiente botón y, después del último, vuelve al primero. Intro activa el marcado.
- **`LogInScene`:** el campo activo puede ser ninguno, cuando hay un botón marcado. En ese caso no se escribe, no se borra y no se envía. Tab pasa por el correo, la contraseña y los botones visibles, y vuelve al correo. Sigue siendo una escena privada.

### Conexiones (`main.py`)

`main` crea la superficie de dibujo antes que las escenas y, con su `text_width`, la única barra del juego. La pasa al inicio de sesión y a «Próximamente».

## Flujo

```mermaid
sequenceDiagram
    participant J as Jugador
    participant I as read_input
    participant S as Escena
    participant T as Toolbar (única)
    S->>T: show, al abrirse, con sus botones
    J->>I: ratón, F2 a F4, Tab, Intro o texto
    I->>S: InputState
    S->>T: update: señalado, clic, teclas y destello
    alt Tab
        S->>T: mark_next, o el campo siguiente
    else Intro con un botón marcado
        S->>T: activate_marked
    else Intro sin botón marcado, en el inicio de sesión
        S->>S: envía los datos
    end
    S->>T: draw, después de la pantalla
```

## Seguridad (SSDLC)

| Activo | Amenaza (OWASP Top 10 2025) | Control | Criterio |
|---|---|---|---|
| La contraseña que se escribe | A06: al cambiar el recorrido de Tab, lo escrito acaba en otro campo, a la vista | Con un botón marcado no hay campo activo, y lo escrito se descarta | R6.1 |
| La cuenta | A07: activar un botón comprueba los datos o gasta un intento | Enviar exige un campo activo; activar un botón no llama a `LogIn` | R6.2, R6.3 |
| El correo en pantalla | A02: la barra hace que la pantalla deje de ser privada | `LogInScene` sigue siendo la escena, sin nada que la envuelva, y se prueba con la barra puesta | R6.4 |
| El juego | A10: el ratón fuera de la ventana o sin botones visibles provoca un error | Posición `None` fuera de la ventana y barra vacía admitida | R2.6, R3.2 |

No hay datos nuevos, ficheros, red ni dependencias. **Riesgos aceptados:** ninguno nuevo.

## Plan de tests (TDD, decisión 0020)

| Criterio | Qué se comprueba | Tipo |
|---|---|---|
| R1.1, R1.2 | Los botones de cada pantalla y su orden, con la misma barra; al pasar de una a otra no quedan la marca ni el destello; y en el juego completo, sin ventana | unitario e integración |
| R1.3, R1.4 | Icono y tecla, sin etiqueta; el modo online, con su dibujo de desactivado | unitario |
| R1.5 | Nada de las dos pantallas empieza por encima del píxel 18 | unitario |
| R1.6 | La carga y la pantalla de error, sin barra, en el juego completo | integración |
| R2.1 a R2.4, R2.6 | Cada parámetro, encendido y apagado; los ocho casos de botones visibles | unitario |
| R2.5 | Con la fuente real y en los dos idiomas, los botones caben y no se pisan; la fuente dibuja los textos | integración |
| R3.1, R3.2 | El puntero se dibuja el último y en su sitio; en los bordes y fuera de la ventana | unitario e integración |
| R3.3 a R3.5 | Las cuatro esquinas de un botón, el hueco entre dos y fuera de la barra | unitario |
| R3.6 | Mover el ratón o hacer clic no cambia el campo activo ni el botón marcado | unitario |
| R4.1, R4.2 | Cada tecla activa solo su botón; la de uno oculto, nada | unitario e integración |
| R4.3, R4.4 | El recorrido de Tab en cada pantalla, dos vueltas seguidas | unitario |
| R4.5 a R4.7 | Un solo borde amarillo a la vez; Intro con botón marcado y sin él | unitario |
| R5.1, R5.3, R5.4 | El destello dura 15 fotogramas, igual con las tres formas; repetir y cambiar de botón a mitad | unitario |
| R5.2 | Activar no cambia de pantalla ni el estado del modo online | unitario |
| R5.5 | Mantener pulsado el clic, la tecla o Intro | integración |
| R6.1 a R6.3 | Con un botón marcado o activado: los campos no cambian, `LogIn` no se llama y la espera no avanza | seguridad |
| R6.4 | Con la barra puesta, las capturas se siguen anulando en el juego completo | seguridad |

**Tests actuales que cambian.** Solo se añade a lo esperado lo que aporta la barra; no se quita ninguna comprobación:
- `test_translator.py` y `test_builtin_translations.py` (002): los tres textos nuevos, ya aprobado con los requisitos;
- `test_read_input.py` (001 y 003): comparan la lectura entera, que ahora incluye la posición del ratón;
- `test_main.py` (001, 002 y 003): comparan todo lo que pintan «Próximamente» y el inicio de sesión en el juego completo, que ahora incluye la barra y el puntero.

Los de las escenas sueltas no cambian, porque las prueban sin barra.

**A mano, porque sin ventana no se puede comprobar:** el aspecto; que el puntero sigue al ratón y desaparece al salir de la ventana, y que Pyxel no usa F2, F3 ni F4 para nada suyo.

## Decisiones de diseño

- **El puntero lo dibuja la barra**, y no `pyxel.mouse(True)`. Así solo sale en las pantallas que la tienen, y se puede probar. Llamada desde `main`, esa función falla en los tests que sustituyen el arranque de Pyxel.
- **Una sola barra, y no una por pantalla** (pedido por `rogermasias`). No se repite código y lo que sea de toda la partida, como el modo online, tendrá un único sitio.
- **La barra es una pieza que la escena usa**, no algo que la envuelve. Una envoltura tendría que copiar la marca de pantalla privada, y olvidarla volvería a permitir las capturas.
- **Las posiciones se calculan en `show`, no al dibujar.** Así el ratón y el dibujo usan las mismas.
- **Activar un botón todavía no avisa a nadie.** Cómo se entera la escena se decide en la spec del primer botón que haga algo.
- **Los dibujos reutilizan `PixelSprite`**, de `core/`, que ya valida y pinta la pantalla. Por eso miden 16 × 16, su tamaño mínimo.
