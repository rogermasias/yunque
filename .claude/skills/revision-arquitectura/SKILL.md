---
name: revision-arquitectura
description: Revisa que el código del TFM cumple Clean Architecture (regla de dependencias, dominio puro, puertos y adaptadores) y los principios SOLID, DRY, KISS y YAGNI. Úsala después de implementar un requisito relevante, antes de cerrar una fase, o cuando el autor pregunte si el diseño o la arquitectura son correctos.
argument-hint: [ruta o funcionalidad; por defecto, core/src y game/src]
---

# Revisión de arquitectura

Skill de **solo lectura**: informa, no corrige. Las correcciones se hacen después con `/implementar`, si el autor lo pide.

En el bucle de `/implementar`, el subagente `evaluador-arquitectura` aplica los apartados 2 y 3 al diff de las vueltas en las que la ficha lo activa, y a la spec entera en el panel final (decisión 0031). Esta skill hace la revisión **completa** del proyecto: antes de cerrar una fase o cuando lo pida el autor.

Alcance: `$ARGUMENTS`. Si está vacío, `core/src/` y `game/src/`, y también `server/` si tiene código. El dominio vive en `core/` (decisión 0026).

## 1. Comprobación automática

Si existe la configuración de import-linter, ejecuta `uv run lint-imports` e incluye el resultado. Si no existe, indícalo.

## 2. Checklist de Clean Architecture

- [ ] El dominio (`core/`) no importa nada de `game/` ni de `server/`, ni librerías externas, de E/S o de juego (`pyxel`, `fastapi`, `json`, `pathlib`, `requests`, `httpx`…). Su `pyproject.toml` no tiene dependencias.
- [ ] El dominio no usa directamente `datetime.now()`, `time`, `random` ni variables de entorno: se inyectan (el reloj, y la aleatoriedad como generador con semilla).
- [ ] `game/` y `server/` no se importan entre sí: se hablan solo por la API REST. El servidor no instala Pyxel.
- [ ] `application/` solo depende de `core`. Los puertos son `typing.Protocol` definidos en `application/`.
- [ ] `infrastructure/` implementa los puertos y no contiene reglas de juego.
- [ ] `presentation/` solo convierte el input en casos de uso y el estado en dibujo. No decide reglas (daño, turnos, victoria…).
- [ ] Solo `main.py` crea y conecta los adaptadores (composition root). No hay singletons ni estado global fuera de `presentation/`.
- [ ] Los tests de `domain` y `application` no necesitan Pyxel ni ficheros reales.
- [ ] Código reutilizable (decisión 0032): lo genérico está en la `shared/` de su capa, y cada `shared/` no importa nada del resto de su capa (ni escenas, ni casos de uso, ni adaptadores concretos). No hay en `shared/` código que solo use un sitio y dependa de él, ni módulos cajón de sastre (`utils.py`, `helpers.py`, `common.py`). Lo que ya se usa en dos sitios no está duplicado fuera de `shared/`.

## 3. Principios

- **S**: cada clase tiene una sola razón para cambiar. Señal de alarma: una clase `Game` o `Battle` que calcula, dibuja, guarda y lee el input.
- **O**: las habilidades, enemigos u objetos nuevos se añaden sin modificar el código existente (estrategias, registro). Señal de alarma: cadenas largas de `if/elif` por tipo.
- **L**: un subtipo puede sustituir a su tipo base sin romper nada. Por ejemplo, un `Enemy` no lanza `NotImplementedError` en un método que el combate necesita.
- **I**: puertos pequeños y específicos. Señal de alarma: un `Repository` con 15 métodos que nadie usa a la vez.
- **D**: los casos de uso dependen de puertos, no de adaptadores concretos.
- **DRY / KISS / YAGNI**: duplicación real, complejidad innecesaria y código "por si acaso".

## 4. Informe

| Severidad | Ubicación | Principio | Problema | Propuesta |
|---|---|---|---|---|
| Alta · Media · Baja | `fichero.py:línea` | p. ej. regla de dependencias | … | … |

Cierra con el veredicto (OK / OK con observaciones / Requiere cambios), los 3 cambios más importantes y si alguno merece registrarse con `/decision`.
