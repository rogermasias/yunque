# 0028 — Nombre del juego: interno `yunque` y comercial Realmsmith

| | |
|---|---|
| **Estado** | Aceptada |
| **Fecha** | 2026-12-28 |
| **Tipo** | Alcance |
| **Fase** | Fase 0 – Cimientos (antes de la tarea 4) |
| **Decidido por** | Autor (los dos nombres y que haya dos) · Propuesta de la IA (los candidatos, las comprobaciones y la regla de separarlos) |
| **Usuario** | `rogermasias` |

## Contexto

- Hasta ahora, los paquetes de Python tenían nombres provisionales con el prefijo `tfm_rpg`: `tfm_rpg`, `tfm_rpg_core` y `tfm_rpg_server` (decisión [0026](0026-paquete-core-compartido.md)).
- El autor quiere que el proyecto tenga continuidad más allá del TFM. Por eso, un nombre con "TFM" no le parece buena idea.
- Quiere dos nombres:
  - uno **interno**, para el código;
  - otro **comercial**, el que ve el jugador.
- Propuso "RPGMakerworld" como nombre comercial. Se descartó porque contiene "RPG Maker", una marca registrada de una saga muy conocida de programas para crear RPG. Daría a entender que el juego está hecho con RPG Maker o que es oficial, y las plataformas retiran el contenido ante una reclamación de marca.
- Es el momento de decidirlo: la tarea 4 crea los paquetes. Hoy, cambiar el nombre interno no cuesta nada; después obligaría a renombrar código, imports y tests.

## Decisión

1. **Nombre interno: `yunque`**, el sitio donde se forja. Es definitivo y no cambia aunque cambie el comercial:
   - paquetes de Python: `yunque` (el juego, en `game/src/yunque/`), `yunque_core` (las reglas, en `core/src/yunque_core/`) y `yunque_server` (el servidor, en una fase futura);
   - nombres de distribución: `yunque`, `yunque-core` y `yunque-server`;
   - el juego se ejecuta con `python -m yunque`;
   - el repositorio de GitHub, cuando se cree (tarea 6), también se llamará `yunque`;
   - las carpetas `core/`, `game/` y `server/` no cambian.
2. **Nombre comercial: Realmsmith**, en inglés "herrero de reinos". Es lo que ve el jugador: el título de la ventana, el README, la página web y la memoria del TFM.
3. **Los dos nombres no se mezclan:**
   - el nombre comercial nunca aparece en nombres de paquetes, módulos ni identificadores;
   - en el código vive en un solo sitio (una constante de `presentation/`).

   Así, cambiar el nombre comercial es cambiar un texto, sin tocar los paquetes ni los tests.
4. **Comprobaciones hechas (2026-12-28):**
   - no hay ningún juego ni producto llamado Realmsmith (búsqueda en la web, Steam e itch.io);
   - `yunque`, `yunque-core` y `yunque-server` están libres en PyPI. Esto evita confundir un paquete nuestro con uno ajeno del mismo nombre al instalar (OWASP A03).
5. **Pendiente:** el autor comprueba que Realmsmith no es una marca registrada en TMview, sobre todo en las clases 9 (software y videojuegos) y 41 (entretenimiento). Si lo fuera, se cambia el nombre comercial con una decisión nueva, sin tocar el código.
6. El nombre comercial se puede revisar en la fase del diseño del juego (decisión [0008](0008-diseno-del-juego-aplazado.md)), si no encaja con lo que acabe siendo el juego.

## Alternativas consideradas

| Alternativa | Por qué no |
|---|---|
| RPGMakerworld | Contiene la marca registrada "RPG Maker". Además, "maker" hace pensar en una herramienta para crear juegos, no en un juego. |
| Mantener `tfm_rpg` como nombre interno | Ata el proyecto al TFM, y el autor quiere que tenga continuidad. |
| El mismo nombre para lo interno y lo comercial (`realmsmith`) | Si un día cambia el nombre comercial, habría que renombrar los paquetes, los imports y los tests. |
| Otros nombres comerciales: Mundifex, Forjamundos y Questloom | Pasaron las comprobaciones, pero el autor prefirió Realmsmith. Worldseed se descartó porque ya existe un RPG llamado World Seed. |
| Otros nombres internos: `tesela`, `fragua`, `crisol`, `brasa` y `telar` | Ya están ocupados en PyPI. `atanor`, `ascua` y `candil` estaban libres, pero el autor prefirió `yunque`. |

## Consecuencias

- **Positivas:**
  - el proyecto tiene identidad propia y puede continuar después del TFM;
  - el nombre comercial se puede cambiar en cualquier momento sin tocar el código;
  - no hay riesgo de confusión con paquetes ajenos en PyPI.
- **Negativas o riesgos:**
  - Realmsmith es difícil de pronunciar en español;
  - falta comprobar las marcas en TMview;
  - la carpeta local del proyecto se sigue llamando `TFM/`. Cambiarla movería las rutas de Synology Drive y de la configuración de Claude Code; se decidirá más adelante, si hace falta.

## Relacionado

[0003](0003-pyxel-motor-de-juego.md) · [0008](0008-diseno-del-juego-aplazado.md) · [0013](0013-ssdlc.md) · [0026](0026-paquete-core-compartido.md) · tareas 4, 6 y 10 de la Fase 0
