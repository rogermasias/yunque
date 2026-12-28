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
