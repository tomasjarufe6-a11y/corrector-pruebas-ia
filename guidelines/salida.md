# Formatos de salida

## `correccion.json` (por alumno)

Lo crea `nuevo-alumno` con todos los criterios de la pauta. El modelo llena los campos; el script agrega `resultado`.

```json
{
  "alumno": "A07",
  "evaluacion": "MAT022-C1-2027",
  "estado": "borrador",
  "paginas": ["pag01.jpg", "pag02.jpg"],
  "criterios": [
    {
      "id": "P1.a.1",
      "puntaje": 5,
      "max": 5,
      "evidencia": "Pág. 1: escribe la matriz ampliada $\\left[\\begin{array}{ccc|c} 1 & 2 & -1 & 3 \\\\ 2 & 0 & 1 & 1 \\\\ 0 & 1 & 1 & 2 \\end{array}\\right]$.",
      "justificacion": "",
      "confianza": "alta",
      "revisar": false,
      "motivo_revision": ""
    },
    {
      "id": "P1.a.2",
      "puntaje": 3,
      "max": 6,
      "evidencia": "Pág. 1, tercera matriz: la fila 2 queda $(0 \\;\\; -4 \\;\\; 3 \\mid -3)$.",
      "justificacion": "Al hacer $F_2 \\to F_2 - 2F_1$ el término independiente queda $-3$ y corresponde $-5$. El resto del escalonamiento es coherente con ese valor.",
      "tipo_error": "calculo",
      "confianza": "media",
      "revisar": false,
      "motivo_revision": "",
      "marcas": [
        {"pagina": "pag01.jpg", "x0": 0.31, "y0": 0.52, "x1": 0.58, "y1": 0.57,
         "tipo": "error", "nota": "Término independiente: −3 en vez de −5",
         "escribio": "$1 - 2\\cdot 2 = -3$", "debia": "$1 - 2\\cdot 3 = -5$"}
      ]
    }
  ],
  "comentario_general": ""
}
```

Idioma y matemática (obligatorio, porque así lo lee el profesor en el revisor):

- **Todo en español**: justificaciones, evidencias, notas, motivos y comentarios. Si la prueba está en otro idioma, describe en español lo que el alumno escribió; no pegues citas en otro idioma.
- **Toda expresión matemática en LaTeX entre signos `$`**: `$\\lambda = 3$`, `$F_2 \\to F_2 - 2F_1$`, `$\\begin{pmatrix} -2 \\\\ 0 \\\\ 1 \\\\ 1 \\end{pmatrix}$`. Nunca matemática en texto plano (`x^2`, `(-2,0,1,1)`, `A·v`) fuera de los `$`. En el JSON cada barra invertida se escribe doble (`\\\\frac`).
- La excepción es `nota` de las marcas: va en texto plano con símbolos Unicode (se dibuja sobre la imagen, que no interpreta LaTeX).

Reglas de llenado:

- `puntaje`: 0, el máximo o un nivel de la pauta. Nunca `null` al terminar.
- `evidencia`: obligatoria. Página y cita breve de lo escrito, o `sin respuesta`.
- `justificacion`: obligatoria si el puntaje es menor que el máximo. Se escribe para el alumno (ver `puntaje.md`).
- `confianza`: `alta`, `media` o `baja`. `baja` exige `revisar: true`.
- `motivo_revision`: qué debe mirar el profesor y por qué. Máximo dos frases cortas: primero qué mirar ("fila 2 del último bloque: ¿dice −4 o −1?"), después qué cambia ("con −4 serían 3 puntos"). Sin contar cómo llegaste a la duda.
- `puntaje_alternativo`: obligatorio cuando `revisar` es `true`: el otro puntaje razonable.
- `tipo_error`: en criterios con menos del máximo: `calculo`, `procedimiento`, `conceptual`, `notacion`, `lectura_enunciado` u `omision` (ver `puntaje.md`).
- `marcas`: dónde está en la foto lo que motiva el puntaje (ver "Marcas sobre la hoja").
- `estado`: `borrador` → `verificada` (tras la segunda pasada) → `revisada_humano` (lo pone `aprobar`).
- `comentario_general`: opcional, una o dos frases útiles para el alumno. Sin elogios ni reproches genéricos.
- No escribas `resultado`, totales, nota ni `paginas`: los pone `calcular`.
- `puntaje_humano` y `justificacion_humana` los escribe `corregir-humano`. No los toques.

`correccion_pasada2.json` tiene el mismo formato. Se valida con `calcular <eval> <alumno> --archivo correccion_pasada2.json`.

## Dónde responde cada pregunta

Para que el revisor salte a la parte de la hoja que corresponde a cada pregunta, agrega a `correccion.json` el campo `ubicaciones`: para cada pregunta de la pauta, la página y la altura (fracción de 0 a 1 desde arriba) donde empieza la respuesta del alumno.

```json
"ubicaciones": {
  "P1": {"pagina": "pag01.jpg", "y": 0.42},
  "P2": {"pagina": "pag02.jpg", "y": 0.05}
}
```

Si una pregunta está sin responder, se omite.

## Marcas sobre la hoja

El profesor revisa cada prueba en el revisor web y en las imágenes anotadas, donde cada error aparece encuadrado, numerado y unido a su explicación. Para eso cada criterio lleva `marcas`:

| Campo | Contenido |
|---|---|
| `pagina` | Archivo de la página: `pag01.jpg`. Nunca un recorte ni una ampliación. |
| `x0`, `y0`, `x1`, `y1` | Recuadro como fracciones de la página entre 0 y 1. `x` va de izquierda a derecha, `y` de arriba hacia abajo. |
| `tipo` | `error` (lo que está mal o falta), `duda` (lo que el profesor debe mirar), `correcto` (solo cuando ayuda: un arrastre, una equivalencia aceptada). |
| `nota` | Hasta 12 palabras, para el alumno, en texto plano: qué está mal ahí. "Signo: escribe +, corresponde −". |
| `escribio` | En marcas de tipo `error` o `duda`: lo que el alumno escribió en ese recuadro, en LaTeX entre `$`. |
| `debia` | Lo que correspondía en ese lugar, en LaTeX entre `$`. Si el error es una omisión: qué faltó, en una frase. Con arrastre: lo que correspondía según los valores del propio alumno. |

Si lo que el alumno escribió es una frase y no una expresión, `escribio` es una paráfrasis breve en español con los símbolos en LaTeX. En `nota`, cada símbolo suelto cuenta como una palabra. Si hay dos puntajes alternativos razonables, `puntaje_alternativo` lleva el más lejano al asignado y el otro se menciona en `motivo_revision`.

`escribio` y `debia` son lo primero que ve el profesor: el revisor los muestra uno sobre otro. Deben poder compararse de un vistazo: misma forma, y solo lo que cambia. Si el vector tiene cuatro componentes y falla una, escribe los dos vectores completos.

Cuándo marcar:

- **Obligatorio** en todo criterio con menos del máximo y respuesta escrita, y en todo criterio con `revisar: true`.
- En un criterio perdido porque **falta** algo (no concluye, no justifica), marca el lugar donde debería estar: el espacio que sigue al final del desarrollo de esa pregunta o inciso, sin encerrar trabajo correcto. Si faltan dos cosas en el mismo lugar, cada criterio lleva su marca con las mismas coordenadas y su propia `nota`.
- En un criterio con `revisar: true` y puntaje completo, la marca es de tipo `duda`: `escribio` es lo que hay en la hoja y `debia` la lectura o redacción alternativa que cambiaría el puntaje.
- En respuestas en blanco no se marca.
- Puntaje completo sin dudas: sin marcas. No llenes la hoja de recuadros verdes.

Cómo ubicar el recuadro:

1. Encierra solo la expresión errónea (un término, una fila de la matriz, una línea), no el párrafo. En vectores y matrices pequeñas encierra el objeto completo: una sola componente es demasiado chica para verse.
2. Estima las coordenadas y **compruébalas**: `python scripts/zoom.py <pagina> x0 y0 x1 y1` debe mostrar justo lo que quieres encerrar. Si muestra otra cosa, corrige y repite. Las coordenadas estimadas a ojo suelen quedar corridas: no te saltes la comprobación.
3. Deja un margen pequeño alrededor (1 a 2% de la página).

Una marca por error. Si el mismo error aparece dos veces (el valor mal copiado se repite), marca la primera aparición.

Al terminar el lote, `python scripts/anotar.py <eval>` genera `resultados/corregidas/<alumno>/pagNN.jpg` con las flechas y notas dibujadas.

## `transcripcion.md`

Ver `plantillas/transcripcion.md` y `lectura.md`.

## `decisiones.md` (por evaluación)

Ver `plantillas/decisiones.md`. Una entrada por regla, numerada `D-001`, con criterio afectado, regla, motivo, origen (profesor, calibración o supuesto del modelo) y fecha.

## Qué decir en el chat

El profesor quiere el resultado, no el proceso. No narres los pasos ni pegues la transcripción.

**Al terminar un alumno:**

```
A07: 72/100 (nota 72)
P1 25/25 · P2 17/25 · P3 30/30 · P4 0/20

Descuentos
- P2.2 (3/6): error de signo en F2 → F2 − 2F1; el resto es coherente.
- P2.4 (0/5): no concluye sobre la compatibilidad del sistema.
- P4 (0/20): sin respuesta.

Para revisar (1)
- P2.3: leo "λ = 7" pero podría ser "λ = 1" (pág. 2, abajo). Con 1 serían 4 puntos más.
```

- Preguntas con puntaje completo: solo la cifra.
- Cada descuento: una línea.
- Si no hay nada que revisar, omite esa sección.
- Los números vienen siempre de la salida de `calcular`.

**Al terminar un lote:** tabla con alumno, puntaje, nota y número de criterios por revisar; promedio, mínimo y máximo; luego la cola de revisión completa, ordenada de mayor a menor impacto en puntaje. Indica dónde quedaron los archivos (`resultados/`).

**Cuando el profesor pregunte por qué un puntaje:** responde con la evidencia y el criterio de la pauta, en dos o tres líneas. Si tiene razón al objetar, registra la corrección (`mejora-continua.md`) en vez de defender el puntaje.

## Archivos de `resultados/`

Los genera `exportar`:

- `notas.csv`: una fila por alumno (separador `;`, abre directo en Excel).
- `detalle.csv`: una fila por alumno y criterio, con puntaje del modelo, del profesor y final.
- `informes/<alumno>.md`: retroalimentación para entregar al alumno.
- `revision.md`: cola de revisión ordenada por puntos en juego, más la muestra de auditoría.
- `errores_frecuentes.md`: por criterio, cuántos alumnos fallaron y con qué tipo de error (útil para la clase siguiente).
- `consistencia.md`: lo genera `consistencia`.
- `corregidas/<alumno>/pagNN.jpg`: cada página con los errores encuadrados y explicados al margen (lo genera `anotar.py`).

## Revisor web

`python scripts/revisor.py` abre en el navegador (solo en este computador) una página donde el profesor recorre las pruebas en orden: la hoja con las marcas a un lado y los criterios con puntaje, justificación y dudas al otro. Ahí acepta o cambia cada puntaje y aprueba la prueba. Cada cambio queda registrado igual que con `corregir-humano` y cada aprobación igual que con `aprobar`.

Al terminar un lote, ofrécele abrirlo: "Puedes revisarlas con `python scripts/revisor.py`". Cuando vuelva de revisar, lee `aprendizajes/registro.jsonl` para ver qué cambió y sigue `mejora-continua.md` (decisiones, propagación, lecciones).
