# 0013 — SSDLC explícito: la seguridad en cada etapa del ciclo de vida

| | |
|---|---|
| **Estado** | Aceptada |
| **Fecha** | 2026-12-17 |
| **Tipo** | Seguridad |
| **Fase** | Fase 0 – Cimientos |
| **Decidido por** | Autor (a propuesta de la IA) |
| **Usuario** | `rogermasias` |

## Contexto

El módulo de Seguridad del máster trata:
- el SSDLC (Secure Software Development Lifecycle);
- *shift-left security*, que adelanta la seguridad en lugar de dejarla para el final;
- *security by design*;
- DevSecOps y herramientas como Snyk.

El TFM tiene que mostrar que la seguridad forma parte del método, no solo de una auditoría final.

## Decisión

La seguridad se integra en cada etapa del ciclo de vida:

| Etapa | Qué se hace |
|---|---|
| Requisitos | Requisitos de `Tipo: Seguridad` en `requirements.md` siempre que intervengan datos, ficheros, red o usuarios |
| Diseño | Sección "Seguridad (SSDLC)" en cada `design.md`: activos, amenazas (categorías OWASP), controles y riesgos aceptados |
| Implementación | Reglas de codificación segura de `CLAUDE.md` y tests negativos |
| Verificación | pre-commit (detect-secrets), bandit (SAST), pip-audit (SCA) y la skill `/revision-seguridad` |
| Despliegue y operación | CI en cada cambio; en fases futuras, Docker, Sentry y monitorización |

Los riesgos aceptados se registran como decisiones.

## Alternativas consideradas

| Alternativa | Por qué no |
|---|---|
| Formalizarlo cuando exista el backend | Llega tarde: va en contra del *shift-left*. |
| Revisar la seguridad solo al final del proyecto | Es justo lo que el máster desaconseja: los cambios tardíos son caros. |

## Consecuencias

- **Positivas:** la seguridad se ve en cada spec y en cada fase, algo fácil de defender ante el tribunal, y los fallos se detectan pronto.
- **Negativas o riesgos:** algo más de trabajo en cada `design.md`. En funcionalidades sin datos, ficheros ni red, la sección se resuelve con "No aplica" y su motivo.

## Relacionado

[0006](0006-backend-fastapi.md) · [0012](0012-sdd-spec-anchored.md) · skill `revision-seguridad` · `CLAUDE.md` (sección "Seguridad (SSDLC)")
