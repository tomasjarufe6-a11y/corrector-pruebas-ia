# Lecciones aprendidas

Se lee al inicio de cada sesión de corrección. Contiene lo que el sistema aprendió de las correcciones del profesor y de las validaciones. Prevalece sobre los valores por defecto de `guidelines/`. Cómo agregar y mantener lecciones: `guidelines/mejora-continua.md`.

Formato:

```
### L-NNN · <alcance: general | asignatura | profesor> · <fecha> · origen: <evaluación o validación>
**Regla:** qué hacer.
**Porqué:** qué error evita.
```

## Preferencias del profesor

(Vacío. Aquí van escala habitual, política de arrastre, tono de comentarios y formato de entrega cuando el profesor los indique.)

## Lectura

### L-002 · general · 2026-12-18 · origen: validación CHECK-MAT ronda 1
**Regla:** Revisar cada elemento de los apoyos gráficos de una justificación (recta de signos: signo de cada intervalo y de cada punto; circunferencia: arco y puntos marcados). Si un signo o marca es incorrecto, el respaldo falla aunque la respuesta final sea correcta.
**Porqué:** En la validación, un apoyo gráfico con un elemento incorrecto bastó para que el experto negara el puntaje aunque la respuesta final fuera correcta.

## Criterio y puntaje

### L-001 · general · 2026-12-18 · origen: validación CHECK-MAT ronda 1
**Regla:** Cuando la respuesta final coincide con la pauta, verificar cada línea del desarrollo recalculando desde la línea anterior del alumno. Un paso mal hecho que "se arregla" en la línea siguiente es un error, no un desliz: aplicar la pauta y marcar `revisar`.
**Porqué:** En la validación, la mayoría de los errores de puntaje fueron por indulgencia ante una respuesta final correcta con un paso intermedio mal hecho.

### L-007 · general · 2026-12-18 · origen: validación CHECK-MAT ronda 2
**Regla:** Si las dos pasadas discrepan, la foto no lo zanja y la respuesta final es correcta, queda el puntaje más bajo, marcado para revisar con el alternativo indicado.
**Porqué:** En la validación, cuando las pasadas discreparon en un caso así, el experto coincidió con la pasada estricta.

### L-008 · general · 2026-12-18 · origen: validación con Opus 5.5
**Regla:** En una tabla de niveles, aplicar el texto literal: corresponde el nivel más alto cuyas condiciones se cumplen tal como están escritas. No existe "un nivel menos" por defecto; si no calza con ningún nivel intermedio, es 0.
**Porqué:** En la validación, todos los desacuerdos con los expertos fueron por otorgar un nivel intermedio a respuestas correctas con fundamento defectuoso que la tabla no contemplaba.

### L-010 · general · 2026-12-18 · origen: validación AP Cálculo BC
**Regla:** Un criterio de "respuesta con respaldo" o "respuesta justificada" no se gana con el valor correcto si la hoja no muestra el trabajo que lo sostiene. Si el criterio de justificación asociado vale 0, marcar el de respuesta para revisión, salvo que la pauta diga expresamente que la respuesta se gana igual.
**Porqué:** En la validación, los dos únicos errores sin marcar sobre 162 criterios fueron de este tipo: valor correcto aceptado sin el respaldo que la pauta exigía, y una expresión parecida a la pedida que no era ninguna de las aceptadas.

### L-003 · general · 2026-12-18 · origen: validación CHECK-MAT ronda 1
**Regla:** Si un caso se describiría como "discutible", "de borde" o "un corrector estricto pondría otra cosa", se marca `revisar`. Sin excepción.
**Porqué:** En la validación, varios errores de puntaje eran casos en que el corrector había notado la duda y no la marcó por no alargar la cola.

## Pauta

### L-005 · USM · 2026-12-18 · origen: validación pauta MAT210 C1 2025
**Regla:** Sumar los puntajes de la pauta antes de nada. Si el total no es 100 (hay certámenes USM de 110), preguntar al profesor si la nota tiene tope en 100 o es proporcional, y fijar `base` en `config.json`.
**Porqué:** Con la convención equivocada todas las notas se desplazan cerca de un 9%.

### L-006 · general · 2026-12-18 · origen: validación pauta MAT210 C1 2025
**Regla:** Resolver cada pregunta antes de usar la solución de la pauta y verificar los resultados con cálculo. Informar las erratas al profesor.
**Porqué:** En una pauta real se encontraron 3 erratas (un factor mal escrito en un determinante de Vandermonde, "máximo" por "mínimo", un índice).

## Procedimiento

### L-009 · general · 2026-12-18 · origen: validación con Opus 5.5
**Regla:** Una decisión de criterio tomada al corregir a un alumno se escribe en `decisiones.md` solo después de comparar la segunda pasada de ese alumno.
**Porqué:** El segundo corrector lee `decisiones.md`; si la decisión ya está ahí, su acuerdo deja de ser una verificación independiente.

### L-004 · general · 2026-12-18 · origen: validación ronda 1
**Regla:** Cerrar la primera pasada (`calcular`) antes de leer cualquier resultado de la segunda. El segundo corrector responde solo "listo".
**Porqué:** Al lanzar ambas en paralelo, los puntajes de la segunda pasada llegaron antes de hacer la primera y el acuerdo entre pasadas dejó de ser evidencia.

## Retiradas

(Lecciones que dejaron de valer, con fecha y motivo.)
