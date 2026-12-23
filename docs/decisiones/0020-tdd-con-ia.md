# 0020 — TDD con IA, ligado al SDD

| | |
|---|---|
| **Estado** | Aceptada |
| **Fecha** | 2026-12-23 |
| **Tipo** | Proceso |
| **Fase** | Fase 0 – Cimientos |
| **Decidido por** | Autor: pidió que el TDD tuviera el mismo peso que el SDD · cobertura y forma de evidenciar el ciclo elegidas por el autor entre las opciones de la IA, alineadas con el máster |
| **Usuario** | `rogermasias` |

## Contexto

El TFM tiene que demostrar TDD, que el máster trabaja en el módulo 08.Calidad:
- "TDD con IA";
- "Setup + Mapa de pruebas";
- "Refactor seguro con TDD".

El autor pidió comprobar si el TDD estaba incluido en el proyecto "igual que el SDD". Lo estaba como práctica:
- el paso 4 del procedimiento de `CLAUDE.md`;
- la skill `/implementar`;
- las plantillas de `/spec`;
- un paso del flujo de la [0011](0011-flujo-de-trabajo.md).

Pero no tenía decisión propia, como la del SDD ([0012](0012-sdd-spec-anchored.md)). Además, le faltaban:
- una estrategia de tests;
- reglas para trabajar con la IA;
- una cobertura y unas quality gates alineadas con el máster;
- una comprobación de que cada criterio tiene su test.

## Decisión

1. **SDD y TDD forman un solo flujo.**
   - El SDD fija **qué** debe hacer el sistema, con los criterios EARS de `requirements.md`.
   - El TDD lo convierte en código. A cada criterio `<funcionalidad> R<n>.<m>` le corresponde al menos un test que lo cita en su docstring. Después viene el código mínimo que lo hace pasar y, por último, el refactor.
   - La trazabilidad queda completa: criterio → test → commit.
2. **Ciclo rojo → verde → refactor, siempre:**
   - **Rojo:** el test se escribe antes que el código y se ve fallar **por el motivo correcto**, no por un error de importación o de sintaxis.
   - **Verde:** se escribe el código mínimo. Se usan los patrones del máster:
     - *fake it till you make it*: al principio se devuelve un valor fijo;
     - triangulación: se añaden casos que obligan a generalizar.
   - **Refactor:** se mejora el código con los tests en verde. Regla del Boy Scout (dejar el código más limpio de lo que estaba), sin números mágicos y con una complejidad baja.
   - El ciclo también se aplica al código que no tiene spec, como las tareas de infraestructura con lógica (por ejemplo, el esqueleto andante de la tarea 10). No hay código de producción sin un test que lo exija.
3. **Pirámide de tests (el "Mapa de pruebas" del máster), por capas:**

   | Tipo | Dónde | Cómo |
   |---|---|---|
   | Unitarios: la base, la mayoría | `domain/` y `application/` | Rápidos, aislados y deterministas: el reloj y el azar se inyectan con semilla ([0004](0004-clean-architecture.md)). Los puertos se sustituyen por *fakes* en memoria que implementan el `Protocol`, mejor que por mocks. |
   | Integración: en torno al 20-30 % | `infrastructure/` | Adaptadores contra recursos reales y controlados: `tmp_path` para ficheros, SQLite en memoria, HTTP falso. Con el backend, la API con el cliente de pruebas de FastAPI. |
   | E2E: pocos | Flujos críticos | Cuando existan. Por ejemplo, descargar un mundo de la API a la base de datos local. |
   | Seguridad | Todas las capas | Tests negativos ([0013](0013-ssdlc.md)): entradas inválidas, path traversal y, en la API, las matrices "usuario A contra los objetos de B" y "rol × endpoint × método" ([0019](0019-api-rest-publica.md)). |
   | IA | Generación de contenido | Generador falso en el CI. La integración con Ollama lleva la marca `llm` y solo se ejecuta en local ([0016](0016-byok-en-el-cliente.md)). |

   `presentation/` (Pyxel) no tiene reglas de juego, así que apenas necesita tests: se prueba lo que hay debajo.
4. **Cobertura, como en el máster:**
   - 80 % de líneas y de ramas en todo el proyecto;
   - **100 % en `domain/`**, donde están las reglas del juego.

   La cobertura es una guía, no el objetivo: un test sin aserciones útiles no cuenta.
5. **Quality gates, como en el máster:**
   - **pre-commit:** lint, formato, tipos, detect-secrets y **tests unitarios**. Así, cada commit está en verde y lleva el test junto con su código.
   - **pre-push y CI:** la suite completa con cobertura (integración y, cuando existan, E2E), los contratos de capas y la seguridad.
   - **Complejidad:** la regla C901 de ruff, con un máximo de 10. No añade dependencias.
6. **Evidencia del ciclo:**
   - En el `tasks.md` de cada spec, la casilla "Test que falla" solo se marca después de ver el test fallar por el motivo correcto.
   - La bitácora lo recoge.
   - Los commits siguen Conventional Commits, con `Refs: <funcionalidad> R<n>.<m>`.
7. **TDD con IA:**
   - La IA propone los tests a partir de los criterios EARS, y añade casos límite y de error. El autor los revisa contra la spec.
   - **La IA nunca modifica, borra, salta ni debilita un test para que pase.** Si un test está mal, es porque la spec está mal o incompleta. Primero se corrige la spec, con el autor (*spec-anchored*, [0012](0012-sdd-spec-anchored.md)), y después el test.
   - Ningún test depende del orden de ejecución, de la red ni de una IA real.
8. **Trazabilidad comprobada:**
   - al cerrar una funcionalidad, `/implementar` comprueba que cada criterio de `requirements.md` tiene al menos un test que lo cita;
   - cuando exista código, `/coherencia` lo vuelve a comprobar.

## Alternativas consideradas

| Alternativa | Por qué no |
|---|---|
| Tests al final (*test-after*) | Ya se descartó en la [0011](0011-flujo-de-trabajo.md): peor diseño y tests de relleno para la cobertura. |
| TDD sin vínculo con la spec | Se pierde la trazabilidad con los criterios EARS, que es lo que une el SDD y el TDD. |
| BDD con Gherkin (Dado/Cuando/Entonces) y pytest-bdd | Duplica los criterios, que ya están en EARS, y añade una dependencia. Ese formato ya se descartó al adoptar el del máster ([0012](0012-sdd-spec-anchored.md)). |
| 80 % global de líneas (lo que había) | Menos alineado con el máster: no mide las ramas ni exige más al dominio. |
| 95 % global | Lleva a tests de relleno. El máster aconseja objetivos diferenciados. |
| Commits separados: `test:` en rojo y `feat:` en verde | El historial de git mostraría el ciclo, pero choca con un pre-commit que ejecuta los tests unitarios: habría que marcar los tests en rojo con `xfail`. |
| Mocks para todo | Atan los tests a la implementación. Los *fakes* de los puertos encajan mejor con Clean Architecture. |

## Consecuencias

- **Positivas:**
  - el TDD queda al mismo nivel que el SDD, con su propia decisión, su estrategia y sus reglas;
  - trazabilidad completa entre criterio, test y commit;
  - la IA acelera la escritura de tests sin hacer trampas;
  - el dominio tiene cobertura total, que es un buen argumento para la defensa.
- **Negativas o riesgos:**
  - los commits tardan algo más, porque el pre-commit ejecuta los tests unitarios. Por eso tienen que ser rápidos;
  - el 100 % en el dominio exige disciplina;
  - la evidencia del rojo depende de `tasks.md` y de la bitácora, no del historial de git.

## Relacionado

[0004](0004-clean-architecture.md) · [0011](0011-flujo-de-trabajo.md) · [0012](0012-sdd-spec-anchored.md) · [0013](0013-ssdlc.md) · [0016](0016-byok-en-el-cliente.md) · [0019](0019-api-rest-publica.md) · skills `spec` e `implementar` · `CLAUDE.md` (procedimiento, paso 4)

Material del máster:
- `../08.Calidad/01.Testing/` ("TDD con IA" y "Setup + Mapa de pruebas");
- `../08.Calidad/02.Code Smells, refactor y deuda/` ("Refactor seguro con TDD").
