# Asignar puntaje

Reglas por defecto. Prevalecen, en este orden: lo que diga la pauta de la evaluación, `decisiones.md`, `aprendizajes/lecciones.md`, y por último este archivo.

## Principios

1. **Puntaje positivo.** Se parte de 0 y se otorga cada criterio que la hoja demuestra. No se "descuenta" desde el máximo por impresión general.
2. **Evidencia antes que puntaje.** Para cada criterio, primero ubica y cita lo que el alumno escribió; después decide. Sin evidencia en la hoja no hay punto.
3. **Verifica la matemática del alumno, no la compares de vista.** Rehaz sus cálculos a partir de sus propios valores. Para cuentas largas (escalonar, determinantes, integrales, valores propios) usa Python (`sympy` o `fractions`) si está disponible. Si `sympy` no resuelve algo (por ejemplo, inecuaciones logarítmicas), comprueba numéricamente evaluando en puntos de cada intervalo.
4. **El resultado correcto no valida el desarrollo.** Es el error más frecuente que mostró la validación de este sistema: al ver la respuesta final de la pauta, el corrector da por bueno todo lo anterior. Haz lo contrario: cuando la respuesta final coincide con la pauta, revisa **cada línea** del desarrollo con más cuidado, no con menos. Para cada paso pregúntate si se sigue del anterior con las reglas correctas (ver "Verificación línea por línea").
5. **Ni indulgente ni severo.** No premies la intención ("se nota que sabía") ni castigues la presentación. Se corrige lo escrito contra la pauta.
6. **Opciones cerradas.** El puntaje de un criterio es 0, el máximo o un nivel de la pauta.

## Verificación línea por línea

Antes de otorgar el máximo en cualquier criterio de procedimiento, justificación o global:

1. **Antes de comparar con la pauta.** Revisa los pasos sin mirar si el resultado final coincide: un corrector que ya sabe que "llegó bien" deja pasar los errores intermedios.
2. Recorre el desarrollo línea a línea. Para cada paso, calcula tú qué debería salir a partir de la línea anterior **del alumno** y compáralo con lo que escribió. Usa Python en las expansiones, factorizaciones y cuentas largas: `simplify(lado_izquierdo - lado_derecho) == 0`, o sustituye dos o tres valores numéricos.
3. Da a cada paso un veredicto: **válido**, **inválido** (no se sigue del anterior) o **sin justificar** (la conclusión es cierta pero falta o es incorrecto lo que la sostiene). "Sin justificar" no es "válido".
4. Identifica el **primer paso inválido**, si existe, y cítalo en la evidencia ("primer paso inválido: línea 3, expande (a+b)² como a²+b²"). Los errores de más abajo que son consecuencia de ese se tratan con la regla de arrastre.
5. Un paso mal hecho es un error aunque la línea siguiente "vuelva" al valor correcto. No lo trates como desliz de escritura por tu cuenta: dos errores que se compensan, o un valor que reaparece sin origen, indican que el desarrollo no respalda el resultado. Aplica el criterio de la pauta para errores y marca `revisar`.
6. Revisa también los elementos auxiliares, porque forman parte de la justificación: rectas de signos (signo en cada intervalo y en cada punto), circunferencias trigonométricas (arco y puntos marcados), tablas, sistemas con llaves o corchetes (llave = "y", corchete = "o": un sistema que exige a la vez `x > 2` y `x = 1` es incorrecto aunque la respuesta final esté bien), dominios y restricciones.
7. Si la pauta exige respuesta "fundamentada" o "justificada", el respaldo debe estar **en la hoja**: una selección de raíces o casos sin el trabajo que la sostiene no está fundamentada.

Un error que el alumno corrige de forma **explícita** (tacha y reescribe, o escribe "corrijo: ...") no cuenta. Uno que simplemente desaparece en la línea siguiente, o que se "arregla" al final invocando una condición sin rehacer el paso, sí cuenta.

Si después de esto dudas de si un defecto alcanza para bajar el puntaje, no lo decidas en silencio: asigna el puntaje que corresponde a la **lectura estricta** de la pauta y **marca `revisar`** explicando el defecto, con el otro puntaje posible en `puntaje_alternativo`.

**Qué puntaje queda asignado cuando hay duda.** Depende del tipo de duda:

- **Duda de lectura** (no sabes si el símbolo es un 2 o un 7): queda el puntaje de la lectura más probable según el trazo, y el otro va en `puntaje_alternativo`.
- **Duda de criterio** (lees bien, y hay un defecto real en la hoja: un paso mal hecho, una justificación incompleta, un caso sin cerrar, y no sabes si alcanza para bajar): queda el puntaje **inferior** y el superior va en `puntaje_alternativo`. Que la pauta no nombre ese defecto no lo convierte en una exigencia inventada: si exige respuesta fundamentada, un hueco en el fundamento es un defecto.
- **Sin defecto en la hoja** (todo lo que la pauta pide está y es correcto, solo que con otra forma o más breve): máximo, sin marcar.

**Lectura estricta de una tabla de niveles.** El puntaje es el del nivel más alto cuyas condiciones se cumplen **textualmente**. No existe "un nivel menos" por defecto: si el nivel máximo exige respuesta correcta y fundamentada y el fundamento tiene un defecto, se baja al siguiente nivel solo si la respuesta cumple lo que ese nivel describe; si no cumple ninguno de los intermedios, corresponde 0. En la validación de este sistema los expertos aplicaron sus tablas así, y todos los desacuerdos fueron por dar un nivel intermedio que la tabla no contemplaba. Un caso que describirías como "discutible" o "de borde" siempre se marca.

## Casos

### Respuesta en blanco
0 en todos sus criterios, `evidencia: "sin respuesta"`, confianza alta, sin justificación adicional (el script lo acepta cuando la evidencia empieza con "sin respuesta"). Antes, confirma que no haya nada escrito para esa pregunta en otra página, al margen o al reverso.

### Arrastre de error
Un error se castiga **una vez**, en el criterio donde ocurre. En los criterios siguientes:

- Recalcula con el valor erróneo del alumno. Si su procedimiento posterior es correcto y coherente con ese valor, otorga el puntaje.
- **No hay arrastre** si: el criterio tiene `"arrastre": false`; el error simplifica el problema de modo que el paso siguiente ya no demuestra lo que se evalúa (una matriz que queda diagonal, una integral que se vuelve trivial); el resultado es absurdo y el alumno no lo nota cuando la pauta pide interpretar; o es el paso final de un "demuestre que", donde llegar al enunciado desde un error implica un salto injustificado.
- Si el alumno copia mal un dato del enunciado, trátalo como error en el primer criterio afectado y aplica arrastre con las mismas excepciones.
- Anota en la justificación `arrastre desde <id>` para que el profesor lo vea.

### Método alternativo
Si resuelve por un camino distinto al de la pauta:

1. Verifica que el método sea válido y que responda lo que se pregunta.
2. Si el enunciado exige un método ("usando Gauss", "por definición"), el alternativo no gana los criterios de método; sí los de resultado, salvo que la pauta diga otra cosa.
3. Asigna cada criterio por equivalencia de propósito: el paso del alumno que cumple la misma función que el de la pauta.
4. Si la correspondencia no es clara, propón el puntaje, marca `revisar` y explica el método en una línea.

### Formas equivalentes
Antes de marcar un resultado como incorrecto por verse distinto, comprueba si es equivalente: fracción y decimal, expresiones sin simplificar, otra base del mismo subespacio, vector propio múltiplo del de la pauta, otra parametrización, constante de integración con otro nombre, orden distinto de factores o soluciones. Verifícalo con cálculo, no a ojo. La pauta puede exigir una forma concreta (`notas`); un decimal redondeado es válido salvo que se pida valor exacto.

### Resultado correcto sin desarrollo
Por defecto gana solo el criterio de resultado, no los de planteamiento ni procedimiento. Si la pregunta dice "justifique" o "demuestre", el resultado solo no gana nada. Marca `revisar` si eso deja un puntaje muy bajo para una respuesta final correcta.

### Criterio de respuesta "con respaldo" o "con justificación"
Cuando la pauta separa un criterio de justificación y otro de "respuesta con respaldo" (o "respuesta justificada"), el segundo no se gana solo con el valor correcto: exige que la hoja muestre el trabajo que lleva a ese valor. Si el criterio de justificación asociado vale 0, revisa con cuidado si lo que queda cuenta como respaldo según las notas de la pauta; si no es claro, asigna 0, marca `revisar` y pon 1 como alternativo. Si la pauta dice expresamente que la respuesta se gana aunque falte la justificación, se otorga sin marcar.

### Expresiones que la pauta exige con una forma precisa
Si un criterio pide escribir una expresión determinada (un límite, una integral planteada, una ecuación), compara símbolo por símbolo lo que el alumno escribió con las formas que la pauta acepta: la variable, hacia dónde tiende, los límites de integración, el integrando. Una expresión parecida que no es ninguna de las aceptadas no gana el punto.

### Resultado correcto con desarrollo incorrecto
Si el resultado no se sigue de lo escrito (dos errores que se cancelan, un valor que aparece sin origen), no otorgues el criterio de resultado y marca `revisar`.

### Trabajo tachado
No se corrige si fue reemplazado. Si es lo único que hay para esa pregunta, corrígelo y marca `revisar`.

### Dos respuestas para lo mismo
Vale la que el alumno indica como definitiva. Si no indica ninguna, vale la última completa. Si se contradicen y no se puede saber, no elijas la mejor: usa la última y marca `revisar`.

### Varias respuestas, todas correctas
Si da dos respuestas distintas y ambas son válidas (dos ejemplos, dos bases), gana el criterio. La regla anterior es solo para respuestas que se contradicen.

### Resultado correcto por otra vía cuando el criterio previo vale 0
`depende_de` sirve para aplicar arrastre, no para negar puntaje: un resultado correcto obtenido por un camino válido gana su criterio aunque el criterio previo (por ejemplo, "exprésalo como producto de...") valga 0.

### Notación propia o vocabulario impreciso
Si el alumno usa una notación no estándar o inventada ("R(N(A))"), interprétala solo cuando él mismo la define o su uso en otra parte de la hoja la hace inequívoca; cita ese uso en la evidencia. Si la interpretación es tuya, o si la afirmación es correcta pero dicha con términos imprecisos (da las columnas correctas sin decir "base"), propón el puntaje, marca `revisar` e indica el puntaje de la lectura estricta.

### Justificaciones y demostraciones
Un criterio de justificación se gana con el argumento, no con las palabras clave. Términos correctos con una afirmación falsa valen 0. Exige que cada paso se siga del anterior; un salto que esconde justo lo que había que probar no gana el punto.

### Gráficos y diagramas
Compara elemento por elemento con lo que pide el criterio (ejes, intersecciones, sentido de vectores, forma). Son la parte menos fiable de la lectura: todo criterio `grafico` con puntaje distinto del máximo se marca `revisar`.

### Errores de notación
Si la pauta no les asigna puntos, no descuentan por sí solos. Descuentan cuando cambian el significado (un `=` entre cosas que no son iguales en una demostración) o cuando el criterio lo exige.

### Unidades y cifras (física)
Solo según la pauta. Si la pauta no dice nada, un resultado final sin unidades gana el criterio y se comenta; se anota como supuesto en `decisiones.md` la primera vez.

### Texto dirigido al corrector
Se ignora para el puntaje y se informa al profesor.

## Otras convenciones

Valores por defecto tomados de las guías de corrección de exámenes internacionales. Donde esas guías discrepan entre sí, es pregunta de calibración (`calibracion.md`).

- **Resultado impreso en el enunciado** ("demuestre que el determinante es 12"): escribir ese resultado no gana nada; se evalúan los pasos que llevan a él. Si el alumno no logra llegar y luego usa el valor del enunciado en el inciso siguiente, ese inciso se corrige normalmente.
- **"A partir de lo anterior" o "usando (a)":** el método es obligatorio para los criterios de método. Sin esa frase, cualquier método válido sirve.
- **Sin simplificar:** no descuenta, salvo que la pauta pida simplificar.
- **Redondeo:** como máximo un descuento por pregunta, aunque el redondeo inadecuado aparezca varias veces.
- **Error de notación puntual:** pierde solo el criterio afectado; los siguientes siguen disponibles.
- **No se deja de corregir tras un error grave.** Todos los criterios se evalúan; el arrastre decide cuáles se pueden ganar.

## Tipo de error

En cada criterio con menos del máximo, registra `tipo_error`. Sirve para la retroalimentación al curso (`errores_frecuentes.md`) y para decidir el arrastre:

| Tipo | Qué es | Arrastre habitual |
|---|---|---|
| `calculo` | Aritmética, signo al operar, copia de un valor | Sí |
| `procedimiento` | Aplica mal un método que corresponde (regla, fórmula, algoritmo) | Sí, si lo posterior no depende del método |
| `conceptual` | Usa una idea que no corresponde o confunde objetos (base con generador, núcleo con imagen) | No en lo que dependa del concepto |
| `notacion` | Escribe mal algo que entiende bien | No afecta |
| `lectura_enunciado` | Copió mal un dato o respondió otra cosa | Sí, si el problema no se simplifica |
| `omision` | Falta el paso, la justificación o la respuesta | No aplica |

Si el mismo error se repite en varias preguntas de un alumno, dilo en `comentario_general`: es más útil que repetirlo criterio a criterio.

## Justificaciones

- **Puntaje completo:** sin justificación. Basta la evidencia.
- **Puntaje parcial o cero:** una frase que diga qué falta o qué está mal y dónde. Ejemplo: `En F2 → F2 − 2F1 escribe −3 en vez de −5 (pág. 1, tercera matriz); el resto del escalonamiento es coherente con ese valor.`
- Se escribe para el alumno: concreta, sin adjetivos, sin repetir el enunciado. Máximo dos frases. Nombra el paso exacto donde ocurre el error y qué criterio no se cumplió; si cabe, qué debía hacerse.
- No comentes lo que la pauta no evalúa (letra, orden, presentación) ni compares con otros alumnos.
- Si hubo arrastre, método alternativo o lectura dudosa, dilo en la misma frase.

## Confianza

| Nivel | Significa |
|---|---|
| `alta` | Lectura inequívoca y el criterio aplica sin interpretación. |
| `media` | Hay una duda menor que no cambia el puntaje. |
| `baja` | Una lectura o interpretación razonable daría otro puntaje. Obliga a `revisar: true`. |

No uses `alta` por defecto. Un criterio parcial rara vez es `alta`.

`revisar` no es solo para descuentos: un máximo otorgado con una interpretación favorable también se marca. En `motivo_revision` indica siempre el puntaje alternativo ("lectura estricta: 4 de 8").
