#!/usr/bin/env python3
"""Compara corridas de validacion contra los puntajes oficiales guardados en _verdad/.

Uso:
  python validacion/medir.py [prefijo ...]      (por defecto: AP- F3- en evaluaciones/ y corridas/)

Por cada evaluacion informa, criterio por criterio, si el puntaje del modelo
coincide con el oficial, si el error estaba marcado para revision y su direccion.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent


def cargar_verdad() -> dict:
    """{evaluacion_base: {alumno: [puntaje por criterio, en orden de pauta]}}"""
    v = {}
    ap = AQUI / "_verdad" / "ap_bc25.json"
    if ap.exists():
        for ev, als in json.loads(ap.read_text(encoding="utf-8")).items():
            v[ev] = {a: d["puntos"] for a, d in als.items()}
    cm = AQUI / "_verdad" / "checkmat_puntajes.json"
    if cm.exists():
        for al, p in json.loads(cm.read_text(encoding="utf-8")).items():
            tarea = "T" + "_".join(al[1:].split("_")[:2])
            v.setdefault(tarea, {})[al] = [p]
    return v


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    prefijos = sys.argv[1:] or ["AP-", "F3-"]
    verdad = cargar_verdad()
    tot = {"crit": 0, "ok": 0, "indulgente": 0, "severo": 0, "marcados": 0, "oculto": 0,
           "alumnos": 0, "total_ok": 0, "abs": 0.0}
    dirs = [d for base in (RAIZ / "evaluaciones", AQUI / "corridas") if base.exists()
            for d in sorted(base.iterdir()) if d.is_dir() and any(d.name.startswith(p) for p in prefijos)]
    for d in dirs:
        base = d.name.split("-", 1)[1]
        if base not in verdad:
            continue
        lineas = []
        for ruta in sorted(d.glob("entregas/*/correccion.json")):
            corr = json.loads(ruta.read_text(encoding="utf-8"))
            al = corr["alumno"]
            if al not in verdad[base]:
                continue
            real = verdad[base][al]
            crits = corr["criterios"]
            if len(crits) != len(real):
                lineas.append(f"  {al}: {len(crits)} criterios, la verdad tiene {len(real)}: no comparable")
                continue
            mod = [c["puntaje"] for c in crits]
            marc = [bool(c.get("motivo_revision")) for c in crits]
            difs = []
            for c, m, r, mk in zip(crits, mod, real, marc):
                tot["crit"] += 1
                tot["marcados"] += mk
                if m == r:
                    tot["ok"] += 1
                else:
                    tot["indulgente" if m > r else "severo"] += 1
                    tot["oculto"] += not mk
                    alt = c.get("puntaje_alternativo")
                    difs.append(f"{c['id']}: modelo {m}, oficial {r}{' [marcado' + (', alt ' + str(alt) if alt is not None else '') + ']' if mk else ' [SIN MARCAR]'}")
            tot["alumnos"] += 1
            tot["total_ok"] += sum(mod) == sum(real)
            tot["abs"] += abs(sum(mod) - sum(real))
            lineas.append(f"  {al}: modelo {sum(mod)} / oficial {sum(real)}"
                          + (f"  ({sum(marc)} marcados)" if any(marc) else "")
                          + ("".join("\n      - " + x for x in difs)))
        if lineas:
            print(d.name)
            print("\n".join(lineas))
    if tot["crit"]:
        n = tot["crit"]
        print(f"\nTOTAL: {tot['ok']}/{n} criterios iguales al oficial ({100 * tot['ok'] / n:.1f}%)"
              f" | indulgentes {tot['indulgente']}, severos {tot['severo']}"
              f" | errores sin marcar {tot['oculto']} | criterios marcados {tot['marcados']} ({100 * tot['marcados'] / n:.0f}%)")
        print(f"       {tot['total_ok']}/{tot['alumnos']} alumnos con total exacto"
              f" | diferencia media por alumno {tot['abs'] / tot['alumnos']:.2f} puntos")
    else:
        print("No hay corridas que comparar.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
