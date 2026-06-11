# Mapa de grafos, Cypress y estado final

Fecha de verificacion: 10/06/2026.

## 1. Donde abrir los grafos

Los diagramas graficos estan versionados como imagenes PNG:

| Diagrama | Archivo grafico | Que representa |
| --- | --- | --- |
| Arquitectura | `docs/validation/diagrams/arquitectura-hu.png` | Flujo desde la API hasta el worker y el archivo PDF |
| Flujo | `docs/validation/diagrams/diagrama-flujo.png` | Decisiones del caso de uso |
| Grafo de control | `docs/validation/diagrams/grafo-control.png` | Nodos N1-N12 y caminos P1-P5 |
| Estados | `docs/validation/diagrams/transicion-estados.png` | Ciclo de sala, lock, solicitud y PDF |

Tambien estan insertados en:

```text
docs/validation/Plan_de_Pruebas_RocketChat_Transcript_PDF.docx
```

Google Doc final:

```text
https://docs.google.com/document/d/1odTtMklTZRjDOjoBkcorSS9XKDDjPVsvaDWjArz_s7U/edit
```

El codigo que dibuja las imagenes esta en:

```text
scripts/validation/build-validation-report.py
```

Funciones relevantes:

- `build_architecture_diagram`: arquitectura.
- `build_flowchart`: diagrama de flujo.
- `build_control_graph`: grafo N1-N12.
- `build_state_diagram`: transiciones de estado.

## 2. Convencion de lectura

En cada rombo:

- Rama izquierda: `No`.
- Rama derecha: `Si`.

La excepcion visual no depende del orden de los `if`; depende de la etiqueta
de la flecha. Por ejemplo, ante `room.open?`, la derecha significa `Si` y lleva
al error `room-still-open`; la izquierda significa `No` y permite continuar.

## 3. Relacion entre grafo, codigo y pruebas

Codigo principal:

```text
apps/meteor/ee/app/livechat-enterprise/server/lib/requestPdfTranscript.ts
```

Pruebas de caminos:

```text
apps/meteor/tests/unit/server/livechat/lib/requestPdfTranscript.spec.ts
```

| Camino | Recorrido | Prueba |
| --- | --- | --- |
| P1 | N1-N2-N3-N12 | Sala abierta |
| P2 | N1-N2-N4-N5-N12 | Sala sin visitante |
| P3 | N1-N2-N4-N6-N7-N12 | Lock activo o PDF existente |
| P4 | N1-N2-N4-N6-N8-N9-N10-N12 | Ejecucion directa en `TEST_MODE` |
| P5 | N1-N2-N4-N6-N8-N9-N11-N12 | Envio a `QueueWorker` |

La complejidad ciclomatica es cinco: cuatro decisiones mas uno. Por eso P1-P5
son el conjunto minimo de caminos independientes.

Para leer el grafo junto al codigo:

1. Abra `grafo-control.png` y ubique el nodo inicial N1.
2. En cada rombo, siga izquierda para `No` y derecha para `Si`.
3. Busque la condicion equivalente en `requestPdfTranscript.ts`.
4. Siga el recorrido hasta N12 y anote el identificador P1-P5.
5. Abra `requestPdfTranscript.spec.ts` y busque el caso que valida ese camino.

## 4. Donde estan las pruebas Cypress

Proyecto Cypress aislado:

```text
scripts/validation/cypress/
```

| Archivo | Cobertura |
| --- | --- |
| `cypress/e2e/transcript-api.cy.js` | 6 API E2E: autenticacion, permiso, sala, PDF e idempotencia |
| `cypress/e2e/transcript-security-performance.cy.js` | 3 controles de seguridad y 1 escenario de rendimiento |
| `cypress/e2e/transcript-ui-accessibility-regression.cy.js` | UI real, Axe, regresion visual y generacion del PDF |
| `lib/rocketchat-api.cjs` | Preparacion de usuarios, visitantes, salas y carga concurrente |
| `cypress/support/commands.js` | Comandos reutilizables de API y autenticacion |
| `cypress.config.cjs` | Tareas Node, evidencia y comparacion visual |
| `snapshots/transcript-pdf-export-view.png` | Linea base versionada de regresion |

Comando unico:

```powershell
.\scripts\validation\run-request-pdf-transcript-cypress-tests.ps1
```

Resultado verificado:

```text
17 passing, 0 failing
6 Cucumber + 6 API + 3 seguridad + 1 rendimiento + 1 UI/a11y/regresion
```

## 5. Evidencias Cypress

```text
docs/validation/evidence/cypress-transcript-validation.log
docs/validation/evidence/cypress-transcript-performance.json
docs/validation/evidence/cypress-transcript-accessibility.json
docs/validation/evidence/cypress-transcript-visual-regression.json
docs/validation/evidence/cypress-transcript-visual-diff.png
docs/validation/evidence/cypress-transcript-pdf.png
```

## 6. Estado de implementacion

Completado:

- 14 pruebas unitarias y de API aislada.
- 6 escenarios Cucumber y 11 pruebas Cypress integrales.
- Screenplay y Gherkin trazados por identificador.
- Factory Method, inyeccion de dependencias, puertos y factory del handler.
- Cobertura focalizada superior al 80%.
- SonarQube con Quality Gate `OK`.
- Jenkins build #11 `SUCCESS` con 14 unitarias, 17 Cypress/Cucumber y Sonar en la misma ejecucion.
- Stagehand y DeepEval.
- Diagramas graficos y trazabilidad P1-P5.

Pendientes o riesgos residuales:

- Faltan capturas manuales individuales de los casos unitarios exigidas por la
  rubrica; los resultados automatizados si estan disponibles.
- La imagen Docker oficial 8.0.1 no incorpora todavia la correccion ARIA local
  de `QuickActionOptions.tsx`. Cypress registra los hallazgos conocidos y falla
  ante cualquier violacion critica no aceptada.
- El lock es local al proceso; un despliegue horizontal requiere lock
  distribuido.
