# Metricas de mejora continua

Actualizado: 2026-12-18T13:02:43

Solo cuentan los alumnos marcados como `revisada_humano` (comando `aprobar`).

- **Acuerdo**: % de criterios donde el profesor mantuvo el puntaje del modelo.
- **Error total medio**: diferencia absoluta promedio por alumno entre el puntaje del modelo y el final.
- **Sorpresas**: cambios del profesor en criterios que el modelo NO habia marcado para revisar (el indicador mas importante: debe tender a 0).

| Evaluacion | Alumnos | Criterios | Acuerdo % | Error total medio | Cambios | Sorpresas | Categorias |
|---|---|---|---|---|---|---|---|
| VAL-T15_1 | 4 | 4 | 50 | 1 / 2 | 2 | 2 | matematica:1, lectura:1 |
| VAL-T13_1 | 4 | 4 | 75 | 0.25 / 2 | 1 | 1 | criterio:1 |
| VAL-T15_2 | 4 | 4 | 100 | 0 / 2 | 0 | 0 | - |
| VAL2-T13_3 | 4 | 4 | 100 | 0 / 2 | 0 | 0 | - |
| VAL2-T13_2 | 4 | 4 | 100 | 0 / 2 | 0 | 0 | - |
| VAL2-T15_3 | 4 | 4 | 75 | 0.5 / 2 | 1 | 0 | criterio:1 |

## Correcciones acumuladas por categoria

- criterio: 2
- matematica: 1
- lectura: 1
