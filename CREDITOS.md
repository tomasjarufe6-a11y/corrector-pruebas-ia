# Créditos

## Componentes de terceros incluidos en el repositorio

| Componente | Dónde | Licencia |
|---|---|---|
| KaTeX 0.16.11 (render de LaTeX) | `revisor/vendor/katex/` | MIT, © Khan Academy y colaboradores |
| Schibsted Grotesk (tipografía) | `revisor/fonts/` | SIL Open Font License 1.1 |
| JetBrains Mono (tipografía) | `revisor/fonts/` | SIL Open Font License 1.1 |

## Material usado para validar (no incluido)

El sistema se midió contra material de terceros que **no se redistribuye aquí**, porque pertenece a sus autores. `validacion/README.md` describe cómo obtenerlo y repetir la medición.

- **AP Calculus BC 2025, respuestas de muestra y pautas de corrección.** © College Board. Disponibles en apcentral.collegeboard.org.
- **CHECK-MAT** (EGE Math Solutions Assessment Benchmark), soluciones manuscritas con puntaje de expertos. Hugging Face: `Karifannaa/EGE_Math_Solutions_Assessment_Benchmark`.
- **MIT 18.06 Linear Algebra**, examen y solución oficial (MIT OpenCourseWare), y una resolución manuscrita publicada en GitHub por `urex101`.
- **Pautas de certámenes** de la Universidad Técnica Federico Santa María (MAT210) y de la Universidad de Chile (MA1102, MA1002), publicadas por sus departamentos.

## Evidencia

Los estudios y guías de corrección en que se apoya el diseño están citados con su enlace en `investigacion/hallazgos.md`.

## Ejemplo

La evaluación `evaluaciones/EJEMPLO-AlgebraLineal` es contenido propio: enunciado inventado y respuestas generadas por `validacion/generar_ejemplo.py`. No corresponde a ningún alumno.
