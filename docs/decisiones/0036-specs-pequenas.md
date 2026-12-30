# 0036 — Specs pequeñas: una sola capacidad por spec

| | |
|---|---|
| **Estado** | Sustituida en parte por [0038](0038-inicio-de-sesion-local.md) |
| **Fecha** | 2026-12-30 |
| **Tipo** | Proceso |
| **Fase** | Fase 0 – Cimientos |
| **Decidido por** | Autor: pidió specs más pequeñas después de probar la 001 y eligió que la siguiente solo haga el juego multiidioma |
| **Usuario** | `rogermasias` |

## Contexto

La spec `001-pantalla-de-carga` hacía muchas cosas a la vez: la criatura, su dibujo, el catálogo, el azar, la barra, las escenas y el arranque. Acabó en 20 tareas y 28 criterios, y un cambio a mitad de camino ([0035](0035-dibujos-de-criaturas-como-datos.md)) obligó a retirar código ya hecho. Una spec así cuesta de leer, de aprobar y de cambiar.

## Decisión

1. **Cada spec hace una sola cosa**, que se puede contar en una frase, probar a mano e integrar por sí sola. Si la frase necesita una "y", probablemente son dos specs.
2. Lo que aparezca al escribirla y no sea imprescindible va a "Fuera de alcance" y, si interesa, a otra spec.
3. **La siguiente spec es `002-textos-multiidioma`**: el juego muestra sus textos en el idioma configurado.
4. **El movimiento por la cuadrícula pasa a ser `003-movimiento-en-cuadricula`**, porque el número sigue el orden de creación. Sigue siendo la segunda parte del esqueleto andante. Al escribirla se valora si cabe en una sola spec.

Sustituye en parte a la [0033](0033-esqueleto-andante-pantalla-de-carga.md): solo cambia el número y el orden de la spec de la cuadrícula.

## Alternativas consideradas

| Alternativa | Por qué no |
|---|---|
| Seguir con specs como la 001 | Se aprueban y se cambian peor, y la rama tarda más en llegar a `main` |
| Un límite fijo de tareas o de criterios | Un número no dice si la spec hace una cosa o varias. Basta con la regla de la frase |
| Añadir los idiomas a la spec de la cuadrícula | Son dos cosas independientes: justo lo que se quiere evitar |

## Consecuencias

- **Positivas:** aprobaciones más rápidas, ramas más cortas y cambios de idea más baratos.
- **Negativas o riesgos:** más specs, y cada una con su documentación, su panel final y su integración. Se compensa ajustando el tamaño de los documentos al de la spec.

## Relacionado

[0024](0024-implementacion-en-bucle.md) · [0025](0025-carpeta-specs.md) · [0030](0030-ramas-por-spec-e-integracion.md) · [0033](0033-esqueleto-andante-pantalla-de-carga.md) · [specs/002-textos-multiidioma](../../specs/002-textos-multiidioma/requirements.md)
