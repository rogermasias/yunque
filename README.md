<div align="center">

# ⚒️ Realmsmith

### Forja tu reino. Juégalo. Compártelo.

Un RPG por turnos en pixel art donde los mundos no se acaban nunca:<br>
juega los que ya existen, forja los tuyos y descubre los que crea la comunidad.

![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Motor: Pyxel](https://img.shields.io/badge/motor-Pyxel-E5484D)
![Estilo: pixel art](https://img.shields.io/badge/estilo-pixel%20art-8B5CF6)
![Licencia: AGPL-3.0](https://img.shields.io/badge/licencia-AGPL--3.0-blue)
![Estado: en desarrollo](https://img.shields.io/badge/estado-en%20desarrollo-orange)

</div>

---

## La idea

Un *realmsmith* es un **herrero de reinos**. Igual que el herrero da forma al hierro sobre el yunque, en Realmsmith tú das forma a los mundos que vas a recorrer.

Combates por turnos, pixel art de los de siempre y una pregunta que lo cambia todo: **¿y si el próximo mundo lo forjas tú?** Pídele a tu IA un mundo nuevo, con sus monstruos, y juégalo en ese mismo momento. Si te gusta, publícalo para que otros jugadores lo descarguen. Y si prefieres explorar, ahí estarán los mundos que ha forjado la comunidad.

## Lo que te espera

- 🗡️ **Combate por turnos.** Un RPG para pensar cada jugada, con todo el encanto del pixel art clásico.
- ⚒️ **La forja de mundos.** Pide a la IA un mundo, sus monstruos y más, y juégalo al instante. Sin IA, un generador procedimental forja por ti. Todo lo que se genera pasa las reglas del juego: mundos que se pueden jugar, no inventos sin sentido.
- 🌍 **Mundos de la comunidad.** Publica lo que forjes y descarga lo que forjan los demás. Cada mundo se valida y se revisa antes de publicarse.
- 📴 **Juega sin conexión.** El juego corre siempre en tu equipo; solo se conecta para descargar o publicar un mundo.
- 💻 **En el ordenador o en el navegador.** Descárgalo o juega directamente desde un enlace.
- 🏆 **Ranking y partidas en la nube.** Con tu cuenta, tus partidas te siguen allá donde juegues y puedes medirte con otros jugadores.
- 🔑 **Tu IA, tu clave.** Usa tu propia cuenta de IA o un modelo gratuito en tu ordenador (Ollama). Tu clave se queda en el almacén de credenciales de tu sistema y nunca llega a nuestros servidores.
- 🧩 **Abierto a otras aplicaciones.** Una API pública para que cualquiera pueda crear sus propias herramientas alrededor del juego, con las mismas reglas que el juego.

## Hoja de ruta

Realmsmith está dando sus primeros pasos: **todavía no hay una versión jugable**. Ahora mismo se están poniendo los cimientos.

- 🔨 **Cimientos:** el plan, el método de trabajo y la base técnica. *En curso.*
- 🎨 **El concepto del juego:** el mundo, la historia, el combate y los personajes.
- 🎮 **La primera versión jugable**, sin conexión.
- ⚒️ **La forja con IA:** mundos y monstruos a petición.
- 🌍 **El servidor:** cuentas, ranking, partidas en la nube y el repositorio de mundos.
- 🌐 **La versión web** y la demo.

El orden puede cambiar. El plan completo está en [plan/](plan/README.md).

## Cómo se construye

Realmsmith se programa en **Python 3.12** con **[Pyxel](https://github.com/kitao/pyxel)**, un motor pensado para el pixel art, y con la IA como compañera en cada paso: cada funcionalidad empieza con su especificación y sus tests, y cada decisión queda registrada con su porqué. Nació como Trabajo Final de Máster.

En el código, el proyecto se llama **`yunque`**: el sitio donde se forjan los reinos.

- [El plan](plan/README.md), por fases.
- [Las especificaciones](specs/README.md) de cada funcionalidad.
- [Las decisiones](DECISIONES.md), con su porqué.
- [La bitácora](docs/bitacora-ia/README.md) del trabajo con IA.

El código vive en [core/](core/README.md) (las reglas del juego), [game/](game/README.md) (el juego) y [server/](server/README.md) (el servidor).

### Instalar y ejecutar

> De momento se ven la pantalla de carga y el inicio de sesión: todavía no hay juego.

Se instala y se ejecuta así, con Python 3.12 y [uv](https://docs.astral.sh/uv/):

```bash
uv sync
uv run --env-file .env --package yunque python -m yunque
```

Antes de ejecutarlo, copia `.env.example` a `.env` y rellena el correo y la contraseña de la cuenta de desarrollo, con la contraseña entre comillas simples:

```bash
YUNQUE_DEV_EMAIL=tu-correo@example.com
YUNQUE_DEV_PASSWORD='<tu-contraseña>'
```

Esa cuenta solo existe en tu equipo: no la uses con una contraseña que tengas en otro sitio, y no subas el `.env` a Git. La contraseña no puede llevar apóstrofos (`'`): uv podría leerla mal o mostrarla en la terminal.

El fichero `.env` tiene que existir: sin él, uv no arranca el juego. Si las dos variables están vacías, o si ejecutas el juego sin `--env-file .env`, se abre, pero avisa de que no hay ninguna cuenta y no deja pasar del inicio de sesión.

También se podrá instalar sin uv, solo con `venv` y `pip`: ver [docs/entorno/sin-uv.md](docs/entorno/sin-uv.md).

## Licencia

- **El código** tiene la licencia [GNU Affero General Public License v3.0](LICENSE) (AGPL-3.0). Puedes usarlo, estudiarlo, modificarlo y compartirlo. Si distribuyes una versión modificada, o la ofreces como servicio en red, tienes que publicar su código con la misma licencia.
- **Los recursos del juego** (sprites, mapas, sonido y música) **y el nombre "Realmsmith"** no están incluidos en esa licencia: todos los derechos reservados.
- Los recursos de terceros se citan con su autor y su licencia:
  - La fuente [PixelMplus10](https://github.com/itouhiro/PixelMplus), de itouhiro y el M+ FONTS PROJECT, con la [M+ FONT LICENSE](game/src/yunque/assets/fonts/LICENSE.txt).

## Autor

Creado por [rogermasias](https://github.com/rogermasias).
