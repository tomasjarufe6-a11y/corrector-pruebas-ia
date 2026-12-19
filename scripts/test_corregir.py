#!/usr/bin/env python3
"""Pruebas automaticas de scripts/corregir.py.

Uso: python scripts/test_corregir.py
Trabaja en una carpeta temporal: no toca evaluaciones ni aprendizajes reales.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
SCRIPT = AQUI / "corregir.py"
PLANTILLAS = AQUI.parent / "plantillas"
fallas: list[str] = []


def correr(raiz: Path, *args: str) -> tuple[int, str]:
    env = {**os.environ, "CORRECION_RAIZ": str(raiz), "PYTHONIOENCODING": "utf-8"}
    r = subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True,
                       encoding="utf-8", env=env)
    return r.returncode, r.stdout + r.stderr


def ok(cond: bool, nombre: str, detalle: str = "") -> None:
    print(("  ok    " if cond else "  FALLA ") + nombre)
    if not cond:
        fallas.append(nombre + (": " + detalle[-400:] if detalle else ""))


def llenar(ruta: Path, puntajes: dict[str, float], **extra) -> None:
    corr = json.loads(ruta.read_text(encoding="utf-8"))
    for c in corr["criterios"]:
        p = puntajes.get(c["id"], c["max"])
        c.pop("nota_lectura", None)
        c.update(puntaje=p, evidencia="pag. 1", confianza="alta",
                 justificacion="" if p == c["max"] else "Falta el paso.")
        c.update(extra.get(c["id"], {}))
    corr["estado"] = "verificada"
    ruta.write_text(json.dumps(corr, ensure_ascii=False, indent=2), encoding="utf-8")


def main() -> int:
    tmp = Path(tempfile.mkdtemp(prefix="correccion_test_"))
    try:
        shutil.copytree(PLANTILLAS, tmp / "plantillas")
        ev = tmp / "evaluaciones" / "T1"

        print("Escalas de nota")
        for args, esperado in [
            (("nota", "55", "100"), "55"),
            (("nota", "72.5", "100"), "73"),
            (("nota", "60", "100", "--escala", "exigencia"), "4"),
            (("nota", "100", "100", "--escala", "exigencia"), "7"),
            (("nota", "0", "100", "--escala", "exigencia"), "1"),
            (("nota", "30", "100", "--escala", "exigencia"), "2.5"),
            (("nota", "80", "100", "--escala", "exigencia"), "5.5"),
            (("nota", "25", "50", "--escala", "exigencia", "--exigencia", "0.5"), "4"),
            (("nota", "35", "50", "--escala", "exigencia", "--nota-min", "1", "--nota-max", "10",
              "--nota-aprobacion", "6", "--exigencia", "0.7"), "6"),
        ]:
            cod, out = correr(tmp, *args)
            ok(cod == 0 and out.strip() == esperado, " ".join(args) + f" -> {esperado}", out)

        print("Evaluacion y pauta")
        cod, out = correr(tmp, "nueva", "T1", "--asignatura", "Algebra Lineal")
        ok(cod == 0 and (ev / "config.json").exists(), "nueva crea la evaluacion", out)
        cfg = json.loads((ev / "config.json").read_text(encoding="utf-8"))
        ok(cfg["escala"] == {"tipo": "directa", "nota_min": 0, "nota_max": 100, "nota_aprobacion": 55,
                             "decimales": 0}, "escala por defecto USM 0-100", str(cfg["escala"]))
        cod, out = correr(tmp, "nueva", "T1")
        ok(cod != 0, "nueva rechaza nombre repetido", out)
        cod, out = correr(tmp, "nueva", "T2", "--nota-max", "20")
        cfg2 = json.loads((tmp / "evaluaciones" / "T2" / "config.json").read_text(encoding="utf-8"))
        ok(cfg2["escala"]["nota_aprobacion"] == 11 and isinstance(cfg2["escala"]["nota_aprobacion"], int), "aprobacion proporcional si cambia nota_max", str(cfg2["escala"]))

        pauta = json.loads((PLANTILLAS / "pauta.ejemplo.json").read_text(encoding="utf-8"))
        mala = json.loads(json.dumps(pauta))
        mala["preguntas"][0]["criterios"][0]["puntaje"] = 6
        (ev / "pauta.json").write_text(json.dumps(mala), encoding="utf-8")
        cod, out = correr(tmp, "validar-pauta", "T1")
        ok(cod != 0 and "suman" in out, "validar-pauta detecta suma incorrecta", out)
        mala = json.loads(json.dumps(pauta))
        mala["preguntas"][1]["criterios"][0]["id"] = "P1.1"
        (ev / "pauta.json").write_text(json.dumps(mala), encoding="utf-8")
        cod, out = correr(tmp, "validar-pauta", "T1")
        ok(cod != 0 and "repetido" in out, "validar-pauta detecta id repetido", out)
        (ev / "pauta.json").write_text(json.dumps(pauta, ensure_ascii=False), encoding="utf-8")
        cod, out = correr(tmp, "validar-pauta", "T1")
        ok(cod == 0, "validar-pauta acepta la pauta de ejemplo", out)

        cod, out = correr(tmp, "nuevo-alumno", "T1", "A01")
        ok(cod != 0 and "confirmada" in out, "nuevo-alumno exige pauta confirmada", out)
        cod, out = correr(tmp, "resumen-pauta", "T1")
        ok(cod == 0 and "| P1.2 |" in out and "10: Un solo error" in out, "resumen-pauta", out)
        cod, out = correr(tmp, "confirmar-pauta", "T1")
        ok(cod == 0, "confirmar-pauta", out)
        con_inc = json.loads(json.dumps(pauta))
        con_inc["preguntas"][1]["incisos"] = {"a": 25, "b": 30}
        (tmp / "evaluaciones" / "T2" / "pauta.json").write_text(json.dumps(con_inc), encoding="utf-8")
        cod, out = correr(tmp, "validar-pauta", "T2")
        ok(cod != 0 and "inciso b" in out, "validar-pauta revisa sumas por inciso", out)
        cod, out = correr(tmp, "nota", "104", "110", "--base", "100")
        ok(out.strip() == "100", "base 100 en prueba de 110: tope", out)
        cod, out = correr(tmp, "nota", "66", "110", "--base", "100")
        ok(out.strip() == "66", "base 100 en prueba de 110: 66", out)
        cod, out = correr(tmp, "nota", "66", "110")
        ok(out.strip() == "60", "sin base: proporcional", out)

        print("Correccion")
        for al in ("A01", "A02"):
            cod, out = correr(tmp, "nuevo-alumno", "T1", al)
            ok(cod == 0, f"nuevo-alumno {al}", out)
        r1 = ev / "entregas" / "A01" / "correccion.json"
        cod, out = correr(tmp, "calcular", "T1", "A01")
        ok(cod != 0 and "sin puntaje" in out, "calcular rechaza correccion incompleta", out)

        llenar(r1, {"P1.2": 10, "P2.b.3": 5, "P2.b.4": 0})
        cod, out = correr(tmp, "calcular", "T1", "A01")
        ok(cod == 0 and "85/100" in out and "nota 85" in out, "calcular suma 85/100", out)
        res = json.loads(r1.read_text(encoding="utf-8"))["resultado"]
        ok([p["puntaje"] for p in res["por_pregunta"]] == [35, 50], "subtotales por pregunta", str(res))

        llenar(r1, {"P1.2": 7})
        cod, out = correr(tmp, "calcular", "T1", "A01")
        ok(cod != 0 and "no permitido" in out, "rechaza puntaje que no es nivel de la pauta", out)
        llenar(r1, {"P1.1": 9})
        cod, out = correr(tmp, "calcular", "T1", "A01")
        ok(cod != 0 and "fuera de" in out, "rechaza puntaje sobre el maximo", out)
        llenar(r1, {"P1.2": 10}, **{"P1.2": {"justificacion": ""}})
        cod, out = correr(tmp, "calcular", "T1", "A01")
        ok(cod != 0 and "justificacion" in out, "exige justificacion al descontar", out)
        llenar(r1, {"P1.2": 10}, **{"P1.2": {"confianza": "baja"}})
        cod, out = correr(tmp, "calcular", "T1", "A01")
        ok(cod != 0 and "revisar" in out, "confianza baja exige revisar", out)
        llenar(r1, {"P1.2": 10}, **{"P1.1": {"evidencia": ""}})
        cod, out = correr(tmp, "calcular", "T1", "A01")
        ok(cod != 0 and "evidencia" in out, "exige evidencia", out)

        llenar(r1, {}, **{"P1.1": {"nota_lectura": "x"}})
        cod, out = correr(tmp, "calcular", "T1", "A01")
        ok(cod != 0 and "no reconocidos" in out, "rechaza campos desconocidos", out)

        llenar(r1, {"P1.2": 10, "P2.b.3": 5, "P2.b.4": 0},
               **{"P2.b.3": {"confianza": "baja", "revisar": True, "motivo_revision": "lectura dudosa"}})
        r2 = ev / "entregas" / "A02" / "correccion.json"
        llenar(r2, {})
        cod, out = correr(tmp, "calcular", "T1")
        ok(cod == 0 and "[A02] 100/100" in out and "REVISAR: P2.b.3" in out, "calcular todo el lote", out)

        print("Segunda pasada")
        p2 = r1.with_name("correccion_pasada2.json")
        shutil.copy(r1, p2)
        cod, out = correr(tmp, "comparar", "T1", "A01")
        ok(cod == 0 and "sin discrepancias" in out, "comparar sin diferencias", out)
        llenar(p2, {"P1.2": 10, "P2.b.3": 5, "P2.b.4": 0}, **{"P2.b.3": {"revisar": False}})
        cod, out = correr(tmp, "comparar", "T1", "A01")
        ok("solo pasada1 lo marco" in out, "comparar avisa marcas de revision distintas", out)
        llenar(p2, {"P1.2": 5, "P2.b.3": 5, "P2.b.4": 0})
        cod, out = correr(tmp, "comparar", "T1", "A01")
        ok(cod == 2 and "P1.2" in out and "1 discrepancias" in out, "comparar detecta discrepancia", out)
        cod, out = correr(tmp, "calcular", "T1", "A01", "--archivo", "correccion_pasada2.json")
        ok(cod == 0 and "80/100" in out, "calcular sobre la segunda pasada", out)

        print("Lote")
        cod, out = correr(tmp, "consistencia", "T1")
        ok(cod == 0 and "## P1.2" in out and "A01" in out, "consistencia lista parciales", out)
        cod, out = correr(tmp, "exportar", "T1")
        res_dir = ev / "resultados"
        ok(cod == 0 and all((res_dir / f).exists() for f in
                            ("notas.csv", "detalle.csv", "revision.md", "informes/A01.md")), "exportar genera archivos", out)
        ok("A01;verificada;85;85;1" in (res_dir / "notas.csv").read_text(encoding="utf-8-sig"), "notas.csv correcto")
        ok("A01 / P2.b.3" in (res_dir / "revision.md").read_text(encoding="utf-8"), "cola de revision")

        print("Mejora continua")
        cod, out = correr(tmp, "corregir-humano", "T1", "A01", "P2.b.3", "10", "--motivo",
                          "Si lo justifica al margen", "--categoria", "omision", "--estaba-marcado")
        ok(cod == 0, "corregir-humano registra", out)
        cod, out = correr(tmp, "corregir-humano", "T1", "A01", "P1.2", "12", "--motivo",
                          "Error menor", "--categoria", "criterio")
        ok(cod == 0, "corregir-humano acepta valor intermedio del profesor", out)
        cod, out = correr(tmp, "corregir-humano", "T1", "A01", "P1.2", "99", "--motivo", "x", "--categoria", "criterio")
        ok(cod != 0, "corregir-humano rechaza fuera de rango", out)
        reg = (tmp / "aprendizajes" / "registro.jsonl").read_text(encoding="utf-8").splitlines()
        ok(len(reg) == 2 and json.loads(reg[0])["puntaje_modelo"] == 5 and json.loads(reg[0])["puntaje_humano"] == 10,
           "registro.jsonl guarda antes y despues")
        cod, out = correr(tmp, "calcular", "T1", "A01")
        ok(cod == 0 and "92/100" in out, "el puntaje humano manda en el total (92)", out)
        cod, out = correr(tmp, "aprobar", "T1", "--todos")
        ok(cod == 0, "aprobar --todos", out)
        cod, out = correr(tmp, "metricas")
        fila = next((l for l in out.splitlines() if l.startswith("| T1 ")), "")
        # 26 criterios (13 x 2 alumnos), 2 cambios -> 92.3 %; error total medio (5+2)/2 = 3.5; 1 sorpresa
        ok("| 2 | 26 | 92.3 | 3.5 / 100 | 2 | 1 |" in fila, "metricas: acuerdo, error y sorpresas", out)
        ok((tmp / "aprendizajes" / "metricas.md").exists(), "metricas.md escrito")
        cod, out = correr(tmp, "estado", "T1")
        ok(cod == 0 and "revisada_humano" in out, "estado", out)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    print()
    if fallas:
        print(f"{len(fallas)} FALLAS:")
        for f in fallas:
            print(" -", f)
        return 1
    print("Todas las pruebas pasaron.")
    return 0


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    sys.exit(main())
