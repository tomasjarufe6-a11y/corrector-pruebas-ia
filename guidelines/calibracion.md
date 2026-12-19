# Calibración

Opcional. Sirve para alinear al modelo con el criterio de **este** profesor en **esta** prueba antes de corregir el lote. Se ofrece una vez, después de confirmar la pauta:

> ¿Quieres calibrar antes de empezar? Opciones: (A) me pasas 2 o 3 pruebas ya corregidas por ti, (B) corrijo las 3 primeras y tú revisas mis descuentos, (C) partimos de inmediato y dejo las dudas en la cola de revisión.

Si responde C o no responde, se sigue con los valores por defecto. `config.json` queda con `"calibrada": false`.

## Modo A: pruebas ya corregidas por el profesor

1. Pide 2 a 5 pruebas con su puntaje por pregunta (idealmente una alta, una media y una baja).
2. Corrígelas con el flujo normal **sin mirar el puntaje del profesor**.
3. Compara por pregunta y por criterio. Presenta solo las diferencias: `P2.3: yo 0, tú 3. Yo leí ... / apliqué ...`.
4. Por cada diferencia, determina con el profesor la causa: lectura, criterio o pauta.
5. Convierte cada acuerdo en una entrada de `decisiones.md` (o en un nivel nuevo de `pauta.json`).
6. Registra los cambios con `corregir-humano` para que cuenten en las métricas.
7. Si hay un sesgo sistemático (el modelo queda siempre por debajo o por encima), anótalo como decisión: indica qué criterio lo causa, no un ajuste global de puntos.

## Modo B: el modelo corrige y el profesor revisa

1. Corrige las primeras 3 pruebas con el flujo completo.
2. Presenta por alumno una tabla breve con cada criterio que no obtuvo el máximo: evidencia, puntaje y justificación. Más la lista de dudas.
3. El profesor acepta o cambia. Cada cambio se registra con `corregir-humano` y se convierte en decisión.
4. Aplica las decisiones a esas 3 pruebas y continúa con el lote.

## Preguntas de calibración útiles

Además de revisar pruebas, conviene preguntar de una vez (máximo cinco, con propuesta por defecto):

- Arrastre: ¿se otorga puntaje al procedimiento posterior a un error de cálculo?
- ¿Algún método está prohibido o es obligatorio en alguna pregunta?
- Resultado correcto sin desarrollo: ¿cuánto vale?
- En los criterios de mayor puntaje: ¿qué errores valen la mitad y cuáles cero?
- Presentación, notación y unidades: ¿descuentan?
- Respuesta final correcta con un paso intermedio mal hecho que no la afecta: ¿puntaje completo, parcial o lo que diga la tabla al pie de la letra?
- Valor exacto o decimal: ¿cuántos decimales se aceptan? ¿se exige simplificar?
- "A partir de lo anterior": ¿se acepta otro método?
- Indicaciones del enunciado: ¿son obligatorias?

## Al terminar

- `config.json`: `"calibrada": true`.
- Resume en tres o cuatro líneas las decisiones tomadas.
- Desde aquí rige la regla de autonomía: no más preguntas caso a caso.

## Calibración continua

Aunque no haya calibración formal, cada corrección del profesor durante la revisión cumple el mismo papel (ver `mejora-continua.md`). Las lecciones de una evaluación sirven de punto de partida para la siguiente del mismo profesor y asignatura.
