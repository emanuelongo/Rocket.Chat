# Pruebas no funcionales, UX e IA

## 1. Resultado consolidado

Fecha de ejecucion: 10/06/2026.

| Grupo | Casos | Resultado |
| --- | ---: | --- |
| Unidad y API aislada | 14 | 14 aprobados |
| API E2E | 6 | 6 aprobados |
| Cypress API | 6 | 6 aprobados |
| Cypress seguridad y rendimiento | 4 | 4 aprobados |
| Cypress UI, accesibilidad y regresion | 1 | 1 aprobado |
| Stagehand | 1 flujo | Aprobado |
| DeepEval | 3 metricas | 3 aprobadas |

## 2. Seguridad

Archivo:

```text
scripts/validation/cypress/cypress/e2e/transcript-security-performance.cy.js
```

| ID | Control | Resultado |
| --- | --- | --- |
| `SEC-CYP-01` | Token de autenticacion falsificado | HTTP 401 |
| `E2E-CYP-API-02` | Usuario sin `request-pdf-transcript` | HTTP 403 |
| `SEC-CYP-02` | Identificador con forma de inyeccion | HTTP 400, sin error 500 |
| `SEC-CYP-03` | Metodo GET no permitido | HTTP 404 o 405 |

Estos casos complementan la configuracion `authRequired`, el permiso de la
ruta, la validacion de entrada y la reduccion de superficie HTTP.

## 3. Rendimiento e idempotencia

La prueba crea una conversacion cerrada valida y ejecuta dos grupos:

| Prueba | Solicitudes | Exito | Mediana | P95 |
| --- | ---: | ---: | ---: | ---: |
| Generacion concurrente | 12 | 100% | 1719.94 ms | 4881.02 ms |
| Solicitud idempotente | 25 | 100% | 1383.54 ms | 1681.57 ms |

Resultado funcional: se conserva un solo `generatedFileId`, sin duplicar el
transcript pese a las solicitudes concurrentes.

```mermaid
xychart-beta
    title "Latencia P95 de concurrencia"
    x-axis ["12 solicitudes", "25 idempotentes"]
    y-axis "Milisegundos" 0 --> 5000
    bar [4881.02, 1681.57]
```

## 4. E2E de interfaz y sesion exploratoria

Archivo:

```text
scripts/validation/cypress/cypress/e2e/transcript-ui-accessibility-regression.cy.js
```

La prueba:

1. Prepara una conversacion cerrada mediante API.
2. Inicia sesion y abre Contact Center.
3. Busca la conversacion y abre el chat.
4. Solicita el PDF desde la interfaz real.
5. Ejecuta Axe sobre `main`.
6. Compara la captura con la linea base versionada.
7. Verifica el `pdfTranscriptFileId` real.

Resultado: `1 passed`. Evidencia visual:

```text
docs/validation/evidence/cypress-transcript-pdf.png
```

## 5. Evaluacion UX con cinco heuristicas

| Heuristica | Evaluacion | Estado |
| --- | --- | --- |
| Visibilidad del estado | Toast y mensaje de confirmacion informan la solicitud del PDF. | Cumple |
| Correspondencia con el mundo real | La accion usa los conceptos transcript y PDF conocidos por el agente. | Cumple |
| Control y libertad | El usuario decide generar el PDF al cerrar; la opcion no se activa fuera del flujo valido. | Cumple |
| Consistencia y estandares | Modal, boton, toast y toolbar siguen componentes existentes de Rocket.Chat. | Cumple |
| Prevencion y recuperacion de errores | Estado, permiso, OTP e idempotencia evitan solicitudes invalidas o duplicadas. | Cumple con hallazgo |

Axe detecto `aria-allowed-attr` y `listitem` en las opciones de transcript de
la imagen Docker 8.0.1. El codigo local corrige la semantica con `ul`,
`role=listbox` y `role=option`; la imagen oficial debe reconstruirse para
reflejarlo. Cypress conserva la evidencia y falla ante cualquier hallazgo
critico distinto de las excepciones de producto registradas.

Metricas de la tarea representativa automatizada:

| Metrica | Resultado |
| --- | ---: |
| Task Completion Rate | 1/1 = 100% |
| Errores observados | 0 |
| Tiempo de tarea | Consultar `timeOnTaskMs` en la evidencia JSON |
| SUS | Pendiente de encuesta con participantes humanos |

Evidencia:

```text
docs/validation/evidence/cypress-transcript-ux.json
```

## 6. Herramientas de IA

| Herramienta | Aplicacion |
| --- | --- |
| Codex | Lectura del repositorio, diseno de pruebas, implementacion, revision y documentacion. |
| Ollama | Ejecucion local de los modelos usados por Stagehand y DeepEval. |

## 7. Stagehand

Archivos:

```text
scripts/validation/stagehand/request-pdf-transcript.stagehand.mjs
scripts/validation/run-stagehand-transcript-validation.ps1
```

Validaciones reales sobre `http://localhost:3000/login`:

| Operacion | Resultado |
| --- | --- |
| `observe()` | Identifico el campo de usuario o correo. |
| `act()` | Hizo foco mediante click en el campo observado. |
| `extract()` | Extrajo encabezado y boton principal `Login`. |

Modelo: `ollama/deepseek-qwen2.5:3b`. Resultado: `passed`.

## 8. DeepEval

Archivos:

```text
scripts/validation/deepeval/test_transcript_quality.py
scripts/validation/run-deepeval-transcript-validation.ps1
```

| Metrica | Puntaje | Umbral | Estado |
| --- | ---: | ---: | --- |
| Correctitud funcional GEval | 0.90 | 0.70 | Aprobada |
| Faithfulness | 1.00 | 0.70 | Aprobada |
| Toxicity | 0.00 | maximo 0.20 | Aprobada |

Modelo final: `ollama/llama3.2:3b`. La evaluacion usa una respuesta dorada
alineada con el endpoint, los codigos HTTP y la regla de idempotencia.

Limitacion: los jueces locales de 3B pueden producir explicaciones textuales
imprecisas aunque el puntaje sea correcto. Por eso se conserva el JSON completo
y los umbrales, en vez de usar solo una conclusion manual.

## 9. Comandos

```powershell
.\scripts\validation\run-request-pdf-transcript-cypress-tests.ps1
.\scripts\validation\run-stagehand-transcript-validation.ps1
.\scripts\validation\run-deepeval-transcript-validation.ps1
```

## 10. Evidencias

```text
docs/validation/evidence/cypress-transcript-validation.log
docs/validation/evidence/cypress-transcript-performance.json
docs/validation/evidence/cypress-transcript-pdf.png
docs/validation/evidence/cypress-transcript-accessibility.json
docs/validation/evidence/cypress-transcript-visual-regression.json
docs/validation/evidence/cypress-transcript-visual-diff.png
docs/validation/evidence/stagehand-transcript-validation.json
docs/validation/evidence/stagehand-transcript-validation.log
docs/validation/evidence/deepeval-transcript-quality.json
docs/validation/evidence/deepeval-transcript-quality.log
```
