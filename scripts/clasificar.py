#!/usr/bin/env python3
"""Ordena las fotos de un lote: a que alumno pertenece cada foto y que pagina es.

El profesor deja TODAS las fotos juntas en evaluaciones/<eval>/fotos_recibidas/.
El modelo mira cada foto y llena clasificacion.json; este script hace lo mecanico.

Uso:
  python scripts/clasificar.py preparar <eval> [--paginas N]
      Numera las fotos, genera miniaturas y recortes de encabezado para leerlas
      rapido, y crea clasificacion/clasificacion.json para llenar.
  python scripts/clasificar.py revisar <eval>
      Valida lo clasificado y muestra la tabla alumno / paginas / problemas.
  python scripts/clasificar.py aplicar <eval>
      Copia cada foto a entregas/<alumno>/originales/ en orden y deja las paginas
      listas en entregas/<alumno>/fotos/. No borra ni mueve las fotos recibidas.

Requiere Pillow. PDF: requiere ademas PyMuPDF (pip install pymupdf).
"""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corregir as C  # noqa: E402

try:
    from PIL import Image, ImageOps
except ImportError:
    sys.exit("Falta Pillow: pip install pillow")
try:
    import pillow_heif

    pillow_heif.register_heif_opener()
except ImportError:
    pass

EXT = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff", ".heic", ".heif"}
CONFIANZAS = ("alta", "media", "baja")


def natural(p: Path):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", p.name)]


def nombre_carpeta(nombre: str) -> str:
    """Nombre de alumno -> nombre de carpeta seguro (conserva letras, tildes y espacios)."""
    limpio = re.sub(r'[\\/:*?"<>|]+', " ", str(nombre)).strip(" .")
    limpio = re.sub(r"\s+", " ", limpio)
    if not limpio:
        raise C.ErrorUso("Hay una foto con 'alumno' vacio.")
    return limpio[:80]


def rutas(evaluacion: str):
    d = C.dir_eval(evaluacion)
    return d, d / "fotos_recibidas", d / "clasificacion"


def cmd_preparar(a):
    d, recibidas, cl = rutas(a.evaluacion)
    recibidas.mkdir(exist_ok=True)
    fuentes = sorted((p for p in recibidas.rglob("*") if p.is_file()), key=lambda p: natural(p.relative_to(recibidas)))
    pdfs = [p for p in fuentes if p.suffix.lower() == ".pdf"]
    if pdfs:
        # cada pagina de PDF pasa a ser una foto mas, junto al PDF
        try:
            import pymupdf as fitz
        except ImportError:
            try:
                import fitz
            except ImportError:
                raise C.ErrorUso("Hay PDF en fotos_recibidas: instale PyMuPDF (pip install pymupdf).")
        for pdf in pdfs:
            destino = pdf.with_suffix("")
            if destino.exists():
                continue
            destino.mkdir()
            with fitz.open(pdf) as doc:
                for i, pag in enumerate(doc, 1):
                    pag.get_pixmap(dpi=200).save(destino / f"{pdf.stem}_{i:03d}.png")
        fuentes = sorted((p for p in recibidas.rglob("*") if p.is_file()), key=lambda p: natural(p.relative_to(recibidas)))
    fotos = [p for p in fuentes if p.suffix.lower() in EXT]
    if not fotos:
        raise C.ErrorUso(f"No hay fotos en {recibidas}. Deje ahi todas las fotos del lote y repita.")
    (cl / "mini").mkdir(parents=True, exist_ok=True)
    (cl / "cabeceras").mkdir(exist_ok=True)
    ruta_json = cl / "clasificacion.json"
    previo = {}
    if ruta_json.exists():
        previo = {f["archivo"]: f for f in C.leer_json(ruta_json).get("fotos", [])}
    filas = []
    for n, src in enumerate(fotos, 1):
        rel = src.relative_to(recibidas).as_posix()
        try:
            img = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
        except Exception as e:
            print(f"  AVISO: no pude abrir {rel} ({e})")
            continue
        w, h = img.size
        mini = img.copy()
        mini.thumbnail((1100, 1100), Image.LANCZOS)
        mini.save(cl / "mini" / f"{n:03d}.jpg", quality=85)
        cab = img.crop((0, 0, w, int(h * 0.26)))
        f = min(2.5, 1800 / max(cab.size))
        if f > 1.1:
            cab = cab.resize((round(cab.width * f), round(cab.height * f)), Image.LANCZOS)
        cab.thumbnail((1800, 1800), Image.LANCZOS)
        cab.save(cl / "cabeceras" / f"{n:03d}.jpg", quality=90)
        ant = previo.get(rel, {})
        filas.append({"n": n, "archivo": rel, "alumno": ant.get("alumno"), "pagina": ant.get("pagina"),
                      "confianza": ant.get("confianza"), "nota": ant.get("nota", "")})
    config = C.leer_json(d / "config.json")
    if a.paginas:
        config["paginas_por_prueba"] = a.paginas
        C.escribir_json(d / "config.json", config)
    C.escribir_json(ruta_json, {"evaluacion": a.evaluacion, "paginas_por_prueba": config.get("paginas_por_prueba"),
                                "confirmada": None, "fotos": filas})
    print(f"{len(filas)} fotos numeradas. Para cada una hay:")
    print(f"  encabezado ampliado: {cl / 'cabeceras'}\\NNN.jpg   (nombre, RUT o rol, numero de pagina)")
    print(f"  pagina completa:     {cl / 'mini'}\\NNN.jpg")
    print(f"Llene 'alumno', 'pagina' y 'confianza' de cada foto en {ruta_json}")
    print("Para comparar letra o leer un detalle: python scripts/zoom.py <foto en fotos_recibidas> x0 y0 x1 y1 -o <salida>")
    if not config.get("paginas_por_prueba"):
        print("AVISO: no se indico cuantas paginas tiene cada prueba (--paginas N); sin eso no se detectan paginas faltantes.")
    return 0


def analizar(evaluacion: str):
    d, recibidas, cl = rutas(evaluacion)
    datos = C.leer_json(cl / "clasificacion.json")
    esperadas = datos.get("paginas_por_prueba")
    err, avisos, por_alumno = [], [], {}
    for f in datos.get("fotos", []):
        ref = f"foto {f.get('n'):03d} ({f.get('archivo')})"
        if f.get("alumno") in (None, ""):
            err.append(f"{ref}: sin alumno. Si no es una hoja de prueba use alumno \"DESCARTAR\" y diga por que en 'nota'.")
            continue
        if str(f["alumno"]).upper() == "DESCARTAR":
            if not str(f.get("nota", "")).strip():
                err.append(f"{ref}: marcada DESCARTAR sin 'nota' que explique por que.")
            continue
        if not isinstance(f.get("pagina"), int) or f["pagina"] < 1:
            err.append(f"{ref}: 'pagina' debe ser un entero desde 1.")
            continue
        if f.get("confianza") not in CONFIANZAS:
            err.append(f"{ref}: 'confianza' debe ser una de {CONFIANZAS}.")
        if f.get("confianza") == "baja" and not str(f.get("nota", "")).strip():
            err.append(f"{ref}: confianza baja exige 'nota' con el motivo.")
        if not (recibidas / f["archivo"]).is_file():
            err.append(f"{ref}: el archivo ya no esta en fotos_recibidas.")
        por_alumno.setdefault(nombre_carpeta(f["alumno"]), []).append(f)
    tabla = []
    for al, fs in sorted(por_alumno.items()):
        pags = sorted(x["pagina"] for x in fs)
        problemas = []
        rep = sorted({p for p in pags if pags.count(p) > 1})
        if rep:
            problemas.append("pagina repetida: " + ", ".join(map(str, rep)))
        tope = esperadas or (max(pags) if pags else 0)
        faltan = [p for p in range(1, tope + 1) if p not in pags]
        if faltan:
            problemas.append("falta pagina: " + ", ".join(map(str, faltan)))
        if esperadas and any(p > esperadas for p in pags):
            problemas.append(f"pagina mayor que {esperadas}")
        dudas = [x for x in fs if x.get("confianza") in ("media", "baja")]
        if dudas:
            problemas.append("por confirmar: " + ", ".join(f"{x['n']:03d}" for x in dudas))
        tabla.append((al, pags, problemas, fs))
    # nombres que parecen el mismo alumno escrito distinto
    claves = {}
    for al in por_alumno:
        k = re.sub(r"[^a-z]", "", al.lower().translate(str.maketrans("áéíóúüñ", "aeiouun")))
        claves.setdefault("".join(sorted(k)), []).append(al)
    for grupo in claves.values():
        if len(grupo) > 1:
            avisos.append("Posible mismo alumno con dos escrituras: " + " / ".join(grupo))
    # alumnos distintos que comparten dos palabras del nombre: riesgo de cruzar sus hojas
    palabras = {al: {w for w in re.findall(r"\w+", al.lower()) if len(w) > 2} for al in por_alumno}
    nombres = sorted(por_alumno)
    for i, x in enumerate(nombres):
        for y in nombres[i + 1:]:
            if len(palabras[x] & palabras[y]) >= 2:
                avisos.append(f"Nombres parecidos, revise que sus hojas no esten cruzadas: {x} / {y}")
    descartadas = [f for f in datos.get("fotos", []) if str(f.get("alumno", "")).upper() == "DESCARTAR"]
    return datos, err, avisos, tabla, descartadas


def cmd_revisar(a):
    d, _, cl = rutas(a.evaluacion)
    datos, err, avisos, tabla, descartadas = analizar(a.evaluacion)
    L = [f"# Clasificacion de fotos - {a.evaluacion}", "",
         f"{len(datos.get('fotos', []))} fotos, {len(tabla)} alumnos"
         + (f", {datos['paginas_por_prueba']} paginas por prueba." if datos.get("paginas_por_prueba") else "."), "",
         "| Alumno | Paginas | Fotos | Observaciones |", "|---|---|---|---|"]
    con_problema = 0
    for al, pags, problemas, fs in tabla:
        con_problema += bool(problemas)
        fotos = ", ".join(f"{x['n']:03d}" for x in sorted(fs, key=lambda x: x["pagina"]))
        L.append(f"| {al} | {len(pags)} | {fotos} | {'; '.join(problemas) if problemas else 'ok'} |")
    por_conf = [f for _, _, _, fs in tabla for f in fs if f.get("confianza") in ("media", "baja")]
    if por_conf:
        L += ["", "## Fotos por confirmar (asignadas sin nombre en la hoja)", ""]
        L += [f"- {f['n']:03d} -> {f['alumno']}, pag. {f['pagina']} (confianza {f['confianza']}): {f.get('nota', '')}"
              for f in sorted(por_conf, key=lambda f: (f["confianza"] != "baja", f["n"]))]
    if descartadas:
        L += ["", "## Fotos descartadas", ""] + [f"- {f['n']:03d} ({f['archivo']}): {f.get('nota', '')}" for f in descartadas]
    if avisos:
        L += ["", "## Avisos", ""] + [f"- {x}" for x in avisos]
    if err:
        L += ["", "## Errores que impiden aplicar", ""] + [f"- {x}" for x in err]
    (cl / "resumen.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    incompletos = sum(1 for _, _, problemas, _ in tabla if any(p.startswith(("falta", "pagina")) for p in problemas))
    print(f"\n{len(tabla) - incompletos} de {len(tabla)} alumnos con sus paginas completas; "
          f"{len(por_conf)} fotos por confirmar; {len(err)} errores.")
    return 1 if err else 0


def cmd_aplicar(a):
    d, recibidas, cl = rutas(a.evaluacion)
    datos, err, avisos, tabla, _ = analizar(a.evaluacion)
    if err:
        raise C.ErrorUso("La clasificacion tiene errores; ejecute `revisar` y corrijalos:\n  - " + "\n  - ".join(err[:8]))
    pendientes = [al for al, _, problemas, _ in tabla if any(p.startswith(("pagina repetida", "pagina mayor")) for p in problemas)]
    if pendientes and not a.forzar:
        raise C.ErrorUso("Hay alumnos con paginas repetidas o fuera de rango: " + ", ".join(pendientes)
                         + ". Corrija clasificacion.json, o use --forzar si el profesor lo acepto.")
    try:
        pauta = C.cargar_pauta(d)
    except C.ErrorUso:
        pauta = None
    preparar = Path(__file__).resolve().parent / "preparar_imagenes.py"
    for al, pags, problemas, fs in tabla:
        da = d / "entregas" / al
        orig = da / "originales"
        if orig.exists():
            shutil.rmtree(orig)
        orig.mkdir(parents=True)
        for k, f in enumerate(sorted(fs, key=lambda x: (x["pagina"], x["n"])), 1):
            src = recibidas / f["archivo"]
            shutil.copy2(src, orig / f"{k:02d}{src.suffix.lower()}")
        fotos = da / "fotos"
        if fotos.exists():
            shutil.rmtree(fotos)
        r = subprocess.run([sys.executable, str(preparar), str(orig), str(fotos), "--recortes", "3"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode != 0:
            print(f"[{al}] ERROR al preparar imagenes: {r.stdout[-300:]}{r.stderr[-300:]}")
            continue
        baja = "BAJA RESOLUCION" in r.stdout
        if pauta and pauta.get("confirmada") and not (da / "correccion.json").exists():
            C.escribir_json(da / "correccion.json", C.esqueleto(pauta, al, a.evaluacion))
        print(f"[{al}] {len(fs)} paginas" + ("  (baja resolucion)" if baja else "")
              + (f"  | {'; '.join(problemas)}" if problemas else ""))
    datos["confirmada"] = C.ahora()
    C.escribir_json(cl / "clasificacion.json", datos)
    print(f"\nListo: {len(tabla)} carpetas en {d / 'entregas'}. Las fotos recibidas quedaron intactas.")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("preparar")
    p.add_argument("evaluacion")
    p.add_argument("--paginas", type=int, help="paginas que tiene cada prueba")
    p.set_defaults(f=cmd_preparar)
    p = sp.add_parser("revisar")
    p.add_argument("evaluacion")
    p.set_defaults(f=cmd_revisar)
    p = sp.add_parser("aplicar")
    p.add_argument("evaluacion")
    p.add_argument("--forzar", action="store_true")
    p.set_defaults(f=cmd_aplicar)
    a = ap.parse_args()
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    try:
        return a.f(a) or 0
    except C.ErrorUso as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
