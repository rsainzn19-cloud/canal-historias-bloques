"""Valida un guion.json antes de producirlo. Sale con código 1 si hay errores.
Uso: python -I validar_guion.py guiones/<id>.json
"""
import json, sys, re

EXPR = {"neutral", "mira_izq", "mira_der", "sorpresa", "panico_a", "feliz", "risa", "esceptico", "enojado", "triste", "amor",
        "alerta_on", "dinero", "glitch_a", "gato_feliz", "gato_omega", "procesando", "confirmado"}
ACC = {"ninguna", "toma", "mirada", "señala", "brazos_arriba", "microfono"}
PLANOS = {"general", "medio", "cerrado", "neko", "objeto"}
import os
CATALOGO = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "blender", "props", "catalogo.json"), encoding="utf-8"))
TRAMOS = ["gancho", "contexto", "escalada", "explicacion", "consecuencia", "remate"]
PAL_SEG = 3.5   # palabras por segundo medidas en la referencia

def validar(g):
    err, warn = [], []
    if "rechazada" in g: return [f"rechazada por el guionista: {g['rechazada']}"], []
    for k in ("id", "idioma", "titulo_youtube", "fuentes", "hechos", "lineas"):
        if k not in g: err.append(f"falta '{k}'")
    if err: return err, warn
    if len(g["titulo_youtube"]) > 60: err.append("titulo_youtube supera 60 caracteres")
    if not g["fuentes"] or not all(str(u).startswith("http") for u in g["fuentes"]): err.append("fuentes vacías o sin URL")
    for h in g["hechos"]:
        if h.get("fuente") not in g["fuentes"]: warn.append(f"hecho con fuente no listada: {h.get('dato','')[:50]}")
    L = g["lineas"]
    lim = (8, 28) if g.get("formato") == "historia" else (8, 14)   # en historias, cada frase es una toma
    if not lim[0] <= len(L) <= lim[1]: err.append(f"{len(L)} líneas (deben ser {lim[0]}-{lim[1]})")
    vistos = []
    historia = g.get("formato") == "historia"
    for i, l in enumerate(L):
        if historia and l.get("lugar") not in ("estudio", "historia"): err.append(f"línea {i}: 'lugar' debe ser estudio o historia")
        if l.get("lugar") == "historia":
            esc = l.get("escena") or {}
            if l.get("personaje") not in ("kino", "neko", "narrador"): err.append(f"línea {i}: personaje inválido")
            if "tomas" in l:
                n_pal = len(l.get("texto", "").split()); prev = -1
                for k, t in enumerate(l["tomas"]):
                    if not t.get("plano"): err.append(f"línea {i} toma {k}: sin plano")
                    d = t.get("desde", 0)
                    if k == 0 and d != 0: err.append(f"línea {i}: la primera toma debe tener desde 0")
                    if d <= prev or d >= max(n_pal, 1): err.append(f"línea {i} toma {k}: 'desde' {d} fuera de orden o fuera de la frase ({n_pal} palabras)")
                    prev = d
            elif not esc.get("plano"): err.append(f"línea {i}: escena sin plano")
            if l.get("tramo") not in TRAMOS: err.append(f"línea {i}: tramo inválido")
            elif not vistos or vistos[-1] != l["tramo"]: vistos.append(l["tramo"])
            continue
        for k, ok in (("expresion", EXPR), ("accion", ACC), ("plano", PLANOS)):
            if l.get(k) not in ok: err.append(f"línea {i}: {k}='{l.get(k)}' no es válido")
        if l.get("personaje") not in ("kino", "neko"): err.append(f"línea {i}: personaje inválido")
        vis = l.get("visual")
        if vis:
            if vis.get("prop") not in CATALOGO: err.append(f"línea {i}: prop '{vis.get('prop')}' no está en el catálogo")
            if vis.get("modo") not in ("mano", "pedestal"): err.append(f"línea {i}: modo de visual inválido")
            if vis.get("modo") == "mano" and l.get("personaje") != "kino": err.append(f"línea {i}: solo Kino sostiene objetos")
        if l.get("plano") == "objeto" and not (vis and vis.get("modo") == "pedestal"):
            warn.append(f"línea {i}: plano 'objeto' sin una pieza en el pedestal")
        if l.get("tramo") not in TRAMOS: err.append(f"línea {i}: tramo inválido")
        elif not vistos or vistos[-1] != l["tramo"]: vistos.append(l["tramo"])
        if re.search(r"[#@\(\)\U0001F300-\U0001FAFF]", l.get("texto", "")): err.append(f"línea {i}: tiene emojis, hashtags o paréntesis")
    esperado = [t for t in TRAMOS if t != "consecuencia" or "consecuencia" in vistos]
    if vistos != esperado: err.append(f"orden de tramos {vistos} (debe ser {esperado})")
    exp = [l for l in L if l.get("tramo") == "explicacion"]
    con_hosts = any(l.get("personaje") in ("kino", "neko") for l in L)
    if con_hosts and exp and not exp[0]["texto"].strip().lower().startswith("procesando"): err.append("la explicación debe empezar con 'Procesando...'")
    palabras = sum(len(l["texto"].split()) for l in L)
    seg = palabras / PAL_SEG
    lim_s = (40, 125) if historia else (40, 62)
    if not lim_s[0] <= seg <= lim_s[1]: err.append(f"{palabras} palabras ~ {seg:.0f}s (objetivo {lim_s[0]}-{lim_s[1]} s)")
    if not historia and sum(1 for l in L if l.get("visual")) < 3: warn.append("menos de 3 líneas con visual: el Short puede verse vacío")
    return err, warn

if __name__ == "__main__":
    try: sys.stdout.reconfigure(encoding="utf-8")
    except Exception: pass
    g = json.load(open(sys.argv[1], encoding="utf-8"))
    err, warn = validar(g)
    for w in warn: print("AVISO:", w)
    for e in err: print("ERROR:", e)
    pal = sum(len(l["texto"].split()) for l in g.get("lineas", []))
    print(f"{'OK' if not err else 'FALLA'} · {len(g.get('lineas', []))} líneas · {pal} palabras · ~{pal / PAL_SEG:.0f}s")
    sys.exit(1 if err else 0)
