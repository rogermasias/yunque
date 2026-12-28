# 0029 — Repositorio en GitHub: cuenta `rogermasias`, licencia AGPL-3.0 y SHA-1

| | |
|---|---|
| **Estado** | Aceptada |
| **Fecha** | 2026-12-28 |
| **Tipo** | Alcance |
| **Fase** | Fase 0 – Cimientos (tarea 6) |
| **Decidido por** | Autor (la cuenta y el correo de los commits) · Propuesta de la IA (nombre, licencia y algoritmo de hash), confirmada por el autor |
| **Usuario** | `rogermasias` |

## Contexto

- El autor va a crear el repositorio de GitHub (tarea 6). Planteó tres preguntas: el nombre (propuso `yunque_project`), la licencia y con qué cuenta y qué correo trabajar.
- Al crear el repositorio, GitHub también pide el algoritmo de hash, que después no se puede cambiar.
- Primero se planteó usar una cuenta personal distinta y firmar los commits con la dirección privada de GitHub, corrigiendo los commits anteriores. **Antes de terminar de registrar la decisión, el autor cambió de idea:** todo lo relacionado con el TFM está registrado con el correo de su cuenta actual (`rogermasias`), y quiere que el tribunal lo identifique sin dudas. Así que sigue con esa cuenta y con ese correo.

## Decisión

1. **Repositorio `yunque`** (el nombre interno de la decisión [0028](0028-nombre-del-juego.md)), **privado** y en la cuenta de GitHub del autor, `rogermasias`.
   - Se crea **vacío**, sin README, `.gitignore` ni licencia, porque el repositorio local ya tiene historia.
   - Se hará público cuando lo decida el autor; como muy tarde, para la defensa.
2. **Algoritmo de hash: SHA-1**, el mismo que el del repositorio local (creado con Git 2.56).
   - El remoto tiene que usar el mismo formato que el local para poder hacer push.
   - Git usa una variante de SHA-1 que detecta los ataques de colisión conocidos.
3. **Licencia del código: AGPL-3.0** (identificador SPDX: `AGPL-3.0-or-later`).
   - El fichero `LICENSE` lleva el texto oficial, sin cambios.
   - Quedan fuera, con todos los derechos reservados, los recursos del juego (sprites, mapas, sonido y música) y el nombre Realmsmith. Se indica en el README de la raíz.
   - Los recursos de terceros que se usen deben tener una licencia compatible y se citan.
4. **Identidad de los commits: el correo de la cuenta de GitHub del autor**, el que ya usa la configuración global de Git.
   - No se cambia la configuración ni se reescriben los commits anteriores.
   - En GitHub **no** se activa "Block command line pushes that expose my email", porque bloquearía los pushes con ese correo.
5. **Ningún registro contiene una dirección de correo** (decisión [0021](0021-autoria-con-usuario-de-git.md)). En los registros solo figura el usuario, `rogermasias`.

## Alternativas consideradas

| Alternativa | Por qué no |
|---|---|
| `yunque_project` como nombre | "_project" no aporta nada, y en GitHub se usan guiones, no guiones bajos. Además, el nombre del repositorio coincide así con el del paquete. |
| Licencia MIT | Permite que cualquiera cierre el código y lo venda. No encaja con la intención de tener un nombre comercial. |
| GPL-3.0 | No obliga a compartir los cambios cuando el código se usa como servidor, y el proyecto tendrá una API pública (decisión 0019). |
| Sin licencia | Deja el código cerrado, pero no sirve para enseñarlo ni para el portafolio. Se puede abrir más adelante, pero lo que se publica con licencia ya no se puede cerrar. |
| SHA-256 como algoritmo de hash | Es el futuro de Git, pero el repositorio local es SHA-1: habría que recrear toda la historia, y muchas herramientas todavía no lo soportan del todo. Si Git cambia el formato por defecto, se estudiará con una decisión nueva. |
| Otra cuenta personal, con la dirección privada de GitHub en los commits y los anteriores corregidos | Fue la primera elección del autor. La descartó porque todo lo relacionado con el TFM está registrado con el correo de su cuenta actual, y quiere que el tribunal lo identifique sin dudas. |

## Consecuencias

- **Positivas:**
  - una sola identidad para todo el TFM: la cuenta y el correo con los que el tribunal conoce al autor;
  - no hay que reescribir la historia: los identificadores de los commits no cambian;
  - el código es abierto, pero nadie puede cerrarlo ni ofrecerlo como servicio sin publicar sus cambios;
  - como único autor, puede ofrecer otra licencia más adelante, por ejemplo para venderlo.
- **Negativas o riesgos (aceptados por el autor):**
  - si el repositorio se hace público, el correo de los commits será visible. Si más adelante quisiera ocultarlo, la dirección privada de GitHub de la misma cuenta lo resolvería para los commits nuevos;
  - la AGPL puede echar atrás a algunos colaboradores o empresas. Si algún día se aceptan contribuciones externas, para poder cambiar la licencia hará falta su permiso (un acuerdo de contribución). Se decidirá entonces.

## Relacionado

[0019](0019-api-rest-publica.md) · [0021](0021-autoria-con-usuario-de-git.md) · [0028](0028-nombre-del-juego.md) · [docs/entorno/git-y-github.md](../entorno/git-y-github.md) · tarea 6 de la Fase 0
