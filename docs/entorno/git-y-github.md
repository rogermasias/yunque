# Git y GitHub: repositorio, identidad y licencia

Cómo se configura el repositorio de GitHub y con qué identidad se hacen los commits ([decisión 0029](../decisiones/0029-repositorio-licencia-e-identidad.md)). Este documento está vivo: se ajusta si algo cambia.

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

3. Comprueba que no quedan cambios sin commit (`git status`) y haz el primer push:

   ```bash
   git push -u origin main
   ```
