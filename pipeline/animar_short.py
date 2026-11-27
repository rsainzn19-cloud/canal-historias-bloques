"""Paso de animación (corre dentro de Blender): guion + tiempos de voz -> escena animada de Kino y NEKO.
Uso: blender --background blender/PRESENTADOR_9.blend --python pipeline/animar_short.py -- <guion.json> <tiempos.json> <salida_dir> [calidad]
calidad: "prueba" (540x960, 16 muestras) o "final" (1080x1920, 32 muestras)
"""
import bpy, os, sys, json, math, random
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
GUION, TIEMPOS, OUTDIR = argv[0], argv[1], argv[2]
CALIDAD = argv[3] if len(argv) > 3 else "prueba"
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
BL = os.path.join(ROOT, "blender")
S = 1 / 16
def V(x, y, z): return Vector((x * S, -z * S, y * S))
g = json.load(open(GUION, encoding="utf-8")); tm = json.load(open(TIEMPOS, encoding="utf-8"))
EX = {v: int(k) for k, v in json.load(open(os.path.join(BL, "texturas", "visor_estados.json"), encoding="utf-8")).items()}
FPS = 30; rnd = random.Random(7)
sc = bpy.context.scene

# ---------------------------------------------------------------- reparto
kino = bpy.data.objects["TV_rig"]
with bpy.data.libraries.load(os.path.join(BL, "NEKO_C_bn.blend"), link=False) as (src, dst):
    dst.collections = ["NEXO"]
sc.collection.children.link(dst.collections[0])
neko = next(o for o in dst.collections[0].all_objects if o.type == "ARMATURE")
neko.location = V(15, 0, 2); neko.scale = (.72, .72, .72); neko.rotation_euler = (0, 0, math.radians(18))
RIG = {"kino": kino, "neko": neko}

def F(t): return 1 + int(round(t * FPS))
def kprop(rig, name, val, f):
    rig[name] = val; rig.keyframe_insert(f'["{name}"]', frame=f)
def kexp(rig, nombre, f): kprop(rig, "expresion", EX[nombre], f)
def krot(rig, bone, f, x=None, y=None, z=None):
    pb = rig.pose.bones[bone]
    for i, v in enumerate((x, y, z)):
        if v is not None: pb.rotation_euler[i] = v; pb.keyframe_insert("rotation_euler", index=i, frame=f)
def kloc(ob, pos, f): ob.location = pos; ob.keyframe_insert("location", frame=f)

def fcurves(idblock):
    ad = idblock.animation_data
    if not ad or not ad.action: return []
    act = ad.action
    if hasattr(act, "fcurves") and len(getattr(act, "fcurves", [])): return list(act.fcurves)
    out = []
    for layer in getattr(act, "layers", []):
        for strip in layer.strips:
            for cb in strip.channelbags: out += list(cb.fcurves)
    return out

# ---------------------------------------------------------------- estado inicial
for r in RIG.values():
    for b in r.pose.bones: b.rotation_mode = "XYZ"
kexp(kino, "neutral", 1); kexp(neko, "gato_omega", 1)
krot(kino, "brazo.R", 1, x=math.radians(-20), z=0); krot(kino, "brazo.L", 1, x=0, z=math.radians(-6))
krot(kino, "cabeza", 1, x=0, y=0, z=0); krot(neko, "cabeza", 1, x=0, y=0, z=0)
krot(neko, "brazo.L", 1, z=math.radians(-8)); krot(neko, "brazo.R", 1, z=math.radians(8))
krot(kino, "cuerpo", 1, x=0, y=0, z=0); krot(neko, "cuerpo", 1, x=0, y=0, z=0)

# ---------------------------------------------------------------- cámara: planos, deslizamientos y acercamiento lento
PLANOS = {  # (cámara, objetivo) en coordenadas de diseño
    "general": ((3, 20, 92), (1, 13, 0)),
    "objeto": ((-4, 15, 36), (-14, 11.5, 5)),
    "medio": ((6, 19, 44), (1, 16.5, 0)),
    "cerrado": ((0, 21, 36), (-1.2, 20.5, 0)),   # centrado en la pantalla (está a la izquierda del panel)
    "neko": ((22, 14, 34), (15, 11, 2)),
}
cam = bpy.data.objects["cam_short"]; tgt = bpy.data.objects["cam_objetivo"]
cam.data.lens = 42; cam.data.dof.aperture_fstop = 2.2

def pose_cam(plano, empuje=0.0):
    c, t = (Vector(p) for p in PLANOS[plano])
    return V(*(c + (t - c) * empuje)), V(*t)

# ---------------------------------------------------------------- luz que sigue al guion
sol = bpy.data.objects["sol_calido"].data
bg = sc.world.node_tree.nodes["Background"].inputs["Strength"]
CALIDA, NOCHE = (1.0, .823, .604), (.56, .69, 1.0)
def kluz(f, noche):
    sol.color = NOCHE if noche else CALIDA; sol.energy = 1.6 if noche else 6.0; bg.default_value = .22 if noche else .55
    sol.keyframe_insert("color", frame=f); sol.keyframe_insert("energy", frame=f); bg.keyframe_insert("default_value", frame=f)
kluz(1, False)

# ---------------------------------------------------------------- líneas
L = g["lineas"]; T = tm["lineas"]; env = tm["intensidad"]
HOLD_EMOCION = int(.45 * FPS)
VISOR_SOLO = {"procesando", "confirmado", "glitch_a", "alerta_on", "dinero", "amor"}
prev_plano, prev_noche = None, False
cam_keys = []
HIST = [i for i, l in enumerate(L) if l.get("lugar") == "historia"]
if HIST:   # formato historia: frames donde se entra y se sale de la pantalla de Kino
    HB = F(T[HIST[0]]["t0"]) - 2
    _sig = next((i for i in range(HIST[-1] + 1, len(L)) if L[i].get("lugar") != "historia"), None)
    HC = (F(T[_sig]["t0"]) - 2) if _sig is not None else None
for i, (l, t) in enumerate(zip(L, T)):
    if l.get("lugar") == "historia":   # Kino narra en off: la imagen la pone animar_historia.py
        continue
    quien, otro = l["personaje"], ("neko" if l["personaje"] == "kino" else "kino")
    r, ro = RIG[quien], RIG[otro]
    f0, f1 = F(t["t0"]), F(t["t1"])
    fr = max(1, f0 - 2)   # la reacción cae 0-3 frames antes de la palabra
    # luz: azul durante la explicación
    noche = l["tramo"] == "explicacion"
    if noche != prev_noche: kluz(max(1, f0 - 20), prev_noche); kluz(f0, noche); prev_noche = noche
    # acción de cuerpo
    acc = l.get("accion", "ninguna")
    if acc == "toma":
        krot(r, "cabeza", max(1, fr - 3), x=0.0); krot(r, "cabeza", fr, x=.12)
        krot(r, "cabeza", fr + 3, x=-.24); krot(r, "cabeza", fr + 9, x=-.12); krot(r, "cabeza", f1, x=-.04)
    if acc == "brazos_arriba":
        for f, a in ((fr, .3), (fr + 4, 2.4), (f1, 2.2)):
            krot(r, "brazo.L", f, z=-a); krot(r, "brazo.R", f, z=a)
        krot(r, "brazo.L", f1 + 6, z=-.1); krot(r, "brazo.R", f1 + 6, z=.1)
    if acc == "señala" and quien == "kino" and (l.get("visual") or {}).get("modo") != "mano":
        krot(kino, "brazo.L", fr, z=math.radians(-6)); krot(kino, "brazo.L", fr + 5, z=math.radians(-75)); krot(kino, "brazo.L", f1 + 4, z=math.radians(-6))
    # Kino levanta el micrófono cuando habla y lo baja cuando escucha
    if quien == "kino":
        krot(kino, "brazo.R", max(1, fr - 4), x=math.radians(-20)); krot(kino, "brazo.R", fr + 2, x=math.radians(-78))
    else:
        krot(kino, "brazo.R", fr, x=math.radians(-78)); krot(kino, "brazo.R", fr + 6, x=math.radians(-20))
    # quien escucha mira al que habla (ojos primero, cabeza 4 frames después)
    lado = -1 if otro == "neko" else 1
    kexp(ro, "mira_izq" if otro == "neko" else "mira_der", fr)
    krot(ro, "cabeza", fr, y=None); krot(ro, "cabeza", fr + 4, y=.28 * (-lado if otro == "kino" else lado))
    krot(r, "cabeza", fr + 4, y=0)
    if f1 - fr > 40: kexp(ro, "parpadeo", fr + 30); kexp(ro, "mira_izq" if otro == "neko" else "mira_der", fr + 32)
    # cara del que habla: emoción primero, luego boca según la voz
    e = l["expresion"]
    kexp(r, e, fr)
    if e == "glitch_a":
        for k, f in enumerate(range(fr, f1, 3)): kexp(r, ("glitch_a", "glitch_b", "glitch_c")[k % 3], f)
    elif e == "alerta_on":
        for k, f in enumerate(range(fr, f1, 6)): kexp(r, "alerta_on" if k % 2 == 0 else "alerta_off", f)
    elif e == "panico_a":
        for k, f in enumerate(range(fr, fr + HOLD_EMOCION, 2)): kexp(r, "panico_a" if k % 2 == 0 else "panico_b", f)
    if e not in VISOR_SOLO:
        last = None
        for f in range(fr + HOLD_EMOCION, f1, 2):
            v = env[min(f - 1, len(env) - 1)]
            m = "neutral" if v < .1 else ("habla_1" if v < .35 else ("habla_2" if v < .65 else "habla_3"))
            if m != last: kexp(r, m, f); last = m
        kexp(r, e if e in ("feliz", "gato_feliz", "esceptico", "risa") else "neutral", f1)
    # cámara
    plano = l.get("plano", "medio")
    ini_c, ini_t = pose_cam(plano, 0.0); fin_c, fin_t = pose_cam(plano, .06)
    if prev_plano is None:
        cam_keys.append((1, ini_c, ini_t))
    elif plano != prev_plano:
        cam_keys.append((max(cam_keys[-1][0] + 1, fr - 10), *pose_cam(prev_plano, .06)))   # empieza a deslizarse
        cam_keys.append((fr + 12, ini_c, ini_t))                                            # llega ~22 frames después
    cam_keys.append((max(f1 - 2, cam_keys[-1][0] + 1), fin_c, fin_t))                      # acercamiento lento
    prev_plano = plano

if HIST:   # entrar a la pantalla antes de la historia y salir de ella al volver
    PANT_C, PANT_T = V(-1.2, 20.5, 8.5), V(-1.2, 20.5, -2)
    cam_keys = [k for k in cam_keys if k[0] < HB - 16 or (HC and k[0] > HC + 18)]
    cam_keys.append((HB - 16, *pose_cam("cerrado", .05))); cam_keys.append((HB - 1, PANT_C, PANT_T))
    if HC:
        sig_plano = L[_sig].get("plano", "medio")
        cam_keys.append((HC, PANT_C, PANT_T)); cam_keys.append((HC + 18, *pose_cam(sig_plano, 0.0)))
    cam_keys.sort(key=lambda k: k[0])
for f, c, t in cam_keys: kloc(cam, c, f); kloc(tgt, t, f)

# ---------------------------------------------------------------- utilería: pedestal, piezas en pedestal y en la mano
sys.path.append(os.path.join(BL, "scripts"))
import voxel_lib as vx
from mathutils import Matrix
CAT = json.load(open(os.path.join(BL, "props", "catalogo.json"), encoding="utf-8"))
PED = (-14, 0, 5)
set_col = bpy.data.collections.get("Set") or sc.collection
vx.box("pedestal", 8, 6, 8, PED[0], 3, PED[2], vx.mat("#1a1a1e", .04, .4), set_col)
vx.box("pedestal_borde", 8.4, .8, 8.4, PED[0], 6.2, PED[2], vx.mat("#d8343f", .04, .4), set_col)

def cargar_prop(nombre):
    with bpy.data.libraries.load(os.path.join(BL, "PROPS.blend"), link=False) as (src, dst):
        dst.collections = [f"prop_{nombre}"]
    c = dst.collections[0]; sc.collection.children.link(c)
    return next(o for o in c.objects if o.type == "EMPTY")

def kscale(ob, s, f): ob.scale = (s, s, s); ob.keyframe_insert("scale", frame=f)
def krotz(ob, a, f): ob.rotation_euler[2] = a; ob.keyframe_insert("rotation_euler", index=2, frame=f)
def pop_in(ob, s, f):
    kscale(ob, 0, max(1, f - 1)); kscale(ob, s * 1.15, f + 4); kscale(ob, s, f + 7)
def pop_out(ob, s, f):
    kscale(ob, s, max(1, f - 4)); kscale(ob, 0, f)

LEVANTA = (-1.25, -.35)   # pose de brazo.L para mostrar un objeto hacia la cámara (x, z)

def ancho_prop(root):
    """Ancho real (en unidades de diseño) de una pieza recién cargada, a escala 1."""
    bpy.context.view_layer.update()
    xs = [(o.matrix_world @ Vector(c)).x for o in root.children for c in o.bound_box]
    return (max(xs) - min(xs)) / S if xs else 1
eventos = [(i, l["visual"], F(t["t0"]) - 2, F(t["t1"])) for i, (l, t) in enumerate(zip(L, T)) if l.get("visual")]
ped_actual = None
for n, (i, vis, fa, fb) in enumerate(eventos):
    root = cargar_prop(vis["prop"]); alto = CAT[vis["prop"]]["alto"]; ancho = ancho_prop(root)
    kscale(root, 0, 1)
    if vis["modo"] == "pedestal":
        s = min(1.6, 12 / alto, 13 / ancho)
        root.location = V(PED[0], 6.6, PED[2]); root.rotation_euler = (0, 0, math.radians(20))
        if ped_actual: pop_out(ped_actual[0], ped_actual[1], fa)
        pop_in(root, s, fa + (3 if ped_actual else 0))
        krotz(root, math.radians(-70), max(1, fa - 1)); krotz(root, math.radians(15), fa + 8); krotz(root, math.radians(-15), fb + 20)
        ped_actual = (root, s)
    else:  # mano: se calcula con el brazo levantado y se emparenta al hueso
        s = min(1.0, 8 / alto, 9 / ancho)
        pb = kino.pose.bones["brazo.L"]; old = pb.rotation_euler.copy()
        pb.rotation_euler = (LEVANTA[0], 0, LEVANTA[1]); bpy.context.view_layer.update()
        tail = kino.matrix_world @ pb.tail
        root.matrix_world = Matrix.Translation(tail + V(0, .6, 1.2))
        mb = kino.matrix_world @ pb.matrix @ Matrix.Translation((0, pb.length, 0))
        root.parent = kino; root.parent_type = "BONE"; root.parent_bone = "brazo.L"
        root.matrix_parent_inverse = mb.inverted()
        pb.rotation_euler = old; bpy.context.view_layer.update()
        krot(kino, "brazo.L", max(1, fa - 3), x=0, z=math.radians(-6))
        krot(kino, "brazo.L", fa + 4, x=LEVANTA[0], z=LEVANTA[1]); krot(kino, "brazo.L", fb, x=LEVANTA[0] + .1, z=LEVANTA[1] + .1)
        krot(kino, "brazo.L", fb + 7, x=0, z=math.radians(-6))
        pop_in(root, s, fa + 2); pop_out(root, s, fb + 5)
for ob in [o for o in bpy.data.objects if o.name.startswith("prop_")]:
    for fc in fcurves(ob):
        for kp in fc.keyframe_points: kp.interpolation = "BEZIER"
END = F(tm["duracion"]) + 12
sc.frame_start, sc.frame_end = 1, END

# ---------------------------------------------------------------- interpolación y micro-movimiento
for ob in (cam, tgt):
    for fc in fcurves(ob):
        for kp in fc.keyframe_points: kp.interpolation = "BEZIER"; kp.easing = "AUTO"; kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
for r in RIG.values():
    for fc in fcurves(r):
        if fc.data_path.startswith('["'):
            for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"
def ruido(rig, bone, idx, fuerza, escala):
    path = f'pose.bones["{bone}"].rotation_euler'
    fc = next((c for c in fcurves(rig) if c.data_path == path and c.array_index == idx), None)
    if fc is None:
        krot(rig, bone, 1, **{"xyz"[idx]: 0.0}); fc = next(c for c in fcurves(rig) if c.data_path == path and c.array_index == idx)
    m = fc.modifiers.new("NOISE"); m.strength = fuerza; m.scale = escala; m.phase = rnd.random() * 100
for r in RIG.values():
    ruido(r, "cuerpo", 0, .03, 40); ruido(r, "cuerpo", 2, .03, 55); ruido(r, "cabeza", 2, .06, 30); ruido(r, "cabeza", 0, .04, 25)
for b in ("cola.0", "cola.2", "oreja.L", "oreja.R"):
    if b in neko.pose.bones: ruido(neko, b, 2, .25 if "cola" in b else .12, 20)
for fc in fcurves(cam):
    if fc.data_path == "location": m = fc.modifiers.new("NOISE"); m.strength = .004; m.scale = 35; m.phase = rnd.random() * 100

# ---------------------------------------------------------------- render
sc.render.fps = FPS
if CALIDAD == "final":
    sc.render.resolution_percentage = 100; sc.eevee.taa_render_samples = 32
else:
    sc.render.resolution_percentage = 50; sc.eevee.taa_render_samples = 16
sc.render.use_motion_blur = True
sc.render.image_settings.file_format = "PNG"
os.makedirs(OUTDIR, exist_ok=True)
sc.render.filepath = os.path.join(OUTDIR, "f_")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUTDIR, "escena.blend"), compress=True)
if os.environ.get("SOLO_FRAMES"):   # revisión rápida: solo algunos frames sueltos
    for f in [int(x) for x in os.environ["SOLO_FRAMES"].split(",")]:
        sc.frame_set(f); sc.render.filepath = os.path.join(OUTDIR, f"chk_{f:04d}.png"); bpy.ops.render.render(write_still=True)
elif HIST:   # solo los tramos del estudio; la historia la renderiza animar_historia.py
    for a, b in [(1, HB - 1)] + ([(HC, END)] if HC else []):
        sc.frame_start, sc.frame_end = a, b; sc.render.filepath = os.path.join(OUTDIR, "f_"); bpy.ops.render.render(animation=True)
else:
    bpy.ops.render.render(animation=True)
print("ANIMACION_OK", END)
