"""Un comando para producir un Short completo a partir de un guion ya escrito y revisado.
Uso: python -I producir.py guiones/<id>.json [borrador|prueba|final] [--revision] [--chequeo] [--sin-cache] [--adoptar]
  formato "historia": validar -> voz -> armar escena y control automático -> render de lo que cambió -> audio -> montar -> medir
  formato noticias (con hosts): validar -> voz -> animar_short (Blender) -> montar
  borrador: video completo en baja calidad para juzgar ritmo y acciones (salida/<id>/<id>_borrador.mp4).
  --revision: un cuadro por toma y una hoja (salida/<id>/revision.jpg).
  --chequeo: arma la escena, corre el control automático y se detiene antes de renderizar.
  --sin-cache: ignora los cuadros guardados y renderiza todo.
  --adoptar: registra en el caché los cuadros que ya están en frames/ (solo si corresponden al guion actual).
Variable PARALELO: cuántos Blender a la vez (por defecto se calcula con la memoria libre).
"""
import os, sys, json, subprocess, time, glob, shutil, ctypes

HERE = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)   # con python -I la carpeta del script no entra sola
import plan_render as PR

# En otra máquina: variable de entorno BLENDER_EXE con la ruta a blender.exe (ver SETUP.md)
BLENDER = os.environ.get("BLENDER_EXE") or r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
PY = [sys.executable, "-I"]
CLAVES_LOG = ("OK", "AVISO", "ERROR", "Error", "Traceback", "FALLA", "mediana", "SALTO", "CONGELADO", "line ")

def paso(nombre, cmd, env=None):
    t = time.time(); print(f"== {nombre} ...", flush=True)
    r = subprocess.run(cmd, cwd=HERE, env=env, capture_output=True, text=True, errors="ignore")
    for linea in (r.stdout + r.stderr).splitlines():
        if any(k in linea for k in CLAVES_LOG): print("   " + linea.strip())
    if r.returncode: sys.exit(f"Falló el paso: {nombre}")
    print(f"   {nombre} listo en {time.time() - t:.0f}s", flush=True)

def memoria_libre_gb():
    class M(ctypes.Structure):
        _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong), ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong), ("ullTotalVirtual", ctypes.c_ulonglong),
                    ("ullAvailVirtual", ctypes.c_ulonglong), ("sullAvailExtendedVirtual", ctypes.c_ulonglong)]
    m = M(); m.dwLength = ctypes.sizeof(M); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.ullAvailPhys / 1024 ** 3

def num_procesos():
    if os.environ.get("PARALELO"): return max(1, int(os.environ["PARALELO"]))
    return max(1, min(3, int((memoria_libre_gb() - .9) / .9)))   # cada proceso usa ~0.8 GB al cargar solo su set

def hoja(carpeta, salida):
    from PIL import Image, ImageDraw
    fs = sorted(glob.glob(os.path.join(carpeta, "chk_*.png")))
    ims = [Image.open(x).convert("RGB").resize((216, 384)) for x in fs]; cols = 11
    if not ims: print("   (no se renderizó ningún frame)"); return
    sh = Image.new("RGB", (216 * cols, 402 * ((len(ims) + cols - 1) // cols)), "#0d111d"); d = ImageDraw.Draw(sh)
    for i, im in enumerate(ims):
        x, y = (i % cols) * 216, (i // cols) * 402; sh.paste(im, (x, y)); d.text((x + 4, y + 388), f"toma {i}", fill="white")
    sh.save(salida, quality=86)

# ---------------------------------------------------------------- caché de cuadros por toma
def enlazar(origen, destino):
    if os.path.exists(destino): os.remove(destino)
    try: os.link(origen, destino)
    except OSError: shutil.copy2(origen, destino)

def png_completo(p):
    """Un PNG a medio escribir (proceso cortado) no termina en su bloque IEND."""
    try:
        with open(p, "rb") as f:
            f.seek(-12, 2); return b"IEND" in f.read()
    except OSError: return False

def cuadros_en_cache(cache, t):
    d = os.path.join(cache, t["hash"])
    return os.path.isdir(d) and len(os.listdir(d)) == t["frames"]

def guardar_en_cache(cache, t, frames):
    d = os.path.join(cache, t["hash"]); os.makedirs(d, exist_ok=True)
    for k in range(t["frames"]):
        enlazar(os.path.join(frames, f"f_{t['ini'] + k:04d}.png"), os.path.join(d, f"{k + 1:04d}.png"))

def limpiar_cache(cache, lista, dias=14):
    vigentes = {t["hash"] for t in lista}; limite = time.time() - dias * 86400
    for h in os.listdir(cache) if os.path.isdir(cache) else []:
        d = os.path.join(cache, h)
        if h not in vigentes and os.path.getmtime(d) < limite: shutil.rmtree(d, ignore_errors=True)

# ---------------------------------------------------------------- escena armada una vez y reutilizada
def armar_escena(guion, tiempos, frames, calidad, sal, huella, lista, qa_dir):
    marca = os.path.join(sal, "escena_huella.txt"); blend = os.path.join(sal, "escena.blend")
    if os.path.exists(blend) and os.path.exists(marca) and open(marca, encoding="utf-8").read().strip() == huella:
        print("== escena sin cambios: se reutiliza", flush=True); return
    pendientes = [t for t in lista if not os.path.exists(os.path.join(qa_dir, t["hash_qa"] + ".json"))]
    env = dict(os.environ); env["CONSTRUIR"] = "1"; env["QA_TOMAS"] = ",".join(str(t["n"]) for t in pendientes) if pendientes else "-"
    paso(f"armar escena y control de {len(pendientes)} tomas", [BLENDER, "--background", "--factory-startup", "--python", os.path.join(HERE, "animar_historia.py"), "--", guion, tiempos, frames, calidad], env)
    open(marca, "w", encoding="utf-8").write(huella)
    nuevo = os.path.join(sal, "qa_nuevo.json")
    if os.path.exists(nuevo):
        for n, d in json.load(open(nuevo, encoding="utf-8")).items():
            json.dump(d, open(os.path.join(qa_dir, lista[int(n)]["hash_qa"] + ".json"), "w", encoding="utf-8"), ensure_ascii=False)
        os.remove(nuevo)

def resumen_qa(lista, qa_dir, sal):
    """Une el control de todas las tomas y avisa solo lo importante."""
    todo = {}
    for t in lista:
        p = os.path.join(qa_dir, t["hash_qa"] + ".json")
        if os.path.exists(p): todo[str(t["n"])] = json.load(open(p, encoding="utf-8"))
    json.dump(todo, open(os.path.join(sal, "qa_escena.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    enc = [(int(n), e) for n, d in todo.items() for e in d["encuadre"]]
    choques = [(int(n), c) for n, d in todo.items() for c in d["clipping"] if c["hundido"] >= 1.6 or (c["entre_actores"] and c["hundido"] >= 1.2) or (c["con"] == "(sí mismo)" and c["hundido"] >= .9)]
    print(f"== control: {len(todo)}/{len(lista)} tomas · {len(enc)} avisos de encuadre · {len(choques)} atravesamientos serios (detalle en qa_escena.json)", flush=True)
    for n, e in sorted(enc, key=lambda x: x[0])[:14]: print(f"   ENCUADRE toma {n}: {e['problema']} {e['de']} {e['pct'] or ''}% (cuadro {e['frame']})")
    for n, c in sorted(choques, key=lambda x: -x[1]["hundido"])[:16]: print(f"   CHOQUE toma {n}: {c['actor']} con {c['con']} [{c['parte']}] ({c['hundido']}, cuadro {c['frame']})")

# ---------------------------------------------------------------- render en paralelo de los tramos que falten
def tramos_de(faltan):
    salida = []
    for t in sorted(faltan, key=lambda x: x["ini"]):
        if salida and salida[-1]["set"] == t["set"] and salida[-1]["fin"] + 1 == t["ini"]: salida[-1]["fin"] = t["fin"]
        else: salida.append({"set": t["set"], "ini": t["ini"], "fin": t["fin"]})
    return salida

def repartir(tramos, n, peso=lambda t: t["fin"] - t["ini"] + 1):
    """Reparte por carga; prefiere el proceso que ya tiene ese set para que cada uno cargue menos."""
    n = max(1, min(n, len(tramos))); total = sum(map(peso, tramos)); meta = total / n * 1.12
    procs = [[] for _ in range(n)]; carga = [0] * n
    for t in sorted(tramos, key=peso, reverse=True):
        con_set = [k for k in range(n) if any(x["set"] == t["set"] for x in procs[k]) and carga[k] + peso(t) <= meta]
        k = min(con_set or range(n), key=lambda q: carga[q]); procs[k].append(t); carga[k] += peso(t)
    return [sorted(p, key=lambda t: (t["set"], t.get("ini", 0))) for p in procs]

def lanzar_render(sal, salida_dir, prefijo, procesos, env):
    t = time.time(); print(f"== render: {sum(len(p) for p in procesos)} tramos en {len(procesos)} procesos ...", flush=True)
    plan_p = os.path.join(sal, "plan_render.json")
    json.dump({"salida": salida_dir, "prefijo": prefijo, "meta": os.path.join(sal, "escena_meta.json"), "procesos": procesos}, open(plan_p, "w", encoding="utf-8"), ensure_ascii=False)
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)   # que Windows no duerma la PC a media corrida (no aplica si se cierra la tapa)
    procs = []
    for k in range(len(procesos)):
        log = open(os.path.join(sal, f"render_{k}.log"), "w", encoding="utf-8", errors="ignore")
        procs.append((subprocess.Popen([BLENDER, "--background", "--factory-startup", "--enable-autoexec", os.path.join(sal, "escena.blend"), "--python", os.path.join(HERE, "render_escena.py"), "--", plan_p, str(k)],
                                       cwd=HERE, env=env, stdout=log, stderr=subprocess.STDOUT), log))
    fallos = [p.wait() for p, _ in procs]
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)
    for _, log in procs: log.close()
    for k in range(len(procesos)):
        for linea in open(os.path.join(sal, f"render_{k}.log"), encoding="utf-8", errors="ignore"):
            if any(x in linea for x in ("PROCESO_", "Traceback", "Error:")): print("   " + linea.strip())
    if any(fallos): sys.exit("Falló el render")
    print(f"   render listo en {time.time() - t:.0f}s", flush=True)

def producir_historia(g, guion, tiempos, vid, sal, frames, calidad, opciones):
    tm = json.load(open(tiempos, encoding="utf-8")); lista, B, C, huella = PR.plan(g, tm, calidad, RAIZ)
    cache = os.path.join(sal, "cache", calidad); qa_dir = os.path.join(sal, "cache", "qa")
    os.makedirs(cache, exist_ok=True); os.makedirs(qa_dir, exist_ok=True); os.makedirs(frames, exist_ok=True); env = dict(os.environ)
    if "--adoptar" in opciones:
        for t in lista: guardar_en_cache(cache, t, frames)
        print(f"== adoptados {sum(t['frames'] for t in lista)} cuadros en el caché", flush=True)
    marca = os.path.join(sal, "render_en_curso.txt")   # si un render se cortó, sus tomas completas se recuperan
    if os.path.exists(marca) and open(marca, encoding="utf-8").read().strip() == huella and "--sin-cache" not in opciones:
        rec = [t for t in lista if not cuadros_en_cache(cache, t) and all(png_completo(os.path.join(frames, f"f_{t['ini'] + k:04d}.png")) for k in range(t["frames"]))]
        for t in rec: guardar_en_cache(cache, t, frames)
        print(f"== render interrumpido: se recuperan {len(rec)} tomas ya terminadas", flush=True)
    faltan = lista if "--sin-cache" in opciones else [t for t in lista if not cuadros_en_cache(cache, t)]
    print(f"== plan: {len(lista)} tomas · {len(lista) - len(faltan)} en caché · {len(faltan)} por renderizar ({sum(t['frames'] for t in faltan)} de {C - B} cuadros)", flush=True)
    armar_escena(guion, tiempos, frames, calidad, sal, huella, lista, qa_dir); resumen_qa(lista, qa_dir, sal)
    if "--chequeo" in opciones: return
    n_proc = num_procesos()
    if "--revision" in opciones:
        chk = os.path.join(sal, "revision"); os.makedirs(chk, exist_ok=True)
        for f in glob.glob(os.path.join(chk, "chk_*.png")): os.remove(f)
        por_set = {}
        for t in lista: por_set.setdefault(t["set"], []).append(t["ini"] + int((t["fin"] - t["ini"]) * .6))
        tramos = [{"set": s, "frames": sorted(fr)} for s, fr in por_set.items()]
        lanzar_render(sal, chk, "chk_", repartir(tramos, n_proc, peso=lambda t: len(t["frames"])), env)
        hoja(chk, os.path.join(sal, "revision.jpg")); print(f"\nHoja de revisión: {os.path.join(sal, 'revision.jpg')}"); return
    for f in glob.glob(os.path.join(frames, "f_*.png")): os.remove(f)
    ids_faltan = {t["n"] for t in faltan}
    for t in lista:
        if t["n"] not in ids_faltan:
            for k in range(t["frames"]): enlazar(os.path.join(cache, t["hash"], f"{k + 1:04d}.png"), os.path.join(frames, f"f_{t['ini'] + k:04d}.png"))
    if faltan:
        open(marca, "w", encoding="utf-8").write(huella)
        lanzar_render(sal, frames, "f_", repartir(tramos_de(faltan), n_proc), env)
        for t in faltan: guardar_en_cache(cache, t, frames)
        os.remove(marca)
    n = len(glob.glob(os.path.join(frames, "f_*.png")))
    if n != C - B: sys.exit(f"Faltan cuadros: hay {n} y se esperaban {C - B}")
    limpiar_cache(cache, lista)
    paso("música y efectos", PY + ["audio.py", vid])
    borrador = calidad == "borrador"
    paso("montaje y control de calidad", PY + ["montar.py", vid] + (["borrador"] if borrador else []))
    if not borrador: paso("medir movimiento", PY + ["medir_movimiento.py", frames, "1", str(n)])
    print(f"\nListo: {os.path.join(sal, vid + ('_borrador' if borrador else '') + '.mp4')}")

def main():
    guion = os.path.abspath(sys.argv[1]); calidad = next((a for a in sys.argv[2:] if a in ("borrador", "prueba", "final")), "prueba")
    opciones = {a for a in sys.argv[2:] if a.startswith("--")}
    g = json.load(open(guion, encoding="utf-8")); vid = g["id"]
    sal = os.path.join(HERE, "salida", vid); frames = os.path.join(sal, "frames"); tiempos = os.path.join(HERE, "voz", vid, "tiempos.json")
    paso("validar guion", PY + ["validar_guion.py", guion])
    env_voz = dict(os.environ)
    if "--adoptar" in opciones: env_voz["VOZ_ADOPTAR"] = "1"
    paso("voz", PY + ["voz.py", guion], env_voz)
    if g.get("formato") == "historia":
        producir_historia(g, guion, tiempos, vid, sal, frames, calidad, opciones)
    else:
        escena = os.path.join(HERE, "..", "blender", "PRESENTADOR_9.blend")
        paso("animación y render", [BLENDER, "--background", escena, "--python", os.path.join(HERE, "animar_short.py"), "--",
                                    guion, tiempos, frames, calidad])
        paso("montaje y control de calidad", PY + ["montar.py", vid])
        print(f"\nListo: {os.path.join(sal, vid + '.mp4')}")

if __name__ == "__main__":
    main()
