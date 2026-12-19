#!/usr/bin/env python3
"""Herramienta de apoyo para la correccion de pruebas.

El modelo JUZGA; este script hace todo lo mecanico: valida la pauta, suma
puntajes, calcula la nota, compara pasadas, exporta y registra aprendizajes.
Solo usa la biblioteca estandar de Python 3.9+.

Uso: python scripts/corregir.py <comando> [opciones]   (ver --help)
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import random
import json
import os
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

# CORRECION_RAIZ permite apuntar a otra carpeta (lo usan las pruebas automaticas).
RAIZ = Path(os.environ.get("CORRECION_RAIZ") or Path(__file__).resolve().parent.parent)
DIR_EVAL = RAIZ / "evaluaciones"
DIR_APR = RAIZ / "aprendizajes"
REGISTRO = DIR_APR / "registro.jsonl"
CONFIANZAS = ("alta", "media", "baja")
CAMPOS_CRITERIO = {"id", "puntaje", "max", "evidencia", "justificacion", "confianza", "revisar",
                   "motivo_revision", "puntaje_humano", "justificacion_humana", "categoria_humana", "marcas",
                   "puntaje_alternativo", "tipo_error"}
TIPOS_ERROR = ("conceptual", "procedimiento", "calculo", "notacion", "lectura_enunciado", "omision")
TIPOS_MARCA = ("error", "duda", "correcto")
CATEGORIAS = ("lectura", "criterio", "pauta", "matematica", "omision", "otro")
ESTADOS = ("borrador", "verificada", "revisada_humano")


class ErrorUso(Exception):
    pass


# ---------------------------------------------------------------- utilidades
def leer_json(ruta: Path):
    if not ruta.exists():
        raise ErrorUso(f"No existe {ruta}")
    try:
        return json.loads(ruta.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as e:
        raise ErrorUso(f"JSON invalido en {ruta}: {e}")


def escribir_json(ruta: Path, datos) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(datos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def D(x) -> Decimal:
    return Decimal(str(x))


def num(x: Decimal):
    """Decimal -> int si es entero, si no float (para JSON y pantalla)."""
    return int(x) if x == x.to_integral_value() else float(x)


def redondear(x: Decimal, decimales: int) -> Decimal:
    return x.quantize(Decimal(1).scaleb(-decimales), rounding=ROUND_HALF_UP)


def dir_eval(nombre: str) -> Path:
    d = DIR_EVAL / nombre
    if not d.is_dir():
        disponibles = sorted(p.name for p in DIR_EVAL.glob("*") if p.is_dir()) if DIR_EVAL.exists() else []
        raise ErrorUso(f"No existe la evaluacion '{nombre}'. Disponibles: {disponibles or 'ninguna'}")
    return d


def alumnos_de(d: Path) -> list[str]:
    e = d / "entregas"
    return sorted(p.name for p in e.glob("*") if p.is_dir()) if e.exists() else []


def ahora() -> str:
    return dt.datetime.now().isoformat(timespec="seconds")


# --------------------------------------------------------------------- pauta
def criterios_de(pauta: dict) -> dict[str, dict]:
    """Devuelve {id_criterio: criterio + 'pregunta'} en orden de pauta."""
    out: dict[str, dict] = {}
    for p in pauta.get("preguntas", []):
        for c in p.get("criterios", []):
            out[c["id"]] = {**c, "pregunta": p["id"]}
    return out


def validar_pauta(pauta: dict) -> list[str]:
    err: list[str] = []
    if "puntaje_total" not in pauta:
        err.append("Falta 'puntaje_total'.")
    preguntas = pauta.get("preguntas")
    if not isinstance(preguntas, list) or not preguntas:
        return err + ["Falta la lista 'preguntas'."]
    vistos: set[str] = set()
    suma_total = Decimal(0)
    for p in preguntas:
        pid = p.get("id")
        if not pid:
            err.append("Hay una pregunta sin 'id'.")
            continue
        if pid in vistos:
            err.append(f"Id repetido: {pid}")
        vistos.add(pid)
        if "puntaje" not in p:
            err.append(f"{pid}: falta 'puntaje'.")
            continue
        crits = p.get("criterios") or []
        if not crits:
            err.append(f"{pid}: no tiene criterios.")
        suma = Decimal(0)
        for c in crits:
            cid = c.get("id")
            if not cid:
                err.append(f"{pid}: criterio sin 'id'.")
                continue
            if cid in vistos:
                err.append(f"Id repetido: {cid}")
            vistos.add(cid)
            if not str(c.get("descripcion", "")).strip():
                err.append(f"{cid}: falta 'descripcion'.")
            try:
                pc = D(c["puntaje"])
                if pc <= 0:
                    err.append(f"{cid}: el puntaje debe ser positivo.")
                suma += pc
            except Exception:
                err.append(f"{cid}: 'puntaje' ausente o no numerico.")
                continue
            for nivel in c.get("niveles", []) or []:
                try:
                    if not (0 <= D(nivel["puntaje"]) <= pc):
                        err.append(f"{cid}: nivel con puntaje fuera de 0..{pc}.")
                except Exception:
                    err.append(f"{cid}: nivel mal formado (requiere 'puntaje' y 'descripcion').")
        for inc, pts in (p.get("incisos") or {}).items():
            pref = f"{pid}.{inc}."
            s_inc = sum((D(c["puntaje"]) for c in crits if str(c.get("id", "")).startswith(pref)
                         and "puntaje" in c), Decimal(0))
            if s_inc != D(pts):
                err.append(f"{pid}: los criterios del inciso {inc} ({pref}*) suman {s_inc} pero el inciso vale {pts}.")
        if not p.get("bonus"):
            suma_total += D(p["puntaje"])
        if suma != D(p["puntaje"]):
            err.append(f"{pid}: los criterios suman {suma} pero la pregunta vale {p['puntaje']}.")
    for cid, c in criterios_de(pauta).items():
        for dep in c.get("depende_de", []) or []:
            if dep not in vistos:
                err.append(f"{cid}: 'depende_de' apunta a un id inexistente ({dep}).")
    if "puntaje_total" in pauta and suma_total != D(pauta["puntaje_total"]):
        err.append(f"Las preguntas suman {suma_total} pero 'puntaje_total' es {pauta['puntaje_total']}.")
    return err


def cargar_pauta(d: Path) -> dict:
    pauta = leer_json(d / "pauta.json")
    err = validar_pauta(pauta)
    if err:
        raise ErrorUso("La pauta tiene errores:\n  - " + "\n  - ".join(err))
    return pauta


# ---------------------------------------------------------------------- nota
def calcular_nota(puntaje: Decimal, total: Decimal, escala: dict) -> Decimal:
    """Convierte puntaje a nota segun config['escala'].

    tipo 'directa': nota = puntaje/total * nota_max (USM: 0 a 100).
    'base' (opcional): puntaje que equivale a la nota maxima. Sirve cuando la
        prueba suma mas que la escala (110 puntos con tope 100): base = 100.
    tipo 'exigencia': dos tramos lineales; con `exigencia` (0-1) del puntaje
        se obtiene `nota_aprobacion` (Chile: 1.0-7.0, 4.0 al 60%).
    """
    tipo = escala.get("tipo", "directa")
    nmin = D(escala.get("nota_min", 0))
    nmax = D(escala.get("nota_max", 100))
    dec = int(escala.get("decimales", 0))
    base = D(escala["base"]) if escala.get("base") else total
    frac = max(Decimal(0), puntaje) / base if base else Decimal(0)
    frac = min(frac, Decimal(1))
    if tipo == "directa":
        nota = nmin + (nmax - nmin) * frac
    elif tipo == "exigencia":
        exi = D(escala.get("exigencia", 0.6))
        napr = D(escala.get("nota_aprobacion", 4))
        if not (0 < exi < 1):
            raise ErrorUso("escala.exigencia debe estar entre 0 y 1 (ej. 0.6).")
        if frac < exi:
            nota = nmin + (napr - nmin) * frac / exi
        else:
            nota = napr + (nmax - napr) * (frac - exi) / (1 - exi)
    else:
        raise ErrorUso(f"escala.tipo desconocido: {tipo} (use 'directa' o 'exigencia').")
    return redondear(nota, dec)


# ---------------------------------------------------------------- correccion
def puntaje_final(c: dict):
    """El puntaje humano, si existe, manda sobre el del modelo."""
    return c["puntaje_humano"] if c.get("puntaje_humano") is not None else c.get("puntaje")


def validar_correccion(corr: dict, pauta: dict) -> list[str]:
    err: list[str] = []
    crits = criterios_de(pauta)
    dados = {}
    for c in corr.get("criterios", []):
        cid = c.get("id")
        if cid in dados:
            err.append(f"{cid}: criterio repetido.")
        dados[cid] = c
    for cid, c in dados.items():
        if cid not in crits:
            err.append(f"{cid}: no existe en la pauta.")
        extra = set(c) - CAMPOS_CRITERIO
        if extra:
            err.append(f"{cid}: campos no reconocidos {sorted(extra)}; use solo los de guidelines/salida.md.")
    for cid, pc in crits.items():
        c = dados.get(cid)
        if c is None:
            err.append(f"{cid}: falta en la correccion.")
            continue
        maximo = D(pc["puntaje"])
        for campo in ("puntaje", "puntaje_humano"):
            v = c.get(campo)
            if v is None:
                if campo == "puntaje":
                    err.append(f"{cid}: sin puntaje asignado.")
                continue
            try:
                v = D(v)
            except Exception:
                err.append(f"{cid}: {campo} no numerico.")
                continue
            if not (0 <= v <= maximo):
                err.append(f"{cid}: {campo}={v} fuera de 0..{maximo}.")
            # El modelo solo puede elegir 0, el maximo o un nivel definido en la pauta.
            # El profesor (puntaje_humano) puede poner cualquier valor dentro del rango.
            permitidos = {D(n["puntaje"]) for n in pc.get("niveles") or []} | {Decimal(0), maximo}
            if campo == "puntaje" and v not in permitidos:
                err.append(f"{cid}: puntaje={v} no permitido; opciones de la pauta: "
                           f"{sorted(num(x) for x in permitidos)}. Si hace falta otro valor, "
                           f"agregue un nivel a la pauta (decision registrada) o marque 'revisar'.")
        for i, m in enumerate(c.get("marcas") or [], 1):
            try:
                x0, y0, x1, y1 = (float(m[k]) for k in ("x0", "y0", "x1", "y1"))
                bien = 0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1
            except Exception:
                bien = False
            if not bien:
                err.append(f"{cid}: marca {i} con coordenadas invalidas (x0,y0,x1,y1 como fracciones 0..1, x0<x1, y0<y1).")
            if not str(m.get("pagina", "")).strip():
                err.append(f"{cid}: marca {i} sin 'pagina' (ej. pag01.jpg).")
            if m.get("tipo") not in TIPOS_MARCA:
                err.append(f"{cid}: marca {i} con 'tipo' invalido; use uno de {TIPOS_MARCA}.")
            extra_m = set(m) - {"pagina", "x0", "y0", "x1", "y1", "tipo", "nota", "escribio", "debia"}
            if extra_m:
                err.append(f"{cid}: marca {i} con campos no reconocidos {sorted(extra_m)}.")
        if c.get("tipo_error") not in (None, "") and c.get("tipo_error") not in TIPOS_ERROR:
            err.append(f"{cid}: 'tipo_error' debe ser uno de {TIPOS_ERROR}.")
        if c.get("puntaje_alternativo") is not None:
            try:
                if not (0 <= D(c["puntaje_alternativo"]) <= maximo):
                    err.append(f"{cid}: 'puntaje_alternativo' fuera de 0..{maximo}.")
            except Exception:
                err.append(f"{cid}: 'puntaje_alternativo' no numerico.")
        if c.get("puntaje") is None:
            continue
        if c.get("confianza") not in CONFIANZAS:
            err.append(f"{cid}: 'confianza' debe ser una de {CONFIANZAS}.")
        if not str(c.get("evidencia", "")).strip():
            err.append(f"{cid}: falta 'evidencia' (cita de lo escrito, o 'sin respuesta').")
        try:
            descuenta = D(c["puntaje"]) < maximo
        except Exception:
            descuenta = False
        en_blanco = str(c.get("evidencia", "")).strip().lower().startswith("sin respuesta")
        if descuenta and not en_blanco and not str(c.get("justificacion", "")).strip():
            err.append(f"{cid}: descuenta puntaje y no tiene 'justificacion'.")
        if c.get("confianza") == "baja" and not c.get("revisar") and c.get("puntaje_humano") is None:
            err.append(f"{cid}: confianza baja exige 'revisar': true con 'motivo_revision'.")
        if c.get("revisar") and not str(c.get("motivo_revision", "")).strip():
            err.append(f"{cid}: 'revisar' es true pero falta 'motivo_revision'.")
    if corr.get("estado") not in ESTADOS:
        err.append(f"'estado' debe ser uno de {ESTADOS}.")
    return err


def calcular(corr: dict, pauta: dict, config: dict) -> dict:
    crits = criterios_de(pauta)
    dados = {c["id"]: c for c in corr["criterios"]}
    por_pregunta = []
    total = Decimal(0)
    for p in pauta["preguntas"]:
        s = sum((D(puntaje_final(dados[c["id"]])) for c in p["criterios"]), Decimal(0))
        por_pregunta.append({"id": p["id"], "puntaje": num(s), "max": num(D(p["puntaje"]))})
        total += s
    maximo = D(pauta["puntaje_total"])
    nota = calcular_nota(total, maximo, config.get("escala", {}))
    pendientes = [cid for cid in crits if dados[cid].get("revisar") and dados[cid].get("puntaje_humano") is None]
    return {
        "puntaje": num(total),
        "puntaje_max": num(maximo),
        "nota": num(nota),
        "por_pregunta": por_pregunta,
        "criterios_por_revisar": pendientes,
        "calculado": ahora(),
    }


def cargar_alumno(d: Path, alumno: str, archivo: str = "correccion.json") -> tuple[Path, dict]:
    ruta = d / "entregas" / alumno / archivo
    return ruta, leer_json(ruta)


# ------------------------------------------------------------------ comandos
def cmd_nueva(a):
    d = DIR_EVAL / a.nombre
    if d.exists():
        raise ErrorUso(f"Ya existe {d}")
    for sub in ("pauta_original", "fotos_recibidas", "entregas", "resultados"):
        (d / sub).mkdir(parents=True)
    if a.escala == "exigencia":
        escala = {"tipo": "exigencia", "nota_min": a.nota_min if a.nota_min is not None else 1,
                  "nota_max": a.nota_max if a.nota_max is not None else 7,
                  "nota_aprobacion": a.nota_aprobacion if a.nota_aprobacion is not None else 4,
                  "exigencia": a.exigencia, "decimales": a.decimales if a.decimales is not None else 1}
    else:
        nmin = a.nota_min if a.nota_min is not None else 0
        nmax = a.nota_max if a.nota_max is not None else 100
        # aprobacion por defecto: 55% del rango (55 en la escala USM de 0 a 100)
        napr = a.nota_aprobacion if a.nota_aprobacion is not None else num(redondear(
            D(nmin) + (D(nmax) - D(nmin)) * D("0.55"), a.decimales if a.decimales is not None else 0))
        escala = {"tipo": "directa", "nota_min": nmin, "nota_max": nmax, "nota_aprobacion": napr,
                  "decimales": a.decimales if a.decimales is not None else 0}
    if a.base is not None:
        escala["base"] = a.base
    config = {
        "evaluacion": a.nombre,
        "asignatura": a.asignatura or "",
        "creada": ahora(),
        "escala": escala,
        "calibrada": False,
        "anonimo": True,
        "permitir_sobre_maximo": False,
    }
    escribir_json(d / "config.json", config)
    plantilla = RAIZ / "plantillas" / "decisiones.md"
    texto = plantilla.read_text(encoding="utf-8") if plantilla.exists() else "# Decisiones de correccion\n"
    (d / "decisiones.md").write_text(texto.replace("{{EVALUACION}}", a.nombre), encoding="utf-8")
    print(f"Creada {d}")
    print("Digale al profesor donde dejar sus archivos:")
    print(f"  LA PAUTA (PDF, foto o texto):      {d / 'pauta_original'}")
    print(f"  TODAS LAS FOTOS de las pruebas:    {d / 'fotos_recibidas'}   (juntas, sin ordenar)")
    print("Despues: estructurar la pauta (guidelines/pauta.md) y clasificar las fotos (guidelines/clasificacion.md).")


def cmd_validar_pauta(a):
    d = dir_eval(a.evaluacion)
    pauta = leer_json(d / "pauta.json")
    err = validar_pauta(pauta)
    if err:
        print("PAUTA CON ERRORES:")
        for e in err:
            print("  -", e)
        return 1
    crits = criterios_de(pauta)
    print(f"Pauta valida: {len(pauta['preguntas'])} preguntas, {len(crits)} criterios, total {pauta['puntaje_total']}.")
    for p in pauta["preguntas"]:
        print(f"  {p['id']}: {p['puntaje']} pts en {len(p['criterios'])} criterios")
    avisos = []
    for cid, c in crits.items():
        if len(str(c.get("descripcion", "")).split()) < 4:
            avisos.append(f"{cid}: descripcion muy corta; diga que debe aparecer en la hoja para ganar el punto.")
        if not c.get("tipo"):
            avisos.append(f"{cid}: falta 'tipo'.")
        if D(c["puntaje"]) >= 4 and not c.get("niveles") and c.get("tipo") not in ("resultado",):
            avisos.append(f"{cid}: vale {c['puntaje']} y no tiene niveles; confirme que es todo o nada.")
        for n in c.get("niveles") or []:
            if len(str(n.get("descripcion", "")).split()) < 3:
                avisos.append(f"{cid}: el nivel de {n.get('puntaje')} puntos necesita una descripcion aplicable.")
    for av in avisos:
        print("  AVISO " + av)
    config = leer_json(d / "config.json")
    esc = config.get("escala", {})
    base = esc.get("base")
    if base:
        print(f"Nota: {base} puntos dan la nota maxima ({esc.get('nota_max')}); el puntaje sobre {base} no suma nota.")
    elif esc.get("tipo", "directa") == "directa" and D(pauta["puntaje_total"]) != D(esc.get("nota_max", 100)) - D(esc.get("nota_min", 0)):
        print(f"AVISO: la pauta suma {pauta['puntaje_total']} y la escala va de {esc.get('nota_min', 0)} a "
              f"{esc.get('nota_max', 100)}. La nota sera proporcional. Si el curso usa tope (ej. 110 puntos, "
              f"nota = min(puntaje, 100)), fije \"base\" en config.json. PREGUNTE AL PROFESOR cual aplica.")
    print("Estado: " + ("CONFIRMADA por el profesor el " + str(pauta.get("confirmada")) if pauta.get("confirmada")
                        else "SIN CONFIRMAR (muestre `resumen-pauta` al profesor y luego `confirmar-pauta`)"))
    return 0


def cmd_resumen_pauta(a):
    """Tabla de la pauta para mostrar al profesor antes de confirmar."""
    d = dir_eval(a.evaluacion)
    pauta = cargar_pauta(d)
    L = [f"# Pauta estructurada: {a.evaluacion}", "",
         f"Total: {pauta['puntaje_total']} puntos. Origen: `pauta` = viene de la pauta original; "
         "`propuesta` = desglose propuesto por el corrector.", ""]
    for p in pauta["preguntas"]:
        L += [f"## {p['id']} ({p['puntaje']} pts){' - ' + p['titulo'] if p.get('titulo') else ''}"
              f"{' [bonus]' if p.get('bonus') else ''}", "",
              "| Criterio | Que debe aparecer en la hoja | Pts | Niveles parciales | Origen |", "|---|---|---|---|---|"]
        for c in p["criterios"]:
            niv = "; ".join(f"{n['puntaje']}: {n['descripcion']}" for n in c.get("niveles") or []) or "todo o nada"
            extra = "" if c.get("arrastre", True) else " (sin arrastre)"
            L.append(f"| {c['id']} | {c['descripcion']}{extra} | {c['puntaje']} | {niv} | {c.get('origen', 'pauta')} |"
                     .replace("\n", " "))
        L.append("")
        notas = [f"- **{c['id']}:** {c['notas']}" for c in p["criterios"] if c.get("notas")]
        if notas:
            L += ["Interpretaciones y supuestos (confirmar):", ""] + notas + [""]
    reglas = pauta.get("reglas") or {}
    if reglas:
        L += ["## Reglas generales", ""] + [f"- {k}: {v}" for k, v in reglas.items() if v != ""] + [""]
    if pauta.get("erratas"):
        L += ["## Erratas detectadas en la pauta original", ""] + [f"- {e}" for e in pauta["erratas"]] + [""]
    salida = d / "resumen_pauta.md"
    salida.write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L))
    print(f"Guardado en {salida}")


def cmd_confirmar_pauta(a):
    d = dir_eval(a.evaluacion)
    cargar_pauta(d)
    pauta = leer_json(d / "pauta.json")
    pauta["confirmada"] = ahora()
    escribir_json(d / "pauta.json", pauta)
    print("Pauta marcada como confirmada por el profesor. Ya se pueden crear alumnos.")


def esqueleto(pauta: dict, alumno: str, evaluacion: str) -> dict:
    return {
        "alumno": alumno,
        "evaluacion": evaluacion,
        "estado": "borrador",
        "paginas": [],
        "criterios": [
            {"id": cid, "puntaje": None, "max": c["puntaje"], "evidencia": "", "justificacion": "",
             "confianza": None, "revisar": False, "motivo_revision": ""}
            for cid, c in criterios_de(pauta).items()
        ],
        "comentario_general": "",
    }


def cmd_nuevo_alumno(a):
    d = dir_eval(a.evaluacion)
    pauta = cargar_pauta(d)
    if not pauta.get("confirmada"):
        raise ErrorUso("La pauta no esta confirmada. Muestre `resumen-pauta` al profesor y, con su visto bueno, "
                       "ejecute `confirmar-pauta`.")
    da = d / "entregas" / a.alumno
    (da / "fotos").mkdir(parents=True, exist_ok=True)
    ruta = da / "correccion.json"
    if ruta.exists() and not a.forzar:
        raise ErrorUso(f"Ya existe {ruta} (use --forzar para reiniciarla).")
    escribir_json(ruta, esqueleto(pauta, a.alumno, a.evaluacion))
    print(f"Creado {ruta}\nFotos en: {da / 'fotos'}")


def cmd_calcular(a):
    d = dir_eval(a.evaluacion)
    pauta = cargar_pauta(d)
    config = leer_json(d / "config.json")
    alumnos = [a.alumno] if a.alumno else alumnos_de(d)
    if not alumnos:
        raise ErrorUso("No hay entregas.")
    fallas = 0
    for al in alumnos:
        try:
            ruta, corr = cargar_alumno(d, al, a.archivo)
        except ErrorUso as e:
            print(f"[{al}] {e}")
            fallas += 1
            continue
        err = validar_correccion(corr, pauta)
        if err:
            fallas += 1
            print(f"[{al}] CORRECCION INVALIDA ({len(err)} problemas):")
            for e in err:
                print("    -", e)
            continue
        res = calcular(corr, pauta, config)
        corr["resultado"] = res
        fotos = ruta.parent / "fotos"
        if fotos.is_dir():
            corr["paginas"] = sorted(p.name for p in fotos.glob("pag[0-9][0-9].*"))
        escribir_json(ruta, corr)
        sin_marca = [c["id"] for c in corr["criterios"]
                     if not c.get("marcas") and c.get("puntaje") is not None
                     and (D(c["puntaje"]) < D(c["max"]) or c.get("revisar"))
                     and not str(c.get("evidencia", "")).strip().lower().startswith("sin respuesta")]
        if sin_marca and a.archivo == "correccion.json":
            print(f"[{al}] AVISO: faltan 'marcas' (ubicacion del error en la foto) en: {', '.join(sin_marca)}")
        partes = "  ".join(f"{p['id']}={p['puntaje']}/{p['max']}" for p in res["por_pregunta"])
        rev = f"  | REVISAR: {', '.join(res['criterios_por_revisar'])}" if res["criterios_por_revisar"] else ""
        print(f"[{al}] {res['puntaje']}/{res['puntaje_max']}  nota {res['nota']}  ({partes}){rev}")
    return 1 if fallas else 0


def cmd_comparar(a):
    """Compara dos pasadas independientes del mismo alumno."""
    d = dir_eval(a.evaluacion)
    pauta = cargar_pauta(d)
    crits = criterios_de(pauta)
    alumnos = [a.alumno] if a.alumno else alumnos_de(d)
    hay = 0
    for al in alumnos:
        try:
            _, c1 = cargar_alumno(d, al, a.primera)
            _, c2 = cargar_alumno(d, al, a.segunda)
        except ErrorUso as e:
            print(f"[{al}] {e}")
            continue
        m1 = {c["id"]: c for c in c1.get("criterios", [])}
        m2 = {c["id"]: c for c in c2.get("criterios", [])}
        difs = []
        for cid in crits:
            p1, p2 = m1.get(cid, {}).get("puntaje"), m2.get(cid, {}).get("puntaje")
            if p1 is None or p2 is None or D(p1) != D(p2):
                difs.append((cid, p1, p2))
        marcas = [cid for cid in crits
                  if bool(m1.get(cid, {}).get("revisar")) != bool(m2.get(cid, {}).get("revisar"))]
        for cid in marcas:
            quien, m = ("pasada2", m2) if m2.get(cid, {}).get("revisar") else ("pasada1", m1)
            print(f"[{al}] {cid}: solo {quien} lo marco para revisar: {m[cid].get('motivo_revision', '')}")
        if marcas:
            print(f"[{al}] Mire esas dudas en la foto: si son reales, la marca se conserva.")
        if not difs:
            print(f"[{al}] sin discrepancias de puntaje entre pasadas.")
            continue
        hay += len(difs)
        print(f"[{al}] {len(difs)} discrepancias:")
        for cid, p1, p2 in difs:
            print(f"    {cid} (max {crits[cid]['puntaje']}): pasada1={p1}  pasada2={p2}")
            print(f"        1: {m1.get(cid, {}).get('justificacion') or m1.get(cid, {}).get('evidencia', '')}")
            print(f"        2: {m2.get(cid, {}).get('justificacion') or m2.get(cid, {}).get('evidencia', '')}")
    return 2 if hay else 0


def cmd_consistencia(a):
    """Tabla por criterio con el puntaje de cada alumno, para detectar trato desigual."""
    d = dir_eval(a.evaluacion)
    pauta = cargar_pauta(d)
    crits = criterios_de(pauta)
    datos = {}
    for al in alumnos_de(d):
        try:
            _, corr = cargar_alumno(d, al)
        except ErrorUso:
            continue
        datos[al] = {c["id"]: c for c in corr.get("criterios", [])}
    if not datos:
        raise ErrorUso("No hay correcciones.")
    lineas = [f"# Consistencia - {a.evaluacion}", "",
              "Para cada criterio: mismos errores deben tener el mismo puntaje. Revise los grupos parciales.", ""]
    for cid, pc in crits.items():
        if a.criterio and cid != a.criterio:
            continue
        grupos: dict[str, list] = {}
        for al, m in datos.items():
            c = m.get(cid)
            if c is None or puntaje_final(c) is None:
                continue
            grupos.setdefault(str(num(D(puntaje_final(c)))), []).append((al, c))
        lineas.append(f"## {cid} (max {pc['puntaje']}) - {pc['descripcion']}")
        for pts in sorted(grupos, key=lambda x: -float(x)):
            lineas.append(f"- **{pts} pts** ({len(grupos[pts])} alumnos)")
            if D(pts) < D(pc["puntaje"]) or a.todo:
                for al, c in grupos[pts]:
                    lineas.append(f"  - {al}: {c.get('justificacion') or c.get('evidencia', '')}")
        lineas.append("")
    salida = d / "resultados" / "consistencia.md"
    salida.parent.mkdir(exist_ok=True)
    salida.write_text("\n".join(lineas), encoding="utf-8")
    print("\n".join(lineas))
    print(f"\nGuardado en {salida}")


def informe_md(corr: dict, pauta: dict, config: dict) -> str:
    res = corr["resultado"]
    dados = {c["id"]: c for c in corr["criterios"]}
    L = [f"# {corr['evaluacion']} - {corr['alumno']}", "",
         f"**Puntaje: {res['puntaje']} / {res['puntaje_max']}**  |  **Nota: {res['nota']}**", ""]
    for p, rp in zip(pauta["preguntas"], res["por_pregunta"]):
        L.append(f"## {p['id']}: {rp['puntaje']} / {rp['max']}")
        if p.get("titulo"):
            L.append(f"_{p['titulo']}_")
        L.append("")
        L.append("| Criterio | Puntaje | Observacion |")
        L.append("|---|---|---|")
        for c in p["criterios"]:
            r = dados[c["id"]]
            pf = num(D(puntaje_final(r)))
            obs = (r.get("justificacion_humana") or r.get("justificacion") or "").replace("|", "\\|").replace("\n", " ")
            if not obs and str(r.get("evidencia", "")).strip().lower().startswith("sin respuesta"):
                obs = "Sin respuesta."
            if D(pf) == D(c["puntaje"]) and not obs:
                obs = "Correcto."
            L.append(f"| {c['descripcion']} | {pf} / {c['puntaje']} | {obs} |")
        L.append("")
    if corr.get("comentario_general"):
        L += ["## Comentario general", "", corr["comentario_general"], ""]
    return "\n".join(L)


def cmd_exportar(a):
    d = dir_eval(a.evaluacion)
    pauta = cargar_pauta(d)
    config = leer_json(d / "config.json")
    crits = criterios_de(pauta)
    res_dir = d / "resultados"
    (res_dir / "informes").mkdir(parents=True, exist_ok=True)
    filas, detalle, revision, invalidas = [], [], [], []
    for al in alumnos_de(d):
        try:
            ruta, corr = cargar_alumno(d, al)
        except ErrorUso:
            invalidas.append((al, ["sin correccion.json"]))
            continue
        err = validar_correccion(corr, pauta)
        if err:
            invalidas.append((al, err))
            continue
        res = calcular(corr, pauta, config)
        corr["resultado"] = res
        escribir_json(ruta, corr)
        fila = {"alumno": al, "estado": corr["estado"], "puntaje": res["puntaje"], "nota": res["nota"],
                "por_revisar": len(res["criterios_por_revisar"])}
        for p in res["por_pregunta"]:
            fila[p["id"]] = p["puntaje"]
        filas.append(fila)
        for c in corr["criterios"]:
            detalle.append({"alumno": al, "criterio": c["id"], "max": crits[c["id"]]["puntaje"],
                            "puntaje_modelo": c["puntaje"], "puntaje_humano": c.get("puntaje_humano", ""),
                            "puntaje_final": puntaje_final(c), "confianza": c.get("confianza"),
                            "revisar": bool(c.get("revisar")), "justificacion": c.get("justificacion", "")})
            if c.get("revisar") and c.get("puntaje_humano") is None:
                revision.append((al, c))
        (res_dir / "informes" / f"{al}.md").write_text(informe_md(corr, pauta, config), encoding="utf-8")
    if filas:
        campos = ["alumno", "estado", "puntaje", "nota", "por_revisar"] + [p["id"] for p in pauta["preguntas"]]
        with open(res_dir / "notas.csv", "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=campos, delimiter=a.separador)
            w.writeheader()
            w.writerows(filas)
        with open(res_dir / "detalle.csv", "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=list(detalle[0].keys()), delimiter=a.separador)
            w.writeheader()
            w.writerows(detalle)
    def impacto(c):
        """Puntos en juego: distancia al puntaje alternativo, o el maximo del criterio si no se indico."""
        alt = c.get("puntaje_alternativo")
        return abs(D(alt) - D(c["puntaje"])) if alt is not None else D(crits[c["id"]]["puntaje"])

    revision.sort(key=lambda t: -impacto(t[1]))
    total_crit = sum(1 for x in detalle)
    L = [f"# Cola de revision humana - {a.evaluacion}", "",
         f"{len(revision)} de {total_crit} criterios marcados, ordenados por puntos en juego.", ""]
    if not revision and not invalidas:
        L.append("No hay criterios pendientes de revision.")
    for al, c in revision:
        alt = f", alternativa {c['puntaje_alternativo']}" if c.get("puntaje_alternativo") is not None else ""
        L.append(f"- **{al} / {c['id']}** ({num(impacto(c))} pts en juego): modelo propone {c['puntaje']} de "
                 f"{crits[c['id']]['puntaje']}{alt} (confianza {c.get('confianza')}). Motivo: {c.get('motivo_revision')}")
    # muestra de auditoria: criterios NO marcados, al azar con semilla fija (reproducible)
    candidatos = []
    for al in alumnos_de(d):
        try:
            _, corr = cargar_alumno(d, al)
        except ErrorUso:
            continue
        for c in corr.get("criterios", []):
            if (c.get("puntaje") is not None and not c.get("motivo_revision") and c.get("puntaje_humano") is None
                    and not str(c.get("evidencia", "")).strip().lower().startswith("sin respuesta")):
                candidatos.append((al, c))
    if candidatos:
        n_aud = min(len(candidatos), max(3, round(len(candidatos) * 0.05)))
        muestra = random.Random(a.evaluacion).sample(candidatos, n_aud)
        L += ["", "## Muestra de auditoria (criterios no marcados, al azar)", "",
              f"Revise estos {n_aud}: si encuentra errores aqui, el modelo esta dejando pasar casos sin marcar. "
              f"Con n criterios auditados sin errores, la tasa de error oculta es menor que 3/n con 95% de confianza.", ""]
        for al, c in sorted(muestra, key=lambda t: (t[0], t[1]["id"])):
            L.append(f"- {al} / {c['id']}: {c['puntaje']} de {crits[c['id']]['puntaje']}")
    # errores frecuentes por criterio (para la retroalimentacion al curso)
    frec: dict[str, dict] = {}
    for fila_d in detalle:
        pass
    for al in alumnos_de(d):
        try:
            _, corr = cargar_alumno(d, al)
        except ErrorUso:
            continue
        for c in corr.get("criterios", []):
            if c.get("puntaje") is None or c["id"] not in crits:
                continue
            f = frec.setdefault(c["id"], {"n": 0, "menos": 0, "tipos": {}, "ej": []})
            f["n"] += 1
            if D(puntaje_final(c)) < D(crits[c["id"]]["puntaje"]):
                f["menos"] += 1
                t = c.get("tipo_error") or ("omision" if str(c.get("evidencia", "")).lower().startswith("sin respuesta") else "sin clasificar")
                f["tipos"][t] = f["tipos"].get(t, 0) + 1
                if len(f["ej"]) < 3 and c.get("justificacion"):
                    f["ej"].append(c["justificacion"])
    E = [f"# Errores frecuentes - {a.evaluacion}", "", "Criterios ordenados por proporcion de alumnos que no obtuvieron el maximo.", ""]
    for cid, f in sorted(frec.items(), key=lambda kv: -(kv[1]["menos"] / kv[1]["n"] if kv[1]["n"] else 0)):
        if not f["menos"]:
            continue
        tipos = ", ".join(f"{k}: {v}" for k, v in sorted(f["tipos"].items(), key=lambda kv: -kv[1]))
        E += [f"## {cid} - {f['menos']} de {f['n']} alumnos ({round(100 * f['menos'] / f['n'])}%)",
              crits[cid]["descripcion"], "", f"Tipos de error: {tipos}", ""] + [f"- {x}" for x in f["ej"]] + [""]
    (res_dir / "errores_frecuentes.md").write_text("\n".join(E) + "\n", encoding="utf-8")
    for al, err in invalidas:
        L.append(f"- **{al}**: correccion incompleta o invalida ({err[0]}{' ...' if len(err) > 1 else ''})")
    (res_dir / "revision.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"Exportados {len(filas)} alumnos a {res_dir}")
    if filas:
        pts = [D(f["puntaje"]) for f in filas]
        print(f"  promedio {num(redondear(sum(pts) / len(pts), 1))}, min {num(min(pts))}, max {num(max(pts))}")
    print(f"  criterios pendientes de revision: {len(revision)}; correcciones invalidas: {len(invalidas)}")
    return 1 if invalidas else 0


def registrar_correccion_humana(evaluacion, alumno, criterio, puntaje, motivo, categoria, estaba_marcado=None):
    """Cambia el puntaje de un criterio por decision del profesor y guarda el aprendizaje.

    La usan el comando `corregir-humano` y el revisor web. Devuelve (anterior, nuevo, correccion).
    """
    if categoria not in CATEGORIAS:
        raise ErrorUso(f"La categoria debe ser una de {CATEGORIAS}")
    if not str(motivo or "").strip():
        raise ErrorUso("Falta el motivo de la correccion.")
    d = dir_eval(evaluacion)
    pauta = cargar_pauta(d)
    config = leer_json(d / "config.json")
    crits = criterios_de(pauta)
    if criterio not in crits:
        raise ErrorUso(f"Criterio inexistente: {criterio}")
    maximo = D(crits[criterio]["puntaje"])
    try:
        nuevo = D(puntaje)
    except Exception:
        raise ErrorUso(f"Puntaje no numerico: {puntaje}")
    if not (0 <= nuevo <= maximo):
        raise ErrorUso(f"Puntaje {nuevo} fuera de 0..{maximo}")
    ruta, corr = cargar_alumno(d, alumno)
    c = next((x for x in corr["criterios"] if x["id"] == criterio), None)
    if c is None:
        raise ErrorUso(f"{criterio} no esta en la correccion de {alumno}")
    if estaba_marcado is None:
        estaba_marcado = bool(c.get("motivo_revision"))
    anterior = puntaje_final(c)
    c["puntaje_humano"] = num(nuevo)
    c["justificacion_humana"] = motivo
    c["categoria_humana"] = categoria
    c["revisar"] = False
    if not validar_correccion(corr, pauta):
        corr["resultado"] = calcular(corr, pauta, config)
    escribir_json(ruta, corr)
    DIR_APR.mkdir(exist_ok=True)
    entrada = {"fecha": ahora(), "evaluacion": evaluacion, "asignatura": config.get("asignatura", ""),
               "alumno": alumno, "criterio": criterio, "descripcion_criterio": crits[criterio]["descripcion"],
               "max": num(maximo), "puntaje_modelo": c.get("puntaje"), "puntaje_anterior": anterior,
               "puntaje_humano": num(nuevo), "categoria": categoria, "motivo": motivo,
               "justificacion_modelo": c.get("justificacion", ""), "confianza_modelo": c.get("confianza"),
               "estaba_marcado_revisar": bool(estaba_marcado)}
    with open(REGISTRO, "a", encoding="utf-8") as f:
        f.write(json.dumps(entrada, ensure_ascii=False) + "\n")
    return anterior, num(nuevo), corr


def quitar_correccion_humana(evaluacion, alumno, criterio):
    """Deshace una correccion del profesor: vuelve a valer el puntaje del modelo."""
    d = dir_eval(evaluacion)
    pauta = cargar_pauta(d)
    config = leer_json(d / "config.json")
    ruta, corr = cargar_alumno(d, alumno)
    c = next((x for x in corr["criterios"] if x["id"] == criterio), None)
    if c is None:
        raise ErrorUso(f"{criterio} no esta en la correccion de {alumno}")
    for k in ("puntaje_humano", "justificacion_humana", "categoria_humana"):
        c.pop(k, None)
    if c.get("motivo_revision"):
        c["revisar"] = True
    if not validar_correccion(corr, pauta):
        corr["resultado"] = calcular(corr, pauta, config)
    escribir_json(ruta, corr)
    DIR_APR.mkdir(exist_ok=True)
    with open(REGISTRO, "a", encoding="utf-8") as f:
        f.write(json.dumps({"fecha": ahora(), "evaluacion": evaluacion, "alumno": alumno, "criterio": criterio,
                            "anula": True}, ensure_ascii=False) + "\n")
    return corr


def aprobar_alumno(evaluacion, alumno, aprobado=True):
    d = dir_eval(evaluacion)
    ruta, corr = cargar_alumno(d, alumno)
    if aprobado:
        corr["estado"] = "revisada_humano"
        corr["revisada"] = ahora()
    else:
        corr["estado"] = "verificada"
        corr.pop("revisada", None)
    escribir_json(ruta, corr)
    return corr


def cmd_corregir_humano(a):
    """Registra una correccion del profesor: cambia el puntaje y guarda el aprendizaje."""
    anterior, nuevo, _ = registrar_correccion_humana(a.evaluacion, a.alumno, a.criterio, a.puntaje, a.motivo,
                                                     a.categoria, True if a.estaba_marcado else None)
    print(f"Registrado: {a.alumno}/{a.criterio} {anterior} -> {nuevo} ({a.categoria}).")
    print("Recuerde: (1) anotar la regla en decisiones.md si aplica a otros alumnos y re-revisarlos;")
    print("          (2) si es generalizable, agregarla a aprendizajes/lecciones.md.")


def cmd_aprobar(a):
    d = dir_eval(a.evaluacion)
    alumnos = alumnos_de(d) if a.todos else [a.alumno]
    if not alumnos or alumnos == [None]:
        raise ErrorUso("Indique un alumno o --todos.")
    for al in alumnos:
        aprobar_alumno(a.evaluacion, al)
    print(f"Marcadas como revisadas por humano: {len(alumnos)}")


def leer_registro() -> list[dict]:
    if not REGISTRO.exists():
        return []
    """Entradas vigentes: una linea con "anula" cancela las anteriores del mismo criterio y alumno."""
    vigentes: list[dict] = []
    for l in REGISTRO.read_text(encoding="utf-8").splitlines():
        if not l.strip():
            continue
        r = json.loads(l)
        clave = (r.get("evaluacion"), r.get("alumno"), r.get("criterio"))
        vigentes = [v for v in vigentes if (v["evaluacion"], v["alumno"], v["criterio"]) != clave]
        if not r.get("anula"):
            vigentes.append(r)
    return vigentes


def cmd_metricas(a):
    """Mide la concordancia modelo-profesor por evaluacion, en orden cronologico."""
    reg = leer_registro()
    filas = []
    por_conf: dict[str, dict] = {}
    conf_tot: dict[str, list] = {}
    mas_corregidos: dict[tuple, int] = {}
    for d in sorted((p for p in DIR_EVAL.glob("*") if p.is_dir()), key=lambda p: p.name) if DIR_EVAL.exists() else []:
        try:
            config = leer_json(d / "config.json")
            pauta = cargar_pauta(d)
        except ErrorUso:
            continue
        por_conf.setdefault(d.name, {})
        n_al = n_crit = n_camb = 0
        abs_total = Decimal(0)
        abs_crit = Decimal(0)
        marcados = marcados_cambiados = no_marcados_cambiados = 0
        for al in alumnos_de(d):
            try:
                _, corr = cargar_alumno(d, al)
            except ErrorUso:
                continue
            if corr.get("estado") != "revisada_humano":
                continue
            n_al += 1
            dif_al = Decimal(0)
            for c in corr["criterios"]:
                if c.get("puntaje") is None:
                    continue
                n_crit += 1
                fue_marcado = bool(c.get("motivo_revision"))
                marcados += fue_marcado
                ph = c.get("puntaje_humano")
                ct = conf_tot.setdefault(c.get("confianza") or "sin dato", [0, 0])
                ct[0] += 1
                if ph is not None and D(ph) != D(c["puntaje"]):
                    ct[1] += 1
                    mas_corregidos[(d.name, c["id"])] = mas_corregidos.get((d.name, c["id"]), 0) + 1
                    n_camb += 1
                    abs_crit += abs(D(ph) - D(c["puntaje"]))
                    dif_al += D(ph) - D(c["puntaje"])
                    if fue_marcado:
                        marcados_cambiados += 1
                    else:
                        no_marcados_cambiados += 1
            abs_total += abs(dif_al)
        if n_al == 0:
            continue
        cats: dict[str, int] = {}
        for r in reg:
            if r["evaluacion"] == d.name and r.get("puntaje_humano") != r.get("puntaje_modelo"):
                cats[r["categoria"]] = cats.get(r["categoria"], 0) + 1
        filas.append({
            "evaluacion": d.name, "creada": config.get("creada", ""), "alumnos": n_al, "criterios": n_crit,
            "acuerdo": num(redondear(Decimal(100) * (n_crit - n_camb) / n_crit, 1)) if n_crit else 0,
            "error_total": num(redondear(abs_total / n_al, 2)),
            "max": pauta["puntaje_total"], "cambios": n_camb,
            "sorpresas": no_marcados_cambiados,
            "categorias": ", ".join(f"{k}:{v}" for k, v in sorted(cats.items(), key=lambda kv: -kv[1])) or "-",
        })
    filas.sort(key=lambda f: f["creada"])
    L = ["# Metricas de mejora continua", "", f"Actualizado: {ahora()}", "",
         "Solo cuentan los alumnos marcados como `revisada_humano` (comando `aprobar`).", "",
         "- **Acuerdo**: % de criterios donde el profesor mantuvo el puntaje del modelo.",
         "- **Error total medio**: diferencia absoluta promedio por alumno entre el puntaje del modelo y el final.",
         "- **Sorpresas**: cambios del profesor en criterios que el modelo NO habia marcado para revisar "
         "(el indicador mas importante: debe tender a 0).", "",
         "| Evaluacion | Alumnos | Criterios | Acuerdo % | Error total medio | Cambios | Sorpresas | Categorias |",
         "|---|---|---|---|---|---|---|---|"]
    for f in filas:
        L.append(f"| {f['evaluacion']} | {f['alumnos']} | {f['criterios']} | {f['acuerdo']} | "
                 f"{f['error_total']} / {f['max']} | {f['cambios']} | {f['sorpresas']} | {f['categorias']} |")
    if not filas:
        L.append("| (sin evaluaciones revisadas todavia) | | | | | | | |")
    if any(v[0] for v in conf_tot.values()):
        L += ["", "## Tasa de cambio segun la confianza que declaro el modelo", "",
              "Si 'alta' tiene una tasa de cambio parecida a 'media', la confianza declarada no sirve para decidir que revisar.", "",
              "| Confianza | Criterios | Cambiados por el profesor | % |", "|---|---|---|---|"]
        for k in ("alta", "media", "baja", "sin dato"):
            if k in conf_tot and conf_tot[k][0]:
                n, cb = conf_tot[k]
                L.append(f"| {k} | {n} | {cb} | {num(redondear(Decimal(100) * cb / n, 1))} |")
    if mas_corregidos:
        L += ["", "## Criterios mas corregidos", "", "Candidatos a reescribir en la pauta o a agregarles niveles.", ""]
        for (ev, cid), k in sorted(mas_corregidos.items(), key=lambda kv: -kv[1])[:8]:
            L.append(f"- {ev} / {cid}: {k} {'cambio' if k == 1 else 'cambios'}")
    tot: dict[str, int] = {}
    for r in reg:
        if r.get("puntaje_humano") == r.get("puntaje_modelo"):
            continue  # confirmaciones sin cambio
        tot[r["categoria"]] = tot.get(r["categoria"], 0) + 1
    if tot:
        L += ["", "## Correcciones acumuladas por categoria", ""]
        L += [f"- {k}: {v}" for k, v in sorted(tot.items(), key=lambda kv: -kv[1])]
    DIR_APR.mkdir(exist_ok=True)
    (DIR_APR / "metricas.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


def cmd_nota(a):
    escala = {"tipo": a.escala, "exigencia": a.exigencia}
    if a.escala == "exigencia":
        escala.update(nota_min=1, nota_max=7, nota_aprobacion=4, decimales=1)
    for k in ("nota_min", "nota_max", "nota_aprobacion", "decimales", "base"):
        if getattr(a, k) is not None:
            escala[k] = getattr(a, k)
    print(num(calcular_nota(D(a.puntaje), D(a.total), escala)))


def cmd_estado(a):
    d = dir_eval(a.evaluacion)
    config = leer_json(d / "config.json")
    print(f"Evaluacion {a.evaluacion} | escala {config.get('escala')} | calibrada: {config.get('calibrada')}")
    if (d / "pauta.json").exists() and not validar_pauta(leer_json(d / "pauta.json")):
        print("Pauta: valida,", "confirmada" if leer_json(d / "pauta.json").get("confirmada") else "SIN CONFIRMAR")
    else:
        print("Pauta: FALTA o con errores")
    for al in alumnos_de(d):
        da = d / "entregas" / al
        fotos = len(list((da / "fotos").glob("pag[0-9][0-9].*"))) if (da / "fotos").exists() else 0
        ruta = da / "correccion.json"
        if ruta.exists():
            corr = leer_json(ruta)
            res = corr.get("resultado") or {}
            hechos = sum(1 for c in corr.get("criterios", []) if c.get("puntaje") is not None)
            print(f"  {al}: {fotos} fotos, transcripcion {'si' if (da / 'transcripcion.md').exists() else 'NO'}, "
                  f"{hechos}/{len(corr.get('criterios', []))} criterios, estado {corr.get('estado')}, "
                  f"puntaje {res.get('puntaje', '-')}, 2a pasada {'si' if (da / 'correccion_pasada2.json').exists() else 'no'}")
        else:
            print(f"  {al}: {fotos} fotos, sin correccion")


# ---------------------------------------------------------------------- main
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)

    def escala_args(p):
        p.add_argument("--escala", choices=("directa", "exigencia"), default="directa",
                       help="directa: nota proporcional (USM 0-100). exigencia: tramos con nota de aprobacion.")
        p.add_argument("--exigencia", type=float, default=0.6, help="fraccion del puntaje para aprobar (ej. 0.6)")
        p.add_argument("--nota-min", type=float, default=None)
        p.add_argument("--nota-max", type=float, default=None)
        p.add_argument("--nota-aprobacion", type=float, default=None)
        p.add_argument("--decimales", type=int, default=None)
        p.add_argument("--base", type=float, default=None,
                       help="puntaje que da la nota maxima, si no es el total de la pauta (ej. 100 en una prueba de 110)")

    p = sp.add_parser("nueva", help="crea la carpeta de una evaluacion")
    p.add_argument("nombre")
    p.add_argument("--asignatura")
    escala_args(p)
    p.set_defaults(f=cmd_nueva)

    p = sp.add_parser("validar-pauta", help="verifica que pauta.json sea coherente y sume bien")
    p.add_argument("evaluacion")
    p.set_defaults(f=cmd_validar_pauta)

    p = sp.add_parser("resumen-pauta", help="tabla de la pauta para mostrar al profesor")
    p.add_argument("evaluacion")
    p.set_defaults(f=cmd_resumen_pauta)

    p = sp.add_parser("confirmar-pauta", help="registra que el profesor aprobo la pauta estructurada")
    p.add_argument("evaluacion")
    p.set_defaults(f=cmd_confirmar_pauta)

    p = sp.add_parser("nuevo-alumno", help="crea la carpeta y el esqueleto de correccion de un alumno")
    p.add_argument("evaluacion")
    p.add_argument("alumno")
    p.add_argument("--forzar", action="store_true")
    p.set_defaults(f=cmd_nuevo_alumno)

    p = sp.add_parser("calcular", help="valida la correccion y calcula puntajes y nota")
    p.add_argument("evaluacion")
    p.add_argument("alumno", nargs="?")
    p.add_argument("--archivo", default="correccion.json")
    p.set_defaults(f=cmd_calcular)

    p = sp.add_parser("comparar", help="discrepancias entre la 1a y la 2a pasada")
    p.add_argument("evaluacion")
    p.add_argument("alumno", nargs="?")
    p.add_argument("--primera", default="correccion.json")
    p.add_argument("--segunda", default="correccion_pasada2.json")
    p.set_defaults(f=cmd_comparar)

    p = sp.add_parser("consistencia", help="tabla por criterio entre alumnos")
    p.add_argument("evaluacion")
    p.add_argument("--criterio")
    p.add_argument("--todo", action="store_true", help="lista tambien a quienes tienen puntaje completo")
    p.set_defaults(f=cmd_consistencia)

    p = sp.add_parser("exportar", help="genera notas.csv, detalle.csv, informes y cola de revision")
    p.add_argument("evaluacion")
    p.add_argument("--separador", default=";")
    p.set_defaults(f=cmd_exportar)

    p = sp.add_parser("corregir-humano", help="registra un cambio de puntaje hecho por el profesor")
    p.add_argument("evaluacion")
    p.add_argument("alumno")
    p.add_argument("criterio")
    p.add_argument("puntaje")
    p.add_argument("--motivo", required=True)
    p.add_argument("--categoria", required=True, help="/".join(CATEGORIAS))
    p.add_argument("--estaba-marcado", action="store_true", help="el modelo ya lo habia marcado para revisar")
    p.set_defaults(f=cmd_corregir_humano)

    p = sp.add_parser("aprobar", help="marca correcciones como revisadas por el profesor")
    p.add_argument("evaluacion")
    p.add_argument("alumno", nargs="?")
    p.add_argument("--todos", action="store_true")
    p.set_defaults(f=cmd_aprobar)

    p = sp.add_parser("metricas", help="concordancia modelo-profesor a lo largo del tiempo")
    p.set_defaults(f=cmd_metricas)

    p = sp.add_parser("nota", help="convierte un puntaje suelto a nota")
    p.add_argument("puntaje")
    p.add_argument("total")
    escala_args(p)
    p.set_defaults(f=cmd_nota)

    p = sp.add_parser("estado", help="resumen del avance de una evaluacion")
    p.add_argument("evaluacion")
    p.set_defaults(f=cmd_estado)

    a = ap.parse_args(argv)
    try:
        return a.f(a) or 0
    except ErrorUso as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    sys.exit(main())
