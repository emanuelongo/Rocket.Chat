# Guia de exposicion y cierre de rubrica

Fecha de revision: 10/06/2026.

Proyecto: Rocket.Chat.

Historia de usuario: `HU-RC-OTP-001 - Solicitar el transcript PDF de una
conversacion omnichannel cerrada`.

## 1. Estado ejecutivo

La implementacion principal esta terminada y es reproducible:

- Rocket.Chat 8.0 funciona en Docker.
- Existen 14 pruebas unitarias y de handler.
- Cypress contiene 17 pruebas: 6 escenarios Cucumber y 11 pruebas de API,
  seguridad, rendimiento, UI, accesibilidad y regresion visual.
- Jenkins build #11 termino en `SUCCESS`.
- SonarQube reporta Quality Gate `OK`, cobertura total 94%, lineas 100% y
  ramas 84.8%.
- Los diagramas de flujo, control, estados y arquitectura estan generados
  como PNG.
- Gherkin, Cucumber y Screenplay estan implementados y ejecutados por identificador.
- Stagehand, DeepEval y Codex estan documentados como herramientas de IA.

No se debe afirmar todavia que toda la rubrica esta en nivel alto. Por alcance
de esta correccion solo se cerro Cucumber. Permanecen sin implementar:

1. La imagen Docker oficial conserva dos hallazgos Axe conocidos. El codigo
   local tiene la correccion, pero falta construir y probar esa imagen.
2. Ya existe Task Completion Rate automatizado, pero falta aplicar una
   encuesta SUS a participantes humanos.
3. Seguridad cubre autorizacion, entrada hostil y SAST con SonarQube, pero
   falta un DAST formal y analisis de dependencias.

Tambien falta exportar el informe definitivo a PDF con citas y referencias
ajustadas a APA.

## 2. Como abrir Cypress correctamente

### 2.1 Opcion recomendada

Desde la raiz del repositorio:

```powershell
.\scripts\validation\open-request-pdf-transcript-cypress.ps1
```

El script:

1. Comprueba `http://127.0.0.1:3000/api/info`.
2. Elimina únicamente datos residuales con prefijo `cypress-transcript-*`.
3. Prepara o restablece el administrador de pruebas.
4. Configura `CYPRESS_BASE_URL`.
5. Abre Cypress con el proyecto correcto.

### 2.2 Comando npx tradicional

```powershell
cd .\scripts\validation\cypress
Remove-Item Env:ELECTRON_RUN_AS_NODE -ErrorAction SilentlyContinue
npx cypress open
```

No se debe ejecutar desde una carpeta distinta sin indicar `--project`.
La suite esta aislada en `scripts/validation/cypress`.

### 2.3 Desde la raiz de Rocket.Chat

La raiz contiene `cypress.config.ts`, que redirige a la suite de validacion.
Cuando Cypress esta disponible mediante `npx`, se puede ejecutar:

```powershell
Remove-Item Env:ELECTRON_RUN_AS_NODE -ErrorAction SilentlyContinue
npx cypress open
```

Alternativa que usa directamente la instalacion versionada:

```powershell
.\scripts\validation\cypress\node_modules\.bin\cypress.cmd open --project .
```

### 2.4 Specs que deben aparecer

En `E2E Testing` deben mostrarse cuatro specs:

```text
request-pdf-transcript.feature
transcript-api.cy.js
transcript-security-performance.cy.js
transcript-ui-accessibility-regression.cy.js
```

Rutas:

```text
scripts/validation/cypress/cypress/e2e/request-pdf-transcript.feature
scripts/validation/cypress/cypress/e2e/request-pdf-transcript.js
scripts/validation/cypress/cypress/e2e/transcript-api.cy.js
scripts/validation/cypress/cypress/e2e/transcript-security-performance.cy.js
scripts/validation/cypress/cypress/e2e/transcript-ui-accessibility-regression.cy.js
```

Configuraciones:

```text
cypress.config.ts
scripts/validation/cypress/cypress.config.cjs
scripts/validation/cypress/cypress/support/e2e.js
scripts/validation/cypress/cypress/support/commands.js
```

### 2.5 Que ejecutar durante la sustentacion

Por tiempo, ejecutar visualmente:

1. `transcript-api.cy.js` para mostrar API real y PDF.
2. `transcript-ui-accessibility-regression.cy.js` para mostrar navegador,
   accesibilidad, captura y regresion.

La suite completa se ejecuta con:

```powershell
.\scripts\validation\run-request-pdf-transcript-cypress-tests.ps1
```

Resultado consolidado verificado:

```text
17 passing
6 Cucumber + 6 API + 3 seguridad + 1 rendimiento + 1 UI/a11y/regresion
```

Las specs API, seguridad, rendimiento y Cucumber autentican un administrador
y visitan Rocket.Chat antes de ejecutar solicitudes. En el panel derecho se
muestra la aplicacion real y no `about:blank`.

## 3. Evaluacion contra la rubrica nueva

La siguiente estimacion es tecnica y no garantiza la calificacion del docente.

| Criterio | Peso | Estado actual | Nivel defendible | Riesgo |
| --- | ---: | --- | --- | --- |
| Presentacion del proyecto | 5 | Completo | Alto | Bajo |
| Diseno del plan | 5 | Completo con cronograma de esta guia | Alto | Bajo |
| Desarrollo del plan | 10 | Completo | Alto | Bajo |
| Caja blanca y caja negra | 10 | Completo | Alto | Bajo |
| Unitarias automatizadas | 10 | Completo | Alto | Bajo |
| Herramientas automatizadas | 10 | Completo | Alto | Bajo |
| Gherkin, BDD y Screenplay | 5 | Cucumber ejecuta seis escenarios | Alto | Bajo |
| Jenkins, Docker y SonarQube | 5 | Completo | Alto | Bajo |
| Regresion | 5 | Completo | Alto | Bajo |
| Accesibilidad | 5 | Axe con excepciones conocidas | Medio | Alto |
| Usabilidad y UX | 5 | Nielsen y TCR; SUS pendiente | Medio | Alto |
| Seguridad | 5 | Parcial frente a OWASP/DAST/dependencias | Medio | Alto |
| IA aplicada al testing | 10 | Completo | Alto | Bajo |
| Informe y sustentacion | 10 | Preparado | Alto si se expone correctamente | Medio |

Estimacion orientativa con el estado actual: `94/100`.

Los puntos de accesibilidad, SUS y seguridad integral no se modificaron en
esta iteracion.

## 4. Cronograma ejecutado

| Fecha | Actividad | Resultado |
| --- | --- | --- |
| 08/06/2026 | Seleccion de HU, alcance y plan | HU-RC-OTP-001 definida |
| 08/06/2026 | Ejecucion Docker y caja blanca | Flujo, grafo y caminos P1-P5 |
| 09/06/2026 | Refactor, patrones y unitarias | Factory, DI, handler y 14 pruebas |
| 09/06/2026 | API, Gherkin y Screenplay | Seis escenarios E2E trazados |
| 09/06/2026 | SonarQube y Jenkins | Gates, comparacion y pipeline |
| 10/06/2026 | Migracion a Cypress | 11 pruebas y evidencias |
| 10/06/2026 | Accesibilidad, UX, IA y CI conjunto | Build #11 exitoso |
| 10/06/2026 | Configuracion Cypress interactiva | Cuatro specs visibles desde navegador |
| 10/06/2026 | Integracion Cucumber | Seis escenarios y reportes JSON/HTML |

## 5. Orden recomendado de exposicion

Duracion sugerida: 18 a 22 minutos.

### 5.1 Proyecto, modulo y alcance

Tiempo: 2 minutos.

Decir:

> Rocket.Chat es una plataforma de comunicacion y atencion omnichannel. El
> alcance se concentra en una sola HU Enterprise: solicitar el transcript PDF
> de una conversacion cerrada. La funcionalidad conecta UI, API, permisos,
> reglas de negocio, cola, servicio de transcript y worker PDF.

Mostrar:

```text
docs/validation/diagrams/arquitectura-hu.png
apps/meteor/ee/app/livechat-enterprise/server/api/transcript.ts
apps/meteor/ee/app/livechat-enterprise/server/lib/requestPdfTranscript.ts
ee/packages/omnichannel-services/src/OmnichannelTranscript.ts
ee/packages/pdf-worker/src/strategies/ChatTranscript.ts
```

### 5.2 Historia de usuario y reglas

Tiempo: 1 minuto.

Decir:

> El actor es un agente, monitor o administrador Omnichannel. Solo puede
> solicitar el PDF con autenticacion, permiso, licencia, acceso a la sala,
> conversacion cerrada, visitante asociado y sin trabajo duplicado.

Mostrar:

```text
docs/validation/request-pdf-transcript-vyv.md
docs/validation/Plan_de_Pruebas_RocketChat_Transcript_PDF_v2.1_sanitized.docx
```

Reglas productivas:

```text
apps/meteor/ee/app/livechat-enterprise/server/api/requestPdfTranscriptRouteConfig.ts
apps/meteor/ee/app/livechat-enterprise/server/lib/createRequestPdfTranscriptApiHandler.ts
apps/meteor/ee/app/livechat-enterprise/server/lib/requestPdfTranscript.ts
```

### 5.3 Plan de pruebas

Tiempo: 1 minuto.

Explicar:

- Objetivo: verificar generacion autorizada, valida e idempotente.
- Alcance: unidad, API, UI, caja blanca, caja negra y no funcionales.
- Riesgos: sala abierta, duplicados, permisos y payload incorrecto.
- Estrategias: caja negra, blanca, gris y basada en riesgos.
- Metricas: cobertura, McCabe, latencia, TCR, hallazgos y Quality Gate.
- Criterio de salida: pruebas aprobadas, cobertura mayor o igual a 80% y gate
  `OK`.

Mostrar:

```text
docs/validation/request-pdf-transcript-vyv.md
docs/validation/PRUEBAS_JENKINS_SONAR_DOCKER.md
```

### 5.4 Caja blanca

Tiempo: 2 minutos.

Abrir en este orden:

```text
docs/validation/diagrams/diagrama-flujo.png
docs/validation/diagrams/grafo-control.png
apps/meteor/ee/app/livechat-enterprise/server/lib/requestPdfTranscript.ts
apps/meteor/tests/unit/server/livechat/lib/requestPdfTranscript.spec.ts
```

Explicar:

1. Hay cuatro decisiones y complejidad ciclomatica `V(G) = 4 + 1 = 5`.
2. El conjunto minimo contiene cinco caminos independientes.
3. En todos los rombos, izquierda significa `No` y derecha significa `Si`.
4. P1 rechaza sala abierta.
5. P2 rechaza sala sin visitante.
6. P3 evita PDF o solicitud duplicada.
7. P4 ejecuta directamente con `TEST_MODE`.
8. P5 envia el trabajo a `QueueWorker`.

Mapa detallado:

```text
docs/validation/MAPA_GRAFOS_CYPRESS_Y_ESTADO_FINAL.md
```

### 5.5 Caja negra

Tiempo: 1 minuto.

Mostrar en el plan:

- Particiones de equivalencia CE-01 a CE-07.
- Valores limite 0 ms, 14.999 ms y 15.000 ms.
- Tabla de decision TD-01 a TD-06.
- Diagrama de transicion de estados.

Archivo grafico:

```text
docs/validation/diagrams/transicion-estados.png
```

### 5.6 Unitarias, AAA, FIRST y dobles

Tiempo: 2 minutos.

Mostrar:

```text
apps/meteor/tests/unit/server/livechat/lib/requestPdfTranscript.spec.ts
apps/meteor/tests/unit/server/livechat/api/createRequestPdfTranscriptApiHandler.spec.ts
apps/meteor/tests/unit/server/livechat/api/transcript.spec.ts
```

Patrones productivos:

```text
apps/meteor/ee/app/livechat-enterprise/server/lib/requestPdfTranscript.ts
apps/meteor/ee/app/livechat-enterprise/server/lib/createRequestPdfTranscriptApiHandler.ts
```

Explicar:

- Arrange: sala, reloj, lock, stubs y entorno.
- Act: invocacion de `requestPdfTranscript`.
- Assert: errores, retornos y llamadas exactas.
- Dummy: `requestedBy`.
- Stub: `workOnPdf` y `queueWork`.
- Spy: `calledOnce`, `notCalled` y `calledWithExactly`.
- Fake: reloj de Sinon y `ExpiryMap`.
- Mock de modulo: Proxyquire.
- FIRST: rapidas, independientes, repetibles, autovalidables y oportunas.
- Chai proporciona una API de aserciones fluida equivalente para TypeScript.

Comandos:

```powershell
.\scripts\validation\run-request-pdf-transcript-tests.ps1
.\scripts\validation\run-request-pdf-transcript-coverage.ps1
```

Resultado:

```text
14 passing
Statements 100%
Lines 100%
Functions 100%
Branches 84.84%
```

Nota TDD:

La estructura actual es compatible con TDD y las pruebas dirigen el refactor,
pero no existe una evidencia historica completa del ciclo rojo-verde-refactor.
No se debe inventar una captura de una prueba fallando.

### 5.7 Cypress y E2E

Tiempo: 3 minutos.

Abrir Cypress con:

```powershell
.\scripts\validation\open-request-pdf-transcript-cypress.ps1
```

Mostrar:

```text
cypress.config.ts
scripts/validation/cypress/cypress.config.cjs
scripts/validation/cypress/cypress/e2e/request-pdf-transcript.feature
scripts/validation/cypress/cypress/e2e/request-pdf-transcript.js
scripts/validation/cypress/cypress/e2e/transcript-api.cy.js
scripts/validation/cypress/cypress/e2e/transcript-security-performance.cy.js
scripts/validation/cypress/cypress/e2e/transcript-ui-accessibility-regression.cy.js
```

Explicar:

- API real mediante `cy.request`.
- Gherkin ejecutado por Cucumber.
- Preparacion de usuario, visitante y sala mediante tareas Node.
- Pantalla real de Rocket.Chat visible tambien durante API y rendimiento.
- UI real del Contact Center.
- Generacion y comprobacion de `pdfTranscriptFileId`.
- Axe para WCAG A y AA.
- Comparacion visual con `pixelmatch`.
- Concurrencia e idempotencia con umbrales P95.
- Task Completion Rate y tiempo de tarea.

Evidencias:

```text
docs/validation/evidence/cypress-transcript-validation.log
docs/validation/evidence/cucumber-transcript-report.json
docs/validation/evidence/cucumber-transcript-report.html
docs/validation/evidence/cypress-transcript-pdf.png
docs/validation/evidence/cypress-transcript-performance.json
docs/validation/evidence/cypress-transcript-accessibility.json
docs/validation/evidence/cypress-transcript-visual-regression.json
docs/validation/evidence/cypress-transcript-ux.json
```

### 5.8 Gherkin, BDD y Screenplay

Tiempo: 2 minutos.

Mostrar primero la feature ejecutable:

```text
scripts/validation/cypress/cypress/e2e/request-pdf-transcript.feature
```

Mostrar sus step definitions:

```text
scripts/validation/cypress/cypress/e2e/request-pdf-transcript.js
```

Despues mostrar el Screenplay:

```text
apps/meteor/tests/end-to-end/api/livechat/support/requestPdfTranscript.screenplay.ts
apps/meteor/tests/end-to-end/api/livechat/request-pdf-transcript.validation.spec.ts
```

Explicar:

- `Actor`: representa al solicitante.
- `UseRocketChatApi`: Ability para usar la API.
- `RequestPdfTranscript`: Task del objetivo de negocio.
- `PostTranscriptRequest`: Interaction HTTP.
- `ResponseStatus` y `GeneratedTranscript`: Questions.
- Los identificadores `E2E-OTP-01` a `E2E-OTP-06` enlazan Gherkin y specs.
- Cucumber ejecuta directamente los seis escenarios del archivo `.feature`.
- Se generan reportes JSON y HTML con cada Given, When y Then.

### 5.9 Regresion, accesibilidad y UX

Tiempo: 2 minutos.

Regresion:

```text
scripts/validation/cypress/snapshots/transcript-pdf-export-view.png
docs/validation/evidence/cypress-transcript-visual-diff.png
docs/validation/evidence/cypress-transcript-visual-regression.json
```

Accesibilidad:

```text
apps/meteor/client/views/room/Header/Omnichannel/QuickActions/QuickActionOptions.tsx
docs/validation/evidence/cypress-transcript-accessibility.json
```

Explicar honestamente:

- Axe se ejecuta contra `main`.
- El codigo local mejora roles de lista y opciones.
- La imagen oficial 8.0.1 aun reporta `aria-allowed-attr` y `listitem`.
- Para nivel alto se debe reconstruir la imagen y obtener cero violaciones
  criticas aceptadas.

UX:

```text
docs/validation/PRUEBAS_NO_FUNCIONALES_UX_IA.md
docs/validation/evidence/cypress-transcript-ux.json
```

Resultados disponibles:

- Cinco heuristicas de Nielsen.
- Task Completion Rate: `1/1 = 100%`.
- Tiempo de tarea automatizada: consultar `timeOnTaskMs`.
- Errores observados: `0`.
- SUS: pendiente de participantes humanos.

### 5.10 Seguridad

Tiempo: 1 minuto.

Mostrar:

```text
scripts/validation/cypress/cypress/e2e/transcript-security-performance.cy.js
docs/validation/evidence/sonarqube-ci.json
```

Cobertura actual:

| Prueba | Relacion OWASP |
| --- | --- |
| Token falso y usuario sin permiso | A01 Broken Access Control |
| Identificador con forma de inyeccion | A03 Injection |
| Metodo GET no expuesto | A05 Security Misconfiguration |
| SonarQube sin vulnerabilidades | SAST y revision estatica |

No afirmar que se cubre todo OWASP Top 10. Faltan:

- DAST formal, por ejemplo OWASP ZAP.
- Analisis de dependencias.
- Evidencia de secretos, headers y configuracion.

### 5.11 Jenkins, Docker y SonarQube

Tiempo: 2 minutos.

Mostrar:

```text
Jenkinsfile.validation
scripts/validation/run-jenkins-pipeline.ps1
docs/validation/evidence/jenkins-build-11.log
docs/validation/evidence/jenkins-pipeline.json
docs/validation/evidence/sonarqube-ci.json
```

Explicar las etapas:

1. Workspace.
2. Unitarias y cobertura.
3. Cypress opcional mediante `RUN_CYPRESS_E2E`.
4. Liberacion temporal de memoria de Rocket.Chat.
5. SonarQube y Quality Gate.
6. Archivo de evidencias.
7. Restauracion y health check de Rocket.Chat.

Resultado:

```text
Build #11 SUCCESS
14 pruebas aisladas
17 Cypress/Cucumber
Quality Gate OK
Coverage 94.0%
Line coverage 100.0%
Branch coverage 84.8%
0 bugs
0 vulnerabilities
0 code smells
```

### 5.12 Inteligencia artificial

Tiempo: 1 minuto.

Mostrar:

```text
scripts/validation/stagehand/request-pdf-transcript.stagehand.mjs
scripts/validation/run-stagehand-transcript-validation.ps1
scripts/validation/run-deepeval-transcript-validation.ps1
docs/validation/evidence/stagehand-transcript-validation.json
docs/validation/evidence/deepeval-transcript-quality.json
```

Explicar:

- Codex: analisis del repositorio, implementacion, pruebas y documentacion.
- Stagehand: `observe`, `act` y `extract` sobre el login real.
- DeepEval: correctitud, fidelidad y toxicidad.
- Ollama: ejecucion local de modelos.

Resultados:

```text
Correctitud 0.90
Fidelidad 1.00
Toxicidad 0.00
```

### 5.13 Cierre

Tiempo: 1 minuto.

Decir:

> La HU fue validada desde el codigo y no desde supuestos. Se cubrieron cinco
> caminos independientes, 14 pruebas aisladas, 11 Cypress y un pipeline con
> Quality Gate. La entrega conserva trazabilidad entre reglas, criterios,
> caminos, pruebas y evidencias. Los pendientes se informan: Cucumber,
> reconstruccion accesible, SUS y seguridad integral.

## 6. Puntos no implementados en esta iteracion

### Accesibilidad sin excepciones

Objetivo:

- Construir una imagen Rocket.Chat desde el codigo local.
- Ejecutar la E2E UI contra esa imagen.
- Retirar `aria-allowed-attr` y `listitem` de las excepciones.
- Obtener evidencia Axe sin impactos critical o serious en la HU.

### SUS

Objetivo:

- Aplicar las diez preguntas SUS a usuarios representativos.
- Usar al menos cinco participantes si el tiempo lo permite.
- Calcular el puntaje individual y promedio.
- Mantener Task Completion Rate y tiempo de tarea como metricas separadas.

No se deben fabricar respuestas SUS mediante automatizacion.

### Seguridad integral

Objetivo:

- Mapear casos a OWASP Top 10.
- Ejecutar OWASP ZAP como DAST sobre la API.
- Ejecutar analisis de dependencias.
- Archivar reportes y definir severidad maxima permitida.
- Integrar los controles al pipeline.

### Entrega APA

Objetivo:

- Incluir citas en el cuerpo del informe.
- Agregar referencias con formato APA.
- Revisar portada, numeracion, tablas y figuras.
- Exportar el documento definitivo como PDF.

### Evidencia TDD

Objetivo:

- Para una mejora pequena adicional, capturar el ciclo rojo-verde-refactor.
- Conservar la prueba fallando, el cambio minimo y la refactorizacion.
- No alterar artificialmente la historia actual.

## 7. Comandos de respaldo

```powershell
# Producto
.\scripts\validation\start-rocketchat.ps1 -TestMode

# Cypress interactivo
.\scripts\validation\open-request-pdf-transcript-cypress.ps1

# Cypress completo
.\scripts\validation\run-request-pdf-transcript-cypress-tests.ps1

# Unidad y cobertura
.\scripts\validation\run-request-pdf-transcript-tests.ps1
.\scripts\validation\run-request-pdf-transcript-coverage.ps1

# IA
.\scripts\validation\run-stagehand-transcript-validation.ps1
.\scripts\validation\run-deepeval-transcript-validation.ps1

# Jenkins y Sonar
$env:SONAR_TOKEN = (Get-Content .runtime\sonar-token.txt -Raw).Trim()
.\scripts\validation\start-sonarqube.ps1
.\scripts\validation\start-jenkins.ps1
.\scripts\validation\run-jenkins-pipeline.ps1 -RunCypressE2E
```

## 8. Checklist antes de sustentar

- [ ] Rocket.Chat responde en `http://127.0.0.1:3000`.
- [ ] Cypress abre y muestra las cuatro specs.
- [ ] El administrador de pruebas fue preparado por el lanzador.
- [ ] Los cuatro PNG de diagramas abren correctamente.
- [ ] Los logs del build #11 estan disponibles.
- [ ] SonarQube muestra 94% y Quality Gate `OK`.
- [ ] Se conoce la convencion izquierda = No, derecha = Si.
- [ ] Se pueden explicar P1-P5 sin leer el documento.
- [ ] Se diferencia Screenplay de Page Object.
- [ ] Se puede abrir el reporte HTML de Cucumber.
- [ ] Se reconoce que SUS necesita participantes humanos.
- [ ] Se reconocen los hallazgos Axe de la imagen oficial.
- [ ] No se afirma cobertura completa de OWASP.
- [ ] El informe final se exporta a PDF con APA.
