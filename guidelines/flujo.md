# Flujo de corrección

Procedimiento completo, en orden. Cada paso deja un archivo en disco: si la sesión se corta, `python scripts/corregir.py estado <eval>` muestra dónde retomar.

## 0. Inicio de sesión

1. Lee `aprendizajes/lecciones.md`.
2. Si el profesor nombra una evaluación existente, corre `estado <eval>` y lee su `decisiones.md` y `pauta.json`.
3. Si es nueva, sigue con el paso 1.

## 1. Crear la evaluación

```
python scripts/corregir.py nueva <nombre> --asignatura "<asignatura>"
```

Nombre sin espacios, por ejemplo `MAT022-C1-2027`. El comando imprime las dos carpetas donde el profesor deja sus archivos; díselas con la ruta completa:

- la pauta en `evaluaciones/<eval>/pauta_original/`;
- todas las fotos de las pruebas, juntas, en `evaluaciones/<eval>/fotos_recibidas/`.

**Escala.** Por defecto es la de la USM: nota de 0 a 100 igual al porcentaje de puntaje, aprobación 55. Si el profesor pide otra, pásala al crear o edita `config.json`:

| Pedido del profesor | Opciones |
|---|---|
| 0 a 100 directa (USM) | (por defecto) |
| 1,0 a 7,0 con 60% de exigencia | `--escala exigencia --exigencia 0.6` |
| Otra exigencia, por ejemplo 50% | `--escala exigencia --exigencia 0.5` |
| Otra escala, por ejemplo 1 a 10 aprobando con 6 al 70% | `--escala exigencia --nota-min 1 --nota-max 10 --nota-aprobacion 6 --exigencia 0.7` |
| Directa con otro máximo, por ejemplo 0 a 20 | `--nota-max 20` (la aprobación queda en el 55%; cámbiala con `--nota-aprobacion`) |
| Con decimales | `--decimales 1` (por defecto: 0 en directa, 1 en exigencia) |
| La prueba suma más que la escala (110 puntos, tope 100) | `--base 100` (ver `pauta.md`) |

"Exigencia" es la fracción del puntaje que da la nota de aprobación. Si el profesor cambia la escala a mitad de camino, edita `config.json` y vuelve a correr `calcular`: los puntajes no cambian, solo la nota.

## 2. Pauta

Sigue `guidelines/pauta.md`. Resultado: `pauta.json` válido y **confirmado por el profesor** (`confirmar-pauta`). Es la única confirmación obligatoria de todo el flujo: una pauta mal estructurada contamina todas las pruebas.

## 2b. Clasificar las fotos

Sigue `guidelines/clasificacion.md`. Resultado: una carpeta por alumno en `entregas/` con sus páginas en orden, a partir de una tabla **confirmada por el profesor**. Es la segunda confirmación obligatoria: una página en la carpeta equivocada cambia la nota de dos alumnos. Si el profesor entrega las fotos ya separadas en una carpeta por alumno, este paso se reduce a copiarlas con `preparar_imagenes.py`.

## 3. Calibración (opcional)

Ofrécela una vez, en una línea, después de confirmar la pauta. Sigue `guidelines/calibracion.md`. Si el profesor no quiere, continúa: las dudas irán a la cola de revisión.

## 4. Corregir a un alumno

Para cada alumno:

1. **Carpeta.** Si se clasificó con `clasificar.py aplicar`, la carpeta y las fotos ya existen; `nuevo-alumno <eval> <alumno>` crea el `correccion.json` si falta (requiere pauta confirmada). Con `"anonimo": true` en `config.json` (valor por defecto) usa identificadores neutros (`A01`, `A02`, o el rol) y no leas ni comentes el nombre: evita sesgos. Si las carpetas ya vienen con un código, úsalo tal cual. Si vienen con nombres, usa el nombre de carpeta como identificador (el profesor necesita encontrarlos) pero no lo consideres al corregir.
2. **Fotos** (solo si no se usó `clasificar.py aplicar`). `python scripts/preparar_imagenes.py <origen> <.../fotos> --recortes 3`. Deja `pagNN.jpg` (página completa) y `pagNN_rK.jpg` (franjas, ampliadas si la foto es chica). Los originales no se tocan.
3. **Control de calidad** (antes de leer nada): páginas completas, derechas y enfocadas; están todas las preguntas; ninguna página pertenece a otro alumno. Si la numeración impresa salta (2, 6, 8) pero están todas las preguntas, son reversos en blanco: sigue y anótalo. Si falta una pregunta, pregunta por la página. Si una foto está cortada, borrosa o falta una página, pide otra foto en vez de corregir a medias. Si el profesor no puede conseguirla, corrige lo legible y marca `revisar` en los criterios afectados. Si el script avisa baja resolución pero los recortes ampliados se leen bien, sigue y anótalo en `decisiones.md`; si no se leen, es el caso anterior.
4. **Transcripción literal** en `transcripcion.md`, según `guidelines/lectura.md`. Con subagentes, encárgala al transcriptor (no ve la pauta).
5. **Primera pasada.** Lee `transcripcion.md` (en especial sus dudas de lectura) y las fotos. Para cada criterio de la pauta, en orden: ubica en la foto el trabajo que le corresponde, verifica la matemática del alumno **línea por línea**, asigna puntaje según `guidelines/puntaje.md` y llena `correccion.json` (formato en `guidelines/salida.md`). La foto manda sobre la transcripción: antes de descontar por un símbolo concreto, míralo de nuevo en el recorte.
6. `calcular <eval> <alumno>`: valida y suma. Corrige lo que el script reclame.
7. **Segunda pasada independiente** según `guidelines/verificacion.md`, luego `comparar <eval> <alumno>` y resolución de discrepancias. No leas nada de la segunda pasada antes de haber cerrado el paso 6.
8. **Marcas.** Agrega a cada criterio con descuento o duda sus `marcas` (ubicación del error en la página, comprobada con `zoom.py`; ver `guidelines/salida.md`).
9. Cambia `estado` a `verificada` y corre `calcular` otra vez. No debe quedar ningún aviso de marcas faltantes.
10. **Informa en el chat** según `guidelines/salida.md`: puntaje, descuentos y dudas. Breve.

En un lote, la transcripción (paso 4) de varios alumnos puede ir en paralelo con subagentes, y también las segundas pasadas (paso 7), siempre que no abras sus resultados hasta cerrar tu primera pasada de ese alumno.

**Idioma.** La transcripción va en el idioma de la hoja. Todo lo demás (evidencias, justificaciones, notas, comentarios, informes) va en español y con la matemática en LaTeX, según `guidelines/salida.md`, salvo que el profesor pida otro idioma.

**Archivos de trabajo.** Los scripts auxiliares y archivos temporales que escribas van en `evaluaciones/<eval>/_trabajo/`, con el nombre del alumno en el archivo. Nunca en una carpeta temporal compartida con nombres genéricos: si hay varios agentes corrigiendo a la vez, se pisan entre sí y uno termina escribiendo sobre la evaluación de otro.

**Materia sin guía propia.** Si no hay archivo en `guidelines/materias/` para la asignatura, usa el más cercano y las reglas generales.

## 5. Cierre de lote

1. `consistencia <eval>`: para cada criterio, compara las justificaciones de quienes recibieron puntaje parcial o cero. Si dos alumnos con el mismo error tienen puntajes distintos, corrige al que se aparta de `decisiones.md` y vuelve a calcular.
2. Revisa deriva: vuelve a mirar las dos primeras pruebas corregidas con los criterios ya asentados.
3. `exportar <eval>` y `python scripts/anotar.py <eval>`: generan `resultados/notas.csv`, `detalle.csv`, `informes/<alumno>.md`, `revision.md` y las páginas anotadas en `corregidas/`.
4. Entrega al profesor el resumen: tabla de notas, promedio y la cola de revisión ordenada por impacto en puntaje. Indícale que puede revisar todo con `python scripts/revisor.py`.

## 6. Revisión del profesor y aprendizaje

Sigue `guidelines/mejora-continua.md`: cada cambio se registra, se propaga a los demás alumnos y se convierte en lección si es generalizable. Al cerrar: `aprobar <eval> --todos`, `metricas` y la entrada de `aprendizajes/historial.md`.

## Cuándo detenerse a preguntar

Solo en estos casos:

- No hay pauta, o le faltan puntajes.
- La pauta se contradice o su solución tiene un error matemático (ver `guidelines/pauta.md`).
- Faltan páginas o las fotos no se pueden leer.
- El profesor pide algo que contradice una decisión registrada: confirma cuál vale y actualiza el registro.

Todo lo demás se decide con las reglas y, si queda duda, va a la cola de revisión sin frenar el trabajo.
