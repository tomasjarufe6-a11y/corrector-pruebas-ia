#!/usr/bin/env python3
"""Revisor web local: muestra cada prueba corregida con sus marcas y deja al
profesor aceptar o cambiar cada puntaje. Todo queda guardado en la carpeta.

Uso:
  python scripts/revisor.py            (abre http://127.0.0.1:8765 en el navegador)
  python scripts/revisor.py --puerto 9000 --sin-navegador

Solo escucha en este computador (127.0.0.1). Usa solo la biblioteca estandar.
Detener: Ctrl+C.
"""
from __future__ import annotations

import argparse
import json
import mimetypes
import re
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corregir as C  # noqa: E402

WEB = C.RAIZ / "revisor"
NOMBRE = re.compile(r"^[\w][\w .,'\-]{0,80}$", re.UNICODE)
CANDADO = threading.Lock()


def ok_nombre(x: str) -> str:
    if not NOMBRE.match(x) or ".." in x:
        raise C.ErrorUso(f"Nombre no valido: {x}")
    return x


def resumen_alumno(d: Path, alumno: str, pauta: dict | None) -> dict:
    ruta = d / "entregas" / alumno / "correccion.json"
    base = {"alumno": alumno, "estado": "sin_corregir", "puntaje": None, "nota": None,
            "por_revisar": 0, "descuentos": 0, "cambios": 0}
    if not ruta.exists() or pauta is None:
        return base
    try:
        corr = C.leer_json(ruta)
    except C.ErrorUso:
        return {**base, "estado": "invalida"}
    res = corr.get("resultado") or {}
    crits = corr.get("criterios", [])
    base.update(
        estado=corr.get("estado", "borrador"), puntaje=res.get("puntaje"), nota=res.get("nota"),
        puntaje_max=res.get("puntaje_max"),
        por_revisar=sum(1 for c in crits if c.get("revisar") and c.get("puntaje_humano") is None),
        descuentos=sum(1 for c in crits if c.get("puntaje") is not None
                       and C.D(C.puntaje_final(c)) < C.D(c.get("max", 0))),
        cambios=sum(1 for c in crits if c.get("puntaje_humano") is not None
                    and c.get("puntaje") is not None and C.D(c["puntaje_humano"]) != C.D(c["puntaje"])),
    )
    return base


def api_evaluaciones() -> list[dict]:
    out = []
    if not C.DIR_EVAL.exists():
        return out
    for d in sorted(p for p in C.DIR_EVAL.iterdir() if p.is_dir()):
        try:
            config = C.leer_json(d / "config.json")
        except C.ErrorUso:
            continue
        try:
            pauta = C.cargar_pauta(d)
        except C.ErrorUso:
            pauta = None
        als = [resumen_alumno(d, a, pauta) for a in C.alumnos_de(d)]
        out.append({
            "nombre": d.name, "asignatura": config.get("asignatura", ""), "creada": config.get("creada", ""),
            "puntaje_total": pauta.get("puntaje_total") if pauta else None,
            "pauta_ok": pauta is not None, "alumnos": len(als),
            "corregidos": sum(1 for a in als if a["estado"] in ("verificada", "revisada_humano")),
            "revisados": sum(1 for a in als if a["estado"] == "revisada_humano"),
            "por_revisar": sum(a["por_revisar"] for a in als),
        })
    out.sort(key=lambda e: e["creada"], reverse=True)
    return out


def api_evaluacion(nombre: str) -> dict:
    d = C.dir_eval(ok_nombre(nombre))
    config = C.leer_json(d / "config.json")
    pauta = C.cargar_pauta(d)
    return {"nombre": d.name, "config": config, "pauta": pauta,
            "alumnos": [resumen_alumno(d, a, pauta) for a in C.alumnos_de(d)]}


def api_alumno(nombre: str, alumno: str) -> dict:
    d = C.dir_eval(ok_nombre(nombre))
    pauta = C.cargar_pauta(d)
    config = C.leer_json(d / "config.json")
    ruta, corr = C.cargar_alumno(d, ok_nombre(alumno))
    errores = C.validar_correccion(corr, pauta)
    if not errores:
        corr["resultado"] = C.calcular(corr, pauta, config)
    fotos = d / "entregas" / alumno / "fotos"
    paginas = sorted(p.name for p in fotos.glob("pag[0-9][0-9].*")) if fotos.is_dir() else []
    tr = d / "entregas" / alumno / "transcripcion.md"
    return {"correccion": corr, "paginas": paginas, "errores": errores,
            "transcripcion": tr.read_text(encoding="utf-8") if tr.exists() else "",
            "resumen": resumen_alumno(d, alumno, pauta)}


class Manejador(BaseHTTPRequestHandler):
    server_version = "RevisorCorreccion/1"

    def log_message(self, fmt, *args):  # silencio en consola
        pass

    # ------------------------------------------------------------ respuestas
    def _json(self, datos, codigo=200):
        cuerpo = json.dumps(datos, ensure_ascii=False).encode("utf-8")
        self.send_response(codigo)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(cuerpo)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(cuerpo)

    def _archivo(self, ruta: Path, raiz: Path, cache="no-cache"):
        try:
            ruta = ruta.resolve()
            ruta.relative_to(raiz.resolve())
        except (ValueError, OSError):
            return self._json({"error": "Ruta no permitida"}, 403)
        if not ruta.is_file():
            return self._json({"error": "No existe"}, 404)
        datos = ruta.read_bytes()
        tipo = mimetypes.guess_type(ruta.name)[0] or "application/octet-stream"
        if tipo.startswith("text/") or tipo in ("application/javascript", "application/json"):
            tipo += "; charset=utf-8"
        self.send_response(200)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(datos)))
        self.send_header("Cache-Control", cache)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(datos)

    def _local(self) -> bool:
        """Rechaza pedidos que no vengan de esta misma pagina (otra web no puede escribir aqui)."""
        host = self.headers.get("Host", "")
        if host.split(":")[0] not in ("127.0.0.1", "localhost"):
            return False
        origen = self.headers.get("Origin")
        return origen is None or urlparse(origen).netloc == host

    # ------------------------------------------------------------------ GET
    def do_GET(self):
        if not self._local():
            return self._json({"error": "Solo acceso local"}, 403)
        partes = [unquote(p) for p in urlparse(self.path).path.split("/") if p]
        try:
            if not partes:
                return self._archivo(WEB / "index.html", WEB)
            if partes[0] == "api":
                if partes[1:] == ["evaluaciones"]:
                    return self._json(api_evaluaciones())
                if len(partes) == 3 and partes[1] == "eval":
                    return self._json(api_evaluacion(partes[2]))
                if len(partes) == 5 and partes[1] == "eval" and partes[3] == "alumno":
                    return self._json(api_alumno(partes[2], partes[4]))
                return self._json({"error": "No existe"}, 404)
            if partes[0] == "img" and len(partes) == 4:
                e, a, f = (ok_nombre(x) for x in partes[1:])
                raiz = C.DIR_EVAL / e / "entregas" / a / "fotos"
                return self._archivo(raiz / f, raiz, cache="max-age=3600")
            return self._archivo(WEB.joinpath(*partes), WEB)
        except C.ErrorUso as e:
            return self._json({"error": str(e)}, 400)
        except Exception as e:  # no botar el servidor por un archivo malo
            return self._json({"error": f"Error interno: {e}"}, 500)

    # ----------------------------------------------------------------- POST
    def do_POST(self):
        if not self._local() or "application/json" not in self.headers.get("Content-Type", ""):
            return self._json({"error": "Pedido no permitido"}, 403)
        partes = [unquote(p) for p in urlparse(self.path).path.split("/") if p]
        try:
            largo = int(self.headers.get("Content-Length", "0"))
            if largo > 100_000:
                return self._json({"error": "Pedido demasiado grande"}, 413)
            cuerpo = json.loads(self.rfile.read(largo) or b"{}")
            if len(partes) < 6 or partes[:2] != ["api", "eval"] or partes[3] != "alumno":
                return self._json({"error": "No existe"}, 404)
            e, a, accion = ok_nombre(partes[2]), ok_nombre(partes[4]), partes[5]
            with CANDADO:
                if accion == "criterio" and len(partes) == 7:
                    C.registrar_correccion_humana(e, a, partes[6], cuerpo.get("puntaje"),
                                                  cuerpo.get("motivo", ""), cuerpo.get("categoria", "otro"))
                elif accion == "restaurar" and len(partes) == 7:
                    C.quitar_correccion_humana(e, a, partes[6])
                elif accion == "aprobar":
                    C.aprobar_alumno(e, a, bool(cuerpo.get("aprobado", True)))
                else:
                    return self._json({"error": "No existe"}, 404)
            return self._json(api_alumno(e, a))
        except C.ErrorUso as err:
            return self._json({"error": str(err)}, 400)
        except (ValueError, json.JSONDecodeError):
            return self._json({"error": "Pedido mal formado"}, 400)
        except Exception as err:
            return self._json({"error": f"Error interno: {err}"}, 500)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--puerto", type=int, default=8765)
    ap.add_argument("--sin-navegador", action="store_true")
    a = ap.parse_args()
    if not (WEB / "index.html").exists():
        sys.exit(f"Falta {WEB / 'index.html'}")
    mimetypes.add_type("font/woff2", ".woff2")
    mimetypes.add_type("application/javascript", ".js")
    try:
        servidor = ThreadingHTTPServer(("127.0.0.1", a.puerto), Manejador)
    except OSError as e:
        sys.exit(f"No pude abrir el puerto {a.puerto} ({e}). Pruebe --puerto 8766.")
    url = f"http://127.0.0.1:{a.puerto}/"
    print(f"Revisor en {url}  (Ctrl+C para detener)")
    if not a.sin_navegador:
        threading.Timer(0.6, webbrowser.open, args=(url,)).start()
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nRevisor detenido.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
