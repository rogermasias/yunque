# 0016 — BYOK en el cliente: la clave del jugador nunca sale de su equipo

| | |
|---|---|
| **Estado** | Aceptada |
| **Fecha** | 2026-12-21 |
| **Tipo** | Seguridad |
| **Fase** | Fase 0 – Cimientos (se planifica aquí; se implementa en una fase futura) |
| **Decidido por** | Propuesta de la IA · confirmada por el autor (2026-12-21), que pidió incluir Ollama para pruebas y generación en local |
| **Usuario** | `rogermasias` |

## Contexto

Con BYOK ([0015](0015-generacion-con-ia-genkit.md)), el juego maneja un secreto de un tercero: la clave de API del jugador, que puede generar gasto en su cuenta. Hay dos formas de usarla:
- llamar al proveedor de IA **desde el cliente**;
- llamar **desde nuestro backend**, lo que obliga a que el jugador nos entregue su clave.

Además, el autor quiere poder usar **IA local con Ollama**, tanto para desarrollar y probar como para generar contenido en partida, sin coste.

## Decisión

1. **La clave nunca sale del equipo del jugador.**
   - Se guarda en el almacén de credenciales del sistema operativo, por ejemplo con la librería `keyring` (Administrador de credenciales de Windows, Llavero de macOS).
   - Nunca va a ficheros de partida, a la configuración en claro, a logs, a la telemetría ni a los prompts.
   - **Nunca se envía a nuestro servidor.**
2. **La generación se ejecuta en el cliente de escritorio**: un adaptador Genkit en `game/.../infrastructure/` llama directamente al proveedor elegido. En la versión web (Pyxel/WASM) probablemente no estará disponible; se confirmará en la spec.
3. **El contenido generado siempre se valida** contra su esquema (Pydantic) y contra las reglas del dominio: límites de estadísticas, equilibrio, longitudes y caracteres permitidos. Si no es válido, se reintenta una vez o se recurre al generador procedimental.
4. **El servidor no confía en el contenido generado.**
   - Si un mundo o monstruo generado afecta a funciones online (ranking, partidas en la nube, compartir), el backend lo vuelve a validar con las mismas reglas del dominio y lo marca como contenido generado, por ejemplo para llevarlo a un ranking separado.
   - Para publicarse en el repositorio de mundos, pasa por la misma validación y moderación que cualquier otro mundo ([0017](0017-dos-bases-de-datos.md)).
5. **La IA es opcional.** Sin un proveedor configurado, el juego usa un generador procedimental con semilla, que también sirve de adaptador en los tests.
6. **Se protege el gasto del jugador**:
   - límite de tokens por petición;
   - timeout;
   - nada de reintentos en bucle;
   - confirmación antes de generar;
   - aviso del proveedor y del modelo en uso.
7. **Proveedores locales (Ollama).**
   - No usan clave: solo se configuran la URL del servidor de Ollama y el modelo.
   - Por defecto, solo se admite `localhost`. Si el jugador apunta a otra máquina, el juego le avisa: Ollama no tiene autenticación, y la petición y el contenido viajan por la red.
   - La URL se valida: solo `http` o `https`.
   - El timeout se mantiene: aquí no se gasta dinero, sino la CPU y la GPU del jugador.
8. **Pruebas sin coste:**

   | Nivel | Con qué | Dónde |
   |---|---|---|
   | Tests unitarios y CI | Generador falso o procedimental, con semilla y sin red | Siempre, también en GitHub Actions |
   | Tests de integración del adaptador Genkit | Ollama local, con el marcador `@pytest.mark.llm`, excluidos por defecto | Solo en local, nunca en CI |
   | Ajuste del prompt base (Dotprompt) | Ollama local | Durante el desarrollo |

### OWASP GenAI LLM Top 10 2026 aplicado (numeración del máster, módulo 10.04)

| Categoría | Control |
|---|---|
| LLM01 Prompt Injection | La petición del jugador entra como dato delimitado dentro de la plantilla, con longitud máxima. La salida está restringida al esquema. |
| LLM02 Sensitive Information Disclosure | La clave nunca entra en prompts, logs ni telemetría. Al servidor solo llega el contenido ya validado. |
| LLM03 Excessive Agency | El generador no tiene herramientas ni permisos: solo devuelve datos. |
| LLM04 Supply Chain | Genkit y sus plugins, fijados en `uv.lock` y auditados con pip-audit. Solo se admiten los proveedores de una lista permitida. |
| LLM06 Unbounded Consumption | Límites de tokens, timeout, ningún bucle de reintentos y confirmación del jugador. Con Ollama, el consumo es de los recursos locales, así que el timeout se mantiene. |
| LLM07 Misinformation | La validación de dominio descarta los valores incoherentes (estadísticas imposibles, reglas rotas). |
| LLM08 Hidden Context Exposure | El prompt base es público (está en el repositorio) y no contiene secretos ni datos internos. |
| LLM10 Improper Output Handling | Validación de esquema y de dominio. El texto se escapa antes de mostrarlo o de enviarlo al servidor (evita XSS en un ranking web, por ejemplo). |

Prácticamente no aplican: LLM05 (envenenamiento de datos o del modelo: no se entrena ningún modelo) y LLM09 (debilidades de vectores y embeddings: no hay RAG).

## Alternativas consideradas

| Alternativa | Por qué no |
|---|---|
| BYOK en el servidor: el jugador entrega su clave a nuestro backend | El proyecto custodiaría secretos de terceros, con cifrado en reposo, gestión de claves y una responsabilidad enorme ante una brecha. |
| La clave en un fichero de configuración en claro | Cualquier malware o una simple copia de la carpeta la expone (OWASP A04 Cryptographic Failures). |
| Tests de CI contra un proveedor real | Cuestan dinero, necesitan una clave en el CI y no son deterministas. |

## Consecuencias

- **Positivas:**
  - el proyecto nunca ve ni custodia claves de terceros;
  - superficie de ataque mínima;
  - con Ollama se puede desarrollar, probar y hacer la demo de la defensa sin internet, sin clave y sin coste;
  - es un buen caso de estudio de OWASP GenAI LLM y de gestión de secretos para la defensa.
- **Negativas o riesgos:**
  - la generación con IA solo funcionará en escritorio (la versión web, a confirmar);
  - el contenido generado en el cliente obliga a revalidarlo en el servidor;
  - se añade una dependencia más (`keyring`);
  - los modelos locales pequeños son menos fiables con la salida estructurada. Por eso la validación y el respaldo procedimental son imprescindibles, y en la spec se comprobará si el plugin de Ollama para Genkit Python admite esquemas.

## Relacionado

[0004](0004-clean-architecture.md) · [0006](0006-backend-fastapi.md) · [0013](0013-ssdlc.md) · [0015](0015-generacion-con-ia-genkit.md) · [0017](0017-dos-bases-de-datos.md)
