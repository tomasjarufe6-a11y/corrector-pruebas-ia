# Corrector de pruebas manuscritas con IA

Una carpeta que convierte a un agente de programación (Claude Code o Codex) en ayudante de corrección: lee las fotos de las pruebas escritas a mano, las corrige contra la pauta del profesor criterio por criterio, marca dónde está cada error y deja todo listo para que el profesor revise y apruebe en una página web local.

No es una aplicación ni un servicio: son instrucciones, scripts y una página de revisión que el agente usa dentro de tu computador. El profesor siempre tiene la última palabra.

![Revisor: la hoja con el error encuadrado y, al lado, qué escribió el alumno y qué correspondía](docs/revisor-error.png)

## Qué hace

- **Ordena las fotos.** Dejas todas las fotos juntas; el agente decide de qué alumno es cada una y qué página, y te muestra la tabla para confirmarla.
- **Estructura la pauta** en criterios con puntaje, la resuelve por su cuenta para detectar erratas y te pide confirmarla.
- **Corrige cada prueba dos veces** de forma independiente: transcribe literalmente, asigna puntaje criterio por criterio citando lo escrito, y compara ambas pasadas.
- **Marca lo dudoso** en vez de adivinar, con el puntaje alternativo, y agrega una muestra al azar de lo no marcado para auditar.
- **No suma a mano:** totales, escalas de nota y validaciones los hace un script.
- **Aprende de tus correcciones:** cada cambio queda registrado y se convierte en reglas que el agente lee en la sesión siguiente.

## El revisor

`python scripts/revisor.py` abre una página en tu navegador (solo en tu computador). A la izquierda la hoja con los errores encuadrados y numerados; a la derecha cada criterio con su puntaje, el tipo de error y la comparación entre lo que el alumno escribió y lo que correspondía, con la matemática en LaTeX.

Lo que requiere tu decisión aparece separado, con sus dos opciones:

![Un criterio marcado para revisar, con los botones para dejar o cambiar el puntaje](docs/revisor-duda.png)

También genera cada página anotada, para devolverla al alumno:

![Página de una prueba con los errores encuadrados, numerados y explicados al margen](docs/pagina-anotada.jpg)

Las imágenes de esta página son de una prueba de ejemplo inventada (`evaluaciones/EJEMPLO-AlgebraLineal`), no de un alumno real.

## Cómo se usa

1. Instala Python 3.9 o superior y los paquetes:

   ```
   pip install pillow sympy pymupdf
   ```

2. Abre esta carpeta con el agente (`claude` o `codex` en una terminal dentro de la carpeta) y dile qué vas a corregir:
   > Voy a corregir el Certamen 1 de MAT022. Cada prueba tiene 4 páginas.

3. El agente crea la carpeta de la evaluación y te dice dónde dejar las dos cosas que necesita:
   - **La pauta** (PDF, foto o texto) en `evaluaciones/<nombre>/pauta_original/`.
   - **Todas las fotos de las pruebas**, juntas y sin ordenar, en `evaluaciones/<nombre>/fotos_recibidas/`.

4. Confirmas la pauta estructurada y la tabla de clasificación de fotos. Son los dos pasos donde un error afecta a todo el lote.

5. Opcional: calibras con dos o tres pruebas corregidas por ti.

6. El agente corrige el lote. Al terminar, revisas en el navegador:

   ```
   python scripts/revisor.py
   ```

   Atajos: `→` siguiente alumno, `A` aprobar, `N` siguiente duda, `?` ver todos.

7. En `evaluaciones/<nombre>/resultados/` quedan la planilla de notas (`notas.csv`), las páginas anotadas, la cola de revisión y un resumen de los errores más frecuentes del curso.

Para ver el revisor sin corregir nada, ejecútalo recién descargado: trae la evaluación de ejemplo.

## Escala de notas

Por defecto es de 0 a 100 directa (la de la Universidad Técnica Federico Santa María). Admite escalas con exigencia (por ejemplo 1,0 a 7,0 con 60%), otros rangos y pruebas que suman más que la escala (110 puntos con tope en 100). Se cambia sin volver a corregir.

## Qué tan bien corrige

Medido contra puntajes oficiales, con Claude Fable 5.2 y las guías de diciembre de 2026:

| Material | Pruebas | Puntos iguales al oficial | Errores sin marcar para revisión |
|---|---|---|---|
| AP Calculus BC 2025: cálculo universitario manuscrito, pauta de 9 puntos por pregunta | 18 | 159 de 162 (98,1%) | 2 |
| CHECK-MAT: examen ruso de ingreso, rúbrica de 0 a 2 | 16 | 15 de 16 | 0 |

Límites que conviene conocer antes de confiarle un lote:

- Son muestras chicas. Sirven para detectar fallas del procedimiento, no para prometer una tasa de acierto.
- No hay material público de pruebas universitarias manuscritas en español con nota humana, así que ese caso no está medido. Tampoco las fotos de celular: lo medido son escaneos.
- El sesgo conocido es la indulgencia: cuando la respuesta final es correcta tiende a dar por bueno el desarrollo. Las guías lo contrarrestan, pero no lo eliminan.
- Con rúbricas de un solo criterio global marca para revisión más de la mitad de las pruebas; con pauta punto por punto, cerca del 9%.
- Con Codex está armado según su documentación, sin probar en vivo.

El detalle, las rondas anteriores y las fuentes están en [`validacion/README.md`](validacion/README.md). La evidencia en que se basa el diseño, en [`investigacion/hallazgos.md`](investigacion/hallazgos.md).

## Fotos: lo que más influye

- Una página por foto, completa, derecha, enfocada y sin sombras.
- Buena resolución: la cámara normal del celular basta; evita las imágenes reducidas por mensajería.
- Si puedes escanear a PDF, mejor.

## Contenido

| Ruta | Qué es |
|---|---|
| `AGENTS.md`, `CLAUDE.md` | Instrucciones que el agente lee automáticamente al abrir la carpeta |
| `guidelines/` | Procedimiento, clasificación de fotos, lectura de manuscritos, criterios de puntaje, verificación, calibración, mejora continua y guías por materia |
| `scripts/` | Cálculo de puntajes y notas, clasificación, preparación de imágenes, páginas anotadas y servidor del revisor |
| `revisor/` | La página web local de revisión |
| `plantillas/` | Ejemplos de pauta estructurada, decisiones y transcripción |
| `aprendizajes/` | Lecciones que el agente lee en cada sesión |
| `evaluaciones/` | Una carpeta por prueba corregida; trae una de ejemplo |
| `validacion/` | Cómo se midió el sistema y con qué resultados |
| `investigacion/` | Estudios y prácticas en que se apoya el diseño |

Verificar la instalación: `python scripts/test_corregir.py`.

## Privacidad

Las fotos y las notas quedan en tu carpeta: `evaluaciones/` está excluida del repositorio, salvo el ejemplo. Para leer las pruebas, el agente las envía al proveedor del modelo (Anthropic u OpenAI), igual que cualquier mensaje del chat; revisa si eso es compatible con las reglas de tu institución antes de usarlo con alumnos reales.

## Con ChatGPT (Codex)

Abre la carpeta con Codex y escríbele lo mismo: lee `AGENTS.md` solo y tiene sus dos ayudantes en `.codex/agents/`. Esta parte no se probó en vivo; la primera vez pídele que te describa una página para confirmar que abrió las fotos. El chat normal de ChatGPT en el navegador no sirve: no puede ejecutar los scripts ni escribir en la carpeta.

## Licencia y créditos

Código y guías bajo licencia MIT: ver [`LICENSE`](LICENSE). Componentes de terceros incluidos y material usado para validar: ver [`CREDITOS.md`](CREDITOS.md).
