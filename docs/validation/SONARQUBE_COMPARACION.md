# Comparacion SonarQube de la HU

Fecha de ultima validacion CI: 10/06/2026 11:20:17 -05:00

La medicion inicial se reconstruye desde `HEAD`, que contiene el codigo previo a la
refactorizacion. La medicion final usa el arbol de trabajo actual. Ambos analisis
cubren solamente los archivos productivos de la HU.

| Metrica | Antes | Despues |
| --- | ---: | ---: |
| Lineas de codigo | 56 | 108 |
| Complejidad ciclomatica | 9 | 16 |
| Complejidad cognitiva | 6 | 6 |
| Code smells | 1 | 0 |
| Bugs | 0 | 0 |
| Vulnerabilidades | 0 | 0 |
| Hotspots de seguridad | 0 | 0 |
| Duplicacion (%) | 0.0 | 0.0 |
| Rating de confiabilidad | 1.0 | 1.0 |
| Rating de seguridad | 1.0 | 1.0 |
| Rating de mantenibilidad | 1.0 | 1.0 |
| Cobertura total (%) | 0.0 | 94.0 |
| Cobertura de lineas (%) | 0.0 | 100.0 |
| Cobertura de ramas (%) | N/D | 84.8 |

| Quality Gate | OK | OK |
| Hallazgos abiertos | 1 | 0 |

## Quality Gate del pipeline

El proyecto CI `rocketchat-transcript-ci` usa el gate
`Rocket.Chat HU - Coverage 80`. La construccion falla cuando la cobertura total
es inferior a 80%.

| Metrica CI | Resultado | Umbral |
| --- | ---: | ---: |
| Cobertura total | 94.0% | >= 80% |
| Cobertura de lineas | 100.0% | >= 80% |
| Cobertura de ramas | 84.8% | >= 80% |
| Bugs | 0 | 0 |
| Vulnerabilidades | 0 | 0 |
| Code smells | 0 | 0 |
| Quality Gate | OK | Obligatorio |

## Evidencia

- `docs/validation/evidence/sonarqube-before.json`
- `docs/validation/evidence/sonarqube-after.json`
- `docs/validation/evidence/sonarqube-ci.json`
- `docs/validation/evidence/jenkins-pipeline.json`
- `docs/validation/evidence/jenkins-build-4.log`
- SonarQube local: http://localhost:9000
- Jenkins build: http://localhost:8080/job/rocketchat-transcript-validation/5/
