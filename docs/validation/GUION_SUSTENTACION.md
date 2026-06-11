# Guion de sustentacion

## 1. Objetivo

Demostrar que la HU `HU-RC-OTP-001` fue analizada desde el codigo real,
refactorizada con patrones verificables y validada en todos los niveles.

## 2. Secuencia sugerida

Duracion estimada: 12 a 15 minutos.

1. Presentar la HU y justificar su seleccion.
2. Mostrar la arquitectura y el endpoint protegido.
3. Explicar el grafo con izquierda = No y derecha = Si.
4. Relacionar los cinco caminos independientes con las pruebas unitarias.
5. Mostrar Factory Method, inyeccion de dependencias y puertos.
6. Ejecutar las 14 pruebas y la cobertura.
7. Ejecutar o mostrar las 6 Cucumber y 11 pruebas Cypress.
8. Mostrar la E2E visual, Axe y la regresion del PDF solicitado.
9. Presentar seguridad, concurrencia y hallazgos ARIA.
10. Presentar Stagehand y DeepEval.
11. Mostrar Jenkins y el Quality Gate de Sonar >= 80%.
12. Cerrar con la matriz de las 30 actividades.

## 3. Comandos de demostracion

```powershell
.\scripts\validation\start-rocketchat.ps1 -TestMode
.\scripts\validation\run-request-pdf-transcript-tests.ps1
.\scripts\validation\run-request-pdf-transcript-coverage.ps1
.\scripts\validation\run-request-pdf-transcript-cypress-tests.ps1
$env:SONAR_TOKEN = (Get-Content .runtime\sonar-token.txt -Raw).Trim()
.\scripts\validation\start-sonarqube.ps1
.\scripts\validation\start-jenkins.ps1
.\scripts\validation\run-jenkins-pipeline.ps1 -RunCypressE2E
```

Las pruebas de IA tardan mas por ejecutarse en CPU local:

```powershell
.\scripts\validation\run-stagehand-transcript-validation.ps1
.\scripts\validation\run-deepeval-transcript-validation.ps1
```

## 4. Lectura del grafo

En cada rombo:

- La salida de la izquierda significa `No`.
- La salida de la derecha significa `Si`.

| Camino | Explicacion |
| --- | --- |
| P1 | La sala esta abierta y se rechaza. |
| P2 | La sala esta cerrada, pero no tiene visitante. |
| P3 | Existe lock o PDF y la solicitud termina sin duplicar trabajo. |
| P4 | Solicitud valida en `TEST_MODE`, ejecuta `workOnPdf`. |
| P5 | Solicitud valida en modo normal, encola `queueWork`. |

## 5. Mensajes clave

- El analisis estructural sale del codigo, no de un diagrama inventado.
- La complejidad ciclomatica es 5 y existen cinco caminos independientes.
- Los patrones se usan en produccion y son ejercitados por pruebas.
- La licencia valida permitio generar el PDF real.
- Sonar registra 94.0% de cobertura y Quality Gate `OK`.
- Jenkins #9 integra 14 pruebas aisladas, 11 Cypress y Sonar en un solo build.
- El hallazgo de accesibilidad se informa aunque no pertenezca a la HU.
- La unica evidencia parcial son capturas manuales unitarias; la ejecucion
  automatizada de esos casos si esta completa.
