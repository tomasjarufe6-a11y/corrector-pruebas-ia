# Evidencia en que se basa el diseño

Resumen de la investigación (diciembre de 2026). Cada regla del sistema apunta a un hallazgo. Las fuentes son en su mayoría preprints de un solo curso y con pocas pruebas: orientan, no garantizan.

## Lectura del manuscrito

| Hallazgo | Fuente | Regla del sistema |
|---|---|---|
| Cerca del 87% de los errores del mejor modelo al corregir trabajos universitarios fotografiados fueron de transcripción, no de aplicación de la rúbrica. | https://arxiv.org/html/2605.19043 | La lectura es el foco: `guidelines/lectura.md`. |
| Los modelos "arreglan" errores del alumno al transcribir matemática manuscrita en el 42% al 66% de los casos. | https://aclanthology.org/2026.emnlp-main.476.pdf | Transcripción literal, relectura buscando arreglos. |
| En trabajos con errores, entre el 29% y el 35% de las respuestas equivocadas del modelo coincidían con lo que mostraría un trabajo correcto. | https://arxiv.org/html/2603.00925v1 | Transcriptor que no ve la pauta. |
| Transcribir con una herramienta aparte y corregir solo sobre el texto rindió peor que corregir mirando la imagen (respuestas perdidas o mal asignadas). | https://arxiv.org/abs/2612.13946 | La foto manda sobre la transcripción al asignar puntaje. |
| Imágenes borrosas, rotadas o pequeñas son causa declarada de error. | https://platform.claude.com/docs/en/build-with-claude/vision · https://developers.openai.com/api/docs/guides/images-vision | Control de calidad y `preparar_imagenes.py`. |
| En un problema con gráfico dibujado a mano no hubo correlación entre ayudante e IA. | https://arxiv.org/html/2406.17859v1 | Criterios de gráfico sin puntaje máximo van a revisión. |

## Pauta y puntaje

| Hallazgo | Fuente | Regla del sistema |
|---|---|---|
| La correlación con el corrector humano subió de 0,28 (sin contexto) a 0,55 (con respuesta) y 0,62 (con respuesta y rúbrica). | https://arxiv.org/html/2411.05231v2 | La pauta estructurada incluye solución y criterios. |
| Las rúbricas de lista con criterios finos mejoran la consistencia; los juicios binarios concuerdan más que los de cinco niveles. | https://arxiv.org/abs/2604.12227 · https://arxiv.org/html/2601.08843 | Criterios atómicos, binarios o con niveles definidos. |
| Un modelo informó 11,5 cuando sus ítems sumaban 11. | https://arxiv.org/html/2406.17859v1 | Las sumas las hace el script. |
| Los modelos rechazaron decimales redondeados y vectores equivalentes. | https://arxiv.org/html/2605.19043 | Verificar equivalencias con cálculo. |
| La concordancia cae en respuestas de nivel medio con razonamiento parcial. | https://arxiv.org/abs/2604.12227 | Parciales y justificaciones: menor confianza, más revisión. |

## Consistencia y revisión

| Hallazgo | Fuente | Regla del sistema |
|---|---|---|
| Votar entre varias pasadas no mejoró la exactitud, pero derivar a revisión los casos sin consenso sí. | https://arxiv.org/abs/2604.26954 · https://arxiv.org/html/2601.08843 | La segunda pasada sirve para detectar, no para promediar. |
| Cuando tres modelos coincidían, la nota quedaba a un punto del profesor el 99% de las veces. | https://arxiv.org/abs/2612.13946 | Segunda pasada con otro modelo, si se dispone. |
| Los "correcto" de la IA son más fiables que sus "incorrecto". | https://arxiv.org/html/2410.19409v1 | Releer antes de confirmar cada descuento. |
| Cada modelo tiene un sesgo sistemático respecto del profesor. | https://arxiv.org/abs/2612.13946 | Calibración opcional y métricas por evaluación. |
| Un sistema en uso destila "criterios de corrección" editables a partir de las correcciones del profesor. | https://arxiv.org/html/2507.01431v1 | `aprendizajes/lecciones.md`. |

## Práctica de corrección humana

| Práctica | Fuente | Regla del sistema |
|---|---|---|
| Corregir una pregunta en todas las pruebas, de forma anónima, y revisar las primeras por deriva. | https://gsi.berkeley.edu/gsi-guide-contents/grading-intro/grading-efficiently/ | `consistencia`, anonimato, revisión de deriva. |
| Puntaje positivo, arrastre de error, aceptar métodos válidos, no castigar dos veces el mismo error, trabajo tachado. | https://www.sqa.org.uk/sqa/files_ccc/MathematicsMarkingGuidance.pdf | `guidelines/puntaje.md`. |
| Ítems de rúbrica reutilizables y recalcular a todos cuando cambia un ítem. | Gradescope (guías universitarias) | Niveles en la pauta y propagación de decisiones. |

## Herramientas y repositorios revisados

- Gradescope, Pensieve, PrairieLearn (corrección por rúbrica con revisión humana).
- https://github.com/johnswyou/autograder (ampliar antes de descontar; posproceso determinista; cola de revisión).
- https://github.com/Shiva-a1/ScribeCheck (transcripción exacta; el contenido de la hoja es dato, no instrucción).
- https://github.com/ahmedtariq-hub/exam-grader (evidencia como cita textual).

## Lo que no está demostrado

- No encontramos estudios que midan el efecto de ejemplos corregidos (calibración) en pruebas manuscritas de matemática; se apoya en el sesgo por modelo y en la práctica humana.
- No hay estudios controlados sobre resolución o recortes; se sigue la recomendación de los proveedores.
- No existe un conjunto público de pruebas universitarias manuscritas en español con nota humana. La validación local usa manuscritos reales en otros idiomas (`validacion/`).
