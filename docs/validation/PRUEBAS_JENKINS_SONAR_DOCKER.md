# Pruebas, Jenkins, SonarQube y Docker

## 1. Estado final

Fecha de verificacion: 10/06/2026.

| Componente | Resultado |
| --- | --- |
| Rocket.Chat Docker | Operativo en `http://127.0.0.1:3000` durante las E2E |
| Pruebas aisladas | 14 passing |
| API E2E | 6 passing, con PDF real |
| Cypress API | 6 passing |
| Cypress seguridad y rendimiento | 4 passing |
| Cypress UI, accesibilidad y regresion | 1 passing |
| Cucumber | 6 escenarios passing |
| Stagehand | `observe`, `act` y `extract` passing |
| DeepEval | Correctitud 0.90, fidelidad 1.00, toxicidad 0.00 |
| Jenkins | Build #11 `SUCCESS`, incluidas las 17 Cypress/Cucumber |
| SonarQube | Quality Gate `OK`, cobertura 94.0% |

## 2. Pruebas automatizadas

| Cantidad | Archivo | Cobertura |
| ---: | --- | --- |
| 8 | `tests/unit/server/livechat/lib/requestPdfTranscript.spec.ts` | Caminos P1-P5, lock, limite y modos |
| 5 | `tests/unit/server/livechat/api/createRequestPdfTranscriptApiHandler.spec.ts` | Sala, acceso, delegacion y errores |
| 1 | `tests/unit/server/livechat/api/transcript.spec.ts` | Cableado productivo |
| 6 | `scripts/validation/cypress/cypress/e2e/transcript-api.cy.js` | API real, PDF e idempotencia |
| 4 | `scripts/validation/cypress/cypress/e2e/transcript-security-performance.cy.js` | Seguridad y concurrencia |
| 1 | `scripts/validation/cypress/cypress/e2e/transcript-ui-accessibility-regression.cy.js` | UI, Axe y regresion visual |
| 6 | `scripts/validation/cypress/cypress/e2e/request-pdf-transcript.feature` | Gherkin ejecutado por Cucumber |

## 3. Que ejecuta Jenkins

`Jenkinsfile.validation` ejecuta:

1. Verificacion del workspace.
2. Las 14 pruebas aisladas.
3. Cobertura NYC con minimo de 80% en todas las metricas.
4. Etapa Cypress/Cucumber opcional mediante `RUN_CYPRESS_E2E`.
5. Detencion temporal de Rocket.Chat despues de Cypress para liberar memoria.
6. Analisis de los cuatro archivos productivos y espera del Quality Gate.
7. Archivo de cobertura y evidencias funcionales, UI e IA.
8. Restauracion de Rocket.Chat y validacion de `/api/info`.

La etapa Cypress requiere la instancia licenciada activa. Con
`-RunCypressE2E`, Jenkins ejecuta Cypress antes de Sonar, detiene solo el
contenedor de Rocket.Chat mientras corre el escaner y lo restaura al finalizar.

## 4. Resultado Jenkins y SonarQube

| Metrica | Resultado | Regla |
| --- | ---: | ---: |
| Build Jenkins | #11 SUCCESS | Obligatorio |
| Cobertura total | 94.0% | >= 80% |
| Cobertura de lineas | 100.0% | >= 80% |
| Cobertura de ramas | 84.8% | >= 80% |
| Bugs | 0 | 0 |
| Vulnerabilidades | 0 | 0 |
| Code smells | 0 | 0 |
| Duplicacion | 0.0% | Informativa |
| Quality Gate | OK | Obligatorio |

SonarQube analiza:

```text
apps/meteor/ee/app/livechat-enterprise/server/api/transcript.ts
apps/meteor/ee/app/livechat-enterprise/server/api/requestPdfTranscriptRouteConfig.ts
apps/meteor/ee/app/livechat-enterprise/server/lib/createRequestPdfTranscriptApiHandler.ts
apps/meteor/ee/app/livechat-enterprise/server/lib/requestPdfTranscript.ts
```

## 5. Comandos reproducibles

Ejecutar desde la raiz del repositorio.

### Producto y pruebas Docker

```powershell
.\scripts\validation\start-rocketchat.ps1 -TestMode
.\scripts\validation\cleanup-cypress-test-data.ps1
.\scripts\validation\run-request-pdf-transcript-tests.ps1
.\scripts\validation\run-request-pdf-transcript-coverage.ps1
.\scripts\validation\run-request-pdf-transcript-cypress-tests.ps1
```

### IA aplicada al testing

```powershell
.\scripts\validation\run-stagehand-transcript-validation.ps1
.\scripts\validation\run-deepeval-transcript-validation.ps1
```

### Jenkins y SonarQube

Iniciar los servicios de validacion:

```powershell
$env:SONAR_TOKEN = (Get-Content .runtime\sonar-token.txt -Raw).Trim()
.\scripts\validation\start-sonarqube.ps1
.\scripts\validation\start-jenkins.ps1
```

Ejecutar el pipeline completo con 6 escenarios Cucumber y 11 pruebas Cypress:

```powershell
.\scripts\validation\run-jenkins-pipeline.ps1 -RunCypressE2E
```

El pipeline detiene y restaura automaticamente solo el contenedor de
Rocket.Chat. Para ejecutar un pipeline rapido sin Cypress:

```powershell
.\scripts\validation\run-jenkins-pipeline.ps1
```

## 6. Evidencias

```text
docs/validation/evidence/jenkins-pipeline.json
docs/validation/evidence/jenkins-build-11.log
docs/validation/evidence/sonarqube-ci.json
docs/validation/evidence/cypress-transcript-validation.log
docs/validation/evidence/cypress-transcript-performance.json
docs/validation/evidence/cypress-transcript-accessibility.json
docs/validation/evidence/cypress-transcript-visual-regression.json
docs/validation/evidence/cypress-transcript-pdf.png
docs/validation/evidence/cucumber-transcript-report.json
docs/validation/evidence/cucumber-transcript-report.html
docs/validation/evidence/stagehand-transcript-validation.json
docs/validation/evidence/deepeval-transcript-quality.json
apps/meteor/coverage/coverage-summary.json
apps/meteor/coverage/lcov.info
```
