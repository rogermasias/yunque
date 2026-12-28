# Ficha — <funcionalidad>, tarea NN

**Spec:** `specs/NNN-<funcionalidad>/` · **Tarea:** NN de `tasks.md` · **Fecha:** AAAA-MM-DD · **Usuario:** `<usuario de Git que lanzó /implementar>` · **Aprobada por:** solo si la ficha necesitó cambiar la spec (decisión 0024)

## Objetivo

<Qué hace la tarea, en una o dos frases.>

## Criterios

Texto literal de `requirements.md`:

- `<funcionalidad> R<n>.<m>`: CUANDO …, EL Sistema DEBERÁ …

## Capas y ficheros

| Capa | Fichero | Nuevo o existente | Qué cambia |
|---|---|---|---|
| `domain` | `core/src/tfm_rpg_core/….py` | Nuevo | … |
| `application` | `game/src/tfm_rpg/application/….py` | Nuevo | … |

## Interfaz

Firmas públicas que crea o usa la tarea, con sus tipos. Si son nuevas, el generador las crea sin lógica antes del rojo.

```python
# firmas, sin cuerpo
```

## Tests

| Criterio | Tipo | Qué comprueba | Casos límite y de error |
|---|---|---|---|
| R<n>.<m> | Unitario · Integración · Seguridad | … | … |

## Fuera de alcance

- …

## Seguridad

<Entradas, ficheros, red o datos que toca la tarea, y el control de `design.md` que aplica. Si no aplica, dilo y explica por qué.>

## Registro del bucle

| Vuelta | Paso | Rol | Resultado | Hallazgos |
|---|---|---|---|---|
| 0 | Rojo | tester | … | — |

**Hallazgos menores pendientes para el autor:** …
