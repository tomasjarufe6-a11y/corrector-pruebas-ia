#!/usr/bin/env python3
"""Amplia una zona de una foto para leer un simbolo o una linea dudosa.

Uso:
  python scripts/zoom.py <imagen> <x0> <y0> <x1> <y1> [--factor 3] [-o salida.jpg]

Las coordenadas son fracciones de la pagina entre 0 y 1 (x: izquierda a derecha,
y: arriba a abajo). Ejemplo, cuarto inferior derecho:
  python scripts/zoom.py fotos/pag02.jpg 0.5 0.75 1 1

Sin -o, guarda en la carpeta "zoom" del alumno (junto a "fotos") e imprime la ruta.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

try:
    from PIL import Image, ImageOps
except ImportError:
    sys.exit("Falta Pillow: pip install pillow")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("imagen", type=Path)
    ap.add_argument("x0", type=float)
    ap.add_argument("y0", type=float)
    ap.add_argument("x1", type=float)
    ap.add_argument("y1", type=float)
    ap.add_argument("--factor", type=float, default=3.0)
    ap.add_argument("--lado", type=int, default=2000, help="lado mayor maximo del resultado")
    ap.add_argument("-o", "--salida", type=Path)
    a = ap.parse_args()

    if not (0 <= a.x0 < a.x1 <= 1 and 0 <= a.y0 < a.y1 <= 1):
        sys.exit("Las coordenadas deben cumplir 0 <= x0 < x1 <= 1 y 0 <= y0 < y1 <= 1.")
    img = ImageOps.exif_transpose(Image.open(a.imagen)).convert("RGB")
    w, h = img.size
    r = img.crop((int(a.x0 * w), int(a.y0 * h), int(a.x1 * w), int(a.y1 * h)))
    f = min(a.factor, a.lado / max(r.size))
    if f > 1:
        r = r.resize((round(r.width * f), round(r.height * f)), Image.LANCZOS)
    salida = a.salida
    if salida is None:  # nunca sobrescribe una ampliacion anterior
        base = f"{a.imagen.stem}_zoom_{int(a.x0 * 100):02d}_{int(a.y0 * 100):02d}"
        # las ampliaciones van a una carpeta "zoom" hermana de "fotos", para no ensuciar las fotos
        carpeta = a.imagen.parent.parent / "zoom" if a.imagen.parent.name == "fotos" else a.imagen.parent
        carpeta.mkdir(exist_ok=True)
        salida, k = carpeta / (base + ".jpg"), 1
        while salida.exists():
            k += 1
            salida = carpeta / f"{base}_{k}.jpg"
    r.save(salida, quality=92)
    print(salida)
    return 0


if __name__ == "__main__":
    sys.exit(main())
