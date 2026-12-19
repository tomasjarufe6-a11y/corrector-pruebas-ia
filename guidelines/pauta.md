# Estructurar la pauta

La pauta del profesor (PDF, foto o texto) se convierte en `evaluaciones/<eval>/pauta.json`. Todo puntaje posterior sale de ese archivo, así que aquí se invierte el cuidado.

## Procedimiento

1. Guarda el original en `pauta_original/` y léelo completo, junto con el enunciado.
2. **Resuelve cada pregunta por tu cuenta** antes de confiar en la solución de la pauta. Si tu resultado difiere, revisa; si la pauta tiene un error, no lo arregles en silencio: avísale al profesor con el cálculo.
3. Escribe `pauta.json` siguiendo `plantillas/pauta.ejemplo.json`.
4. `python scripts/corregir.py validar-pauta <eval>` hasta que pase. Atiende sus avisos (por ejemplo, si el total no coincide con la escala).
5. `python scripts/corregir.py resumen-pauta <eval>` genera la tabla (criterio, puntos, niveles, origen). Muéstrasela al profesor junto con las erratas detectadas, los supuestos y las preguntas. No copies la tabla a mano.
6. Cuando el profesor apruebe (o diga de antemano que la da por confirmada), `python scripts/corregir.py confirmar-pauta <eval>`. Sin ese paso el script no deja crear alumnos.

`pauta.json` se escribe desde el principio con tu mejor propuesta completa, incluido el desglose que propongas; el campo `origen` de cada criterio distingue lo que viene de la pauta de lo que propones tú. Los supuestos se anotan de inmediato en `decisiones.md` como `supuesto`, para que sobrevivan a un corte de sesión.

## Criterios atómicos

- Un criterio es **una sola cosa verificable** con puntaje propio: "plantea la matriz ampliada", "escalona correctamente", "concluye que el sistema es incompatible".
- Respeta el desglose de la pauta. Si la pauta dice "planteamiento 10, desarrollo 10, resultado 5", esos son los criterios; no redistribuyas puntos.
- Si la pauta da un bloque grande sin desglose (por ejemplo, "10 puntos por calcular la inversa"), **no inventes un desglose por tu cuenta**: propón uno al profesor en el resumen del paso 5, o usa niveles.
- La descripción debe poder aplicarse sin ver la solución: di qué debe aparecer en la hoja para ganar el punto.
- Agrupa por pregunta e inciso. Usa ids estables y legibles: `P1.a.1`, `P1.a.2`, `P2.1`.

## Niveles (puntaje parcial)

Un criterio sin `niveles` es binario: 0 o el máximo. Si el profesor quiere puntaje intermedio, se define aquí, con descripción:

```json
{"id": "P2.2", "descripcion": "Calcula los valores propios", "puntaje": 6,
 "niveles": [
   {"puntaje": 3, "descripcion": "Polinomio característico correcto pero raíces mal calculadas"}
 ]}
```

El script rechaza cualquier puntaje que no sea 0, el máximo o un nivel. Así, dos alumnos con el mismo error reciben siempre lo mismo. Si al corregir aparece un caso que merece un valor no previsto, agrégalo como nivel, anótalo en `decisiones.md` y revisa a los alumnos ya corregidos en ese criterio.

Regla práctica para pautas con desglose: criterios de 1 a 3 puntos, binarios; criterios de 4 o más, con uno o dos niveles salvo que sean realmente todo o nada. No aplica a pautas holísticas (ver más abajo), donde los niveles son los de la tabla.

## Campos de cada criterio

| Campo | Uso |
|---|---|
| `id`, `descripcion`, `puntaje` | Obligatorios. |
| `tipo` | `planteamiento`, `procedimiento`, `resultado`, `justificacion`, `demostracion` (paso de una prueba), `grafico` o `global` (rúbrica holística: evalúa la respuesta completa). Los `grafico`, `justificacion`, `demostracion` y `global` son los menos fiables para un modelo: ver `verificacion.md`. |
| `niveles` | Puntajes intermedios permitidos, con descripción. |
| `arrastre` | `false` si el criterio exige el valor correcto aunque el error venga de antes. Por defecto `true`. |
| `depende_de` | Ids de criterios cuyo resultado alimenta este (para aplicar arrastre). |
| `notas` | Formas equivalentes aceptadas, errores típicos, qué no basta. |
| `origen` | `pauta` (por defecto) si el criterio y su puntaje vienen de la pauta original; `propuesta` si el desglose es tuyo. |

Cada pregunta lleva además `enunciado` (texto completo; matemática en LaTeX simple o texto plano) y `solucion` (la solución de la pauta **ya corregida**, con resultados intermedios: los necesitarás para verificar arrastres). Una pregunta con `"bonus": true` no cuenta para `puntaje_total`.

Opcionales:

- `incisos` en una pregunta, por ejemplo `{"a": 10, "b": 10, "c": 10}`: el validador comprueba que los criterios `P1.a.*` sumen 10, etc. Úsalo siempre que la pauta dé puntaje por inciso.
- `erratas` en la raíz: lista de errores encontrados en la pauta original, con el cálculo. Se muestran al profesor en el resumen.

## El total no coincide con la escala

Si la pauta suma distinto de la nota máxima (por ejemplo 110 puntos en un certamen de 0 a 100), hay dos convenciones y **es pregunta obligatoria al profesor**, porque cambia todas las notas:

- **Tope:** nota = min(puntaje, 100). Se fija `"base": 100` en `escala` de `config.json` (o `--base 100` al crear).
- **Proporcional:** nota = puntaje / 110 × 100. Es lo que ocurre sin `base`.

Mientras no responda, usa la que indique el propio enunciado; si no dice nada, tope (es lo habitual cuando hay puntos de holgura) y déjalo como supuesto visible.

## Pautas holísticas

Algunas pautas no desglosan pasos: dan una tabla global ("2 puntos: respuesta correcta y fundamentada; 1 punto: ...; 0: no cumple"). En ese caso:

- Un solo criterio por pregunta (o inciso), `tipo: "global"`, con un nivel por cada puntaje intermedio de la tabla. No inventes subcriterios.
- Copia en la descripción de cada nivel el texto de la tabla. Si un nivel tiene varias vías ("o bien..."), enuméralas (a), (b) en la descripción y exige que la justificación diga por cuál vía se asignó.
- La tabla manda sobre las reglas por defecto de `puntaje.md`: si ya define qué pasa con un error de cálculo, no se aplica además el arrastre (`"arrastre": false`).
- Define en `notas` los términos interpretables de la tabla con tu mejor lectura, y anótalos como supuestos; `resumen-pauta` los muestra al profesor. Por defecto: **error de cálculo** es un error aritmético, de signo al operar o de copia dentro de un procedimiento bien planteado; **error de método** es aplicar mal una fórmula, propiedad o definición (una identidad notable mal desarrollada, una serie de soluciones mal escrita, un paso no equivalente). **Fundamentado** significa que cada resultado tiene en la hoja el trabajo que lo origina.
- Estos criterios concentran todo el juicio en una decisión: aplica siempre la verificación línea por línea de `puntaje.md`.
- **La tabla se aplica textualmente.** Corresponde el nivel más alto cuyas condiciones se cumplen tal como están escritas. Una respuesta final correcta con el fundamento defectuoso no gana el nivel máximo, y gana un nivel intermedio solo si calza con lo que ese nivel describe; si no calza con ninguno, es 0. Escribe esta regla en `notas` del criterio.

## Preguntas de demostración

Habitual en certámenes de la USM: incisos de 10 puntos, todos "pruebe que", sin desglose.

- **Desglose:** propón dos a cuatro criterios por inciso que correspondan a los pasos lógicos de la prueba (hipótesis usada, paso clave, conclusión), con `origen: "propuesta"`. Alternativa si el profesor prefiere: un criterio por inciso con niveles en múltiplos de la mitad (0, 5, 10).
- **Niveles:** descríbelos por lo que falta en el argumento ("no justifica que W es estable"), no por errores aritméticos.
- **Indicaciones del enunciado:** son sugerencias, no método obligatorio, salvo que el enunciado diga "usando...". Una demostración válida y completa por otro camino gana el inciso completo; anótalo en `notas` del primer criterio.
- **Incisos anteriores:** un inciso puede usar el resultado de uno anterior aunque el alumno no lo haya probado.
- **Rigor exigido:** el de la solución de la pauta. Si la pauta esboza, no exijas más que el esbozo.
- **Arrastre:** marca `"arrastre": false` en el criterio de conclusión de cada "pruebe que".
- **Afirmar no es demostrar:** un criterio de justificación o demostración no se gana enunciando el resultado.

## Pautas con puntos rotulados y notas de corrección

Algunas pautas ya vienen con puntos numerados de 1 punto y notas que dicen qué gana y qué no gana cada uno (por ejemplo, las de exámenes estandarizados). En ese caso:

- Un criterio binario por punto, con los ids de la pauta.
- Copia en `notas` de cada criterio sus notas de corrección completas: qué formas se aceptan, qué no basta, qué lo vuelve no elegible. Al corregir se aplican tal como están escritas, aunque sean más estrictas o más generosas que las reglas por defecto.
- Si un punto exige "respuesta correcta", marca `"arrastre": false`. Si la pauta dice "respuesta consistente con lo anterior", deja el arrastre.
- Reglas que valen para toda la pregunta (un solo descuento por redondeo, unidades no evaluadas) van en `reglas.notas`.

## Reglas generales de la evaluación

En la raíz de `pauta.json`, el objeto `reglas` registra lo que el profesor definió para toda la prueba. Valores por defecto (detalle en `puntaje.md`):

```json
"reglas": {
  "arrastre_de_error": true,
  "metodos_alternativos": true,
  "resultado_sin_desarrollo": "solo_criterio_resultado",
  "notas": ""
}
```

## Preguntas al profesor

Junta todas las dudas en un solo mensaje, con tu propuesta por defecto en cada una, para que pueda responder "ok a todo". Las típicas:

- Total distinto de la escala: ¿tope o proporcional?
- Bloques de puntaje sin desglose: propón el desglose o niveles.
- Erratas de la pauta: ¿se corrige contra la versión corregida?
- Si alguna pregunta exige un método específico.
- Qué pasa con resultados sin desarrollo.
- Errores u omisiones detectados en la pauta.

Si el profesor no responde algo, aplica tu propuesta y déjala anotada en `decisiones.md` como supuesto.
