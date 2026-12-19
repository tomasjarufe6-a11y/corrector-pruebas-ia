# Clasificar las fotos por alumno

El profesor saca fotos de todas las pruebas y las deja juntas, sin ordenar. Antes de corregir hay que saber de quién es cada foto y qué página es. Este paso va **antes** de cualquier corrección y termina con una tabla que el profesor confirma.

## Dónde llegan las fotos

Todas juntas en `evaluaciones/<eval>/fotos_recibidas/` (pueden venir en subcarpetas o como PDF escaneado; el script los abre). Esa carpeta no se toca nunca: se copia desde ella.

## Procedimiento

1. Pregunta, si no lo sabes, **cuántas páginas tiene cada prueba** y cómo se identifican los alumnos (nombre, RUT, rol, número de lista).
2. `python scripts/clasificar.py preparar <eval> --paginas N`. Numera cada foto (001, 002, ...) y genera:
   - `clasificacion/cabeceras/NNN.jpg`: el cuarto superior de la hoja, ampliado. Ahí suelen estar el nombre y el número de página.
   - `clasificacion/mini/NNN.jpg`: la hoja completa en tamaño reducido.
   - `clasificacion/clasificacion.json`: una entrada por foto, para llenar.
3. **Mira cada foto.** Primero la cabecera; si no trae nombre o página, la hoja completa. Para cada una anota en `clasificacion.json`:
   - `alumno`: el nombre tal como está escrito en la hoja ("Juan Pérez Soto"), siempre igual en todas sus fotos. No lo reordenes ni lo abrevies, salvo que el profesor pida otro formato (por ejemplo, el RUT). Si la hoja no es de una prueba (una foto movida, la mesa, la pauta), `"DESCARTAR"` con el motivo en `nota`, `pagina` en `null` y `confianza` `alta`.
   - `pagina`: número de página dentro de la prueba, desde 1.
   - `confianza`: `alta` si el nombre y la página se leen en la hoja; `media` si los dedujiste con buen respaldo; `baja` si es una suposición. Con `media` o `baja`, explica en `nota` de dónde lo sacaste.
4. `python scripts/clasificar.py revisar <eval>`: valida y muestra la tabla alumno, páginas, observaciones. Corrige lo que marque.
5. **Muestra la tabla al profesor** y espera su confirmación. Señala primero los problemas: alumnos con páginas de menos o de más, fotos con duda, fotos descartadas.
6. Con su visto bueno: `python scripts/clasificar.py aplicar <eval>`. Crea `entregas/<alumno>/` con las fotos en orden (`originales/`) y las páginas listas para leer (`fotos/pag01.jpg`, ...).

## Cómo identificar una hoja sin nombre

Lo normal es que solo la primera página lleve el nombre. Para las demás, usa en este orden:

1. **Lo escrito en la hoja**: nombre, RUT, rol, iniciales, número de hoja ("2/4"), número de pregunta.
2. **El orden de las fotos.** Quien fotografía suele ir alumno por alumno y página por página: una hoja sin nombre que viene justo después de la página 1 de un alumno y antes de la página 1 del siguiente es, casi siempre, de ese alumno. Es el indicio más útil, pero no es prueba.
3. **La letra y el lápiz**: compara con la página que sí tiene nombre (forma de los números, de la `x`, color y grosor del trazo).
4. **La continuidad del contenido**: un desarrollo que sigue de la página anterior, la misma notación, el mismo error arrastrado.
5. **Lo impreso**: si las páginas del enunciado son distintas entre sí (pregunta 1 en la página 1, pregunta 3 en la 3), eso da el número de página aunque no esté escrito.

Para comparar letra, la cabecera no basta: mira la hoja completa y amplía una zona con `python scripts/zoom.py <foto> x0 y0 x1 y1 -o <salida>`. Los códigos impresos al pie o al borde de la hoja también sirven si difieren entre alumnos.

**Cuando el orden no ayuda** (las primeras páginas de dos alumnos vienen seguidas, o las fotos llegaron desordenadas), manda la letra, la confianza nunca pasa de `media` y esas hojas van primero entre las dudas que le muestras al profesor. Con dos alumnos de nombre parecido, compara las dos hojas dudosas contra las dos primeras páginas, no una sola.

Si después de esto no puedes asignar una hoja con al menos confianza `media`, ponla con tu mejor hipótesis, confianza `baja` y la `nota`; aparecerá en la tabla para que el profesor la resuelva. **Nunca asignes una hoja dudosa con confianza alta**: una página en la carpeta equivocada cambia la nota de dos alumnos.

## Qué revisar antes de mostrar la tabla

- Cada alumno tiene exactamente las páginas esperadas. Si a uno le falta una y a otro le sobra, lo más probable es un cruce: mira esas hojas otra vez.
- Ningún nombre aparece escrito de dos formas ("Juan Pérez" y "Pérez Juan"): unifícalos.
- Dos alumnos con el mismo nombre o apellido: distínguelos con el segundo apellido o el RUT.
- Fotos repetidas de la misma página: quédate con la más nítida y marca la otra `DESCARTAR` con la nota "repetida de NNN".
- Fotos giradas, cortadas o borrosas: se clasifican igual; empieza la `nota` con "PEDIR OTRA FOTO:" y el motivo.
- Notas cortas: una línea con el indicio decisivo ("sin nombre; va entre sus págs. 1 y 3; misma letra").

## Lotes grandes

Con muchas fotos, clasifica por tramos de 20 a 30 en orden (si hay subagentes, un tramo por subagente, dándole también la última hoja del tramo anterior para la continuidad) y junta los resultados en `clasificacion.json`. Después corre `revisar` sobre el total: los cruces entre tramos aparecen como páginas que faltan y sobran.

## Privacidad

Los nombres se usan solo para ordenar las carpetas y la planilla de notas. Al corregir no se considera quién es el alumno.
