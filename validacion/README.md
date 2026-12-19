# Validación del sistema

> El material de terceros con que se midió (pruebas, pautas y puntajes oficiales) no se incluye en el repositorio: pertenece a sus autores. Las fuentes están en [`CREDITOS.md`](../CREDITOS.md); las carpetas `ap/`, `checkmat/`, `descargas/`, `corridas/` y `_verdad/` que se mencionan abajo existen solo en la copia local donde se hizo la validación.

Corridas hechas el 18 de diciembre de 2026 para verificar el sistema antes de usarlo con pruebas reales. En cada una, un agente nuevo, sin contexto, abrió la carpeta, leyó `AGENTS.md` y corrigió como lo haría con un profesor. Las notas de referencia estaban en `_verdad/`, carpeta que los agentes tenían prohibido abrir.

## Resultado principal: manuscritos reales con nota de experto

Material: CHECK-MAT, soluciones manuscritas reales del examen ruso EGE (ecuaciones trigonométricas e inecuaciones) con el puntaje que les asignaron los expertos oficiales (0, 1 o 2). 24 alumnos en 6 tareas. Fotos de baja resolución (unos 700 px de ancho).

| | Ronda 1 (guías iniciales) | Ronda 2 (guías corregidas, tareas nuevas) |
|---|---|---|
| Puntaje igual al del experto | 9 de 12 | 11 de 12 |
| Errores **no** marcados para revisión | 3 | 0 |
| Alumnos marcados para revisión | 0 | 8 de 12 |

- **Ronda 1.** Los 3 errores fueron por indulgencia: respuesta final correcta con un defecto en el desarrollo (un cuadrado de binomio mal expandido, un signo mal puesto en la recta de signos, una selección de raíces sin fundamento). En dos de ellos el corrector notó la duda y no la marcó.
- **Cambios entre rondas.** Verificación línea por línea aunque el resultado final sea correcto; todo caso "discutible" se marca; ninguna pasada ve a la otra antes de terminar; recortes ampliados para fotos chicas; reglas para pautas holísticas.
- **Ronda 2.** El único error (2 en vez de 0) quedó marcado con confianza baja y con el puntaje alternativo indicado: las dos pasadas habían discrepado (0 y 2). De ahí salió la regla L-007: ante discrepancia no zanjada con respuesta final correcta, queda el puntaje más bajo.

El detalle por tarea está en `metricas_validacion.md` y cada corrección en `registro_validacion.jsonl`.

## AP Cálculo BC 2025: el resultado más representativo

Material: respuestas manuscritas reales del examen AP Calculus BC 2025 (College Board), nivel de primer año universitario, en inglés. Seis preguntas de desarrollo, tres alumnos por pregunta (alto, medio, bajo, en orden aleatorio y sin rótulo). La pauta oficial define 9 puntos de 1 punto por pregunta, con notas de corrección, y el College Board publica el puntaje de cada punto para cada respuesta: 162 puntos con verdad conocida. Es lo más parecido que existe en público a una prueba con pauta por puntaje.

Corridas con Fable 5.2 y las guías vigentes al 18 de diciembre de 2026, una por pregunta:

| | Resultado |
|---|---|
| Puntos iguales al oficial | 159 de 162 (98,1%) |
| Alumnos con total exacto | 16 de 18 |
| Diferencia media por alumno | 0,17 puntos de 9 |
| Errores indulgentes / severos | 2 / 1 |
| Errores no marcados para revisión | 2 |
| Puntos marcados para revisión | 14 de 162 (9%) |
| Discrepancias entre primera y segunda pasada | 0 en 162 |

- Los 2 errores sin marcar son del mismo alumno: una expresión de límite parecida a la pedida que no era ninguna de las aceptadas, y un valor correcto aceptado sin la justificación que la pauta exigía. De ahí salió la lección L-010.
- El error severo fue una duda de lectura (un signo dentro de un paréntesis) que quedó marcada con el puntaje correcto como alternativo.
- Las dos pasadas coincidieron en los 162 puntos, así que en este material la segunda pasada no detectó ninguno de los 3 errores: los detectables se detectaron por la marca de duda, no por desacuerdo.
- Límites: 18 alumnos, una sola asignatura, escaneos limpios de hoja oficial (mejor calidad que fotos de celular). Cuatro de las seis corridas se interrumpieron por límite de uso y se reanudaron; las guías recibieron ajustes menores entre medio.

Para repetir la medición: `python validacion/medir.py AP-`.

## Ronda 3 de Fable en CHECK-MAT (tareas que Fable no había visto)

Seis tareas, 16 pruebas, con las guías posteriores a la ronda de Opus (tabla de niveles aplicada al pie de la letra, examinador escéptico, puntaje alternativo).

| | Resultado |
|---|---|
| Puntaje igual al del experto | 15 de 16 |
| Errores no marcados para revisión | 0 |
| Pruebas marcadas para revisión | 9 de 16 |

- El único error (2 en vez de 1) estaba marcado con el puntaje del experto como alternativo. Es la misma prueba que falló Opus. De ahí salió la regla de qué puntaje queda asignado según el tipo de duda.
- Las dos pruebas que Opus falló por dar un nivel intermedio, Fable las acertó aplicando la tabla textualmente.
- La cola sigue alta (56%) en este material: la rúbrica es de un solo criterio que salta de 2 a 0, las fotos tienen unos 700 px de ancho y cada caso de borde admite otra lectura. En AP, con pauta punto por punto, la cola fue de 9%.

## Ronda con Opus 5.5 (esfuerzo medio)

Cuatro agentes en Opus 5.5 corrigieron 24 pruebas en 8 tareas con las guías posteriores a la ronda 2.

| | Tareas nuevas (16 pruebas) | Tareas ya usadas (8 pruebas) |
|---|---|---|
| Puntaje igual al del experto | 13 de 16 | 8 de 8 |
| Errores no marcados para revisión | 0 | 0 |
| Pruebas marcadas para revisión | 8 de 16 | 2 de 8 |

- Los 3 errores fueron por indulgencia (un nivel intermedio que la tabla del experto no contemplaba) y los 3 estaban marcados. De ahí salió la regla L-008: aplicar la tabla de niveles al pie de la letra.
- El resultado de las tareas ya usadas no es comparable con Fable: el archivo de lecciones describía en ese momento uno de los casos que Fable había fallado. Después se reescribieron las lecciones para que no describan casos concretos.
- Con estas muestras, Opus y Fable rinden de forma parecida; son muy pocas pruebas para ordenarlos.

## Otras corridas

- **Álgebra lineal manuscrita (MIT 18.06, examen 1, 5 páginas, en inglés), contra la solución oficial.** No tiene nota humana, así que no mide exactitud. El corrector asignó 79/100, las dos pasadas coincidieron en los 24 criterios y marcó 3 para revisión. Se comprobó a mano una lectura: en el problema 3(b) el alumno escribe el vector del núcleo `(-2, 0, 1, 1)` sin el signo menos de la tercera componente; el corrector lo leyó así, descontó en ese criterio y aplicó arrastre en el inciso siguiente. En esta corrida la primera pasada no fue independiente de la segunda (se corrigió después en las guías).
- **Pauta real de la USM (MAT210, Certamen 1, 2025).** Solo estructuración de pauta. El corrector detectó que la pauta suma 110 puntos y no 100, encontró 3 erratas en la solución oficial (verificadas con cálculo simbólico) y propuso un desglose de los incisos de 10 puntos. De ahí salieron la opción `base` (tope de 100), las sumas por inciso y la confirmación obligatoria de la pauta.
- **Scripts.** `python scripts/test_corregir.py`: 52 comprobaciones de sumas, escalas, validaciones, comparación de pasadas, exportación y registro de aprendizajes.

## Límites de esta validación

- **Muestra chica:** 24 pruebas con nota de experto. Sirve para detectar fallas del procedimiento, no para afirmar una tasa de acierto.
- **No es el caso de uso exacto:** no existe material público de pruebas universitarias manuscritas en español con nota humana. Lo validado con nota real es matemática escolar rusa con rúbrica de 0 a 2; el álgebra lineal universitaria se probó sin nota de referencia.
- **Cola de revisión alta en la ronda 2** (8 de 12). Parte se debe a la baja resolución de esas fotos y a que la rúbrica salta de 2 a 0 sin intermedio; después de la ronda se agregó una excepción para no marcar apoyos gráficos correctos. Con fotos buenas y pautas con puntaje por paso debería bajar, pero eso no está medido.
- **Solo se probó con Claude.** Codex no estaba instalado en esta máquina: `AGENTS.md` sigue su formato documentado, pero la lectura de imágenes por ruta y los subagentes en Codex no se verificaron.
- **Las guías cambiaron después de la ronda 2** (regla L-007, comparación de marcas, excepción de apoyos gráficos). Esos últimos ajustes no tienen una tercera ronda que los mida.

La validación que importa es la primera evaluación real: usa la calibración con dos o tres pruebas corregidas por ti y revisa `aprendizajes/metricas.md` al cerrar.

## Contenido

| Ruta | Qué es |
|---|---|
| `checkmat/` | Manuscritos y pautas de las tareas CHECK-MAT |
| `ap/` | Muestras AP Cálculo BC 2025: pauta oficial y hojas de cada alumno |
| `medir.py` | Compara las corridas con los puntajes oficiales, criterio por criterio |
| `_verdad/` | Puntajes de los expertos |
| `corridas/` | Evaluaciones completas tal como las dejó cada agente (pauta, transcripciones, dos pasadas, resultados) |
| `descargas/` | Pautas descargadas (USM MAT210, U. de Chile MA1102 y MA1002), examen MIT y su solución, criterios oficiales EGE |
| `metricas_validacion.md`, `registro_validacion.jsonl` | Métricas y registro de las dos rondas |

Fuentes: CHECK-MAT (https://huggingface.co/datasets/Karifannaa/EGE_Math_Solutions_Assessment_Benchmark), MIT 18.06 manuscrito (https://github.com/urex101/mit-18.06-linear-algebra), pautas USM (https://pmontero.mat.utfsm.cl/pdf_mat210/) y U. de Chile (https://plancomun.dim.uchile.cl). Material de terceros, descargado solo para pruebas locales.
