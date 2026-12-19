@AGENTS.md

## Específico de Claude Code

- Las fotos se leen con la herramienta Read sobre la ruta del archivo (una página por lectura). Read reduce las imágenes grandes: para letra chica o apretada genera recortes con `scripts/preparar_imagenes.py --recortes 3` y lee los recortes.
- Los subagentes `transcriptor` y `segundo-corrector` están definidos en `.claude/agents/`. Lánzalos con la herramienta Agent; para un lote, varios alumnos en paralelo.
- Si el usuario pega imágenes en el chat en vez de dejar archivos, pídele la ruta de la carpeta o guarda la transcripción de inmediato: los subagentes solo pueden leer archivos en disco.
