#!/usr/bin/env python3
"""Genera la evaluacion de ejemplo EJEMPLO-AlgebraLineal.

Todo el contenido es propio: enunciado inventado, respuestas escritas con una
fuente de letra manuscrita y errores plantados a proposito. Sirve para mostrar el
revisor y las paginas anotadas sin usar pruebas de alumnos reales.

Uso: python validacion/generar_ejemplo.py     (requiere Pillow; fuente Ink Free de Windows)
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parent.parent
EV = "EJEMPLO-AlgebraLineal"
D = RAIZ / "evaluaciones" / EV
W, H = 1500, 2100
TINTA = (28, 40, 110)


def fuente(nombres, tam):
    for n in nombres:
        try:
            return ImageFont.truetype(n, tam)
        except OSError:
            pass
    return ImageFont.load_default()


F_IMP = fuente(["georgia.ttf", "times.ttf", "DejaVuSerif.ttf"], 34)
F_IMP_B = fuente(["georgiab.ttf", "timesbd.ttf", "DejaVuSerif-Bold.ttf"], 38)
F_MAN = fuente(["Inkfree.ttf", "segoepr.ttf", "comic.ttf"], 50)


class Hoja:
    def __init__(self, alumno):
        self.img = Image.new("RGB", (W, H), (253, 252, 249))
        self.d = ImageDraw.Draw(self.img)
        self.cajas = {}
        self.d.text((110, 80), "Álgebra Lineal · Certamen 1 (ejemplo)", font=F_IMP_B, fill=(20, 20, 20))
        self.d.text((110, 140), "Nombre:", font=F_IMP, fill=(20, 20, 20))
        self.d.line([250, 180, 900, 180], fill=(60, 60, 60), width=2)
        self.d.text((265, 124), alumno, font=F_MAN, fill=TINTA)
        self.d.line([110, 215, W - 110, 215], fill=(60, 60, 60), width=3)

    def impreso(self, y, texto, negrita=False):
        self.d.text((110, y), texto, font=F_IMP_B if negrita else F_IMP, fill=(20, 20, 20))

    @staticmethod
    def _letra(t):
        # la fuente manuscrita no trae estos simbolos: se escriben como lo haria un alumno
        return str(t).replace("−", "-").replace("→", "=>").replace("⁻¹", "^-1").replace("·", " . ")

    def mano(self, x, y, texto, clave=None):
        texto = self._letra(texto)
        self.d.text((x, y), texto, font=F_MAN, fill=TINTA)
        caja = self.d.textbbox((x, y), texto, font=F_MAN)
        if clave:
            self.cajas[clave] = caja
        return caja

    def matriz(self, x, y, filas, clave=None, sep=95):
        alto = 62 * len(filas)
        for i, fila in enumerate(filas):
            for j, v in enumerate(fila):
                self.d.text((x + 28 + j * sep, y + i * 62), self._letra(v), font=F_MAN, fill=TINTA)
        ancho = 40 + sep * len(filas[0])
        for xx, s in ((x, 1), (x + ancho, -1)):
            self.d.line([xx + 16 * s, y + 4, xx, y + 4, xx, y + alto + 6, xx + 16 * s, y + alto + 6], fill=TINTA, width=4)
        caja = (x - 6, y - 4, x + ancho + 6, y + alto + 14)
        if clave:
            self.cajas[clave] = caja
        return caja

    def frac(self, caja):
        x0, y0, x1, y1 = caja
        m = 0.012
        return {"x0": round(max(0, x0 / W - m), 3), "y0": round(max(0, y0 / H - m), 3),
                "x1": round(min(1, x1 / W + m), 3), "y1": round(min(1, y1 / H + m), 3)}


def enunciado(h: Hoja):
    h.impreso(250, "Problema 1 (50 puntos).", True)
    h.impreso(305, "Sea A la matriz de 2×2 con filas (2, 1) y (1, 3).")
    h.impreso(352, "(a) Calcule det(A).      (b) Calcule la inversa de A.")
    h.impreso(1080, "Problema 2 (50 puntos).", True)
    h.impreso(1135, "Sea B la matriz de 2×2 con filas (4, 1) y (2, 3).")
    h.impreso(1182, "Encuentre los valores propios de B y un vector propio para cada uno.")


def hoja_a01():
    h = Hoja("Alumno 01")
    enunciado(h)
    h.mano(130, 440, "a)  det A = 2·3 − 1·1 = 5")
    h.mano(130, 560, "b)  adj A =")
    h.matriz(480, 540, [["3", "1"], ["−1", "2"]], "adj")          # error: debia ser −1 arriba a la derecha
    h.mano(130, 760, "A⁻¹ = 1/5 ·")
    h.matriz(480, 740, [["3", "1"], ["−1", "2"]], "inv")
    h.mano(130, 1270, "det(B − λI) = (4−λ)(3−λ) − 2 = 0")
    h.mano(130, 1370, "λ² − 7λ + 10 = 0   →   λ = 2 ,  λ = 5")
    h.mano(130, 1500, "λ = 2:   (B − 2I)v = 0   →   2x + y = 0")
    h.mano(130, 1600, "v =")
    h.matriz(260, 1572, [["1"], ["2"]], "v2")                      # error: debia ser (1, −2)
    h.mano(130, 1790, "λ = 5:   −x + y = 0   →   v =")
    h.matriz(760, 1760, [["2"], ["2"]], "v5")                      # multiplo valido de (1, 1)
    return h


def hoja_a02():
    h = Hoja("Alumno 02")
    enunciado(h)
    h.mano(130, 440, "a)  det A = 6 − 1 = 5")
    h.mano(130, 560, "b)  A⁻¹ = 1/5 ·")
    h.matriz(560, 540, [["3", "−1"], ["−1", "2"]], "inv")
    h.mano(130, 1270, "(4−λ)(3−λ) − 2·1 = 0")
    h.mano(130, 1370, "λ² − 7λ + 10 = 0")
    h.mano(130, 1470, "(λ − 2)(λ − 5) = 0  →  λ = 2, 5", "vals")
    return h


PAUTA = {
    "evaluacion": EV, "asignatura": "Álgebra Lineal", "puntaje_total": 100,
    "reglas": {"arrastre_de_error": True, "metodos_alternativos": True,
               "resultado_sin_desarrollo": "solo_criterio_resultado", "notas": "Evaluación de ejemplo con contenido inventado."},
    "preguntas": [
        {"id": "P1", "titulo": "Determinante e inversa de una matriz de $2\\times 2$", "puntaje": 50,
         "incisos": {"a": 15, "b": 35},
         "enunciado": "Sea $A = \\begin{pmatrix} 2 & 1 \\\\ 1 & 3 \\end{pmatrix}$. (a) Calcule $\\det A$. (b) Calcule $A^{-1}$.",
         "solucion": "$\\det A = 5$. $\\operatorname{adj} A = \\begin{pmatrix} 3 & -1 \\\\ -1 & 2 \\end{pmatrix}$, $A^{-1} = \\frac{1}{5}\\begin{pmatrix} 3 & -1 \\\\ -1 & 2 \\end{pmatrix}$.",
         "criterios": [
             {"id": "P1.a.1", "descripcion": "Calcula $\\det A = 5$ mostrando el producto cruzado", "puntaje": 15, "tipo": "resultado"},
             {"id": "P1.b.1", "descripcion": "Escribe la matriz adjunta (o de cofactores traspuesta) $\\begin{pmatrix} 3 & -1 \\\\ -1 & 2 \\end{pmatrix}$", "puntaje": 15, "tipo": "procedimiento",
              "notas": "Un solo signo equivocado: 0, porque el criterio es la adjunta completa."},
             {"id": "P1.b.2", "descripcion": "Divide la adjunta por $\\det A$ y entrega $A^{-1}$", "puntaje": 20, "tipo": "resultado",
              "depende_de": ["P1.a.1", "P1.b.1"], "niveles": [{"puntaje": 10, "descripcion": "Divide por el determinante pero con un error nuevo en las entradas"}]}]},
        {"id": "P2", "titulo": "Valores y vectores propios", "puntaje": 50,
         "enunciado": "Sea $B = \\begin{pmatrix} 4 & 1 \\\\ 2 & 3 \\end{pmatrix}$. Encuentre los valores propios de $B$ y un vector propio para cada uno.",
         "solucion": "$\\det(B-\\lambda I) = \\lambda^2 - 7\\lambda + 10 = (\\lambda-2)(\\lambda-5)$. Para $\\lambda=2$: $v=(1,-2)$. Para $\\lambda=5$: $v=(1,1)$.",
         "criterios": [
             {"id": "P2.1", "descripcion": "Plantea $\\det(B - \\lambda I) = 0$", "puntaje": 10, "tipo": "planteamiento"},
             {"id": "P2.2", "descripcion": "Obtiene el polinomio característico $\\lambda^2 - 7\\lambda + 10$", "puntaje": 10, "tipo": "procedimiento", "depende_de": ["P2.1"]},
             {"id": "P2.3", "descripcion": "Encuentra los valores propios $\\lambda = 2$ y $\\lambda = 5$", "puntaje": 10, "tipo": "resultado", "depende_de": ["P2.2"]},
             {"id": "P2.4", "descripcion": "Entrega un vector propio para $\\lambda = 2$: cualquier múltiplo no nulo de $(1, -2)$", "puntaje": 10, "tipo": "resultado", "depende_de": ["P2.3"]},
             {"id": "P2.5", "descripcion": "Entrega un vector propio para $\\lambda = 5$: cualquier múltiplo no nulo de $(1, 1)$", "puntaje": 10, "tipo": "resultado", "depende_de": ["P2.3"]}]},
    ],
}


def crit(cid, pts, mx, evid, just="", conf="alta", **extra):
    c = {"id": cid, "puntaje": pts, "max": mx, "evidencia": evid, "justificacion": just, "confianza": conf,
         "revisar": False, "motivo_revision": ""}
    c.update(extra)
    return c


def correcciones(h1: Hoja, h2: Hoja):
    m = lambda h, k, tipo, nota, esc, deb: {"pagina": "pag01.jpg", **h.frac(h.cajas[k]), "tipo": tipo, "nota": nota,
                                            "escribio": esc, "debia": deb}
    a01 = {"alumno": "A01", "evaluacion": EV, "estado": "verificada", "paginas": [],
           "ubicaciones": {"P1": {"pagina": "pag01.jpg", "y": 0.11}, "P2": {"pagina": "pag01.jpg", "y": 0.51}},
           "comentario_general": "Los dos descuentos son errores de signo: conviene comprobar la adjunta y cada vector propio sustituyendo.",
           "criterios": [
               crit("P1.a.1", 15, 15, "Escribe $\\det A = 2\\cdot 3 - 1\\cdot 1 = 5$."),
               crit("P1.b.1", 0, 15, "Escribe $\\operatorname{adj} A = \\begin{pmatrix} 3 & 1 \\\\ -1 & 2 \\end{pmatrix}$.",
                    "En la adjunta, la entrada de arriba a la derecha debe cambiar de signo: es $-1$ y escribe $1$.", "alta",
                    tipo_error="calculo",
                    marcas=[m(h1, "adj", "error", "Entrada (1,2): escribe 1, corresponde −1",
                              "$\\begin{pmatrix} 3 & 1 \\\\ -1 & 2 \\end{pmatrix}$", "$\\begin{pmatrix} 3 & -1 \\\\ -1 & 2 \\end{pmatrix}$")]),
               crit("P1.b.2", 20, 20, "Escribe $A^{-1} = \\frac{1}{5}\\begin{pmatrix} 3 & 1 \\\\ -1 & 2 \\end{pmatrix}$.",
                    "Divide correctamente por $\\det A = 5$ su propia adjunta; el signo equivocado viene de P1.b.1 (arrastre desde P1.b.1).", "media",
                    revisar=True, puntaje_alternativo=0,
                    motivo_revision="¿Se otorga por arrastre? La inversa final es incorrecta solo por el signo ya descontado en la adjunta. Si se exige la inversa correcta, serían 0.",
                    marcas=[m(h1, "inv", "duda", "Mismo signo de la adjunta: ¿arrastre?",
                              "$\\frac{1}{5}\\begin{pmatrix} 3 & 1 \\\\ -1 & 2 \\end{pmatrix}$", "$\\frac{1}{5}\\begin{pmatrix} 3 & -1 \\\\ -1 & 2 \\end{pmatrix}$")]),
               crit("P2.1", 10, 10, "Escribe $\\det(B-\\lambda I) = (4-\\lambda)(3-\\lambda) - 2 = 0$."),
               crit("P2.2", 10, 10, "Escribe $\\lambda^2 - 7\\lambda + 10 = 0$."),
               crit("P2.3", 10, 10, "Escribe $\\lambda = 2$, $\\lambda = 5$."),
               crit("P2.4", 0, 10, "Para $\\lambda = 2$ plantea $2x + y = 0$ y responde $v = \\begin{pmatrix} 1 \\\\ 2 \\end{pmatrix}$.",
                    "Su propia ecuación $2x + y = 0$ da $y = -2x$; el vector $(1, 2)$ no la cumple: $2\\cdot 1 + 2 = 4 \\neq 0$.", "alta",
                    tipo_error="calculo",
                    marcas=[m(h1, "v2", "error", "No cumple 2x + y = 0: falta el signo menos",
                              "$\\begin{pmatrix} 1 \\\\ 2 \\end{pmatrix}$", "$\\begin{pmatrix} 1 \\\\ -2 \\end{pmatrix}$")]),
               crit("P2.5", 10, 10, "Para $\\lambda = 5$ plantea $-x + y = 0$ y responde $v = \\begin{pmatrix} 2 \\\\ 2 \\end{pmatrix}$, múltiplo de $(1, 1)$.", "", "alta",
                    marcas=[m(h1, "v5", "correcto", "Múltiplo de (1, 1): se acepta",
                              "$\\begin{pmatrix} 2 \\\\ 2 \\end{pmatrix}$", "$\\begin{pmatrix} 1 \\\\ 1 \\end{pmatrix}$ o cualquier múltiplo")]),
           ]}
    falta = h2.frac((130, 1560, 1100, 1700))
    a02 = {"alumno": "A02", "evaluacion": EV, "estado": "verificada", "paginas": [],
           "ubicaciones": {"P1": {"pagina": "pag01.jpg", "y": 0.11}, "P2": {"pagina": "pag01.jpg", "y": 0.51}},
           "comentario_general": "",
           "criterios": [
               crit("P1.a.1", 15, 15, "Escribe $\\det A = 6 - 1 = 5$."),
               crit("P1.b.1", 15, 15, "La adjunta aparece dentro de la inversa: $\\begin{pmatrix} 3 & -1 \\\\ -1 & 2 \\end{pmatrix}$."),
               crit("P1.b.2", 20, 20, "Escribe $A^{-1} = \\frac{1}{5}\\begin{pmatrix} 3 & -1 \\\\ -1 & 2 \\end{pmatrix}$."),
               crit("P2.1", 10, 10, "Escribe $(4-\\lambda)(3-\\lambda) - 2\\cdot 1 = 0$."),
               crit("P2.2", 10, 10, "Escribe $\\lambda^2 - 7\\lambda + 10 = 0$."),
               crit("P2.3", 10, 10, "Escribe $(\\lambda-2)(\\lambda-5) = 0 \\to \\lambda = 2, 5$."),
               crit("P2.4", 0, 10, "Después de los valores propios no hay más desarrollo.",
                    "No entrega vector propio para $\\lambda = 2$: la respuesta termina en los valores propios.", "alta", tipo_error="omision",
                    marcas=[{"pagina": "pag01.jpg", **falta, "tipo": "error", "nota": "Faltan los vectores propios",
                             "escribio": "(nada después de $\\lambda = 2, 5$)", "debia": "$v = \\begin{pmatrix} 1 \\\\ -2 \\end{pmatrix}$ para $\\lambda = 2$"}]),
               crit("P2.5", 0, 10, "Después de los valores propios no hay más desarrollo.",
                    "No entrega vector propio para $\\lambda = 5$.", "alta", tipo_error="omision",
                    marcas=[{"pagina": "pag01.jpg", **falta, "tipo": "error", "nota": "Falta el vector propio de λ = 5",
                             "escribio": "(nada)", "debia": "$v = \\begin{pmatrix} 1 \\\\ 1 \\end{pmatrix}$ para $\\lambda = 5$"}]),
           ]}
    return {"A01": a01, "A02": a02}


def correr(*args):
    r = subprocess.run([sys.executable, *map(str, args)], capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=RAIZ)
    print((r.stdout + r.stderr).strip()[-400:])
    if r.returncode not in (0, 2):
        sys.exit(f"fallo: {args}")


def main():
    if D.exists():
        shutil.rmtree(D)
    correr("scripts/corregir.py", "nueva", EV, "--asignatura", "Álgebra Lineal")
    (D / "pauta_original" / "LEEME.txt").write_text("Evaluación de ejemplo: la pauta se escribió directamente en pauta.json.\n", encoding="utf-8")
    (D / "pauta.json").write_text(json.dumps(PAUTA, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    correr("scripts/corregir.py", "validar-pauta", EV)
    correr("scripts/corregir.py", "confirmar-pauta", EV)
    hojas = {"A01": hoja_a01(), "A02": hoja_a02()}
    for al, h in hojas.items():
        orig = D / "fotos_recibidas"
        h.img.save(orig / f"{al}_hoja1.jpg", quality=92)
        tmp = D / "entregas" / al / "originales"
        tmp.mkdir(parents=True)
        shutil.copy(orig / f"{al}_hoja1.jpg", tmp / "01.jpg")
        correr("scripts/preparar_imagenes.py", tmp, D / "entregas" / al / "fotos", "--recortes", "3")
    for al, corr in correcciones(hojas["A01"], hojas["A02"]).items():
        (D / "entregas" / al / "correccion.json").write_text(json.dumps(corr, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        (D / "entregas" / al / "transcripcion.md").write_text(
            f"# Transcripción: {al} · {EV}\n\nPrueba de ejemplo generada por `validacion/generar_ejemplo.py`.\n", encoding="utf-8")
    (D / "decisiones.md").write_text(
        f"# Decisiones de corrección: {EV}\n\n## D-001 · P1.b.2 · supuesto\n**Regla:** Si la inversa hereda un error de la adjunta y la división por el determinante es correcta, se otorga por arrastre y se marca el primer caso para revisión.\n**Motivo:** El error ya se descontó en P1.b.1.\n**Aplicada a:** A01.\n", encoding="utf-8")
    correr("scripts/corregir.py", "calcular", EV)
    correr("scripts/corregir.py", "exportar", EV)
    correr("scripts/anotar.py", EV)


if __name__ == "__main__":
    main()
