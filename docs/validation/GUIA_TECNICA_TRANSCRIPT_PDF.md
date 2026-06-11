# Guia tecnica de la HU de transcript PDF

## 1. Proposito

Esta guia indica donde encontrar cada elemento de la historia de usuario
`HU-RC-OTP-001`, como ejecutar Rocket.Chat y sus pruebas, y como relacionar el
codigo con los diagramas del plan de pruebas.

Historia de usuario:

> Como agente, monitor o administrador de Omnichannel, quiero solicitar el
> transcript PDF de una conversacion cerrada para conservar evidencia auditable
> y compartir el historial del caso.

## 2. Mapa de archivos

### 2.1 Codigo productivo

| Responsabilidad          | Archivo                                                                                | Elemento principal                              |
| ------------------------ | -------------------------------------------------------------------------------------- | ----------------------------------------------- |
| Endpoint REST            | `apps/meteor/ee/app/livechat-enterprise/server/api/transcript.ts`                      | Ruta `POST omnichannel/:rid/request-transcript` |
| Configuración de ruta    | `apps/meteor/ee/app/livechat-enterprise/server/api/requestPdfTranscriptRouteConfig.ts` | Ruta, autenticación, permiso y licencia         |
| Caso de uso              | `apps/meteor/ee/app/livechat-enterprise/server/lib/requestPdfTranscript.ts`            | `requestPdfTranscript`                          |
| Factory para pruebas     | Mismo archivo del caso de uso                                                          | `createRequestPdfTranscript`                    |
| Lock temporal            | Mismo archivo del caso de uso                                                          | `createPdfTranscriptRequestLock`                |
| Solicitud al cerrar sala | `apps/meteor/ee/app/livechat-enterprise/server/hooks/sendPdfTranscriptOnClose.ts`      | `sendPdfTranscriptOnClose`                      |
| Generacion del PDF       | `apps/meteor/ee/app/livechat-enterprise/server/services/omnichannelTranscript.ts`      | Servicio de transcript                          |
| Worker de PDF            | `apps/pdf-worker/src`                                                                  | Renderizado del documento                       |

### 2.2 Pruebas

| Nivel                    | Archivo                                                                                   | Estado                                   |
| ------------------------ | ----------------------------------------------------------------------------------------- | ---------------------------------------- |
| Unitario del caso de uso | `apps/meteor/tests/unit/server/livechat/lib/requestPdfTranscript.spec.ts`                 | 8 pruebas ejecutables                    |
| API aislado              | `apps/meteor/tests/unit/server/livechat/api/createRequestPdfTranscriptApiHandler.spec.ts` | 5 pruebas ejecutables                    |
| Cableado de la ruta      | `apps/meteor/tests/unit/server/livechat/api/transcript.spec.ts`                          | 1 prueba ejecutable                     |
| API E2E focalizado       | `apps/meteor/tests/end-to-end/api/livechat/request-pdf-transcript.validation.spec.ts`     | 6 pruebas ejecutadas contra Docker       |
| Seguridad y rendimiento | `apps/meteor/tests/end-to-end/api/livechat/request-pdf-transcript.nonfunctional.spec.ts`  | 5 pruebas aprobadas                      |
| Cypress API             | `scripts/validation/cypress/cypress/e2e/transcript-api.cy.js`                              | 6 escenarios reales aprobados            |
| Cypress no funcional    | `scripts/validation/cypress/cypress/e2e/transcript-security-performance.cy.js`             | 4 escenarios aprobados                   |
| Cypress UI              | `scripts/validation/cypress/cypress/e2e/transcript-ui-accessibility-regression.cy.js`      | UI, Axe y regresion aprobados             |
| API E2E del proyecto     | `apps/meteor/tests/end-to-end/api/livechat/00-rooms.ts`                                   | Suite amplia de regresion de Rocket.Chat |

La prueba focalizada comprueba autenticacion, permiso, existencia y estado de
la sala, generacion real del PDF y solicitud idempotente.

### 2.3 Automatizacion y documentacion

| Archivo                                                          | Uso                                                                  |
| ---------------------------------------------------------------- | -------------------------------------------------------------------- |
| `scripts/validation/start-rocketchat.ps1`                        | Descarga la composicion oficial, inicia Docker y valida `/api/info`. |
| `scripts/validation/docker-compose.test-mode.yml`                | Activa `TEST_MODE=api` sin modificar la composicion oficial.         |
| `scripts/validation/seed-api-test-admin.ps1`                     | Crea el administrador tecnico aislado usado por las pruebas API.     |
| `scripts/validation/run-request-pdf-transcript-tests.ps1`        | Prepara Node 22.22.3 y ejecuta la suite unitaria focalizada.         |
| `scripts/validation/run-request-pdf-transcript-cypress-tests.ps1` | Ejecuta 6 escenarios Cucumber y 11 pruebas Cypress.                  |
| `scripts/validation/run-stagehand-transcript-validation.ps1`     | Ejecuta `observe`, `act` y `extract` con Ollama local.               |
| `scripts/validation/run-deepeval-transcript-validation.ps1`      | Evalua correctitud, fidelidad y toxicidad con DeepEval.              |
| `scripts/validation/run-request-pdf-transcript-coverage.ps1`     | Exige 80% y genera JSON y LCOV para los cuatro modulos productivos.  |
| `apps/meteor/tsconfig.sonar-validation.json`                     | Limita Sonar a los cuatro archivos productivos de la HU.             |
| `Jenkinsfile.validation`                                        | Pipeline de pruebas, cobertura y Quality Gate.                       |
| `scripts/validation/start-jenkins.ps1`                           | Inicia Jenkins y conecta el agente Windows.                          |
| `scripts/validation/run-jenkins-pipeline.ps1`                    | Ejecuta el pipeline y guarda log y resumen JSON.                     |
| `scripts/validation/run-sonarqube-current.ps1`                   | Analiza el estado actual y espera el gate de cobertura.              |
| `scripts/validation/build-validation-report.py`                  | Genera diagramas y el informe Word.                                  |
| `docs/validation/MAPA_GRAFOS_CYPRESS_Y_ESTADO_FINAL.md`          | Mapa directo de grafos, pruebas, evidencias y pendientes.            |
| `docs/validation/Plan_de_Pruebas_RocketChat_Transcript_PDF.docx` | Informe formal para sustentacion.                                    |
| `docs/validation/request-pdf-transcript-vyv.md`                  | Analisis tecnico extenso y trazabilidad.                             |
| `docs/validation/GUIA_TECNICA_TRANSCRIPT_PDF.md`                 | Guia operativa actual.                                               |
| `docs/validation/PRUEBAS_JENKINS_SONAR_DOCKER.md`               | Catalogo directo de pruebas, comandos y resultados CI.               |
| `docs/validation/AUDITORIA_CUMPLIMIENTO_RUBRICA.md`              | Estado de las 30 actividades y brechas pendientes.                   |
| `docs/validation/PRUEBAS_NO_FUNCIONALES_UX_IA.md`                | Seguridad, rendimiento, UX, Stagehand y DeepEval.                    |
| `docs/validation/GUION_SUSTENTACION.md`                           | Secuencia y comandos para la demostracion final.                     |

## 3. Orden recomendado de lectura

1. Abra `server/api/transcript.ts` para conocer las precondiciones externas.
2. Continue con `server/lib/requestPdfTranscript.ts` para estudiar las decisiones.
3. Lea `requestPdfTranscript.spec.ts` y relacione cada prueba con una decision.
4. Lea `createRequestPdfTranscriptApiHandler.spec.ts` para las validaciones API.
5. Lea `request-pdf-transcript.validation.spec.ts` para seguir el contrato HTTP real.
6. Abra los PNG de `docs/validation/diagrams` o las figuras 1 a 4 del plan.
7. Revise `Jenkinsfile.validation` para ver el orden automatizado.
8. Use la matriz de trazabilidad para comprobar que cada criterio tenga prueba.

## 4. Como leer el endpoint REST

Archivo:

```text
apps/meteor/ee/app/livechat-enterprise/server/api/transcript.ts
```

La ruta declara tres controles antes de ejecutar el cuerpo:

```ts
{
  authRequired: true,
  permissionsRequired: ['request-pdf-transcript'],
  license: ['livechat-enterprise'],
}
```

Interpretacion:

1. El usuario debe estar autenticado.
2. Debe tener el permiso `request-pdf-transcript`.
3. La instancia debe tener la licencia `livechat-enterprise`.

Dentro de `post()` se ejecuta este flujo:

1. El handler consulta `LivechatRooms.findOneById` y carga solo los campos necesarios.
2. Si la sala no existe, se produce `error-invalid-room`.
3. `canAccessRoomAsync` valida que el usuario pueda acceder a esa sala.
4. Si no puede acceder, se produce `error-not-allowed`.
5. `requestPdfTranscript` aplica las reglas internas.
6. `API.v1.success()` devuelve la respuesta HTTP satisfactoria.

Estas decisiones pertenecen al contrato API. No se incluyen en la complejidad
ciclomatica 5 del caso de uso porque estan en otro archivo y otra unidad.

La logica comprobable se encuentra en:

```text
apps/meteor/ee/app/livechat-enterprise/server/lib/createRequestPdfTranscriptApiHandler.ts
```

El endpoint inyecta el modelo, la autorizacion y el caso de uso. El handler
puede probarse sin registrar una ruta real de Meteor.

## 5. Como leer el caso de uso y sus patrones

Archivo:

```text
apps/meteor/ee/app/livechat-enterprise/server/lib/requestPdfTranscript.ts
```

### 5.1 Constante de negocio

```ts
PDF_TRANSCRIPT_REQUEST_LOCK_TTL = 15_000;
```

Representa la ventana de 15 segundos durante la cual una segunda solicitud para
la misma sala se considera duplicada.

### 5.2 Puerto del lock

```ts
type TranscriptRequestLock = Pick<Map<string, boolean>, 'has' | 'set'>;
```

El caso de uso no necesita conocer todos los metodos de `ExpiryMap`. Solo exige
consultar y registrar una clave. Esta interfaz minima funciona como puerto.

### 5.3 Inyeccion de dependencias

`RequestPdfTranscriptDependencies` agrupa:

- `lockMap`: control de duplicados.
- `omnichannelTranscript`: ejecucion directa del trabajo.
- `queueWorker`: encolado para ejecucion asincrona.
- `logger`: registro de solicitudes.
- `isTestMode`: seleccion del modo de ejecucion.

Beneficio: la prueba sustituye servicios reales por stubs y controla cada rama
sin iniciar MongoDB, NATS ni el worker.

### 5.4 Factory

```ts
createRequestPdfTranscript(dependencies);
```

Es una Factory porque construye y devuelve una funcion configurada. En
produccion recibe servicios reales; en pruebas recibe dobles controlados.

### 5.5 Cableado productivo

```ts
requestPdfTranscript = createRequestPdfTranscript(...)
```

Esta exportacion conserva la interfaz usada por el endpoint y el hook. La ultima
prueba de la suite comprueba que el cableado productivo siga funcionando.

## 6. Como leer el diagrama de flujo

Archivos:

```text
docs/validation/diagrams/diagrama-flujo.png
scripts/validation/build-validation-report.py -> build_flowchart
```

La misma imagen aparece como figura 2 del plan de pruebas.

Convencion obligatoria:

- Izquierda: respuesta **No**.
- Derecha: respuesta **Si**.

Recorrido:

1. `room.open?`
   - Si, derecha: error `room-still-open`.
   - No, izquierda: continuar a la existencia del visitante.
2. `Existe room.v?`
   - No, izquierda: error `improper-room-state`.
   - Si, derecha: continuar al control de duplicados.
3. `Lock activo o PDF existente?`
   - Si, derecha: registrar el duplicado y retornar sin trabajo.
   - No, izquierda: crear lock por 15 segundos y construir `details`.
4. `TEST_MODE?`
   - Si, derecha: ejecutar `workOnPdf`.
   - No, izquierda: ejecutar `QueueWorker.queueWork`.

La direccion grafica coincide con las respuestas, no necesariamente con el
orden textual de los `if` en TypeScript.

## 7. Como leer el grafo de control

Archivos:

```text
docs/validation/diagrams/grafo-control.png
scripts/validation/build-validation-report.py -> build_control_graph
apps/meteor/ee/app/livechat-enterprise/server/lib/requestPdfTranscript.ts
```

La misma imagen aparece como figura 3 del plan de pruebas.

Cada caja `N` representa una instruccion o bloque. Cada rombo representa una
decision. Las lineas discontinuas unen salidas tempranas con el nodo final.

| Nodo | Codigo relacionado                                      | Significado                |
| ---- | ------------------------------------------------------- | -------------------------- |
| N1   | Entrada de la funcion                                   | Inicio                     |
| N2   | `if (room.open)`                                        | Sala abierta               |
| N3   | `throw new Error('room-still-open')`                    | Primera salida de error    |
| N4   | `if (!room.v)`                                          | Existencia de visitante    |
| N5   | `throw new Error('improper-room-state')`                | Segunda salida de error    |
| N6   | `lockMap.has(...) || room.pdfTranscriptFileId`          | Duplicado                  |
| N7   | `logger.info(...)` y `return`                           | Salida sin generar trabajo |
| N8   | `lockMap.set(...)` y construccion de `details`          | Preparacion                |
| N9   | `if (isTestMode())`                                     | Seleccion de modo          |
| N10  | `omnichannelTranscript.workOnPdf(...)`                  | Ejecucion directa          |
| N11  | `queueWorker.queueWork(...)`                            | Ejecucion asincrona        |
| N12  | Retorno                                                 | Fin                        |

### 7.1 Complejidad ciclomatica

Hay cuatro decisiones:

1. Sala abierta.
2. Visitante existente.
3. Duplicado por lock o PDF.
4. Modo de prueba.

Formula:

```text
V(G) = decisiones + 1 = 4 + 1 = 5
```

Por eso se necesitan al menos cinco caminos independientes.

### 7.2 Caminos y pruebas

| Camino | Nodos                     | Prueba principal                 |
| ------ | ------------------------- | -------------------------------- |
| P1     | N1-N2-N3-N12              | Rechaza sala abierta             |
| P2     | N1-N2-N4-N5-N12           | Rechaza sala sin visitante       |
| P3     | N1-N2-N4-N6-N7-N12        | Ignora PDF o solicitud duplicada |
| P4     | N1-N2-N4-N6-N8-N9-N10-N12 | Ejecuta `workOnPdf`              |
| P5     | N1-N2-N4-N6-N8-N9-N11-N12 | Encola `queueWork`               |

La prueba del limite de 15 segundos profundiza P3:

- `14.999 ms`: permanece en N7.
- `15.000 ms`: avanza a N8 y genera un nuevo trabajo.

## 8. Como leer el diagrama de estados

Archivos:

```text
docs/validation/diagrams/transicion-estados.png
scripts/validation/build-validation-report.py -> build_state_diagram
```

La misma imagen aparece como figura 4 del plan de pruebas.

Este diagrama no representa lineas de codigo; representa cambios observables:

1. Una sala abierta pasa a cerrada.
2. Una solicitud valida crea un bloqueo temporal.
3. Durante el bloqueo, un duplicado se ignora.
4. El trabajo pasa a PDF pendiente.
5. El worker termina en PDF generado o error de generacion.
6. Si el lock expira sin PDF, la sala puede recibir otra solicitud.

Utilidad: comprobar escenarios de negocio y transiciones temporales, mientras
el grafo de control sirve para cobertura estructural.

## 9. Como leer la arquitectura

Archivos:

```text
docs/validation/diagrams/arquitectura-hu.png
scripts/validation/build-validation-report.py -> build_architecture_diagram
```

La misma imagen aparece como figura 1 del plan de pruebas.

El flujo completo es:

```text
Cliente -> API REST -> requestPdfTranscript
        -> QueueWorker o workOnPdf
        -> OmnichannelTranscript
        -> PdfWorker
        -> Upload Service
        -> sala y usuario
```

`TEST_MODE` evita la cola para hacer determinista la prueba. En modo normal,
NATS y `QueueWorker` desacoplan la solicitud HTTP de la generacion del PDF.

## 10. Como leer las pruebas unitarias

Archivo:

```text
apps/meteor/tests/unit/server/livechat/lib/requestPdfTranscript.spec.ts
```

Cada prueba usa AAA:

1. `Arrange`: prepara sala, stubs, lock y modo.
2. `Act`: ejecuta `requestTranscript`.
3. `Assert`: comprueba error, retorno y servicios llamados o no llamados.

Dobles usados:

| Doble          | Ejemplo                                        |
| -------------- | ---------------------------------------------- |
| Stub           | `workOnPdf` y `queueWork`                      |
| Spy            | `calledOnceWithExactly`, `notCalled`           |
| Fake           | `ExpiryMap` con reloj falso                    |
| Mock de modulo | `proxyquire` para `@rocket.chat/core-services` |
| Dummy          | Identificador `requestedBy`                    |

La ausencia de efectos secundarios es parte de la prueba: las ramas de error y
duplicado verifican que no se llame ni al worker ni a la cola.

### 10.1 Pruebas del handler API

Archivo:

```text
apps/meteor/tests/unit/server/livechat/api/createRequestPdfTranscriptApiHandler.spec.ts
```

Las cinco pruebas comprueban:

1. Sala inexistente y consulta con proyeccion minima.
2. Usuario sin acceso y ausencia de delegacion.
3. Solicitud valida delegada al caso de uso.
4. Propagacion de errores como `room-still-open`.
5. Conservacion de ruta, autenticacion, permiso y licencia.

Estas pruebas no sustituyen la cobertura del framework sobre autenticacion,
permiso y licencia. Esas reglas permanecen declaradas en `transcript.ts` y
cubiertas por la prueba E2E focalizada sobre una instancia Enterprise.

### 10.2 Como leer la prueba E2E mediante el grafo

Archivo:

```text
apps/meteor/tests/end-to-end/api/livechat/request-pdf-transcript.validation.spec.ts
```

Equivalente Cypress ejecutado:

```text
scripts/validation/cypress/cypress/e2e/transcript-api.cy.js
```

| Prueba E2E                | Lectura del grafo                                                      |
| ------------------------- | ---------------------------------------------------------------------- |
| `N1` sin autenticacion    | La solicitud se detiene en el control externo anterior al caso de uso. |
| `N2` sin permiso          | La ruta rechaza al actor antes de procesar la sala.                    |
| `N3-N4` sala desconocida  | El handler toma la salida `error-invalid-room`.                        |
| `N5-N6` sala abierta      | `room.open = Si`: se toma la rama derecha y se rechaza.                |
| `N7-N11` solicitud valida | Se crea el lock, se encola el trabajo y aparece `pdfTranscriptFileId`. |
| `N8-N12` PDF existente    | Duplicado = Si: se toma la rama derecha y retorna sin regenerar.       |

El grafo N1-N12 de la figura 3 corresponde al caso de uso. Autenticacion,
permiso, existencia y acceso son controles de la frontera HTTP anteriores a
ese grafo.

### 10.3 Screenplay ejecutable

```text
apps/meteor/tests/end-to-end/api/livechat/support/requestPdfTranscript.screenplay.ts
```

- `Actor`: usuario que ejecuta el escenario.
- `UseRocketChatApi`: Ability para consumir la API.
- `RequestPdfTranscript`: Task de negocio.
- `PostTranscriptRequest`: Interaction HTTP.
- `ResponseStatus` y `GeneratedTranscript`: Questions.

El spec usa `actor.attemptsTo(...)` y `actor.asks(...)`. Screenplay ya no es
solamente una descripcion documental.

### 10.4 Gherkin trazado a E2E

```text
apps/meteor/tests/end-to-end/api/livechat/features/request-pdf-transcript.feature
```

Los identificadores `E2E-OTP-01` a `E2E-OTP-06` coinciden entre el archivo
`.feature` y el spec ejecutable.

## 11. Comandos operativos

Ejecute los comandos desde la raiz del repositorio:

```powershell
cd "C:\Users\emanu\VSCode Projects\Rocket.Chat"
```

### 11.1 Iniciar Rocket.Chat

```powershell
.\scripts\validation\start-rocketchat.ps1 -TestMode
```

URL:

```text
http://localhost:3000
```

El script:

1. Verifica Docker Desktop.
2. Descarga o actualiza `rocketchat-compose` en `.runtime`.
3. Inicia Rocket.Chat, MongoDB y NATS.
4. Espera hasta que `/api/info` responda.

`-TestMode` aplica un override aislado. La cuenta real y la licencia no se
modifican.

### 11.2 Verificar que responde

```powershell
Invoke-RestMethod http://localhost:3000/api/info |
    Select-Object version, success
```

### 11.3 Ver contenedores

```powershell
docker compose `
  -p rocketchat-validation `
  -f .runtime\rocketchat-compose\compose.database.yml `
  -f .runtime\rocketchat-compose\compose.yml `
  ps
```

### 11.4 Ver logs de Rocket.Chat

```powershell
docker compose `
  -p rocketchat-validation `
  -f .runtime\rocketchat-compose\compose.database.yml `
  -f .runtime\rocketchat-compose\compose.yml `
  logs --tail 100 rocketchat
```

### 11.5 Detener el entorno

```powershell
docker compose `
  -p rocketchat-validation `
  -f .runtime\rocketchat-compose\compose.database.yml `
  -f .runtime\rocketchat-compose\compose.yml `
  down
```

### 11.6 Ejecutar las pruebas de la HU

```powershell
.\scripts\validation\run-request-pdf-transcript-tests.ps1
```

Resultado esperado:

```text
14 passing
```

El script descarga Node `22.22.3` en `.runtime` si no existe. No modifica la
version global de Node instalada en Windows.

### 11.7 Ejecutar las pruebas Cypress

```powershell
.\scripts\validation\run-request-pdf-transcript-cypress-tests.ps1
```

Requisito previo: licencia Enterprise activa en la base Docker actual.

Resultado esperado con licencia:

```text
17 passing
6 Cucumber + 11 Cypress
```

El script prepara el administrador tecnico, crea visitantes, salas y usuarios
temporales, valida API, seguridad, rendimiento, interfaz, Axe y regresion
visual, y limpia los datos transitorios.

### 11.8 Medir cobertura

```powershell
.\scripts\validation\run-request-pdf-transcript-coverage.ps1
```

Resultado verificado:

```text
Statements 100%
Lines      100%
Functions  100%
Branches    84.84%
```

El script falla si cualquiera de las cuatro metricas queda por debajo de 80%.
Los reportes quedan en `apps/meteor/coverage/coverage-summary.json` y
`apps/meteor/coverage/lcov.info`.

### 11.9 Ejecutar el spec manualmente

```powershell
$nodeRoot = Resolve-Path .runtime\node-v22.22.3-win-x64
$env:PATH = "$nodeRoot;$env:PATH"

& "$nodeRoot\node.exe" .yarn\releases\yarn-4.12.0.cjs `
  workspace '@rocket.chat/meteor' `
  mocha `
  --no-config `
  --require tsx `
  --require ./tests/setup/chaiPlugins.ts `
  tests/unit/server/livechat/lib/requestPdfTranscript.spec.ts `
  tests/unit/server/livechat/api/createRequestPdfTranscriptApiHandler.spec.ts `
  tests/unit/server/livechat/api/transcript.spec.ts
```

### 11.10 Comprobar formato

```powershell
$nodeRoot = Resolve-Path .runtime\node-v22.22.3-win-x64
$env:PATH = "$nodeRoot;$env:PATH"

& "$nodeRoot\node.exe" .yarn\releases\yarn-4.12.0.cjs `
  workspace '@rocket.chat/meteor' `
  exec prettier --check `
  ee/app/livechat-enterprise/server/lib/requestPdfTranscript.ts `
  ee/app/livechat-enterprise/server/lib/createRequestPdfTranscriptApiHandler.ts `
  ee/app/livechat-enterprise/server/api/requestPdfTranscriptRouteConfig.ts `
  ee/app/livechat-enterprise/server/api/transcript.ts `
  tests/unit/server/livechat/lib/requestPdfTranscript.spec.ts `
  tests/unit/server/livechat/api/createRequestPdfTranscriptApiHandler.spec.ts `
  tests/unit/server/livechat/api/transcript.spec.ts `
  tests/end-to-end/api/livechat/request-pdf-transcript.validation.spec.ts
```

### 11.11 Regenerar el informe

```powershell
python .\scripts\validation\build-validation-report.py
```

Salida:

```text
docs\validation\Plan_de_Pruebas_RocketChat_Transcript_PDF.docx
```

### 11.12 Ejecutar SonarQube

Por la memoria disponible en Docker Desktop, conviene detener Rocket.Chat
mientras se ejecuta el analizador TypeScript:

```powershell
docker stop `
  rocketchat-validation-rocketchat-1 `
  rocketchat-validation-nats-exporter-1 `
  rocketchat-validation-mongodb-exporter-1 `
  rocketchat-validation-nats-1 `
  rocketchat-validation-mongodb-1

.\scripts\validation\start-sonarqube.ps1
.\scripts\validation\run-sonarqube-comparison.ps1
```

El script reconstruye el estado anterior desde `HEAD`, toma el estado actual
del arbol de trabajo y analiza ambos como proyectos independientes.

Evidencia generada:

```text
docs/validation/SONARQUBE_COMPARACION.md
docs/validation/evidence/sonarqube-before.json
docs/validation/evidence/sonarqube-after.json
```

Para exportar otra vez los resultados ya procesados, sin repetir el escaneo:

```powershell
.\scripts\validation\run-sonarqube-comparison.ps1 -SkipScan
```

Para detener SonarQube sin borrar sus resultados:

```powershell
.\scripts\validation\stop-sonarqube.ps1
```

Resultado verificado:

| Metrica               | Antes | Despues |
| --------------------- | ----: | ------: |
| Quality Gate          |    OK |      OK |
| Code smells           |     1 |       0 |
| Bugs                  |     0 |       0 |
| Vulnerabilidades      |     0 |       0 |
| Duplicacion           |    0% |      0% |
| Complejidad cognitiva |     6 |       6 |

La complejidad ciclomatica total cambia de 9 a 16 porque el analisis final
incluye cuatro modulos productivos en lugar de dos. No representa por si sola
un deterioro: la complejidad cognitiva no aumenta, se elimina el unico
hallazgo y las responsabilidades quedan separadas.

### 11.13 Ejecutar Jenkins y el Quality Gate del 80%

```powershell
$env:SONAR_TOKEN = (Get-Content .runtime\sonar-token.txt -Raw).Trim()
.\scripts\validation\start-sonarqube.ps1
.\scripts\validation\start-jenkins.ps1
.\scripts\validation\run-jenkins-pipeline.ps1 -RunCypressE2E
```

Orden del pipeline:

1. Comprueba el workspace.
2. Ejecuta las 14 pruebas y genera LCOV.
3. Exige al menos 80% en sentencias, lineas, funciones y ramas.
4. Ejecuta 6 escenarios Cucumber y 11 pruebas Cypress contra la instancia licenciada.
5. Detiene temporalmente Rocket.Chat para liberar memoria.
6. Ejecuta Sonar sobre los cuatro archivos productivos.
7. Espera el Quality Gate y falla si Sonar no devuelve `OK`.
8. Archiva las evidencias y restaura Rocket.Chat.

Resultado verificado:

```text
Jenkins build #11: SUCCESS
Cypress/Cucumber: 17/17
Quality Gate: OK
Cobertura Sonar: 94.0%
Lineas: 100.0%
Ramas: 84.8%
```

Evidencia:

```text
docs/validation/evidence/jenkins-pipeline.json
docs/validation/evidence/jenkins-build-11.log
docs/validation/evidence/sonarqube-ci.json
```

### 11.14 Pruebas incluidas y excluidas del pipeline

Jenkins ejecuta:

| Cantidad | Suite | Proposito |
| ---: | --- | --- |
| 8 | `requestPdfTranscript.spec.ts` | Reglas, caminos P1-P5, lock y modos |
| 5 | `createRequestPdfTranscriptApiHandler.spec.ts` | Sala, acceso, delegacion y errores |
| 1 | `transcript.spec.ts` | Cableado productivo del endpoint |

SonarQube analiza los cuatro archivos productivos de la HU e importa
`apps/meteor/coverage/lcov.info`.

Los seis escenarios Cucumber y las once pruebas Cypress requieren licencia
Enterprise y datos Omnichannel.
`Jenkinsfile.validation` incluye una etapa parametrizable
`RUN_CYPRESS_E2E`; sin el parametro, archiva la evidencia generada previamente.
Con `-RunCypressE2E`, el pipeline ejecuta API, seguridad, rendimiento, UI,
accesibilidad y regresion visual antes de SonarQube.

Catalogo operativo completo:

```text
docs/validation/PRUEBAS_JENKINS_SONAR_DOCKER.md
```

Comando Cypress:

```powershell
.\scripts\validation\run-request-pdf-transcript-cypress-tests.ps1
```

Resultado verificado: `17 passing`, `0 failing`.

### 11.15 Ejecutar Cypress integral

```powershell
.\scripts\validation\run-request-pdf-transcript-cypress-tests.ps1
```

Resultado verificado:

```text
17 passing
6 Cucumber, 6 API, 3 seguridad, 1 rendimiento y 1 UI/a11y/regresion
12 solicitudes concurrentes: 100% exitosas, P95 4881.02 ms
25 solicitudes idempotentes: 100% exitosas, P95 1681.57 ms
```

### 11.16 Ejecutar Stagehand

```powershell
.\scripts\validation\run-stagehand-transcript-validation.ps1
```

Stagehand observa el campo de usuario, ejecuta el click y extrae el encabezado
y el boton principal del login real.

### 11.18 Ejecutar DeepEval

```powershell
.\scripts\validation\run-deepeval-transcript-validation.ps1
```

Resultado verificado con `ollama/llama3.2:3b`:

```text
Correctitud 0.90 >= 0.70
Faithfulness 1.00 >= 0.70
Toxicity 0.00 <= 0.20
```

## 12. Limitaciones actuales

- La imagen Docker ejecutada es Rocket.Chat `8.0.1`.
- El codigo local analizado pertenece a `8.6.0-develop`.
- El lock es local al proceso y no evita duplicados entre varias instancias.
- Axe encontro `aria-allowed-attr` y `listitem` en las opciones de transcript
  de la imagen Docker 8.0.1; el codigo local contiene la correccion.
- Los modelos locales de 3B tardan varios minutos en CPU y sus explicaciones
  deben contrastarse con el puntaje y el contexto guardado.
- La validacion manual conserva una brecha menor: faltan capturas individuales
  de los casos unitarios, aunque los resultados automatizados estan disponibles.

## 13. Siguiente etapa

La entrega academica queda completa. Los incrementos de producto recomendados
son distribuir el lock entre instancias, reconstruir la imagen con la
correccion ARIA y ejecutar carga sostenida en una infraestructura superior.
