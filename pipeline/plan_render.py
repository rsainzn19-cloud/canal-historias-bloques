"""Plan de render: qué tomas hay, en qué cuadros caen y qué huella tiene cada una (sin bpy: lo usan producir.py y Blender).

Huella de una toma = todo lo que puede cambiar su imagen:
  - cómo está hecha la toma (plano y acciones, no los textos de montaje)
  - cuánto dura
  - lo que ya les pasó a los actores de ese set en tomas anteriores (acciones, no cámaras)
  - el reparto de ese set, los ajustes globales del guion, el kit (sets, gente, motor) y la calidad
Si la huella no cambia, sus cuadros se reutilizan del caché aunque la toma se haya movido en el tiempo.
"""
import hashlib, json, os

FPS = 30
NO_IMAGEN = ("texto", "etiqueta", "año", "icono", "grado", "desde", "hud")   # eso se dibuja en el montaje, no en Blender
KIT = ("blender/scripts/voxel_lib.py", "blender/scripts/gente.py", "blender/scripts/gente_v7.py", "blender/scripts/sets.py", "blender/scripts/sets_v7.py",
       "blender/scripts/sets_alk.py", "blender/scripts/efectos.py",   # si aún no existen, simplemente no cuentan
       "blender/props/catalogo.json", "pipeline/animar_historia.py")

MARCA_QA = "# ---------------------------------------------------------------- control automático".encode("utf-8")

def F(t): return 1 + int(round(t * FPS))

def expandir_tomas(lineas, tiempos):
    """Cada línea puede tener "tomas": [{"desde": índice_de_palabra, "plano": ..., "acciones": [...], ...}].
    Devuelve una lista de "líneas virtuales" (una por toma) con su propio tramo de tiempo, para que todo
    lo demás (acciones con "en", cámara, luz) funcione igual que antes."""
    L2, T2 = [], []
    for l, t in zip(lineas, tiempos):
        if l.get("lugar") != "historia" or "tomas" not in l:
            L2.append(l); T2.append(t); continue
        pal = t["palabras"]; tomas = l["tomas"]
        inicios = [t["t0"] if k == 0 else pal[min(tm_.get("desde", 0), len(pal) - 1)]["t0"] - .05 for k, tm_ in enumerate(tomas)]
        for k, tm_ in enumerate(tomas):
            t0, t1 = inicios[k], (inicios[k + 1] if k + 1 < len(tomas) else t["t1"])
            esc = {kk: vv for kk, vv in tm_.items() if kk not in ("desde",)}
            esc.setdefault("set", l.get("set"))
            if esc["set"] is None: esc.pop("set")
            if esc.get("plano", {}).get("tipo") == "inserto" if isinstance(esc.get("plano"), dict) else False:
                esc["set"] = "insertos"
            L2.append({"tramo": l["tramo"], "lugar": "historia", "personaje": l.get("personaje", "narrador"), "texto": "", "escena": esc})
            T2.append({"t0": t0, "t1": t1, "palabras": [p for p in pal if t0 <= p["t0"] < t1]})
    return L2, T2

def tramo_video(L, T, tm):
    """(índices de las tomas de historia, primer cuadro B, cuadro siguiente al último C)."""
    idx = [i for i, l in enumerate(L) if l.get("lugar") == "historia"]
    B = max(1, F(T[idx[0]]["t0"]) - 2)
    sig = next((i for i in range(idx[-1] + 1, len(L)) if L[i].get("lugar") != "historia"), None)
    C = (F(T[sig]["t0"]) - 2) if sig is not None else F(tm["duracion"]) + 12
    return idx, B, C

def _sha(obj): return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()[:24]

def kit_hash(raiz):
    h = hashlib.sha256()
    for rel in KIT:
        p = os.path.join(raiz, *rel.split("/"))
        if os.path.exists(p):
            datos = open(p, "rb").read()
            if rel.endswith("animar_historia.py"): datos = datos.split(MARCA_QA)[0]   # ajustar el control no cambia la imagen
            h.update(datos)
    pb = os.path.join(raiz, "blender", "PROPS.blend")
    if os.path.exists(pb): h.update(str(os.path.getsize(pb)).encode())
    return h.hexdigest()[:24]

def plan(g, tm, calidad, raiz):
    """Devuelve (tomas, B, C, huella_de_escena). Cada toma: n, ini, fin, frames, set, hash, hash_qa."""
    L, T = expandir_tomas(g["lineas"], tm["lineas"])
    idx, B, C = tramo_video(L, T, tm)
    sets_ = g.get("sets") or [g["set"]]; kit = kit_hash(raiz)
    glob_ = {k: g.get(k) for k in ("paleta", "lente_abierta", "roll_auto", "quitar_objetos", "sets", "set")}
    salida, por_set = [], {}
    for n, i in enumerate(idx):
        esc = L[i]["escena"]; st = esc.get("set", sets_[0])
        ini = B if n == 0 else F(T[i]["t0"]) - 2
        fin = (F(T[idx[n + 1]]["t0"]) - 3) if n + 1 < len(idx) else C - 1
        dur = fin - ini + 1; previas = por_set.setdefault(st, [])
        datos = {"glob": glob_, "kit": kit, "set": st, "dur": dur, "previas": list(previas),
                 "reparto": {k: v for k, v in g["reparto"].items() if v.get("set", sets_[0]) == st},
                 "toma": {k: v for k, v in esc.items() if k not in NO_IMAGEN}}
        salida.append({"n": n, "ini": ini, "fin": fin, "frames": dur, "set": st, "hash_qa": _sha(datos), "hash": _sha({**datos, "calidad": calidad})})
        previas.append({"acc": esc.get("acciones", []), "dur": dur})
    huella = _sha({"guion": g, "duracion": tm["duracion"], "lineas": [(l["t0"], l["t1"]) for l in tm["lineas"]], "kit": kit, "calidad": calidad})
    return salida, B, C, huella
