# Cálculo

Cuidados propios de la materia. Complementa `lectura.md` y `puntaje.md`.

## Lectura

- **Exponentes y subíndices** a media altura: decide por el uso que el alumno hace en la línea siguiente.
- **Límites de integración y de sumatoria:** son chicos y se pierden. Léelos en recorte.
- **Diferenciales:** `dx`, `du`, `dθ`. Transcribe si están o no; no los agregues.
- **Fracciones largas y raíces:** registra con paréntesis qué abarca cada una.
- **Primas y puntos:** `f'`, `f''`, `ẋ`. Una prima puede ser una mancha: compara con otras del mismo alumno.
- **Símbolos:** `∂` contra `d` o `2`; `∞` contra `8` o `α`; `∫` contra `S`; `ln` contra `lm` o `In`; `θ` contra `0`; `ε` y `δ`.
- **Gráficos:** describe ejes, intersecciones, asíntotas, puntos marcados y concavidad en `[figura: ...]`.

## Verificación con cálculo

Usa `sympy` para derivadas, integrales, límites, series y ecuaciones, con las expresiones del alumno:

```python
from sympy import symbols, diff, integrate, limit, simplify, sin, oo
x = symbols('x')
print(simplify(diff(x**2*sin(x), x)))
# equivalencia de dos primitivas: su diferencia debe ser constante
print(simplify(diff(F_alumno - F_pauta, x)))  # debe dar 0
```

## Equivalencias que no son errores

- **Primitivas:** pueden diferir en una constante y verse muy distintas (`−cos²x/2` y `sin²x/2`). Compara derivando.
- **Formas algebraicas y trigonométricas** sin simplificar, salvo que la pauta pida simplificar.
- **Logaritmos:** `ln|x|` contra `ln x`: aplica lo que diga la pauta; si no dice nada, no descuenta y se anota como supuesto.
- **Decimales:** un valor redondeado es válido salvo que se pida valor exacto.
- **Orden de integración, cambio de variable o parametrización distintos** de los de la pauta: método alternativo, se verifica el resultado.

## Errores típicos y cómo tratarlos

- **Constante de integración omitida:** descuenta solo si la pauta lo indica. Regístralo en `decisiones.md` la primera vez.
- **Regla de la cadena o del producto mal aplicada:** error de método en el criterio de la derivada; lo posterior va con arrastre.
- **Límites:** aplicar L'Hôpital sin forma indeterminada, o "sustituir" infinito, es error de justificación aunque el número final coincida.
- **Cambio de variable sin cambiar los límites** o sin el diferencial: error en el criterio del cambio, no en el de la integral posterior si esta es coherente.
- **Convergencia de series e integrales impropias:** se exige nombrar el criterio usado y verificar sus hipótesis si la pauta lo pide. Concluir "converge" sin argumento no gana el criterio.
- **Notación:** `=` encadenados entre cosas que no son iguales, o `lim` que desaparece a mitad de camino, descuentan solo si la pauta o el profesor lo establecen.
- **Optimización y aplicaciones:** responder con el valor de `x` cuando se pide el valor máximo (o viceversa) pierde el criterio de respuesta, no los anteriores.
- **Varias variables:** gradiente contra derivada direccional, orden de las derivadas parciales, jacobiano olvidado al cambiar de coordenadas (error de método en el criterio del cambio).
