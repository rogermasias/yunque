# Git y GitHub: repositorio, identidad y licencia

Cómo se configura el repositorio de GitHub, con qué identidad se hacen los commits ([decisión 0029](../decisiones/0029-repositorio-licencia-e-identidad.md)) y cómo se usan las ramas de las specs ([decisión 0030](../decisiones/0030-ramas-por-spec-e-integracion.md)). Este documento está vivo: se ajusta si algo cambia.

> **Nunca escribas aquí ni en ningún registro una dirección de correo** (decisión 0021). En los registros solo figura el usuario, `rogermasias`.

## El repositorio

- Nombre: `yunque`, en la cuenta de GitHub del autor, `rogermasias`.
- Privado hasta que el autor decida hacerlo público; como muy tarde, para la defensa.
- Algoritmo de hash: SHA-1, el mismo que el del repositorio local.
- Licencia del código: AGPL-3.0 (fichero `LICENSE`). Los recursos del juego y el nombre Realmsmith quedan fuera, con todos los derechos reservados.

## Identidad de los commits

Los commits se firman con el correo de la cuenta de GitHub del autor, el que ya tiene la configuración global de Git. No hay que configurar nada más en este repositorio.

- Para comprobarlo: `git config user.email` debe mostrar el correo de la cuenta `rogermasias`.
- **En GitHub no actives "Block command line pushes that expose my email"**: bloquearía los pushes con ese correo.
- **En un equipo nuevo**, comprueba lo mismo antes del primer commit.

## Crear el repositorio y hacer el primer push

1. En GitHub, crea el repositorio `yunque`, **privado y vacío**: sin README, sin `.gitignore` y sin licencia. El repositorio local ya tiene su historia; si GitHub crea un commit propio, el primer push falla.
   - En "Choose hash algorithm", elige **SHA-1**, el mismo que el del repositorio local (`git rev-parse --show-object-format`). No se puede cambiar después.
2. Conecta el repositorio local por SSH, con la clave SSH de la cuenta `rogermasias` (hecho el 2026-12-28):

   ```bash
   git remote add origin git@github.com:rogermasias/yunque.git
   git ls-remote origin      # sin salida y sin error: conexión correcta y repositorio vacío
   ```

3. Comprueba que no quedan cambios sin commit (`git status`) y haz el primer push (hecho por el autor el 2026-12-28):

   ```bash
   git push -u origin main
   ```

## Ramas de las specs

Cada spec se implementa en su propia rama ([decisión 0030](../decisiones/0030-ramas-por-spec-e-integracion.md)). `/implementar` lo hace solo; esto es lo que pasa por debajo, para revisarlo o hacerlo a mano:

| Paso | Quién | Comando |
|---|---|---|
| Subir la spec aprobada a `main` | El autor | `git commit` en `main` |
| Crear la rama | `/implementar` | `git switch -c spec/NNN-<funcionalidad>` desde un `main` limpio |
| Un commit por tarea validada | `/implementar` | `git commit` en la rama, con `Refs:` y sin `Co-Authored-By` |
| Subir la rama | `/implementar`, sin preguntar | `git push -u origin spec/NNN-<funcionalidad>` |
| Integrar en `main` | `/implementar`, solo cuando el autor dice "integra" | `git switch main` y `git merge --no-ff spec/NNN-<funcionalidad>` |
| Subir `main` | Solo si el autor lo pide | `git push` |
| Borrar la rama | Solo con la confirmación del autor | `git branch -d spec/NNN-<funcionalidad>` y `git push origin --delete spec/NNN-<funcionalidad>` |

Reglas:
- solo hay una rama `spec/*` abierta a la vez;
- nunca se hace un commit del bucle en `main`;
- nunca se usa `--no-verify` ni `--force`;
- si un merge da conflictos, se aborta (`git merge --abort`) y decide el autor;
- para deshacer una spec ya integrada: `git revert -m 1 <commit del merge>`.

En un repositorio privado del plan gratuito de GitHub no se puede proteger `main`: hace falta GitHub Pro (unos 4 $ al mes) o un repositorio público. No hace falta, porque los permisos de `.claude/settings.json` lo controlan en local.

## Permisos de Git de Claude Code

Están en `.claude/settings.json` desde el 2026-12-28 ([decisión 0030](../decisiones/0030-ramas-por-spec-e-integracion.md), punto 7) y se aplican a Claude en este proyecto, no a los comandos que escribe el autor. Cada regla está dos veces: una para la herramienta `Bash` y otra para `PowerShell`, porque Claude Code las comprueba por separado.

| Tipo | Qué cubre | Reglas, en resumen |
|---|---|---|
| **Permitir** (no pregunta) | Subir las ramas de las specs | `git push origin spec/*` y `git push -u origin spec/*` |
| **Preguntar** siempre | Integrar | `git merge *`, `git pull *` y `git rebase *` |
| | Subir `main` | `git push` sin nada más, y cualquier push que contenga `main` o `HEAD` |
| | Borrar ramas | `git branch` con `-d` o `-D`; `git push` con `--delete`, `-d` o `:spec/…`; y `git push --all` |
| | Perder cambios | `git reset --hard` y `git clean` |
| **Prohibir** | Push forzado | `git push` con `-f`, `--force` (también `--force-with-lease`), `--mirror` o un `+` en la rama, y lo mismo con `git -C` o `git -c` delante |
| | Saltarse los hooks del pre-commit | `--no-verify`, `git commit -n` y cambiar `core.hooksPath` |

`git pull`, `git rebase`, `git clean`, `--mirror`, el `+` y `core.hooksPath` no estaban en la lista de la decisión. Se añadieron porque son otras formas de integrar, de reescribir la historia, de borrar ficheros o de forzar el push y saltarse los hooks.

Cómo funcionan (según la documentación de Claude Code):
- prohibir gana a preguntar, y preguntar gana a permitir. Por eso `git push origin spec/x:main` pregunta, aunque empiece como una subida permitida;
- en un comando compuesto (`&&`, `;`, `|`…), basta con que una parte coincida con una regla de prohibir o de preguntar;
- las reglas de prohibir valen en todos los modos, y las de preguntar también preguntan en el modo automático;
- si el autor responde "sí, y no preguntes más" a un aviso, Claude Code guarda una regla de permitir en `.claude/settings.local.json`, pero las de preguntar y prohibir siguen ganando.

**Pruebas del 2026-12-28**, con comandos que no hacen nada aunque se ejecuten (`--dry-run` y una rama que no existe, `spec/000-prueba-permisos`):
- prohibir: 8 variantes en Bash (`--force`, `-f` delante y detrás, `+`, `git -C . push --force`, `--no-verify`, `commit -n` y `core.hooksPath`) y 4 en PowerShell. Todas, bloqueadas;
- permitir: `git push origin spec/000-prueba-permisos` se ejecutó sin preguntar. Git dio error porque la rama no existe;
- preguntar: el merge (en Bash y en PowerShell), el push a `main`, el push de una rama `spec/*` a `main`, el borrado remoto, el borrado local y `git reset --hard`. Los 7 pidieron permiso.

Límites:
- **Son una red de seguridad, no un control completo.** La propia documentación de Claude Code avisa de que las reglas que filtran los argumentos de un comando son frágiles: se pueden esquivar escribiendo el comando de otra forma (por ejemplo, dentro de `bash -c "…"` o con variables de entorno como `SKIP`, que el pre-commit respeta). El control principal sigue siendo el "integra" del autor. Si hiciera falta más, el siguiente paso es un hook `PreToolUse` que revise el comando entero;
- dan algún aviso de más, que no hace daño: una rama cuyo nombre contenga `main` (por ejemplo, `spec/005-domain`) o `-d` pregunta al subirla o al crearla; un commit cuyo mensaje contenga `--no-verify`, o `push` y `--force`, se bloquea, y hay que escribir el mensaje de otra forma;
- los commits del bucle siguen pidiendo permiso, porque una regla no puede distinguir en qué rama se hace el commit;
- `git merge --abort`, que el bucle usa si hay conflictos, también pregunta.
