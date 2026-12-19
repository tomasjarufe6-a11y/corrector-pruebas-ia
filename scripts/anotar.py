#!/usr/bin/env python3
"""Genera las pruebas corregidas como imagenes: cada pagina con los errores
encuadrados, numerados y unidos por una flecha a su explicacion en el margen.

Uso:
  python scripts/anotar.py <evaluacion> [alumno]

Salida: evaluaciones/<evaluacion>/resultados/corregidas/<alumno>/pagNN.jpg
Lee las 'marcas' de cada criterio en correccion.json. Requiere Pillow.
Los originales no se modifican.
"""
from __future__ import annotations

import argparse
import sys
import textwrap
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corregir as C  # noqa: E402

try:
    from PIL import Image, ImageDraw, ImageFont, ImageOps
except ImportError:
    sys.exit("Falta Pillow: pip install pillow")

COLOR = {"error": (179, 38, 30), "duda": (138, 83, 0), "correcto": (31, 107, 58)}
TINTA, GRIS, PAPEL, LINEA = (13, 43, 48), (74, 106, 112), (247, 249, 248), (214, 224, 221)


def fuente(tam: int, negrita=False):
    nombres = (["segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"] if negrita
               else ["segoeui.ttf", "arial.ttf", "DejaVuSans.ttf"])
    for n in nombres:
        try:
            return ImageFont.truetype(n, tam)
        except OSError:
            continue
    return ImageFont.load_default()


def anotar_alumno(d: Path, alumno: str, pauta: dict, config: dict) -> int:
    ruta, corr = C.cargar_alumno(d, alumno)
    if C.validar_correccion(corr, pauta):
        print(f"[{alumno}] correccion invalida: ejecute `calcular` primero.")
        return 0
    res = C.calcular(corr, pauta, config)
    crits = C.criterios_de(pauta)
    fotos = d / "entregas" / alumno / "fotos"
    paginas = sorted(fotos.glob("pag[0-9][0-9].*"))
    destino = d / "resultados" / "corregidas" / alumno
    destino.mkdir(parents=True, exist_ok=True)
    numero, n = {}, 0
    for c in corr["criterios"]:
        if c.get("marcas"):
            n += 1
            numero[c["id"]] = n

    for k, pag in enumerate(paginas):
        img = ImageOps.exif_transpose(Image.open(pag)).convert("RGB")
        w, h = img.size
        u = max(w, h) / 2000  # escala de trazos y letras
        margen = int(w * 0.46)
        cab = int(96 * u)
        lienzo = Image.new("RGB", (w + margen, h + cab), PAPEL)
        lienzo.paste(img, (0, cab))
        dib = ImageDraw.Draw(lienzo)
        f_t, f_n, f_s, f_b = fuente(int(34 * u), True), fuente(int(25 * u)), fuente(int(21 * u)), fuente(int(24 * u), True)

        # cabecera
        dib.rectangle([0, 0, w + margen, cab], fill=(6, 82, 92))
        dib.text((int(28 * u), int(26 * u)), f"{corr['evaluacion']}  ·  {alumno}  ·  página {k + 1} de {len(paginas)}",
                 font=f_t, fill=PAPEL)
        tot = f"{res['puntaje']} / {res['puntaje_max']}   nota {res['nota']}"
        dib.text((w + margen - int(28 * u) - dib.textlength(tot, font=f_t), int(26 * u)), tot, font=f_t, fill=PAPEL)
        dib.line([w, cab, w, h + cab], fill=LINEA, width=max(1, int(2 * u)))

        # notas de esta pagina, ordenadas de arriba hacia abajo
        notas = []
        for c in corr["criterios"]:
            for m in c.get("marcas") or []:
                if m.get("pagina") == pag.name:
                    notas.append((float(m["y0"]), c, m))
        notas.sort(key=lambda t: t[0])
        y_nota = cab + int(24 * u)
        x_nota = w + int(64 * u)
        ancho_txt = max(24, int((margen - 96 * u) / (12.5 * u)))
        radio = int(19 * u)
        for _, c, m in notas:
            col = COLOR.get(m.get("tipo"), COLOR["error"])
            x0, y0, x1, y1 = (int(float(m["x0"]) * w), cab + int(float(m["y0"]) * h),
                              int(float(m["x1"]) * w), cab + int(float(m["y1"]) * h))
            grosor = max(2, int(4 * u))
            dib.rounded_rectangle([x0, y0, x1, y1], radius=int(8 * u), outline=col, width=grosor)
            # texto de la nota
            pc = crits[c["id"]]
            pf = C.puntaje_final(c)
            titulo = f"{c['id']}   {pf} / {pc['puntaje']}"
            cuerpo = m.get("nota") or c.get("justificacion_humana") or c.get("justificacion") or c.get("motivo_revision") or ""
            lineas = textwrap.wrap(cuerpo, ancho_txt)[:7]
            alto = int(34 * u) + len(lineas) * int(29 * u) + int(18 * u)
            y_nota = max(y_nota, min(y0 - radio, h + cab - alto - int(10 * u)))
            # flecha: del borde derecho del recuadro al numero de la nota
            cx, cy = w + int(30 * u), y_nota + radio
            inicio = (x1 + grosor, (y0 + y1) // 2)
            dib.line([inicio, (w - int(14 * u), inicio[1]), (cx - radio, cy)], fill=col, width=max(2, int(3 * u)), joint="curve")
            p = int(11 * u)
            dib.polygon([(inicio[0], inicio[1]), (inicio[0] + p, inicio[1] - p // 2 - 1), (inicio[0] + p, inicio[1] + p // 2 + 1)], fill=col)
            dib.ellipse([cx - radio, cy - radio, cx + radio, cy + radio], fill=col)
            num = str(numero[c["id"]])
            dib.text((cx - dib.textlength(num, font=f_b) / 2, cy - int(15 * u)), num, font=f_b, fill=(255, 255, 255))
            # el numero va solo en el margen: junto al recuadro taparia lo que escribio el alumno
            dib.text((x_nota, y_nota), titulo, font=f_b, fill=col)
            for i, ln in enumerate(lineas):
                dib.text((x_nota, y_nota + int(36 * u) + i * int(29 * u)), ln, font=f_n, fill=TINTA)
            y_nota += alto

        # en la ultima pagina, resumen por pregunta
        if k == len(paginas) - 1:
            y = max(y_nota + int(20 * u), h + cab - int(40 * u) - len(res["por_pregunta"]) * int(30 * u))
            dib.text((x_nota, y - int(34 * u)), "Puntaje por pregunta", font=f_s, fill=GRIS)
            for rp in res["por_pregunta"]:
                dib.text((x_nota, y), f"{rp['id']}", font=f_n, fill=TINTA)
                t = f"{rp['puntaje']} / {rp['max']}"
                dib.text((w + margen - int(40 * u) - dib.textlength(t, font=f_n), y), t, font=f_n, fill=TINTA)
                y += int(30 * u)
        lienzo.save(destino / f"{pag.stem}.jpg", quality=90)
    print(f"[{alumno}] {len(paginas)} paginas anotadas en {destino}")
    return len(paginas)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("evaluacion")
    ap.add_argument("alumno", nargs="?")
    a = ap.parse_args()
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    try:
        d = C.dir_eval(a.evaluacion)
        pauta = C.cargar_pauta(d)
        config = C.leer_json(d / "config.json")
        for al in ([a.alumno] if a.alumno else C.alumnos_de(d)):
            try:
                anotar_alumno(d, al, pauta, config)
            except C.ErrorUso as e:
                print(f"[{al}] {e}")
    except C.ErrorUso as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
