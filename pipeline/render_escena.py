"""Renderiza tramos de una escena ya armada (corre dentro de Blender, abriendo escena.blend).
Uso: blender --background --factory-startup --enable-autoexec escena.blend --python render_escena.py -- plan.json <k>
Cada proceso borra lo que no va a usar y, en cada tramo, solo deja visible el set que se ve:
así cada cuadro evalúa una fracción de la escena.
"""
import bpy, bmesh, json, os, sys, time

argv = sys.argv[sys.argv.index("--") + 1:]
plan = json.load(open(argv[0], encoding="utf-8")); k = int(argv[1])
meta = json.load(open(plan["meta"], encoding="utf-8")); trabajos = plan["procesos"][k]
sc = bpy.context.scene; usados = {t["set"] for t in trabajos}; t0 = time.time()

sobran = {}
for st, cn in meta["colecciones"].items():
    c = bpy.data.collections.get(cn)
    if c and st not in usados: sobran.update((o.name, o) for o in c.all_objects)
for cn, st in meta["props"].items():
    c = bpy.data.collections.get(cn)
    if c and st not in usados: sobran.update((o.name, o) for o in c.all_objects)
for a, d in meta["actores"].items():
    if d["set"] not in usados:
        for n in d["objetos"]:
            o = bpy.data.objects.get(n)
            if o: sobran[n] = o
for n, st in meta["fx"].items():
    if st not in usados:
        o = bpy.data.objects.get(n)
        if o: sobran[n] = o
if sobran:
    bpy.data.batch_remove(ids=list(sobran.values()))
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=False, do_recursive=True)
OB = {o.name: o for o in bpy.data.objects}; COLS = {c.name: c for c in bpy.data.collections}
print(f"PROCESO_{k}: quitó {len(sobran)} objetos y quedan {len(OB)} ({time.time() - t0:.0f}s)", flush=True)

# Eevee afina la sombra del sol según qué tan lejos, hacia +X, exista algún objeto. Sin nada lejano las sombras salen
# blandas y con grano. Este cubito (invisible por lo lejos y lo pequeño) deja la misma nitidez en todos los sets.
ANCLA_DIST = 12600 / 16
me_ = bpy.data.meshes.new("ancla_sol"); bm_ = bmesh.new(); bmesh.ops.create_cube(bm_, size=.06); bm_.to_mesh(me_); bm_.free()
ANCLA = bpy.data.objects.new("ancla_sol", me_); sc.collection.objects.link(ANCLA)

def ver_solo(st):
    ANCLA.location = (meta["off"][st] / 16 + ANCLA_DIST, 0, 2)
    for s, cn in meta["colecciones"].items():
        if cn in COLS: COLS[cn].hide_render = s != st
    for cn, s in meta["props"].items():
        if cn in COLS: COLS[cn].hide_render = s != st
    for d in meta["actores"].values():
        oc = d["set"] != st
        for n in d["objetos"]:
            if n in OB: OB[n].hide_render = oc
    for n, s in meta["fx"].items():
        if n in OB: OB[n].hide_render = s != st

for t in trabajos:
    ver_solo(t["set"]); ti = time.time()
    if "frames" in t:
        for f in t["frames"]:
            sc.frame_set(f); sc.render.filepath = os.path.join(plan["salida"], f"{plan['prefijo']}{f:04d}.png"); bpy.ops.render.render(write_still=True)
        n = len(t["frames"])
    else:
        sc.frame_start, sc.frame_end = t["ini"], t["fin"]; sc.render.filepath = os.path.join(plan["salida"], plan["prefijo"])
        bpy.ops.render.render(animation=True); n = t["fin"] - t["ini"] + 1
    print(f"TRAMO_OK {t['set']} {n} cuadros en {time.time() - ti:.1f}s", flush=True)
print(f"PROCESO_OK {k} {time.time() - t0:.0f}s", flush=True)
