# Álgebra lineal

Cuidados propios de la materia. Complementa `lectura.md` y `puntaje.md`.

## Lectura

- **Matrices:** transcribe fila por fila y cuenta filas y columnas. Las filas torcidas se confunden: guíate por la alineación de columnas que usa el alumno en esa misma matriz.
- **Signos dentro de matrices:** un `−` pegado al corchete o a la entrada anterior se pierde con facilidad. Lee el recorte antes de descontar por un signo.
- **Operaciones fila:** `F2 → F2 − 2F1`, `F2 − 2F1`, `E21(−2)`, flechas sobre la matriz. Regístralas tal cual: sirven para verificar el arrastre.
- **Barras:** `|A|` determinante, `‖v‖` norma, `|x|` valor absoluto; fíjate si son simples o dobles.
- **Símbolos:** `λ` contra `x` o `1`; `∈` contra `ε`; `⊕`, `⊥`, `∩`, `⟨u, v⟩`; `Ker`, `Im`, `gen` o `span`, `dim`, `rg`.
- **Vectores:** fila, columna o tupla con comas. La coma decimal y la coma separadora se confunden: decide por el número de componentes esperado según la escritura del alumno en otras líneas.

## Verificación con cálculo

Usa `sympy` para rehacer, con los valores del alumno: escalonamientos, determinantes, inversas, polinomio característico, valores y vectores propios, Gram-Schmidt, cambio de base. Ejemplo:

```python
from sympy import Matrix, symbols
A = Matrix([[2, 1], [1, 2]])
print(A.rref(), A.det(), A.eigenvects())
```

## Equivalencias que no son errores

- **Forma escalonada:** no es única (la reducida sí). Otra secuencia de operaciones da otra matriz escalonada igualmente válida. Verifica que sea equivalente por filas a la original, no que coincida con la pauta.
- **Bases:** otra base del mismo subespacio es correcta. Comprueba que genere el mismo espacio (mismo rango al juntar ambas) y que sea linealmente independiente.
- **Vectores propios:** cualquier múltiplo no nulo. En espacios propios de dimensión mayor que 1, cualquier base del espacio propio.
- **Diagonalización:** el orden de los valores propios en `D` es libre si las columnas de `P` van en el mismo orden. Verifica `A·P = P·D`.
- **Solución general de un sistema:** otra solución particular u otros generadores del núcleo son válidos. Verifica sustituyendo.
- **Bases ortonormales:** signos y orden pueden variar.
- **Núcleo e imagen:** descritos por ecuaciones o por generadores, ambos valen si describen el mismo conjunto.

## Errores típicos y cómo tratarlos

- **Error aritmético al escalonar:** se castiga en el criterio del escalonamiento. Lo que sigue (rango, solución, conclusión) va con arrastre, salvo que el error cambie la naturaleza del problema (un sistema compatible que pasa a incompatible y deja sin contenido lo siguiente): entonces sin arrastre y `revisar`.
- **Determinante:** error de signo en un cofactor contra error de método (expandir mal) son cosas distintas; el primero es aritmético.
- **Subespacios:** para probar que algo es subespacio se exigen las condiciones que la pauta enumere. Verificar con un ejemplo numérico no es una demostración.
- **Independencia lineal:** plantear la combinación lineal igual a cero y concluir sin resolver no gana el criterio de conclusión.
- **Demostraciones:** revisa que no se use lo que se quiere probar y que los cuantificadores sean los correctos ("para todo" contra "existe").
- **Dimensiones:** una respuesta con dimensiones imposibles (producto no conformable, base con vectores de más) indica error conceptual, no aritmético.
- **Transformaciones lineales:** matriz asociada en bases distintas de las pedidas es un error de planteamiento; revisa `notas` del criterio antes de aplicar arrastre.
