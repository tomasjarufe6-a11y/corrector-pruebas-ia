# Lectura de manuscritos y transcripción

La lectura es la principal fuente de error al corregir con un modelo: en los estudios disponibles, la gran mayoría de las fallas vienen de leer mal, no de aplicar mal la pauta. Las dos fallas típicas:

- **Arreglar al transcribir:** el modelo escribe el paso correcto donde el alumno escribió uno incorrecto.
- **Ver la respuesta esperada:** el modelo "lee" el resultado de la pauta en una letra dudosa.

Por eso la transcripción es literal, se hace antes de juzgar y, cuando hay subagentes, la hace alguien que no ha visto la pauta.

## Cómo mirar las fotos

- Una página por imagen, derecha. Si viene rotada, corrígela con `preparar_imagenes.py` antes de leer.
- Primero la página completa (para entender el orden y qué pertenece a qué pregunta), después los recortes para el detalle: `--recortes 3` genera franjas `pagNN_rK.jpg`.
- Si un tramo es chico, apretado o tenue, lee el recorte. Para una zona concreta (un margen, un vector, un exponente): `python scripts/zoom.py <imagen> x0 y0 x1 y1`, con coordenadas como fracciones de la página. Nunca decidas un puntaje sobre un símbolo que solo viste en la página completa reducida.
- Los recortes por franjas quedan en `fotos/` junto a las páginas; las ampliaciones de `zoom.py` van a la carpeta `zoom/` del alumno. Son archivos de trabajo: no los cites como páginas.
- Foto borrosa, cortada o con sombra sobre el texto: pide otra antes de transcribir. Si no hay otra y el problema es sombra o lápiz tenue, `preparar_imagenes.py --realce` genera una vista de alto contraste (`pagNN_realce.jpg`). Es una ayuda adicional: lee siempre también la original, porque el realce puede borrar trazos finos.
- No uses herramientas que "mejoren" la imagen inventando detalle (superresolución): pueden cambiar un 1 por un 7.

## Reglas de transcripción

1. **Literal.** Copia cada línea como está, errores incluidos. Si el alumno escribe `2·3 = 5`, transcribe `2·3 = 5`.
2. **Sin completar.** Si falta un paso, falta. No agregues signos, paréntesis, diferenciales, unidades ni "= 0" que no estén.
3. **Dudas explícitas.** Usa estos marcadores:
   - `[ilegible]` no se puede leer.
   - `[dudoso: 7 | 1]` dos lecturas posibles, la más probable primero **según el trazo**, no según lo que sería correcto.
   - `[tachado: ...]` trabajo tachado, con su contenido si se lee.
   - `[figura: ...]` descripción de diagramas, gráficos o tablas: ejes, marcas, valores escritos, forma.
   - `[flecha a ...]`, `[al margen]`, `[continúa en pág. N]` para el orden no lineal.
4. **Decide el símbolo por el trazo y por la escritura del propio alumno**, no por la matemática. Compara con cómo ese alumno escribe el mismo símbolo en otra línea. La coherencia con la línea siguiente es evidencia válida; la coherencia con la pauta no.
5. **Ubicación.** Indica página y pregunta de cada bloque. Si el alumno responde una pregunta en dos lugares o fuera de orden, regístralo.
6. **Vectores y matrices.** Matrices fila por fila entre corchetes, filas separadas por `;`. Vectores columna como `(a; b; c)` anotando "columna". Respuestas sin rótulo de inciso: transcríbelas en el orden de la hoja e indica a qué inciso parecen corresponder con `[parece (b)]`.
7. **Todo cuenta.** Transcribe también lo que parece borrador, lo escrito en márgenes y al reverso. Decidir qué vale es tarea de la corrección.
8. **Notación.** Texto plano o LaTeX simple. Matrices fila por fila. Conserva la notación del alumno aunque sea no estándar.

## Confusiones frecuentes

Revisa dos veces cuando el puntaje dependa de alguno de estos:

| Confusión | Dónde importa |
|---|---|
| `1` / `7` / `l` / `t` | Coeficientes, exponentes |
| `4` / `9` / `y`; `5` / `S` / `s`; `2` / `z` / `Z`; `0` / `6` / `o` / `θ` | Cualquier cálculo |
| `+` / `t` / `÷`; `-` omitido o pegado a la línea de fracción | Signos: la confusión más cara |
| `x` / `×` / `χ`; `u` / `v` / `ν` / `μ`; `a` / `α` / `d`; `n` / `h` / `η` / `r` | Variables |
| `λ` / `x` / `1`; `ω` / `w`; `ρ` / `p`; `ε` / `∈` / `E` | Valores propios, física |
| Exponentes y subíndices a la altura de la línea (`x2` por `x²` o `x₂`) | Polinomios, índices |
| Coma decimal / punto / separador de componentes | Vectores, decimales |
| Barras: valor absoluto, norma, determinante, `1` | Álgebra lineal |
| Corchetes de matriz que no cierran, filas desalineadas | Matrices |
| Raya de fracción larga: qué queda arriba y qué abajo | Cualquier cociente |
| Raíz: hasta dónde llega el techo | Normas, cuadráticas |

## Formato de `transcripcion.md`

Ver `plantillas/transcripcion.md`. Al final incluye siempre la sección **Dudas de lectura**: lista de los puntos donde la lectura es incierta, con página y ubicación. Esa lista alimenta la verificación.

## Si no hay subagentes

Transcribe antes de mirar la solución de la pregunta. Si ya la conoces, compensa: en cada resultado numérico del alumno, pregúntate "¿lo estoy leyendo o lo estoy recordando?" y confirma en el recorte.
