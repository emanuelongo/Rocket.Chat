# Validacion y Verificacion - HU Solicitud de transcript PDF

## 1. Introduccion

Este documento adapta el trabajo de Validacion y Verificacion aplicado previamente a Parkontrol al proyecto Rocket.Chat. El alcance se reduce intencionalmente a una sola historia de usuario para profundizar en el analisis, las pruebas y la trazabilidad.

La funcionalidad seleccionada pertenece a Omnichannel Enterprise: solicitud de transcript PDF de una conversacion de livechat. No se seleccionan funcionalidades tipicas como envio de mensajes o creacion de canales.

## 1.1 Proposito

Definir el plan, estrategia, diseno y evidencia de pruebas para validar que Rocket.Chat permita solicitar correctamente un transcript PDF de una sala omnichannel cerrada, respetando permisos, licencia, estado de sala, idempotencia temporal y modo de ejecucion.

## 1.2 Alcance

Incluye:

- Analisis de la HU seleccionada.
- Base de pruebas desde codigo real del repositorio.
- Pruebas de caja negra, caja blanca y caja gris.
- Grafo de control, diagrama de flujo y caminos independientes.
- Complejidad ciclomatica y metricas manuales.
- Matriz de trazabilidad.
- Comandos de ejecucion y estado real del ambiente.
- Refactorizacion orientada a pruebas, CI con Jenkins y Quality Gate Sonar.

Excluye:

- Funcionalidades distintas de la HU seleccionada.
- Envio de mensajes y creacion de canales.

## 1.3 Referencias del repositorio

| Artefacto            | Ruta                                                                                      | Uso                                             |
| -------------------- | ----------------------------------------------------------------------------------------- | ----------------------------------------------- |
| API REST             | `apps/meteor/ee/app/livechat-enterprise/server/api/transcript.ts`                         | Endpoint `omnichannel/:rid/request-transcript`. |
| Logica principal     | `apps/meteor/ee/app/livechat-enterprise/server/lib/requestPdfTranscript.ts`               | Funcion bajo prueba.                            |
| Callback de cierre   | `apps/meteor/ee/app/livechat-enterprise/server/hooks/sendPdfTranscriptOnClose.ts`         | Solicitud automatica al cerrar sala.            |
| Permisos EE          | `apps/meteor/ee/app/livechat-enterprise/server/permissions.ts`                            | Permiso `request-pdf-transcript`.               |
| Servicio PDF         | `ee/packages/omnichannel-services/src/OmnichannelTranscript.ts`                           | Procesamiento real del PDF.                     |
| Worker PDF           | `ee/packages/pdf-worker/src/strategies/ChatTranscript.ts`                                 | Formateo de datos para plantilla PDF.           |
| Pruebas existentes   | `apps/meteor/tests/unit/server/livechat/lib/requestPdfTranscript.spec.ts`                 | Cobertura unitaria directa.                     |
| Pruebas API aisladas | `apps/meteor/tests/unit/server/livechat/api/createRequestPdfTranscriptApiHandler.spec.ts` | Sala, acceso, proyeccion y delegacion.          |

## 2. Descripcion del producto

Rocket.Chat es una plataforma de comunicacion open source con mensajeria, colaboracion, administracion de usuarios, canales, integraciones y atencion omnichannel. La funcionalidad analizada pertenece al modulo Enterprise de livechat/omnichannel, donde agentes, monitores o administradores pueden solicitar un PDF con el transcript de una conversacion para auditoria, seguimiento o soporte.

## 2.1 Contexto organizacional

En un entorno de soporte al cliente, los transcripts permiten conservar evidencia de conversaciones cerradas, compartir contexto con otros equipos y auditar la atencion. Por esto, la funcionalidad tiene riesgo funcional, de permisos y de consistencia: no debe generar PDFs de salas abiertas, salas invalidas, salas inaccesibles o solicitudes duplicadas.

## 2.2 Arquitectura general de la HU

Flujo principal:

1. El cliente muestra la accion PDF si hay licencia Enterprise y permiso `request-pdf-transcript`.
2. El endpoint REST recibe `POST /api/v1/omnichannel/:rid/request-transcript`.
3. El endpoint busca la sala, valida acceso y delega en `requestPdfTranscript`.
4. `requestPdfTranscript` valida estado de sala, visitante, duplicados y modo de ejecucion.
5. En modo test ejecuta `OmnichannelTranscript.workOnPdf`.
6. En modo normal encola `omnichannel-transcript.workOnPdf`.
7. El servicio genera, sube y notifica el archivo PDF.

## 3. Base de pruebas

## 3.1 Historia de usuario seleccionada

**HU-RC-OTP-001 - Solicitar transcript PDF de una conversacion omnichannel cerrada**

Como agente, monitor o administrador de Omnichannel, quiero solicitar el transcript PDF de una conversacion cerrada para conservar evidencia auditable y compartir el historial del caso cuando sea necesario.

## 3.2 Requisito funcional

RF-RC-OTP-001: El sistema debe permitir solicitar la generacion de un transcript PDF para una sala omnichannel cerrada, siempre que exista visitante asociado, el usuario tenga acceso, no exista un PDF previamente generado y no haya una solicitud reciente bloqueada por la ventana de 15 segundos.

## 3.3 Reglas de negocio

| ID    | Regla                                                                                    | Fuente                                |
| ----- | ---------------------------------------------------------------------------------------- | ------------------------------------- |
| RN-01 | Solo usuarios autenticados con permiso `request-pdf-transcript` pueden usar el endpoint. | `api/transcript.ts`, `permissions.ts` |
| RN-02 | La funcionalidad requiere licencia `livechat-enterprise`.                                | `api/transcript.ts`                   |
| RN-03 | La sala debe existir.                                                                    | `api/transcript.ts`                   |
| RN-04 | El usuario debe poder acceder a la sala.                                                 | `api/transcript.ts`                   |
| RN-05 | La sala no puede estar abierta.                                                          | `requestPdfTranscript.ts`             |
| RN-06 | La sala debe tener visitante `v`.                                                        | `requestPdfTranscript.ts`             |
| RN-07 | Si ya existe `pdfTranscriptFileId`, no se genera otro PDF.                               | `requestPdfTranscript.ts`             |
| RN-08 | Si la sala esta bloqueada en `LockMap`, no se repite la solicitud.                       | `requestPdfTranscript.ts`             |
| RN-09 | El bloqueo dura 15 segundos.                                                             | `ExpiryMap<string, boolean>(15000)`   |
| RN-10 | En `TEST_MODE`, el trabajo se ejecuta sincronamente.                                     | `requestPdfTranscript.ts`             |
| RN-11 | Fuera de `TEST_MODE`, el trabajo se encola.                                              | `requestPdfTranscript.ts`             |

## 3.4 Criterios de aceptacion

| ID    | Criterio                                                                                                                                |
| ----- | --------------------------------------------------------------------------------------------------------------------------------------- |
| CA-01 | Dado un usuario con permiso y licencia, cuando solicita transcript de una sala cerrada valida, entonces el sistema acepta la solicitud. |
| CA-02 | Dada una sala abierta, cuando se solicita transcript, entonces se rechaza con `room-still-open`.                                        |
| CA-03 | Dada una sala sin visitante, cuando se solicita transcript, entonces se rechaza con `improper-room-state`.                              |
| CA-04 | Dada una sala con PDF existente, cuando se solicita transcript, entonces el sistema no encola ni procesa otra solicitud.                |
| CA-05 | Dada una sala solicitada dentro de los ultimos 15 segundos, cuando se solicita de nuevo, entonces el sistema no duplica el trabajo.     |
| CA-06 | Dado `TEST_MODE=true`, cuando la solicitud es valida, entonces se invoca `OmnichannelTranscript.workOnPdf`.                             |
| CA-07 | Dado modo normal, cuando la solicitud es valida, entonces se invoca `QueueWorker.queueWork`.                                            |

## 3.5 Caso de uso

| Campo                 | Descripcion                                                                                                 |
| --------------------- | ----------------------------------------------------------------------------------------------------------- |
| Actor primario        | Agente, monitor, manager o administrador omnichannel.                                                       |
| Precondiciones        | Usuario autenticado, permiso `request-pdf-transcript`, licencia Enterprise activa y sala existente.         |
| Disparador            | Accion de solicitar transcript PDF desde UI, API o cierre de sala con opcion PDF.                           |
| Flujo basico          | Buscar sala, validar acceso, validar estado, bloquear solicitud, ejecutar o encolar generacion PDF.         |
| Flujos alternos       | Sala abierta, sala sin visitante, PDF existente, solicitud duplicada, usuario sin acceso, sala inexistente. |
| Postcondicion exitosa | Trabajo de generacion ejecutado o encolado con `rid`, `userId` y origen `omnichannel-transcript`.           |
| Postcondicion fallida | Se informa error o se evita duplicado sin generar trabajo adicional.                                        |

## 4. Objetivos de prueba

- Validar que la HU cumple las reglas de negocio principales.
- Cubrir todos los caminos independientes de `requestPdfTranscript`.
- Verificar tratamiento de errores esperados.
- Verificar idempotencia temporal por `LockMap`.
- Verificar divergencia entre modo test y modo normal.
- Asegurar trazabilidad entre HU, requisitos, criterios, caminos y pruebas.

## 5. Alcance de pruebas

Incluido:

- Unidad: `requestPdfTranscript`.
- Integracion ligera: contrato con API REST, permisos y servicio de cola.
- Caja negra: entradas, estados y decisiones observables.
- Caja blanca: decisiones internas, complejidad ciclomatica y caminos.
- Regresion: spec existente como suite base.

No incluido:

- Validacion pixel a pixel del contenido interno del PDF.
- Carga sostenida distribuida sobre varias instancias de Rocket.Chat.

## 6. Estrategia de pruebas

## 6.1 Caja negra

Se valida la funcionalidad desde condiciones de entrada y salidas esperadas, sin depender de la implementacion interna:

- Sala abierta vs cerrada.
- Visitante presente vs ausente.
- PDF existente vs inexistente.
- Solicitud duplicada vs primera solicitud.
- Modo test vs modo normal.
- Permiso/licencia/acceso desde el endpoint.

## 6.2 Caja blanca

Se inspecciona `requestPdfTranscript.ts`, identificando decisiones, nodos, aristas y caminos independientes. La funcion tiene cuatro decisiones principales y complejidad ciclomatica 5.

## 6.3 Caja gris

Se combinan contratos visibles del endpoint con conocimiento interno del servicio:

- El endpoint exige permiso y licencia.
- La libreria evita duplicados con `LockMap`.
- La ejecucion cambia segun `process.env.TEST_MODE`.
- La cola llama al servicio `omnichannel-transcript.workOnPdf`.

## 6.4 Pruebas basadas en riesgo

| Riesgo                          | Impacto    | Mitigacion                                         |
| ------------------------------- | ---------- | -------------------------------------------------- |
| Generar PDF de sala abierta     | Alto       | Prueba de rechazo `room-still-open`.               |
| Duplicar PDFs                   | Medio/Alto | Pruebas de `pdfTranscriptFileId` y `LockMap`.      |
| Encolar con datos incorrectos   | Alto       | Verificar payload exacto de `queueWork`.           |
| Bloquear pruebas por asincronia | Medio      | `TEST_MODE` ejecuta sincronamente.                 |
| Permisos mal configurados       | Alto       | Prueba API/E2E posterior sobre endpoint protegido. |

## 7. Niveles de prueba

| Nivel       | Aplicacion en esta HU                                                      |
| ----------- | -------------------------------------------------------------------------- |
| Unitario    | `requestPdfTranscript.spec.ts` con mocks de servicios externos.            |
| Integracion | Endpoint `omnichannel/:rid/request-transcript` con modelos y autorizacion. |
| Sistema     | Solicitud real desde UI de Omnichannel con sala cerrada.                   |
| Aceptacion  | Validacion de criterios CA-01 a CA-07 por usuario de negocio.              |
| Regresion   | Reejecucion del spec y flujo API cada vez que cambie livechat/omnichannel. |

## 8. Tipos de prueba

| Tipo                   | Objetivo                                                     |
| ---------------------- | ------------------------------------------------------------ |
| Funcional              | Confirmar que se acepta o rechaza la solicitud segun reglas. |
| Seguridad/autorizacion | Validar permiso, licencia y acceso a sala.                   |
| Regresion              | Evitar cambios en reglas de duplicado y encolado.            |
| Rendimiento            | Medir latencia, concurrencia e idempotencia.                 |
| Estatica               | Revisar complejidad, comentarios, acoplamiento y deuda.      |

## 9. Analisis estructural de caja blanca

## 9.1 Codigo bajo analisis

Funcion: `requestPdfTranscript`.

Ruta: `apps/meteor/ee/app/livechat-enterprise/server/lib/requestPdfTranscript.ts`.

Lineas relevantes:

- `16-18`: rechaza sala abierta.
- `20-22`: rechaza sala sin visitante.
- `25-29`: evita duplicado por lock o PDF existente.
- `31`: registra lock por 15 segundos.
- `33`: construye payload del trabajo.
- `36-39`: ejecuta sincronamente en `TEST_MODE`.
- `41-42`: encola en modo normal.

## 9.2 Pseudocodigo

```text
requestPdfTranscript(room, requestedBy)
  si room.open
    lanzar "room-still-open"

  si no existe room.v
    lanzar "improper-room-state"

  si LockMap contiene room._id o room.pdfTranscriptFileId existe
    registrar "Transcript already requested"
    retornar

  LockMap[room._id] = true
  details = { rid: room._id, userId: requestedBy, from: "omnichannel-transcript" }

  si TEST_MODE esta activo
    ejecutar OmnichannelTranscript.workOnPdf(details)
    retornar

  encolar QueueWorker.queueWork("work", "omnichannel-transcript.workOnPdf", details)
```

## 9.3 Convencion de diagramas

Para todos los nodos de decision:

- Rama izquierda = No.
- Rama derecha = Si.

Cuando Mermaid no garantice visualmente la posicion exacta en todos los renderizadores, la etiqueta de la arista conserva la convencion: `No / izquierda` y `Si / derecha`.

## 9.4 Diagrama de flujo

```mermaid
flowchart TD
    A([Inicio]) --> B{room.open?}
    B -- "No / izquierda" --> C{existe room.v?}
    B -- "Si / derecha" --> E1[Error: room-still-open]

    C -- "No / izquierda" --> E2[Error: improper-room-state]
    C -- "Si / derecha" --> D{LockMap.has(room._id) o pdfTranscriptFileId?}

    D -- "No / izquierda" --> F[LockMap.set(room._id, true)]
    D -- "Si / derecha" --> R1[Log y return]

    F --> G[Construir details]
    G --> H{TEST_MODE activo?}

    H -- "No / izquierda" --> Q[QueueWorker.queueWork]
    H -- "Si / derecha" --> W[OmnichannelTranscript.workOnPdf]

    Q --> Z([Fin])
    W --> Z
    R1 --> Z
    E1 --> Z
    E2 --> Z
```

## 9.5 Grafo de control

```mermaid
flowchart LR
    N1((N1 Inicio))
    N2{N2 room.open?}
    N3[[N3 throw room-still-open]]
    N4{N4 existe room.v?}
    N5[[N5 throw improper-room-state]]
    N6{N6 lock o pdf existente?}
    N7[[N7 log return]]
    N8[N8 set lock y crear details]
    N9{N9 TEST_MODE?}
    N10[[N10 workOnPdf]]
    N11[[N11 queueWork]]
    N12((N12 Fin))

    N1 --> N2
    N2 -- "No / izquierda" --> N4
    N2 -- "Si / derecha" --> N3
    N3 --> N12
    N4 -- "No / izquierda" --> N5
    N4 -- "Si / derecha" --> N6
    N5 --> N12
    N6 -- "No / izquierda" --> N8
    N6 -- "Si / derecha" --> N7
    N7 --> N12
    N8 --> N9
    N9 -- "No / izquierda" --> N11
    N9 -- "Si / derecha" --> N10
    N10 --> N12
    N11 --> N12
```

## 9.6 Complejidad ciclomatica

Formula por decisiones:

```text
V(G) = numero de decisiones + 1
V(G) = 4 + 1
V(G) = 5
```

Decisiones:

1. `room.open`
2. `!room.v`
3. `LockMap.has(room._id) || room.pdfTranscriptFileId`
4. `process.env.TEST_MODE`

Nota: para cobertura de condicion se separa la decision 3 en subcondiciones `LockMap.has(room._id)` y `room.pdfTranscriptFileId`, aunque para McCabe se cuenta como una decision compuesta.

## 9.7 Caminos independientes

| Camino | Nodos                     | Condiciones                                     | Resultado esperado              |
| ------ | ------------------------- | ----------------------------------------------- | ------------------------------- |
| P1     | N1-N2-N3-N12              | `room.open = Si`                                | Lanza `room-still-open`.        |
| P2     | N1-N2-N4-N5-N12           | `room.open = No`, `room.v = No`                 | Lanza `improper-room-state`.    |
| P3     | N1-N2-N4-N6-N7-N12        | `room.open = No`, `room.v = Si`, duplicado = Si | Registra y retorna sin trabajo. |
| P4     | N1-N2-N4-N6-N8-N9-N10-N12 | Valida, duplicado = No, `TEST_MODE = Si`        | Ejecuta `workOnPdf`.            |
| P5     | N1-N2-N4-N6-N8-N9-N11-N12 | Valida, duplicado = No, `TEST_MODE = No`        | Encola `queueWork`.             |

## 9.8 Pruebas unitarias derivadas de caminos

| Camino | Prueba existente                                                                                      | Entrada clave                  | Assert principal               |
| ------ | ----------------------------------------------------------------------------------------------------- | ------------------------------ | ------------------------------ |
| P1     | `should throw an error if room is still open`                                                         | `{ open: true }`               | Rechazo `room-still-open`.     |
| P2     | `should throw an error if room doesnt have a v property`                                              | `{}`                           | Rechazo `improper-room-state`. |
| P3a    | `should not allow to request a transcript if it already exists`                                       | `pdfTranscriptFileId` presente | Retorna `undefined`.           |
| P3b    | `should not allow to request a transcript if it was already requested during the previous 15 seconds` | Misma sala dos veces           | No duplica llamadas.           |
| P4     | `should call workOnPdf if TEST_MODE is true`                                                          | `TEST_MODE=true`               | Payload exacto a `workOnPdf`.  |
| P5     | `should queue work if TEST_MODE is not set`                                                           | `TEST_MODE` ausente            | Payload exacto a `queueWork`.  |

## 9.9 Cobertura de condiciones

| Decision                   | Variante | Cubierta | Observacion           |
| -------------------------- | -------- | -------- | --------------------- |
| `room.open`                | true     | Si       | P1.                   |
| `room.open`                | false    | Si       | P2-P5.                |
| `room.v`                   | ausente  | Si       | P2.                   |
| `room.v`                   | presente | Si       | P3-P5.                |
| `LockMap.has(room._id)`    | true     | Si       | P3b, segunda llamada. |
| `LockMap.has(room._id)`    | false    | Si       | P3a-P5.               |
| `room.pdfTranscriptFileId` | truthy   | Si       | P3a.                  |
| `room.pdfTranscriptFileId` | falsy    | Si       | P3b-P5.               |
| `TEST_MODE`                | truthy   | Si       | P4.                   |
| `TEST_MODE`                | falsy    | Si       | P5.                   |

## 10. Diseno de caja negra

## 10.1 Particion de equivalencia

| Clase                    | Entrada                                             | Resultado                    |
| ------------------------ | --------------------------------------------------- | ---------------------------- |
| CE-01 valida             | Sala cerrada, visitante presente, sin PDF, sin lock | Solicitud aceptada.          |
| CE-02 sala abierta       | `open=true`                                         | Error `room-still-open`.     |
| CE-03 sala sin visitante | `v` ausente/null                                    | Error `improper-room-state`. |
| CE-04 PDF existente      | `pdfTranscriptFileId` truthy                        | No genera trabajo.           |
| CE-05 solicitud reciente | Lock activo para `room._id`                         | No genera trabajo.           |
| CE-06 modo test          | `TEST_MODE` truthy                                  | Ejecuta directo.             |
| CE-07 modo normal        | `TEST_MODE` ausente                                 | Encola.                      |

## 10.2 Analisis de valores limite

La regla temporal tiene un limite de 15 segundos por `ExpiryMap<string, boolean>(15000)`.

| Caso   | Tiempo desde primera solicitud | Esperado                                  |
| ------ | ------------------------------ | ----------------------------------------- |
| AVL-01 | 0 ms                           | Bloquea duplicado.                        |
| AVL-02 | 14.999 ms                      | Bloquea duplicado.                        |
| AVL-03 | 15.000 ms o mas                | Permite nueva solicitud si no existe PDF. |

Implementacion: el limite exacto se cubre con fake timers de Sinon. A los `14.999 ms` la solicitud sigue bloqueada y a los `15.000 ms` se acepta nuevamente, sin esperas reales.

## 10.3 Tabla de decision

| Caso  | Sala abierta | Visitante existe | Lock activo | PDF existente | TEST_MODE | Accion esperada              |
| ----- | ------------ | ---------------- | ----------- | ------------- | --------- | ---------------------------- |
| TD-01 | Si           | N/A              | N/A         | N/A           | N/A       | Error `room-still-open`.     |
| TD-02 | No           | No               | N/A         | N/A           | N/A       | Error `improper-room-state`. |
| TD-03 | No           | Si               | Si          | No            | N/A       | Retorna sin trabajo.         |
| TD-04 | No           | Si               | No          | Si            | N/A       | Retorna sin trabajo.         |
| TD-05 | No           | Si               | No          | No            | Si        | Ejecuta `workOnPdf`.         |
| TD-06 | No           | Si               | No          | No            | No        | Encola `queueWork`.          |

## 10.4 Transicion de estados

```mermaid
stateDiagram-v2
    [*] --> SalaAbierta
    SalaAbierta --> Rechazada: solicitar PDF
    SalaAbierta --> SalaCerrada: cerrar conversacion
    SalaCerrada --> SolicitudBloqueada: solicitud valida / lock 15s
    SolicitudBloqueada --> PDFPendiente: trabajo encolado o ejecutado
    SolicitudBloqueada --> SalaCerrada: expira lock sin PDF
    PDFPendiente --> PDFGenerado: workOnPdf exitoso
    PDFPendiente --> ErrorGeneracion: fallo del servicio
    PDFGenerado --> SolicitudIgnorada: nueva solicitud con pdfTranscriptFileId
    Rechazada --> [*]
    SolicitudIgnorada --> [*]
    PDFGenerado --> [*]
    ErrorGeneracion --> [*]
```

Cada intento termina de forma explícita. Una vez expira el lock, un reintento
posterior comienza como una nueva solicitud desde `SalaCerrada`.

## 11. Automatizacion, patrones y mocks

El caso de uso fue refactorizado sin cambiar su contrato publico. Se implementaron una Factory (`createRequestPdfTranscript`) e inyeccion de dependencias para controlar lock, servicios, logger y modo de prueba. El spec usa `proxyquire` y `sinon` para aislar dependencias externas.

| Tipo de mock   | Aplicacion en esta HU                                               |
| -------------- | ------------------------------------------------------------------- |
| Dummy          | `requestedBy = "userId"` cuando solo se necesita construir payload. |
| Stub           | `workOnPdfStub` y `queueWorkStub` sustituyen servicios reales.      |
| Spy            | Verificaciones `calledWithExactly`, `calledOnce`, `callCount`.      |
| Mock de modulo | `proxyquire` reemplaza `@rocket.chat/core-services`.                |
| Fake           | `ExpiryMap` real con reloj falso y objetos de sala en memoria.      |

Principios FIRST:

- Fast: no genera PDFs reales.
- Independent: crea lock y dependencias frescas en `beforeEach`.
- Repeatable: no depende de red ni base de datos.
- Self-validating: usa `expect` para resultados claros.
- Timely: prueba la logica justo en la unidad de validacion.

Patron AAA:

- Arrange: configurar sala, `TEST_MODE`, stubs.
- Act: llamar `requestPdfTranscript`.
- Assert: validar error, retorno o llamada exacta.

## 12. Casos de prueba manuales

| ID     | Escenario                  | Entrada                          | Resultado esperado                                    |
| ------ | -------------------------- | -------------------------------- | ----------------------------------------------------- |
| CTM-01 | Sala abierta               | Sala livechat activa             | No se genera transcript; error `room-still-open`.     |
| CTM-02 | Sala cerrada sin visitante | Sala inconsistente               | No se genera transcript; error `improper-room-state`. |
| CTM-03 | Sala cerrada valida        | Sala cerrada con visitante       | Solicitud aceptada.                                   |
| CTM-04 | Doble clic rapido          | Dos solicitudes sobre misma sala | Solo una solicitud produce trabajo.                   |
| CTM-05 | PDF ya generado            | Sala con `pdfTranscriptFileId`   | No se genera otro PDF.                                |
| CTM-06 | Usuario sin permiso        | Sin `request-pdf-transcript`     | Endpoint rechaza por autorizacion.                    |

## 13. Pruebas API propuestas

| ID     | Metodo y ruta                                      | Precondicion                             | Esperado                    |
| ------ | -------------------------------------------------- | ---------------------------------------- | --------------------------- |
| API-01 | `POST /api/v1/omnichannel/:rid/request-transcript` | Usuario con permiso, sala cerrada valida | `success: true`.            |
| API-02 | Igual                                              | Sala inexistente                         | Error `error-invalid-room`. |
| API-03 | Igual                                              | Usuario sin acceso a la sala             | Error `error-not-allowed`.  |
| API-04 | Igual                                              | Usuario sin permiso                      | Rechazo de autorizacion.    |
| API-05 | Igual                                              | Licencia Enterprise ausente              | Rechazo por licencia.       |

## 14. Gherkin implementado

Archivo ejecutable y trazado:

```text
apps/meteor/tests/end-to-end/api/livechat/features/request-pdf-transcript.feature
```

```gherkin
Feature: Solicitud de transcript PDF omnichannel

  Scenario: Solicitar PDF de una conversacion cerrada valida
    Given existe una conversacion omnichannel cerrada con visitante asociado
    And el usuario tiene permiso "request-pdf-transcript"
    And la licencia "livechat-enterprise" esta activa
    When el usuario solicita el transcript PDF
    Then el sistema acepta la solicitud
    And se encola el trabajo "omnichannel-transcript.workOnPdf"

  Scenario: Rechazar PDF de una conversacion abierta
    Given existe una conversacion omnichannel abierta
    When el usuario solicita el transcript PDF
    Then el sistema rechaza la solicitud con "room-still-open"
```

Los identificadores `E2E-OTP-01` a `E2E-OTP-06` coinciden con los nombres de
las pruebas del spec E2E.

## 15. Screenplay implementado

| Elemento    | Definicion                                |
| ----------- | ----------------------------------------- |
| Actor       | `Actor`.                                  |
| Ability     | `UseRocketChatApi`.                       |
| Tarea       | `RequestPdfTranscript`.                   |
| Interaccion | `PostTranscriptRequest`.                  |
| Pregunta    | `ResponseStatus` y `GeneratedTranscript`. |

Implementacion:

```text
apps/meteor/tests/end-to-end/api/livechat/support/requestPdfTranscript.screenplay.ts
```

Uso:

```text
apps/meteor/tests/end-to-end/api/livechat/request-pdf-transcript.validation.spec.ts
```

Los actores ejecutan `attemptsTo(...)` y consultan resultados mediante
`asks(...)`.

## 16. Metricas manuales

| Metrica                 | Resultado  | Interpretacion                                                     |
| ----------------------- | ---------- | ------------------------------------------------------------------ |
| LOC archivo productivo  | 68         | Incluye Factory, tipos de puertos y cableado productivo.           |
| LOC specs               | 300 aprox. | Incluye ocho escenarios, cinco del handler y uno de cableado.      |
| Decisiones              | 4          | Control de flujo moderado.                                         |
| Complejidad ciclomatica | 5          | Requiere 5 caminos independientes.                                 |
| Acoplamiento            | Medio-bajo | Las dependencias externas se inyectan mediante interfaces minimas. |
| Cohesion                | Alta       | La funcion se concentra en validar y disparar la solicitud.        |
| Mantenibilidad          | Mejorada   | El TTL, el lock y el cableado son verificables de forma aislada.   |

### 16.1 Comparacion SonarQube

Se analizaron dos instantaneas independientes:

- Antes: codigo reconstruido desde `HEAD`, previo a la refactorizacion.
- Despues: codigo productivo actual con Factory, DI y handler API.

| Metrica                       | Antes | Despues |
| ----------------------------- | ----: | ------: |
| Lineas de codigo              |    56 |     108 |
| Complejidad ciclomatica total |     9 |      16 |
| Complejidad cognitiva         |     6 |       6 |
| Code smells                   |     1 |       0 |
| Bugs                          |     0 |       0 |
| Vulnerabilidades              |     0 |       0 |
| Duplicacion                   |    0% |      0% |
| Quality Gate                  |    OK |      OK |
| Cobertura total               |  0.0% |   94.0% |
| Cobertura de lineas           |  0.0% |  100.0% |
| Cobertura de ramas            |   N/D |   84.8% |

El aumento de complejidad ciclomatica total corresponde al crecimiento de dos
a cuatro archivos productivos. La complejidad cognitiva permanece estable y el
unico hallazgo anterior, un comentario `TODO`, desaparece.

Evidencia:

```text
docs/validation/SONARQUBE_COMPARACION.md
docs/validation/evidence/sonarqube-before.json
docs/validation/evidence/sonarqube-after.json
```

## 17. Matriz de trazabilidad

| HU            | RF            | CA    | Regla                   | Camino      | Prueba                   |
| ------------- | ------------- | ----- | ----------------------- | ----------- | ------------------------ |
| HU-RC-OTP-001 | RF-RC-OTP-001 | CA-02 | RN-05                   | P1          | Unit: sala abierta.      |
| HU-RC-OTP-001 | RF-RC-OTP-001 | CA-03 | RN-06                   | P2          | Unit: sin `v`.           |
| HU-RC-OTP-001 | RF-RC-OTP-001 | CA-04 | RN-07                   | P3          | Unit: PDF existente.     |
| HU-RC-OTP-001 | RF-RC-OTP-001 | CA-05 | RN-08/RN-09             | P3          | Unit: doble solicitud.   |
| HU-RC-OTP-001 | RF-RC-OTP-001 | CA-06 | RN-10                   | P4          | Unit: `TEST_MODE=true`.  |
| HU-RC-OTP-001 | RF-RC-OTP-001 | CA-07 | RN-11                   | P5          | Unit: modo normal.       |
| HU-RC-OTP-001 | RF-RC-OTP-001 | CA-01 | RN-01/RN-02/RN-03/RN-04 | Integracion | E2E focalizado aprobado. |

## 18. Evidencia de ejecucion local

Ejecucion del producto:

```powershell
.\scripts\validation\start-rocketchat.ps1 -TestMode
```

Resultado:

```text
Rocket.Chat 8.0.1 operativo en http://localhost:3000
GET /api/info => HTTP 200, version 8.0
MongoDB healthy, NATS y servicios auxiliares activos
```

Ejecucion de la suite focalizada:

```powershell
.\scripts\validation\run-request-pdf-transcript-tests.ps1
```

```text
14 passing
Duracion observada: 18-22 ms
Node 22.22.3 portatil y Yarn 4.12.0
```

Ejecucion Cypress contra Docker:

```powershell
.\scripts\validation\run-request-pdf-transcript-cypress-tests.ps1
```

```text
17 passing
6 Cucumber y 11 Cypress
API, seguridad, rendimiento, UI, Axe y regresion visual
```

Estado posterior a renovar la licencia:

```text
Rocket.Chat 8.0 operativo
MongoDB healthy
TEST_MODE=api
14 pruebas aisladas passing
6 escenarios Cucumber passing
11 Cypress passing: 6 API, 3 seguridad, 1 rendimiento y 1 UI/a11y/regresion
```

Cobertura focalizada:

```powershell
.\scripts\validation\run-request-pdf-transcript-coverage.ps1
```

```text
Statements 100%; Lines 100%; Functions 100%; Branches 84.84%
```

SonarQube:

```powershell
.\scripts\validation\start-sonarqube.ps1
.\scripts\validation\run-sonarqube-comparison.ps1
```

```text
Quality Gate antes: OK
Quality Gate despues: OK
Hallazgos abiertos: 1 -> 0
```

Pipeline Jenkins:

```powershell
$env:SONAR_TOKEN = (Get-Content .runtime\sonar-token.txt -Raw).Trim()
.\scripts\validation\start-sonarqube.ps1
.\scripts\validation\start-jenkins.ps1
.\scripts\validation\run-jenkins-pipeline.ps1 -RunCypressE2E
```

```text
Build #11: SUCCESS
14 pruebas aisladas y 17 Cypress/Cucumber passing
Quality Gate: OK
Cobertura Sonar: 94.0% (umbral: 80%)
Rocket.Chat restaurado y saludable al finalizar
```

Interfaz, API y no funcionales con Cypress:

```powershell
.\scripts\validation\run-request-pdf-transcript-cypress-tests.ps1
```

```text
17 passing
6 Cucumber + 11 Cypress
PDF real, seguridad, rendimiento, Axe y regresion visual
```

IA aplicada al testing:

```powershell
.\scripts\validation\run-stagehand-transcript-validation.ps1
.\scripts\validation\run-deepeval-transcript-validation.ps1
```

```text
Stagehand: observe, act y extract aprobados
DeepEval: correctitud 0.90; fidelidad 1.00; toxicidad 0.00
```

Conclusion de evidencia: el producto responde correctamente en Docker, todas
las suites focalizadas pasan y Jenkins impide aceptar cambios que no superen
las pruebas unitarias, la cobertura minima o el Quality Gate.

## 19. Comandos reproducibles

Para iniciar Rocket.Chat:

```powershell
.\scripts\validation\start-rocketchat.ps1 -TestMode
```

Para ejecutar las pruebas de la HU:

```powershell
.\scripts\validation\run-request-pdf-transcript-tests.ps1
```

Para ejecutar API, seguridad, rendimiento, interfaz, accesibilidad y regresion:

```powershell
.\scripts\validation\run-request-pdf-transcript-cypress-tests.ps1
```

Para Stagehand y DeepEval:

```powershell
.\scripts\validation\run-stagehand-transcript-validation.ps1
.\scripts\validation\run-deepeval-transcript-validation.ps1
```

Para medir cobertura:

```powershell
.\scripts\validation\run-request-pdf-transcript-coverage.ps1
```

Para iniciar y ejecutar la comparacion SonarQube:

```powershell
.\scripts\validation\start-sonarqube.ps1
.\scripts\validation\run-sonarqube-comparison.ps1
```

Para ejecutar el pipeline CI:

```powershell
$env:SONAR_TOKEN = (Get-Content .runtime\sonar-token.txt -Raw).Trim()
.\scripts\validation\start-jenkins.ps1
.\scripts\validation\run-jenkins-pipeline.ps1
```

Catalogo de pruebas y comandos:

```text
docs/validation/PRUEBAS_JENKINS_SONAR_DOCKER.md
```

Para suite unitaria del workspace Meteor:

```powershell
yarn workspace '@rocket.chat/meteor' run .testunit:server
```

Para pruebas del worker PDF:

```powershell
yarn workspace '@rocket.chat/pdf-worker' testunit
```

Para pruebas del servicio Omnichannel:

```powershell
yarn workspace '@rocket.chat/omnichannel-services' testunit
```

## 20. Recomendaciones tecnicas

1. Mantener `requestPdfTranscript` como unidad principal de caja blanca para esta entrega.
2. Mantener el pipeline Jenkins como control obligatorio de regresion.
3. Mantener el escenario sin licencia fuera del entorno licenciado actual.
4. Evaluar un lock distribuido para despliegues con multiples instancias.
5. Reconstruir la imagen Docker con la correccion ARIA de las opciones de transcript.
6. Ejecutar carga sostenida en infraestructura de mayor capacidad.

## 21. Resultado del analisis

La HU seleccionada es adecuada para el proyecto porque:

- No es una funcionalidad trivial.
- Tiene reglas de negocio claras.
- Tiene decisiones internas suficientes para caja blanca.
- Tiene pruebas unitarias existentes alineadas con los caminos independientes.
- Conecta frontend, API, permisos, cola, servicio y worker PDF.
- Permitio implementar patrones de testeabilidad y cubrir unidad, API, UI, seguridad, rendimiento, UX, Gherkin, Screenplay, Stagehand, DeepEval y regresion.
