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
| `domain` | `core/src/yunque_core/….py` | Nuevo | … |
| `application` | `game/src/yunque/application/….py` | Nuevo | … |

Lo genérico y reutilizable (un componente de UI, una utilidad de E/S…) va en la `shared/` de su capa, y lo que ya existe en otro sitio y gana aquí su segundo uso se mueve allí (decisión 0032).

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

## Evaluación (decisión 0031)

El `evaluador` funcional actúa siempre. Los especialistas, según el riesgo de la tarea; en caso de duda, se activan.

| Especialista | ¿Actúa? | Por qué |
|---|---|---|
| `evaluador-arquitectura` | Sí · No | Crea módulos, puertos o adaptadores, o cruza capas o el composition root… |
| `evaluador-seguridad` | Sí · No | Toca entradas externas, ficheros, red, configuración, persistencia, usuarios, dependencias o IA… |

## Registro del bucle

| Vuelta | Paso | Rol | Resultado | Hallazgos |
|---|---|---|---|---|
| 0 | Rojo | tester | … | — |

**Veredictos del verificador:**

| Id | Veredicto | Evidencia | Qué se hizo |
|---|---|---|---|
| F1 | Confirmado · Plausible · Descartado | … | Test de regresión y corrección · Anotado para el autor · Motivo del descarte |

**Pendiente para el autor:** hallazgos plausibles y menores.

**Commit de la tarea:** `<hash corto>` en `spec/NNN-<funcionalidad>` (decisión 0030).
