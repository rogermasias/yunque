# Sesión 2026-12-23 — API REST pública, TDD al nivel del SDD, autoría de los registros, Git y contrato OpenAPI

**Fase:** Fase 0 – Cimientos · **Tareas:** 3 (Git), 5 (quality gates), 7 (decisiones y bitácora), 8 (`CLAUDE.md`), 9 (skills) y 10 (esqueleto andante) de `plan/fase-00-cimientos/tareas.md` · **Usuarios:** `rogermasias`

## Objetivo de la sesión

Seguir registrando en el plan las ideas del autor, sin implementar código:
- **Bloque 1:** la API REST del servidor y su seguridad.
- **Bloque 2:** comprobar que el TDD está incluido en el proyecto con el mismo peso que el SDD.
- **Bloque 3:** dejar constancia de qué usuario pide o hace cada cosa en todos los registros, e inicializar Git.
- **Bloque 4:** definir y documentar la API REST con OpenAPI.

## Qué se pidió a la IA

- **Bloque 1**, pedido por `rogermasias`: añadir al plan una **API de tipo REST** en el servidor. Contexto del autor:
  - el cliente, donde está el juego, tiene que ser totalmente offline;
  - se conecta para descargar los mundos y datos disponibles, y se desconecta: nunca juega conectado en remoto;
  - el servidor es donde está el repositorio de datos.
- Que la API sirva para las descargas del juego y también para que **otras aplicaciones** puedan conectarse.
- Que siga el estándar de seguridad del módulo **"03. OWASP Top 10 API Security (2023)"** del máster.
- **Bloque 2**, pedido por `rogermasias`:
  - el autor preguntó si la IA sabía qué es el TDD, como ampliación del SDD;
  - después pidió revisar si estaba realmente incluido en el alcance del proyecto ("es una parte importante igual que el SDD"). Si no lo estaba, había que decírselo e incluirlo; si lo estaba, no había que hacer nada.
- **Bloque 3**, pedido por `rogermasias`:
  - que todos los registros, empezando por la bitácora, indiquen qué usuario ha pedido o hecho cada cosa. El usuario tenía que salir de su configuración de GitHub, y si la IA no lo sabía, tenía que decirlo;
  - inicializar Git en la carpeta, sin conectarlo todavía a GitHub;
  - después, preparar el mensaje del primer commit, sin hacerlo y sin la línea de coautor.
- **Bloque 4**, pedido por `rogermasias`: el autor preguntó si sería interesante añadir **OpenAPI** para definir o documentar de forma interactiva la API REST.

## Qué hizo la IA

- **Comprobó que no hubiera contradicciones** con las decisiones aceptadas: la nueva decisión completa la 0006 (backend FastAPI) y la 0017 (todo pasa por la API), sin cambiarlas.
- **Leyó el material del máster:**
  - los apuntes del autor sobre API1 a API10;
  - la skill de referencia `owasp-api-security` (`Skill.zip`): principios, checklist por endpoint y controles por riesgo.
- **Preguntó antes de suponer** tres cosas, con opciones y una recomendación:
  - qué pueden hacer las aplicaciones de terceros;
  - cómo se autentican;
  - si hace falta cuenta para descargar.
- **Comprobó en la web el estado de los estándares de OAuth** antes de citarlos:
  - el RFC 9700 (enero de 2025) dedica la sección 2.4 al flujo de contraseña;
  - OAuth 2.1 sigue siendo un borrador del IETF; elimina ese flujo y exige PKCE.

  Eso respalda la intuición del autor de que el método de conexión del juego tiene que poder cambiar.
- **Registró la decisión 0019** con su tabla de controles para API1 a API10, y la propagó siguiendo la matriz de `CLAUDE.md`.
- **Herramientas:** lectura de ficheros, del `.docx` y del `.zip` del máster (`unzip`), búsqueda web, preguntas con opciones al autor y edición de los `.md`.
- **Bloque 2, revisión del TDD.**
  - **Leyó el material del máster** con `pdftotext` (descubrió que funciona en Git Bash):
    - "TDD con IA": rojo, verde y refactor, *fake it* y triangulación, funciones puras y el papel de la IA;
    - "Setup + Mapa de pruebas": la pirámide y una cobertura del 80 % en líneas y ramas y del 100 % en la lógica crítica;
    - "Refactor seguro con TDD": quality gates con tests unitarios en el pre-commit, complejidad ciclomática y la regla del Boy Scout.
  - **Buscó el TDD en todo el proyecto** y lo comparó con el SDD. Conclusión: estaba como práctica (`CLAUDE.md`, `/implementar`, plantillas de `/spec` y las decisiones 0011 y 0012), pero **no al nivel del SDD**. Le faltaban:
    - una decisión propia;
    - una sección en el plan;
    - una estrategia de tests;
    - una cobertura y unas quality gates como las del máster;
    - reglas para trabajar con la IA;
    - aplicarlo a la tarea 10;
    - una comprobación de la trazabilidad.
  - **Preguntó al autor** las dos elecciones reales: la cobertura y cómo se demuestra el ciclo. El autor eligió las dos opciones alineadas con el máster.
  - **Registró la decisión 0020** y la propagó siguiendo la matriz.
- **Bloque 3, autoría y Git.**
  - **Dijo lo que no sabía.** En el equipo no hay ningún usuario de GitHub configurado como tal: `gh` no está instalado y no existe `github.user`. Solo estaba `git config user.name = rogermasias`. La IA lo explicó y preguntó si era su usuario de GitHub. El autor lo confirmó.
  - **Preguntó** tres cosas más: el alcance de la autoría, cómo se obtiene el usuario en cada sesión y cómo inicializar Git (rama y primer commit).
  - **Git (tarea 3):**
    - `git init -b main`, con la rama `main`, como GitHub, aunque la configuración del equipo crea `master`;
    - `.gitignore`: entornos, cachés, cobertura, `.env` (salvo `.env.example`), `settings.local.json`, ficheros de Synology y del sistema operativo;
    - `.gitattributes`: LF en el repositorio, CRLF para los scripts de Windows, y los recursos de Pyxel como binarios.

    Comprobó con `git check-ignore` que las reglas funcionan. Sin commits ni remoto, como pidió el autor.
  - **Hook:** el `SessionStart` ahora también muestra el usuario de Git. Lo probó con una entrada simulada y validó el JSON.
  - **Registró la decisión 0021** y añadió la autoría a todos los registros, también a los anteriores:
    - la fila "Usuario" en las 21 decisiones, con una sola orden `sed` y sin tocar su contenido;
    - las cabeceras de la bitácora y la columna del índice;
    - el historial de sesiones;
    - las tareas;
    - las plantillas de la spec.
  - **Primer commit.** Pasó `/coherencia` y revisó con `git status` lo que iba a entrar: 53 ficheros, sin `.env` ni `settings.local.json`. Después preparó el mensaje en Conventional Commits, en español y sin coautor. El autor hizo el commit (`2303bc2`).
- **Bloque 4, contrato OpenAPI.**
  - **Leyó el material del máster:**
    - 08.Calidad, "Documentación con IA" (`02.APIs-y-componentes.pdf`): OpenAPI como fuente única de verdad, generada desde el código;
    - el proyecto de 11.05 (`invoices-api.zip`): el diseño va primero, con un documento de diseño y un `openapi.yaml` escrito a mano. No leyó el `.env` que trae el zip;
    - 10.03 (API9) y 10.06 ("Seguridad en el uso de APIs"): inventario con OpenAPI y revisión de los contratos con IA.
  - **Preguntó** tres cosas, con opciones: quién define el contrato, cómo se documenta y cómo se comprueba.
  - **Buscó en la web** el estado de las herramientas propuestas.
  - **El autor rechazó el primer borrador** de la decisión y preguntó para qué hacían falta oasdiff y Schemathesis. La IA lo explicó: ninguna de las dos está en el máster, y lo básico ya lo cubren un test de pytest y la revisión del diff. También corrigió un dato: lo de "experimental" en Schemathesis venía de una página antigua de su documentación. Después volvió a preguntar.
  - **Registró la decisión 0022** y la propagó siguiendo la matriz. La plantilla `design.md` de `/spec` tiene ahora una sección "Contrato de la API (OpenAPI)".

## Decisiones tomadas

- [0019 — API REST pública en el servidor, con OWASP API Security Top 10 2023](../decisiones/0019-api-rest-publica.md). Aceptada. El autor decidió:
  - **lo mismo para todos:** nuestro juego y las aplicaciones de terceros usan los mismos endpoints y las mismas reglas (era la opción recomendada);
  - **tokens personales para terceros**, con ámbitos y revocables, y JWT para el juego (era la opción recomendada);
  - **todo exige cuenta**, también descargar;
  - el juego usa **un método de conexión distinto** del de los terceros. Hay que pensar bien cuál, y tiene que ser fácil de cambiar si los estándares lo requieren. Queda como punto abierto para la spec de la fase del backend, aislado detrás de una abstracción en el servidor y en el cliente.
- [0020 — TDD con IA, ligado al SDD](../decisiones/0020-tdd-con-ia.md). Aceptada. El autor pidió que el TDD tuviera el mismo peso que el SDD, y eligió:
  - **cobertura como la del máster:** 80 % de líneas y ramas y 100 % en `domain/`;
  - **evidencia como la del máster:** tests unitarios en el pre-commit, así que cada commit está en verde. El rojo se comprueba en `tasks.md` y se recoge en la bitácora.

  La decisión también incluye:
  - la pirámide de tests con *fakes* de los puertos;
  - la regla de que la IA nunca modifica ni debilita un test para que pase;
  - la trazabilidad criterio → test, comprobada en `/implementar` y en `/coherencia`.
- [0021 — Autoría de los registros con el usuario de Git](../decisiones/0021-autoria-con-usuario-de-git.md). Aceptada. El autor decidió:
  - el usuario es `rogermasias`, solo el nombre y nunca el email;
  - consta en **todos** los registros: bitácora, decisiones, historial, tareas y specs, también en los anteriores;
  - lo carga el hook `SessionStart`.

  Además, se inicializó Git con la rama `main`, sin commits.
- [0022 — OpenAPI como contrato y documentación de la API REST](../decisiones/0022-openapi-contrato-y-documentacion.md). Aceptada. El autor eligió, entre las opciones propuestas por la IA:
  - **primero, un borrador en la spec; después, desde el código:** el contrato se diseña en el `design.md`, y cuando existe el código, la fuente de verdad es la spec que genera FastAPI, versionada en `server/openapi.json` y comprobada con un test de pytest;
  - **Swagger solo en desarrollo** y, para terceros, una página estática de ReDoc sin los endpoints de administración, que siguen en el inventario;
  - **sin oasdiff ni Schemathesis:** no añadir dependencias nuevas que no están en el máster. Si hicieran falta, se decide con una decisión nueva en la fase del backend.

## Correcciones del autor

- **Descarga con cuenta.** La IA recomendó un catálogo y una descarga públicos, sin cuenta y con límites. El autor prefirió que todo exija cuenta.
- **El método de conexión del juego.** El autor añadió un requisito que la IA no había planteado: el juego tiene su propio método de conexión, que se tiene que poder cambiar si cambian los estándares. La IA lo convirtió en un punto abierto y en una abstracción (identidad común en el servidor, puerto en el cliente).
- **El TDD no estaba al nivel del SDD.** Desde la sesión 1, la IA había dado el TDD por cubierto porque aparecía en el procedimiento y en las skills. La pregunta del autor obligó a revisarlo de verdad, y salieron varias carencias. Ahora están todas cubiertas con la 0020.
- **Un dato del entorno estaba mal.** `CONTINUIDAD.md` decía que los PDF del máster no se podían leer. Con `pdftotext`, que viene con Git Bash, sí se pueden leer como texto. Corregido.
- **Herramientas recomendadas sin explicar.** La IA marcó oasdiff y Schemathesis como "Recomendado", y el autor las aceptó. Cuando vio el borrador de la 0022, rechazó el fichero y preguntó para qué hacían falta. Al explicarlo, quedó claro que ninguna estaba en el máster y que lo básico ya estaba cubierto sin ellas. Se descartaron. Además, el dato de que Schemathesis era "experimental" con OpenAPI 3.1 venía de una página antigua de su documentación: la versión 4 ya lo estabilizó.

## Ficheros creados o modificados

- Nuevos:
  - `docs/decisiones/0019-api-rest-publica.md`;
  - esta entrada.
- `DECISIONES.md`: fila en Arquitectura.
- `CLAUDE.md`: Stack, mapa de carpetas (`server/`), capa `infrastructure/` y reglas de seguridad de la API.
- `plan/README.md` (roadmap), `plan/fase-00-cimientos/README.md` ("Decisiones tomadas" y "Decisiones relacionadas") y `plan/fase-00-cimientos/tareas.md`.
- `.claude/skills/revision-seguridad/SKILL.md` (qué comprobar de la 0019) y `.claude/skills/spec/SKILL.md` (revisar la 0019 antes de proponer controles).
- `CONTINUIDAD.md` y `docs/bitacora-ia/README.md`.
- Bloque 2:
  - nuevo: `docs/decisiones/0020-tdd-con-ia.md`;
  - `DECISIONES.md` (Proceso);
  - `CLAUDE.md`: procedimiento, paso 4, y comandos;
  - `plan/README.md`: sección "Tests (TDD con IA, ligado al SDD)";
  - `plan/fase-00-cimientos/README.md`: decisiones y criterios de salida;
  - `plan/fase-00-cimientos/tareas.md`: tareas 5, 7, 8, 9 y 10;
  - `.claude/skills/implementar/SKILL.md`, `.claude/skills/spec/SKILL.md`, las plantillas `design.md` y `tasks.md`, y `.claude/skills/coherencia/SKILL.md`;
  - `CONTINUIDAD.md`: estado, material del máster, lectura de PDF e historial.
- Bloque 3:
  - nuevos: `.git/` (repositorio vacío, rama `main`), `.gitignore`, `.gitattributes` y `docs/decisiones/0021-autoria-con-usuario-de-git.md`;
  - `.claude/settings.json`: el hook muestra también el usuario de Git;
  - las 20 decisiones anteriores (fila "Usuario"), `DECISIONES.md` y la plantilla de decisión;
  - la bitácora: las tres entradas, el índice y la plantilla;
  - `CLAUDE.md`, `CONTINUIDAD.md`, el README de la Fase 0 y `tareas.md`;
  - las skills `bitacora`, `decision`, `cierre`, `spec` (y sus plantillas), `implementar`, `fase` (plantilla de tareas) y `coherencia`.
- Bloque 4:
  - nuevo: `docs/decisiones/0022-openapi-contrato-y-documentacion.md`;
  - `DECISIONES.md` (Arquitectura);
  - `CLAUDE.md`: Stack, mapa de carpetas (`server/` y el estado de Git) y reglas de seguridad de la API;
  - `plan/README.md`: tabla de la spec y roadmap;
  - `plan/fase-00-cimientos/README.md` y `tareas.md`: la 0022 y el primer commit;
  - `.claude/skills/spec/SKILL.md`, su plantilla `design.md` y `.claude/skills/revision-seguridad/SKILL.md`;
  - `CONTINUIDAD.md` y `docs/bitacora-ia/README.md`.

## Aprendizajes y prompts útiles

- **Una abstracción como respuesta a un estándar que cambia.** El autor pidió que el método de conexión fuera fácil de cambiar. En Clean Architecture eso se resuelve así:
  - en el servidor, cada método de conexión solo produce una identidad común, y la autorización trabaja con esa identidad;
  - en el cliente, un puerto con su adaptador.

  Es un ejemplo directo del principio abierto/cerrado para la defensa.
- **Los mismos endpoints para todos.** Un servidor no puede saber con certeza qué cliente lo llama, así que la seguridad no puede depender de "es nuestro juego". Por eso la autorización es la misma para todos, y lo único que cambia es cómo se obtiene la identidad.
- **Estar mencionado no es estar incluido.** Que una práctica aparezca en el procedimiento no significa que tenga el peso que debe. La prueba consiste en compararla con otra práctica de referencia (aquí, el SDD) apartado por apartado: decisión, plan, estrategia, reglas, comprobaciones y material del máster.
- **TDD con IA: la regla que más importa.** Una IA que puede editar tests tiene la tentación de "arreglar" el test en lugar del código. La regla "nunca se modifica ni se debilita un test para que pase; primero, la spec" está ahora en `CLAUDE.md` y en `/implementar`.
- **Decir lo que no se sabe.** El autor pidió el usuario "de GitHub", pero el equipo solo tenía el usuario de Git. En lugar de suponer que coincidían, la IA lo explicó y pidió confirmación.
- **Autoría sin datos personales.** El nombre de usuario basta para la trazabilidad. El email se queda fuera de los registros, porque el repositorio irá a GitHub.
- **El hook funcionó al retomar.** La conversación se retomó otro día, y el hook `SessionStart` (`resume`) cargó `CONTINUIDAD.md` sin que nadie lo pidiera.
- **Diseño primero y código como fuente de verdad.** El máster muestra dos enfoques de OpenAPI: el 11.05 escribe el contrato a mano antes del código, y 08.Calidad lo genera desde el código. La 0022 los combina. El borrador encaja con el SDD, y la spec generada evita tener dos copias. Un test de pytest hace de puente entre las dos fases, sin dependencias nuevas.
- **"Recomendado" exige un porqué.** Una herramienta que no está en el máster y que añade una dependencia necesita una explicación antes de recomendarla. La pregunta del autor ("¿para qué?") fue la mejor revisión de la decisión.
- **Comprobar la fecha de la fuente.** La documentación de una herramienta puede tener páginas antiguas. Antes de citar un dato como "experimental" o "beta", hay que mirar a qué versión se refiere.

## Siguiente paso

Seguir con la Fase 0. Las opciones están en "Siguiente paso recomendado" de `CONTINUIDAD.md`:
- la tarea 2 (`plan/00-global/`), cuya matriz del máster ya debe incluir OWASP API (10.03) y TDD (08.01 y 08.02);
- la tarea 7 (arquitectura);
- o seguir añadiendo ideas del autor.

El primer ciclo de TDD demostrable será el del esqueleto andante (tarea 10).

Git: el repositorio local está creado (rama `main`) y tiene el primer commit, que hizo el autor. No tiene remoto: la conexión con GitHub se hará cuando el autor lo pida.
