#!/usr/bin/env python3
"""Prepara las fotos de una prueba para que el modelo las lea bien.

- Endereza segun EXIF, convierte a JPG y limita el lado mayor (por defecto 2000 px).
- Renombra en orden: pag01.jpg, pag02.jpg, ...
- Convierte PDF a una imagen por pagina (requiere PyMuPDF o `pdftoppm`).
- `--realce` genera ademas una vista de alto contraste por pagina (pagNN_realce.jpg).
- `--recortes N` genera ademas N franjas horizontales solapadas por pagina
  (pag01_r1.jpg, ...) para leer con mas detalle letra chica o apretada. Si la foto
  es de baja resolucion, los recortes se amplian (hasta 3x) para que se lean mejor.

Uso:
  python scripts/preparar_imagenes.py <carpeta_origen> <carpeta_destino> [--lado 2000] [--recortes 0]

Requiere Pillow (pip install pillow). HEIC requiere ademas pillow-heif.
Los originales nunca se modifican.
"""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    from PIL import Image, ImageChops, ImageFilter, ImageOps
except ImportError:
    sys.exit("Falta Pillow: pip install pillow")

try:  # opcional, fotos de iPhone
    import pillow_heif

    pillow_heif.register_heif_opener()
except ImportError:
    pass

EXT_IMG = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff", ".heic", ".heif"}


def orden_natural(p: Path):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", p.name)]


def pdf_a_imagenes(pdf: Path, tmp: Path, dpi: int) -> list[Path]:
    try:
        try:
            import pymupdf as fitz
        except ImportError:
            import fitz  # nombre antiguo de PyMuPDF

        salida = []
        with fitz.open(pdf) as doc:
            for i, pagina in enumerate(doc, 1):
                ruta = tmp / f"{pdf.stem}_{i:03d}.png"
                pagina.get_pixmap(dpi=dpi).save(ruta)
                salida.append(ruta)
        return salida
    except ImportError:
        pass
    if shutil.which("pdftoppm"):
        subprocess.run(["pdftoppm", "-r", str(dpi), "-png", str(pdf), str(tmp / pdf.stem)], check=True)
        return sorted(tmp.glob(f"{pdf.stem}*.png"), key=orden_natural)
    sys.exit(f"No puedo convertir {pdf.name}: instale PyMuPDF (pip install pymupdf) o pdftoppm.")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("origen", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--lado", type=int, default=2000, help="lado mayor maximo en pixeles")
    ap.add_argument("--recortes", type=int, default=0, help="franjas horizontales por pagina (0 = ninguna)")
    ap.add_argument("--dpi", type=int, default=200, help="resolucion al convertir PDF")
    ap.add_argument("--calidad", type=int, default=92)
    ap.add_argument("--realce", action="store_true",
                    help="genera ademas pagNN_realce.jpg (aplana sombras y sube contraste) para lapiz tenue o fotos con sombra")
    a = ap.parse_args()

    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    if not a.origen.exists():
        sys.exit(f"No existe {a.origen}")
    a.destino.mkdir(parents=True, exist_ok=True)
    entradas = [a.origen] if a.origen.is_file() else sorted(
        (p for p in a.origen.iterdir() if p.is_file()), key=orden_natural)

    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        fuentes: list[Path] = []
        for p in entradas:
            if p.suffix.lower() == ".pdf":
                fuentes += pdf_a_imagenes(p, tmp, a.dpi)
            elif p.suffix.lower() in EXT_IMG:
                fuentes.append(p)
        if not fuentes:
            sys.exit("No se encontraron imagenes ni PDF.")
        for n, src in enumerate(fuentes, 1):
            try:
                img = Image.open(src)
            except Exception as e:
                print(f"  AVISO: no pude abrir {src.name} ({e})")
                continue
            img = ImageOps.exif_transpose(img).convert("RGB")
            original = img.size
            if a.recortes > 0:
                # los recortes salen de la imagen a resolucion completa
                w, h = img.size
                alto = h / a.recortes
                solape = alto * 0.12
                for i in range(a.recortes):
                    y0 = max(0, int(i * alto - solape))
                    y1 = min(h, int((i + 1) * alto + solape))
                    r = img.crop((0, y0, w, y1))
                    f = min(3.0, a.lado / max(r.size))
                    if f > 1.15:  # foto chica: ampliar el recorte
                        r = r.resize((round(r.width * f), round(r.height * f)), Image.LANCZOS)
                    r.thumbnail((a.lado, a.lado), Image.LANCZOS)
                    r.save(a.destino / f"pag{n:02d}_r{i + 1}.jpg", quality=a.calidad)
            if a.realce:
                # vista extra, nunca reemplaza al original: quita el fondo desigual y estira el contraste
                gris = img.convert("L")
                fondo = gris.filter(ImageFilter.GaussianBlur(max(8, max(gris.size) // 40)))
                trazo = ImageOps.autocontrast(ImageChops.subtract(fondo, gris), cutoff=0.5)
                realce = ImageOps.invert(trazo)
                realce.thumbnail((a.lado, a.lado), Image.LANCZOS)
                realce.save(a.destino / f"pag{n:02d}_realce.jpg", quality=a.calidad)
            img.thumbnail((a.lado, a.lado), Image.LANCZOS)
            dst = a.destino / f"pag{n:02d}.jpg"
            img.save(dst, quality=a.calidad)
            aviso = "  (BAJA RESOLUCION: pida una foto mejor si es posible; si no, lea los recortes ampliados)" if max(original) < 1000 else ""
            print(f"  {src.name} {original} -> {dst.name} {img.size}{aviso}")
    print(f"Listo: {a.destino}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
