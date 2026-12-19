# Verificación

Ninguna prueba se da por corregida con una sola pasada. El objetivo no es promediar opiniones sino **detectar dónde puede haber un error** y resolverlo mirando la foto, o dejarlo a la vista del profesor.

## Segunda pasada independiente

**Orden obligatorio.** La independencia vale en los dos sentidos: ninguna pasada puede conocer el puntaje de la otra.

1. Termina tu primera pasada y deja `correccion.json` validado con `calcular`.
2. Recién entonces lanza al segundo corrector, o lánzalo antes pero **no leas su informe ni su archivo** hasta haber cerrado la tuya. El segundo corrector devuelve solo "listo"; los puntajes se comparan con `comparar`.
3. Si por cualquier motivo viste la segunda pasada antes de terminar la primera, dilo en el informe: ese acuerdo no cuenta como verificación y los puntajes parciales o cero de ese alumno se marcan `revisar`.

**Papel de la segunda pasada: examinador escéptico.** La segunda pasada no repite la primera: para cada criterio busca el argumento más fuerte para **no** otorgar el punto y solo lo otorga si puede citar la línea de la hoja que lo establece. Así las dos pasadas fallan de maneras distintas y su desacuerdo es más informativo. Su severidad no decide sola: decide la comparación.

**Las decisiones nuevas se anotan después.** Si al corregir a un alumno tomas una decisión de criterio nueva, guárdala aparte y escríbela en `decisiones.md` solo cuando la segunda pasada de **ese** alumno ya esté comparada. El segundo corrector lee `decisiones.md`: si la decisión ya está ahí, deja de ser independiente en ese caso. Los supuestos generales hechos al armar la pauta (escala, arrastre, interpretación de un término) sí se anotan al inicio: no hablan de ningún alumno.

**Con subagentes (preferido).** Lanza al segundo corrector (`guidelines/roles/segundo-corrector.md`) con las fotos, `pauta.json`, `decisiones.md` y `lecciones.md`. No debe ver `correccion.json` ni `transcripcion.md`. Escribe `correccion_pasada2.json`.

**Sin subagentes.** Haz la segunda pasada tú, con estas condiciones para que no sea una relectura complaciente:

- Recorre las preguntas en orden inverso.
- Parte de los recortes de imagen, no de tu transcripción.
- Escribe los puntajes en `correccion_pasada2.json` sin abrir `correccion.json`.

**Con otro modelo.** Si el profesor dispone de dos agentes (por ejemplo, Claude Code y Codex), la segunda pasada hecha por el otro modelo es la verificación más fuerte: el desacuerdo entre modelos distintos es la mejor señal de error conocida.

## Resolver discrepancias

`python scripts/corregir.py comparar <eval> <alumno>` lista los criterios donde las pasadas difieren. Para cada uno:

1. Abre el recorte de la zona exacta y lee de nuevo.
2. Identifica la causa: **lectura** (leyeron símbolos distintos), **criterio** (interpretaron distinto la pauta) o **matemática** (una pasada verificó mal un cálculo).
3. Resuelve:
   - Matemática: rehaz el cálculo con Python. Es objetivo, se resuelve sin marcar.
   - Lectura: si el recorte lo aclara sin duda, corrige. Si no, deja el puntaje de la lectura más probable según el trazo, confianza `baja`, `revisar: true`.
   - **Si la foto no zanja y la respuesta final del alumno es correcta, queda el puntaje más bajo de las dos pasadas**, marcado, con el alternativo en `motivo_revision`. El sesgo conocido de este sistema es la indulgencia ante respuestas finales correctas; en la validación, la única discrepancia de este tipo la acertó la pasada estricta.
   - Criterio: busca en `decisiones.md`. Si hay regla, aplícala. Si no, decide, **anota la decisión nueva** y marca `revisar` solo en este primer caso.
4. Deja el resultado final en `correccion.json` y menciona en `motivo_revision` que hubo discrepancia y cuál.

Cuando las dos pasadas coinciden en un puntaje parcial o cero, revisa igual que la justificación describa el mismo error. Coincidir en el número por razones distintas es una discrepancia.

`comparar` avisa también cuando solo una pasada marcó un criterio para revisar. Mira esa duda en la foto: si es real, la marca se conserva aunque los puntajes coincidan.

## Qué se marca para revisión

Marca `revisar: true` con `motivo_revision` concreto cuando:

- Una lectura dudosa cambia el puntaje.
- Las pasadas discrepan y la foto no lo zanja.
- El método es alternativo y la correspondencia con los criterios no es evidente.
- El criterio es `grafico` y no obtuvo el máximo, o es una demostración larga con puntaje parcial.
- Hay trabajo tachado sin reemplazo, dos respuestas, o resultado correcto sin respaldo.
- Faltan páginas o la foto es deficiente en esa zona.
- Al resolver un caso tomaste una decisión de criterio nueva (no cuentan los supuestos generales hechos al armar la pauta). Se marca solo el primer alumno al que se aplica.
- No hubo arrastre por una de las excepciones.
- Hay un paso incorrecto en el desarrollo que no cambia el resultado final (errores que se compensan, signo mal copiado que luego reaparece bien).
- Otorgaste el máximo en un criterio que exige justificación y el respaldo es escaso o está solo en un dibujo. Excepción: si el apoyo gráfico es el mismo método que usa la solución de la pauta (recta de signos, circunferencia) y verificaste que cada elemento del dibujo es correcto, no se marca.
- **Prueba del informe:** si al describir el caso usarías palabras como "discutible", "de borde", "un corrector estricto pondría otra cosa" o "lo traté como desliz", el caso se marca. No hay excepción.

Una duda de lectura que el recorte ampliado resuelve sin ambigüedad no se marca. Si la lectura alternativa cambiaría el puntaje y solo "parece" más probable, se marca.

**Dudas que se repiten.** Si la misma duda de criterio aparece en tres o más alumnos del lote (por ejemplo, "¿este tipo de error es de cálculo o de método?"), no la dejes como marca en cada uno: junta los casos, pregúntale al profesor una vez con un ejemplo, anota la decisión y aplícala a todos. Es la única pregunta que justifica interrumpir un lote.

**Proporción de marcas.** `exportar` informa cuántos criterios quedaron marcados. Si supera el 40% de las pruebas, casi siempre hay una duda repetida sin resolver (regla anterior) o fotos deficientes; dilo al entregar el lote en vez de presentar una cola enorme.

**Puntaje alternativo.** Toda marca lleva `puntaje_alternativo`: el otro puntaje razonable. `exportar` ordena la cola por los puntos en juego para que el profesor mire primero lo que más pesa.

**Muestra de auditoría.** `exportar` agrega a `revision.md` una muestra al azar de criterios no marcados. Es la forma de medir lo que el sistema deja pasar sin avisar; no la quites ni la elijas a mano.

Cada marca debe decir qué mirar y por qué en una línea. La regla contra el exceso es no marcar lo que está claro; nunca es motivo para callar una duda real. En la validación de este sistema, todos los errores de puntaje fueron casos que el corrector había notado y decidió no marcar.

## Asimetría

Los estudios muestran que un modelo acierta más cuando dice "correcto" que cuando dice "incorrecto": muchos descuentos falsos vienen de leer mal. Por eso:

- Antes de confirmar cualquier 0 o parcial en un criterio con respuesta escrita, vuelve al recorte una vez más.
- La asimetría inversa también existe y en la validación fue la dominante: cuando la respuesta final es correcta, el corrector tiende a regalar el desarrollo. Antes de confirmar un máximo en una respuesta con desarrollo largo, aplica la verificación línea por línea de `puntaje.md`.
- Si el puntaje final queda a 3 puntos o menos del umbral de aprobación, repasa todos los descuentos de la prueba antes de cerrarla.
- En pruebas con puntaje muy bajo pero con mucho desarrollo escrito, sospecha de la lectura antes que del alumno.

## Lista de cierre por alumno

- [ ] `calcular` pasa sin errores.
- [ ] `comparar` se ejecutó después de la última edición de ambas pasadas (no cambies `estado` a `verificada` sin haberlo corrido).
- [ ] Hay segunda pasada y `comparar` no deja discrepancias sin resolver.
- [ ] Todo criterio con menos del máximo tiene justificación que cita la hoja.
- [ ] Las dudas de lectura de la transcripción que afectan puntaje están resueltas o marcadas.
- [ ] Las decisiones nuevas están en `decisiones.md`.
- [ ] `estado` es `verificada`.

## Verificación del lote

Ver `flujo.md`, paso 5: `consistencia`, deriva y `exportar`.
