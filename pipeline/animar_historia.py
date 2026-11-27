"""Animación de una historia (corre dentro de Blender, escena vacía).
guion (formato historia) + tiempos de voz -> sets, reparto, acciones, efectos, tomas de cámara, sfx.json y render.
Uso: blender --background --factory-startup --python animar_historia.py -- <guion> <tiempos> <frames_dir> [prueba|final]
Env SOLO_FRAMES="a,b,c" renderiza solo esos frames (revisión rápida).

Cada línea = una toma. Tipos de toma (escena.plano):
  "nombre_de_plano_del_set"
  {"tipo": "actor", "actor": X, "encuadre": "cara|bolsillo|cuerpo|pies", "angulo": grados}
  {"tipo": "detalle", "punto": nombre|[x,y,z], "dist": 9, "angulo": 0, "alto": 1.5}
  {"tipo": "contrapicado", "actor"|"punto": ..., "dist": 26, "angulo": 0}
  {"tipo": "sobre_hombro", "desde": actor, "hacia": actor|punto}
  {"tipo": "primera_persona", "actor": X, "mira": punto|[x,y,z]|actor, "lente": 24, "inclina": 18}   (oculta su cabeza en esa toma)
  {"tipo": "sigue", "actor": X, "dist": 30, "angulo": grados, "elev": 0}   (la cámara sigue al actor cuadro a cuadro)
  + "mov": "acerca|aleja|orbita|sube|baja|lateral|quieta", "cantidad": n, "lente": mm, "f": fstop,
  + "transicion": "corte" (por defecto) | "desliza"
"""
import bpy, os, sys, json, math, random
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:]
GUION, TIEMPOS, OUTDIR = argv[0], argv[1], argv[2]
CALIDAD = argv[3] if len(argv) > 3 else "prueba"
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
BL = os.path.join(ROOT, "blender"); sys.path.append(os.path.join(BL, "scripts")); sys.path.append(os.path.join(ROOT, "pipeline"))
from plan_render import expandir_tomas, tramo_video
import voxel_lib as vx, gente, sets, colision
from voxel_lib import V, S
try:   # kit v7: sets históricos y acciones de personajes
    import sets_v7; sets.SETS.update(sets_v7.SETS)
except ImportError: sets_v7 = None
try: import gente_v7; ACC_V7 = gente_v7.ACCIONES
except ImportError: ACC_V7 = {}
try:   # kit Alkemade: sets nuevos (los arma otro bloque; puede no existir todavía)
    import sets_alk; sets.SETS.update(sets_alk.SETS)
except ImportError: sets_alk = None
except Exception as e_:   # a medio escribir: que no tumbe las historias que no lo usan
    sets_alk = None; print("AVISO: sets_alk no carga:", repr(e_))
import efectos   # fuego, trazadoras, humo, nieve, gas, chorro, ramas, explosión grande, nubes, ruta, flecha

g = json.load(open(GUION, encoding="utf-8")); tm = json.load(open(TIEMPOS, encoding="utf-8"))
FPS = 30; rnd = random.Random(11)
def F(t): return 1 + int(round(t * FPS))

L, T = expandir_tomas(g["lineas"], tm["lineas"])
USA_INSERTOS = any(l.get("escena", {}).get("set") == "insertos" for l in L)
idx_h, B, C = tramo_video(L, T, tm)
SFX = []   # (frame, tipo, duracion_frames)

# ---------------------------------------------------------------- escena y sets (cada set desplazado en X)
vx.escena_limpia("HISTORIA"); sc = bpy.context.scene
SETS_USADOS = g.get("sets") or [g["set"]]
PUNTOS, PLANOS, LIM, OBJ, OFF = {}, {}, {}, {}, {}
for k, nombre in enumerate(SETS_USADOS):
    off = k * 900; OFF[nombre] = off   # hay exteriores grandes: que ningún set alcance al vecino
    col = vx.coll(f"SET_{nombre}")
    info = sets.SETS[nombre](col)
    for ob in col.objects:
        if ob.parent is None: ob.location.x += off * S
    for n, p in info["puntos"].items():
        PUNTOS[n] = (p[0] + off, p[1], p[2]); PUNTOS[f"{nombre}:{n}"] = PUNTOS[n]   # "set:punto" evita choques de nombres
    for n, (c, t) in info["planos"].items(): PLANOS[n] = ((c[0] + off, c[1], c[2]), (t[0] + off, t[1], t[2]))
    a, b, z0, z1 = info.get("limites", (-1e9, 1e9, -1e9, 1e9)); LIM[nombre] = (a + off, b + off, z0, z1)
    OBJ.update(info["objetos"])
if USA_INSERTOS:   # escenario de insertos: fondos de color donde aparece el objeto o número del que se habla
    off = -2000; OFF["insertos"] = off; col = vx.coll("SET_insertos")
    info = sets.insertos(col)
    for ob in col.objects:
        if ob.parent is None: ob.location.x += off * S
    for n, p in info["puntos"].items(): PUNTOS[n] = (p[0] + off, p[1], p[2])
    LIM["insertos"] = (-1e9, 1e9, -1e9, 1e9); OBJ.update(info["objetos"]); SETS_USADOS.append("insertos")
for ob_q in [o for o in bpy.data.objects if any(o.name.startswith(q) for q in g.get("quitar_objetos", []))]:   # relleno que estorba a los actores
    bpy.data.objects.remove(ob_q, do_unlink=True)
cam, tgt = vx.set_estandar(cam_pos=(0, 20, 60), cam_obj=(0, 12, 0))
bpy.data.objects["piso"].hide_render = bpy.data.objects["piso"].hide_viewport = True
COL_G = vx.coll("GENTE"); COL_FX = vx.coll("EFECTOS")

def set_de_linea(i): return L[i]["escena"].get("set", SETS_USADOS[0])

SET_ACT = None; PROP_SET = {}; FX_SET = {}   # a qué set pertenece cada objeto: el render solo carga lo que se ve
def marcar_fx():
    for o_ in COL_FX.objects:
        if o_.name not in FX_SET: FX_SET[o_.name] = SET_ACT

def cargar_prop(nombre):
    with bpy.data.libraries.load(os.path.join(BL, "PROPS.blend"), link=False) as (src, dst):
        dst.collections = [f"prop_{nombre}"]
    c = dst.collections[0]; sc.collection.children.link(c); PROP_SET[c.name] = SET_ACT
    return next(o for o in c.objects if o.type == "EMPTY")

def bone_parent(ob, rig, bone):
    pb = rig.pose.bones[bone]
    mb = rig.matrix_world @ pb.matrix @ Matrix.Translation((0, pb.length, 0))
    w = ob.matrix_world.copy(); ob.parent = rig; ob.parent_type = "BONE"; ob.parent_bone = bone
    ob.matrix_parent_inverse = mb.inverted(); ob.matrix_world = w

# ---------------------------------------------------------------- reparto
R, POS, BOLS, SET_DE = {}, {}, {}, {}
ALTO = {}   # actores que empiezan en el aire (reparto "alto" o "pos" = punto con altura): las tomas de actor miran a esa altura
EMUS = {n for n, d in g["reparto"].items() if d.get("especie") == "emu"}
CAT = json.load(open(os.path.join(BL, "props", "catalogo.json"), encoding="utf-8"))
for nombre, d in g["reparto"].items():
    st = d.get("set", SETS_USADOS[0]); off = OFF[st]; SET_DE[nombre] = st
    if isinstance(d["pos"], str):   # "pos": nombre de un punto del set (con su altura)
        q_ = PUNTOS.get(f"{st}:{d['pos']}") or PUNTOS.get(d["pos"])
        if q_ is None: raise ValueError(f"reparto '{nombre}': el set {st} no tiene el punto '{d['pos']}'")
        x, z = q_[0], q_[2]
        if abs(q_[1]) > .01: ALTO[nombre] = q_[1]
    else: x, z = d["pos"][0] + off, d["pos"][1]
    if d.get("alto") is not None: ALTO[nombre] = d["alto"]
    if d.get("especie") == "emu": r = gente.emu(nombre, COL_G, x=x, z=z, rot_y=d.get("rot", 0))
    else: r = gente.persona(nombre, d.get("look", {}), COL_G, x=x, z=z, rot_y=d.get("rot", 0))
    if d.get("escala"): r.scale = (d["escala"],) * 3   # niños y jóvenes
    R[nombre] = r; POS[nombre] = (x, z)
    gente.kpos(r, 1, x, z, rot=d.get("rot", 0)); gente.kexp(r, d.get("cara", "neutral"), 1)
    if nombre in ALTO: r.location[2] = ALTO[nombre] * S; r.keyframe_insert("location", index=2, frame=1)
    for bn in ("cabeza", "cuerpo", "brazo.L", "brazo.R"): gente.k(r, bn, 1, x=0, y=0, z=0)
    if d.get("bolsillo"):
        bpy.context.view_layer.update()
        SET_ACT = st; p = cargar_prop(d["bolsillo"])
        p.matrix_world = r.matrix_world @ Matrix.Translation(V(1.7, gente.PIERNA + 6.2, 1.95)) @ Matrix.Diagonal((.4, .4, .4, 1))
        bone_parent(p, r, "cuerpo"); BOLS[nombre] = p

MANO = {}   # (quién, objeto) -> objeto en la mano
LLEVADOS = {}   # quién carga qué: el control revisa que no se le meta en el cuerpo
def poner_en_mano(nombre, prop, lado, f, escala=1.0, ajuste=(0, 0, 0), rot=0, hueso=None, pos=None, rot3=None):
    """Pone un objeto en la mano (sigue al brazo) o, con hueso="cuerpo" y pos=(x, y, z), lo sostiene frente al cuerpo. Aparece en el frame f."""
    r = R[nombre]; p = cargar_prop(prop); sx = 1 if lado == "L" else -1; hn_ = hueso or f"brazo.{lado}"; hb = r.data.bones[hn_]
    punta = hb.matrix_local @ Matrix.Translation((0, hb.length, 0))
    p.parent = r; p.parent_type = "BONE"; p.parent_bone = hn_; p.matrix_parent_inverse = punta.inverted()
    p.location = V(*pos) if pos else V(sx * 5.25 + ajuste[0], gente.PIERNA - .6 + ajuste[1], 2.2 + ajuste[2])
    p.rotation_euler = tuple(math.radians(a_) for a_ in rot3) if rot3 else (0, 0, math.radians(rot))
    LLEVADOS.setdefault(nombre, []).append((prop, [o for o in p.children_recursive if o.type == "MESH"], hn_))
    kscale(p, 0, 1)
    if f > 2: kscale(p, 0, f - 1)
    kscale(p, escala, f); p["es"] = escala; MANO[(nombre, prop)] = p
    return p

def frame_de(i, en):
    a, b = F(T[i]["t0"]), F(T[i]["t1"])
    if isinstance(en, list): return a + int((b - a) * en[0]), a + int((b - a) * en[1])
    return a + int((b - a) * (en or 0))

def punto(p, quien=None):
    if isinstance(p, str): q = PUNTOS[p]; return (q[0], q[2])
    off = OFF[SET_DE[quien]] if quien else 0
    return (p[0] + off, p[1])

def punto3(p, i):
    if isinstance(p, str): return Vector(PUNTOS[p])
    off = OFF[set_de_linea(i)]
    return Vector((p[0] + off, p[1], p[2]))

# ---------------------------------------------------------------- acciones y efectos, en orden de tiempo
acciones = []
for i in idx_h:
    pl = L[i]["escena"].get("plano")
    if isinstance(pl, dict) and pl.get("tipo") == "inserto":   # contenido automático del inserto
        st = pl.get("escenario", "inserto")
        extra = [{"fondo": pl.get("fondo", "#2f8f7a"), "escenario": st, "en": 0.0}]
        if pl.get("prop"): extra += [{"aparece": pl["prop"], "donde": st, "rot": pl.get("rot", 25), "escala": pl.get("escala"), "en": 0.0},
                                     {"desaparece": pl["prop"], "en": 1.0}]
        if pl.get("numero") or pl.get("contador"):
            extra += [{"numero": str(pl.get("numero", pl.get("contador", [""])[-1])), "contador": pl.get("contador", []), "donde": st,
                       "color": pl.get("color", "#ffd23f"), "en": [0.0, 1.0]}]
        if pl.get("resaltar") and pl.get("prop"): extra += [{"resaltar": pl["prop"], "en": [0.25, 1.0]}]
        if pl.get("derrite") and pl.get("prop"): extra += [{"efecto": "derretir_prop", "prop": pl["prop"], "donde": st, "en": [0.15, 0.85]}]
        L[i]["escena"]["acciones"] = extra + L[i]["escena"].get("acciones", [])
    for a in L[i]["escena"].get("acciones", []):
        f = frame_de(i, a.get("en", 0)); fa = f[0] if isinstance(f, tuple) else f
        acciones.append((fa, i, a, f))
acciones.sort(key=lambda x: x[0])
PROPS_VIVOS = {}
INS_ALTO, INS_ANCHO = {}, {}   # tamaño del contenido de cada inserto (para encuadrarlo)
def kscale(ob, s, f): ob.scale = (s, s, s); ob.keyframe_insert("scale", frame=f)
ZUMBIDO_DESDE = None
EFECTOS_ALK = {"fuego", "trazadoras", "humo", "nieve_cae", "gas", "chorro", "ramas", "explosion_grande", "nubes_suben", "ruta", "flecha"}
DIFERIDOS = []   # efectos de efectos.py: se arman después de la cámara

def objeto_de(nombre):
    """Objeto animable por nombre: del set (OBJ) o un accesorio que ya apareció (PROPS_VIVOS)."""
    ob_ = OBJ.get(nombre) or PROPS_VIVOS.get(nombre)
    if ob_ is None: print(f"AVISO: no existe el objeto '{nombre}' (ni en el set ni en escena): se omite la acción")
    return ob_

def girar_obj(ob_, f0, f1, grados):
    """Gira el objeto en Z (vertical) unos grados entre f0 y f1, partiendo de su giro en f0."""
    r0_ = gente._valor(ob_, "rotation_euler", 2, f0, ob_.rotation_euler[2])
    ob_.rotation_euler[2] = r0_; ob_.keyframe_insert("rotation_euler", index=2, frame=f0)
    ob_.rotation_euler[2] = r0_ + math.radians(grados); ob_.keyframe_insert("rotation_euler", index=2, frame=f1)

for fa, i, a, f in acciones:
    marcar_fx(); SET_ACT = SET_DE[a["quien"]] if a.get("quien") in SET_DE else set_de_linea(i)
    fr = f if not isinstance(f, tuple) else f[0]
    if not a.get("en") and (a.get("hace") in ("oculta", "muestra", "agarra") or a.get("entrada") == "seco" or "fondo" in a or "desaparece" in a):
        fr = max(2, fr - 2)   # lo que ya debe estar así al cortar: el corte cae 2 cuadros antes que el inicio de la frase
    if "quien" in a and "hace" in a:
        r = R[a["quien"]]; h = a["hace"]
        if h == "camina":
            dest = punto(a["a"], a["quien"]); gente.caminar(r, f[0], f[1], POS[a["quien"]], dest, brazos=a.get("brazos", True)); POS[a["quien"]] = dest
        elif h == "gira": gente.girar(r, fr, a["grados"], dur=a.get("dur", 8)); SFX.append((fr, "giro", 8)) if a.get("dur", 8) <= 5 else None
        elif h == "cara": gente.kexp(r, a["cara"], fr)
        elif h == "reaccion":
            gente.reaccion(r, fr, a["cara"], salto=a.get("salto", False), brazos=a.get("brazos"))
            if a.get("salto"): SFX.append((fr + 12, "aterriza", 6))
        elif h == "mira": gente.mirar(r, fr, a.get("yaw", 0), a.get("cara"))
        elif h == "asoma": gente.asomarse(r, fr)
        elif h == "brazos_abajo": gente.brazos_abajo(r, fr)
        elif h == "cubrirse": gente.cubrirse(r, fr)
        elif h == "senala": gente.senalar(r, fr, a.get("lado", "L"))
        elif h == "presenta": gente.presentar(r, fr, a.get("lado", "L")); SFX.append((fr + 4, "tada", 30))
        elif h == "habla": gente.hablar(r, f[0], f[1])
        elif h == "oculta": kscale(r, 1.0 * r.get("es_base", r.scale[0]), max(2, fr - 1)); kscale(r, 0, fr)
        elif h == "muestra":   # el actor no existe en pantalla hasta este frame
            base_ = r.get("es_base", r.scale[0] or 1.0); r["es_base"] = base_; kscale(r, 0, 1); kscale(r, 0, max(2, fr - 1)); kscale(r, base_, fr)
        elif h == "agarra": poner_en_mano(a["quien"], a["prop"], a.get("lado", "R"), fr, a.get("escala", 1.0), a.get("ajuste", (0, 0, 0)), a.get("rot", 0), a.get("hueso"), a.get("pos"), a.get("rot3"))
        elif h == "suelta":
            p_ = MANO.pop((a["quien"], a["prop"])); kscale(p_, p_["es"], max(2, fr - 1)); kscale(p_, 0, fr)
        elif h in ACC_V7:
            f0_, f1_ = f if isinstance(f, tuple) else (fr, fr + 30)
            ACC_V7[h](r, f0_, f1_, **{k_: v_ for k_, v_ in a.items() if k_ not in ("quien", "hace", "en")})
            if h == "sellar": SFX.append((int((f0_ + f1_) / 2), "sello", 10))
            elif h in ("teclear", "aplaude"): SFX.extend((ff_, "tic", 3) for ff_ in range(f0_, f1_, 6))
            elif h == "sube_escalera": SFX.extend((ff_, "paso", 4) for ff_ in range(f0_, f1_, 8))
            elif h == "dispara": SFX.extend((ff_, "disparo", 6) for ff_ in range(f0_, f1_, 4))
            elif h == "silba": SFX.append((f0_, "ondas", f1_ - f0_))   # tono agudo que ondula: el silbato
            elif h == "descarga": SFX.append((f0_, "chisporroteo", f1_ - f0_))
            elif h == "clavado": SFX.append((f1_, "aterriza", 6)); SFX.append((f1_, "burbujas", 20))
            if h in ("voltereta_atras", "clavado"):   # mueven el objeto del actor: el próximo "camina" parte de donde quedó
                POS[a["quien"]] = (gente._valor(r, "location", 0, f1_ + 2, r.location[0]) / S, -gente._valor(r, "location", 1, f1_ + 2, r.location[1]) / S)
        else: raise ValueError(f"Acción desconocida: {h}")
    elif "flujo" in a:   # línea de montaje: copias de un objeto que avanzan una tras otra
        f0, f1 = f if isinstance(f, tuple) else (f, f + 90)
        d0, d1 = PUNTOS[a["desde"]], PUNTOS[a["a"]]; paso = a.get("cada", 10); viaje = a.get("viaje", 70)
        for k_ in range(a.get("n", 10)):
            p = cargar_prop(a["flujo"]); g0 = f0 + k_ * paso; g1 = g0 + viaje
            kscale(p, 0, 1); kscale(p, 0, max(2, g0 - 1)); kscale(p, a.get("escala", 1.0), g0); kscale(p, a.get("escala", 1.0), g1); kscale(p, 0, g1 + 1)
            p.location = V(*d0); p.keyframe_insert("location", frame=g0); p.location = V(*d1); p.keyframe_insert("location", frame=g1)
            for c_ in gente._fcurves(p):
                if c_.data_path == "location":
                    for kp_ in c_.keyframe_points: kp_.interpolation = "LINEAR"
    elif "gira_objeto" in a and "grados" in a:   # giro de unos grados, con arranque y frenado suaves (la torreta)
        ob_ = objeto_de(a["gira_objeto"])
        if ob_ is not None:
            f0, f1 = f if isinstance(f, tuple) else (f, f + 30)
            girar_obj(ob_, f0, f1, a["grados"]); SFX.append((f0, "motor", f1 - f0))
    elif "gira_objeto" in a:
        ob_ = OBJ[a["gira_objeto"]]; f0, f1 = f if isinstance(f, tuple) else (f, f + 60)
        ob_.keyframe_insert("rotation_euler", index=2, frame=f0); ob_.rotation_euler[2] += a.get("vueltas", 1) * 2 * math.pi; ob_.keyframe_insert("rotation_euler", index=2, frame=f1)
        for c_ in gente._fcurves(ob_):
            for kp_ in c_.keyframe_points: kp_.interpolation = "LINEAR"
    elif "abre" in a:   # puertas: el Empty gira en Z (grados negativos = cierra)
        ob_ = objeto_de(a["abre"])
        if ob_ is not None:
            f0, f1 = f if isinstance(f, tuple) else (f, f + 12)
            girar_obj(ob_, f0, f1, a.get("grados", 100)); SFX.append((f0, "giro", 8))
    elif "cae_objeto" in a:   # cae "alto" con gravedad, rebota dos veces y levanta polvo
        ob_ = objeto_de(a["cae_objeto"])
        if ob_ is not None:
            alto_ = a.get("alto", 14); f0 = fr; z0 = gente._valor(ob_, "location", 2, f0, ob_.location[2])
            caida_ = max(4, int(round(math.sqrt(2 * alto_ / .174))))   # gravedad real: 9.8 m/s² = 0.174 unidades/frame²
            if isinstance(f, tuple): caida_ = max(4, min(caida_, f[1] - f[0]))
            pts_ = [(f0 + k_, alto_ * (1 - (k_ / caida_) ** 2)) for k_ in range(caida_ + 1)]
            fl_ = f0 + caida_; rb_ = alto_ * .1
            pts_ += [(fl_ + 3, rb_), (fl_ + 6, 0), (fl_ + 8, rb_ * .3), (fl_ + 10, 0)]
            ob_.location[2] = z0; ob_.keyframe_insert("location", index=2, frame=max(1, f0 - 1))
            for ff_, h_ in pts_: ob_.location[2] = z0 - (alto_ - h_) * S; ob_.keyframe_insert("location", index=2, frame=ff_)
            efectos._interp(ob_, "location", "LINEAR", desde=f0, hasta=fl_)
            loc_ = Vector((ob_.location[0], ob_.location[1], z0 - alto_ * S))   # donde aterriza (en mundo)
            w_ = (ob_.parent.matrix_world @ ob_.matrix_parent_inverse @ loc_) if ob_.parent else loc_
            if a.get("polvo", True): sets.polvo((w_.x / S, w_.z / S, -w_.y / S), fl_, fl_ + 20, COL_FX, n=12, seed=fa, color=a.get("color", "#c9a46a"))
            SFX.append((fl_, "aterriza", 6)); SFX.append((fl_, "polvo", 20))
    elif "vuela" in a:   # el objeto avanza dir * dist (diseño) a velocidad constante
        ob_ = objeto_de(a["vuela"])
        if ob_ is not None:
            f0, f1 = f if isinstance(f, tuple) else (f, f + 60)
            d_ = Vector(a.get("dir", (1, 0, 0))); d_ = d_.normalized() if d_.length > 1e-6 else Vector((1, 0, 0))
            p0_ = Vector([gente._valor(ob_, "location", k_, f0, ob_.location[k_]) for k_ in range(3)])
            ob_.location = p0_; ob_.keyframe_insert("location", frame=f0)
            ob_.location = p0_ + V(*(d_ * a.get("dist", 60))); ob_.keyframe_insert("location", frame=f1)
            efectos._interp(ob_, "location", "LINEAR", desde=f0, hasta=f0)
            if a.get("son", "motor"): SFX.append((f0, a.get("son", "motor"), f1 - f0))
    elif "muestra_objeto" in a or "oculta_objeto" in a:   # objeto del set que empieza con escala 0 (nieve_hueco) o que se va
        muestra_ = "muestra_objeto" in a; ob_ = objeto_de(a.get("muestra_objeto") or a.get("oculta_objeto"))
        if ob_ is not None:
            f0, f1 = f if isinstance(f, tuple) else (fr, fr + (1 if a.get("seco") else 8))
            es_ = a.get("escala", 1.0) if muestra_ else 0.0
            s0_ = [gente._valor(ob_, "scale", k_, f0, ob_.scale[k_]) for k_ in range(3)]
            ob_.scale = s0_; ob_.keyframe_insert("scale", frame=max(1, f0))
            ob_.scale = (es_,) * 3; ob_.keyframe_insert("scale", frame=max(2, f1))
            efectos._interp(ob_, "scale", "CONSTANT" if a.get("seco") else "BEZIER", desde=f0, hasta=f0)
    elif "efecto" in a and a["efecto"] in EFECTOS_ALK:   # se arman después de la cámara: leen posiciones animadas y la distancia a la cámara
        DIFERIDOS.append((fa, i, a, f, SET_ACT))
    elif "efecto" in a:
        e = a["efecto"]; d = PUNTOS.get(a.get("donde", "boca"), (0, 12, 0))
        if e == "encender":
            sets.encender(OBJ[a["objeto"]], fr); SFX.append((fr, "enciende", 20))
            if a["objeto"] == "tubo": ZUMBIDO_DESDE = fr
        elif e == "derretir":
            barra = BOLS[a["quien"]]; sc.frame_set(f[0]); bpy.context.view_layer.update()
            w = barra.matrix_world.translation
            m = sets.derretir(barra, f[0], f[1], COL_FX, (w.x / S, w.z / S - 1.2, -w.y / S + .3))
            m.parent = R[a["quien"]]; m.matrix_parent_inverse = R[a["quien"]].matrix_world.inverted()
            SFX.append((f[0], "chisporroteo", f[1] - f[0]))
        elif e == "palomitas":
            for fb in sets.palomitas((d[0], d[1] + 4, d[2]), f[0], f[1], COL_FX): SFX.append((fb, "pop", 4))
        elif e == "explotar": sets.explotar((d[0] + .5, d[1] + a.get("alto", 5), d[2]), fr, COL_FX, n=a.get("n", 40)); SFX.append((fr, "explosion", 20))
        elif e == "chispazo": sets.explotar((d[0], d[1], d[2]), fr, COL_FX, n=a.get("n", 14), seed=fa, colores=("#fff3a0", "#ffb52e")); SFX.append((fr, "chisporroteo", 14))
        elif e == "ondas": sets.ondas((d[0] - 1.5, d[1] + 4.5, d[2]), f[0], f[1], COL_FX); SFX.append((f[0], "ondas", f[1] - f[0]))
        elif e == "agua_vibra":
            grande = dict(n=a.get("n", 16), radio=a.get("radio", 3.4), lado=a.get("lado", 2.0), amp_max=a.get("amp", 1.6)) if (str(a.get("donde", "")).startswith("inserto") or a.get("grande")) else {}
            sets.agua_vibra((d[0], d[1] + a.get("alto", 10), d[2] + a.get("z", 0)), f[0], f[1], COL_FX, seed=fa, **grande); SFX.append((f[0], "burbujas", f[1] - f[0]))
        elif e == "sellar": sets.sellar(d, fr, COL_FX); SFX.append((fr, "sello", 10))
        elif e == "derretir_prop":
            p = PROPS_VIVOS[a["prop"]]
            m_ = sets.derretir(p, f[0], f[1], COL_FX, (d[0], d[1] + 1.2, d[2] + 3)); SFX.append((f[0], "chisporroteo", f[1] - f[0]))
            fin_ = next((ff for ff2, ii, aa, ff in acciones if aa.get("desaparece") == a["prop"] and ff2 > f[0]), f[1] + 10)
            m_.keyframe_insert("scale", frame=fin_ - 1); m_.scale = (0, 0, 0); m_.keyframe_insert("scale", frame=fin_)   # la mancha se va con el inserto
        elif e == "polvo":
            f0, f1 = f if isinstance(f, tuple) else (f, f + 30)
            sets.polvo(d, f0, f1, COL_FX, seed=fa); SFX.append((f0, "polvo", f1 - f0))
        elif e == "disparo_fallido":
            f0, f1 = f if isinstance(f, tuple) else (f, f + 40)
            for fd in sets.disparo_fallido(d, f0, f1, COL_FX, seed=fa): SFX.append((fd, "disparo", 6))
        elif e == "atasco":   # la ametralladora se traba: humo y un "clonc"
            sets.polvo((d[0], d[1] + 7, d[2]), fr, fr + 10, COL_FX, n=6, seed=fa, color="#9a9a9a"); SFX.append((fr, "atasco", 12))
    elif "bandada" in a:
        n = a.get("n", 12); o = punto(a["desde"]); dest = punto(a["a"]) if a.get("a") else o
        f0, f1 = f if isinstance(f, tuple) else (f, f + 90); modo = a.get("modo", "come")
        lado = max(5, (n ** .5) * 2.8)
        for k_ in range(n):
            rx, rz = rnd.uniform(-lado, lado), rnd.uniform(-lado * .7, lado * .7)
            nom = f"emu_b{fa}_{k_}"; esc = rnd.uniform(.85, 1.1)
            e_ = gente.emu(nom, COL_G, x=o[0] + rx, z=o[1] + rz, rot_y=rnd.uniform(-180, 180), escala=esc)
            e_.keyframe_insert("location", frame=1); e_.keyframe_insert("rotation_euler", index=2, frame=1)
            e_.scale = (0,) * 3; e_.keyframe_insert("scale", frame=1); e_.keyframe_insert("scale", frame=f0 - 1)
            e_.scale = (esc,) * 3; e_.keyframe_insert("scale", frame=f0)
            if modo == "come": gente.picotear(e_, f0, f1, seed=k_)
            else:
                ini = (o[0] + rx, o[1] + rz)
                if modo == "dispersa":
                    ang = math.atan2(rx, rz) + rnd.uniform(-.5, .5); dist = rnd.uniform(35, 60)
                    fin = (ini[0] + math.sin(ang) * dist, ini[1] + math.cos(ang) * dist)
                else: fin = (dest[0] + rx * .8, dest[1] + rz * .8)
                j = rnd.randint(0, 10)
                gente.caminar(e_, f0 + j, f1, ini, fin, zancada=10)
            gente.vida(e_, seed=k_)
        SFX.append((f0, "emus", f1 - f0))
    elif "resaltar" in a:
        f0, f1 = f if isinstance(f, tuple) else (f, f + 30)
        obj = PROPS_VIVOS.get(a["resaltar"]) or R.get(a["resaltar"])
        if obj is not None:
            mallas = [o for o in obj.children_recursive if o.type == "MESH"] if obj.type == "EMPTY" else \
                     [o for o in bpy.data.objects if o.type == "MESH" and o.parent == obj]
            sets.contorno(mallas, f0, f1); SFX.append((f0, "brillo", 10))
    elif "fondo" in a:
        sets.color_fondo(OBJ[f"fondo_{a['escenario']}"], a["fondo"], fr)
    elif "numero" in a:
        f0, f1 = f if isinstance(f, tuple) else (f, f + 30)
        d = PUNTOS[a["donde"]] if isinstance(a["donde"], str) else tuple(punto3(a["donde"], i))
        valores = [str(v) for v in a.get("contador", [])] or [a["numero"]]   # contador: muestra varios valores seguidos
        largo = max(len(v) for v in valores)
        INS_ALTO[i] = 9; INS_ANCHO[i] = (largo * 4 - 1) * 1.1
        paso = max(3, int((f1 - f0) * .55 / max(len(valores), 1)))
        for kv, val in enumerate(valores):
            num, chars = sets.numero_3d(val, (d[0], d[1] + 1, d[2]), COL_FX, a.get("color", "#ffd23f"), px=a.get("px", 1.1), por_caracter=True)
            g0 = f0 + kv * paso; g1 = (f0 + (kv + 1) * paso) if kv + 1 < len(valores) else f1
            kscale(num, 0, 1); kscale(num, 0, g0 - 1); kscale(num, 1, g0); kscale(num, 1, g1 - 1); kscale(num, 0, g1)
            yaw_ = a.get("yaw", 20)
            num.rotation_euler[2] = math.radians(-yaw_); num.keyframe_insert("rotation_euler", index=2, frame=f0)
            num.rotation_euler[2] = math.radians(yaw_ * .85); num.keyframe_insert("rotation_euler", index=2, frame=f1)
            if kv == 0 or kv == len(valores) - 1:   # el primero y el último caen dígito por dígito
                for kc, ch in enumerate(chars):
                    fc_ = g0 + kc * 2; base = ch.location.copy()
                    ch.scale = (0, 0, 0); ch.keyframe_insert("scale", frame=1); ch.keyframe_insert("scale", frame=fc_)
                    ch.location = base + V(0, 9, 0); ch.keyframe_insert("location", frame=fc_)
                    ch.scale = (1.15, 1.15, 1.15); ch.keyframe_insert("scale", frame=fc_ + 4)
                    ch.location = base; ch.keyframe_insert("location", frame=fc_ + 5)
                    ch.location = base + V(0, .9, 0); ch.keyframe_insert("location", frame=fc_ + 8)
                    ch.scale = (1, 1, 1); ch.keyframe_insert("scale", frame=fc_ + 9); ch.location = base; ch.keyframe_insert("location", frame=fc_ + 11)
                    SFX.append((fc_ + 5, "aterriza", 4))
            else:
                SFX.append((g0, "tic", 3))
    elif "mueve" in a:
        p = PROPS_VIVOS[a["mueve"]]; d = PUNTOS[a["a"]] if isinstance(a["a"], str) else (a["a"][0] + OFF[set_de_linea(i)], 0, a["a"][1])
        p.keyframe_insert("location", frame=f[0]); p.location = V(*d); p.keyframe_insert("location", frame=f[1])
        if a.get("son", "motor"): SFX.append((f[0], a.get("son", "motor"), f[1] - f[0]))
    elif "aparece" in a:
        p = cargar_prop(a["aparece"]); d = PUNTOS[a["donde"]] if isinstance(a["donde"], str) else punto3(a["donde"], i)
        clave_ = a.get("como", a["aparece"])   # "como": nombre propio para tener varias copias del mismo objeto
        if "rot" in a: p.rotation_euler[2] = math.radians(a["rot"])
        kscale(p, 0, 1); kscale(p, 0, fr - 1)
        if str(a.get("donde", "")).startswith("inserto"):   # en el escenario de insertos: se ajusta al cuadro y gira lento
            p.scale = (1, 1, 1); bpy.context.view_layer.update()
            pts = [(o.matrix_world @ Vector(c)) for o in p.children for c in o.bound_box]
            ancho = max(max(v.x for v in pts) - min(v.x for v in pts), max(v.y for v in pts) - min(v.y for v in pts)) / S if pts else 8
            alto = (max(v.z for v in pts) - min(v.z for v in pts)) / S if pts else 8
            es = min(14 / max(ancho, 1), 13 / max(alto, 1), 3.5)
            INS_ALTO[i] = alto * es; p["es"] = es
            ff1 = next((ff for ff2, ii, aa, ff in acciones if "desaparece" in aa and aa["desaparece"] == a["aparece"] and ff2 > fr), fr + 40)
            entrada = a.get("entrada") or ("cae", "vuela", "cae", "crece")[i % 4]
            r0 = math.radians(a.get("rot", 25))
            if entrada == "cae":       # cae desde arriba girando, rebota y se asienta
                kscale(p, es, fr)
                for ff, dy in ((fr, 26), (fr + 7, 0), (fr + 10, 2.2), (fr + 13, 0), (fr + 15, .5), (fr + 17, 0)):
                    p.location = V(d[0], d[1] + dy, d[2]); p.keyframe_insert("location", frame=ff)
                p.rotation_euler[2] = r0 - 1.6; p.keyframe_insert("rotation_euler", index=2, frame=fr)
                SFX.append((fr + 7, "aterriza", 6))
            elif entrada == "vuela":   # entra volando desde un costado, girando
                kscale(p, es * .8, fr); kscale(p, es, fr + 8)
                p.location = V(d[0] - 34, d[1] + 10, d[2] + 6); p.keyframe_insert("location", frame=fr)
                p.location = V(d[0] + 1.5, d[1] + 1, d[2]); p.keyframe_insert("location", frame=fr + 8)
                p.location = V(*d); p.keyframe_insert("location", frame=fr + 12)
                p.rotation_euler[2] = r0 - 3.2; p.keyframe_insert("rotation_euler", index=2, frame=fr)
                SFX.append((fr, "giro", 8))
            else:                      # crece con rebote
                p.location = V(*d); kscale(p, es * 1.25, fr + 4); kscale(p, es * .92, fr + 8); kscale(p, es, fr + 11)
                p.rotation_euler[2] = r0 - .6; p.keyframe_insert("rotation_euler", index=2, frame=fr)
                SFX.append((fr, "aparece", 8))
            # después de entrar sigue girando y flotando: nunca queda quieto
            p.rotation_euler[2] = r0 - .35; p.keyframe_insert("rotation_euler", index=2, frame=fr + 12)
            p.rotation_euler[2] = r0 + .55; p.keyframe_insert("rotation_euler", index=2, frame=ff1)
            p.location = V(*d); p.keyframe_insert("location", frame=fr + 18)
            p.location = V(d[0], d[1] + 1.6, d[2]); p.keyframe_insert("location", frame=ff1)
            PROPS_VIVOS[clave_] = p
            continue
        es_a = a.get("escala") or 1.0; p["es"] = es_a
        if a.get("cae"):
            kscale(p, es_a, fr)
            for ff, dy in ((fr, 22), (fr + 9, 0), (fr + 12, 1.2), (fr + 15, 0)):
                p.location = V(d[0], d[1] + dy, d[2]); p.keyframe_insert("location", frame=ff)
            p.rotation_euler[2] = 1.2; p.keyframe_insert("rotation_euler", index=2, frame=fr)
            p.rotation_euler[2] = .2; p.keyframe_insert("rotation_euler", index=2, frame=fr + 12)
            SFX.append((fr + 9, a.get("son", "caja_registradora"), 30))
        elif a.get("entrada") == "seco":   # ya estaba ahí: sin rebote ni sonido (lo deja una persona)
            p.location = V(*d); kscale(p, es_a, fr)
        else:
            p.location = V(*d); kscale(p, es_a * 1.15, fr + 4); kscale(p, es_a, fr + 7); SFX.append((fr, "aparece", 8))
        PROPS_VIVOS[clave_] = p
    elif "desaparece" in a:
        p = PROPS_VIVOS.pop(a["desaparece"]); es_ = p.get("es", 1.0)
        kscale(p, es_, max(2, fr - 4)); kscale(p, 0, fr)
marcar_fx()
_pasos = set()
for f in sorted(gente.PASOS):   # cientos de pisadas de emú: una por cada 3 frames como máximo
    if not any(f - k_ in _pasos for k_ in range(3)): _pasos.add(f); SFX.append((f, "paso", 4))

# ---------------------------------------------------------------- tomas de cámara
def actor_en(nombre, f):
    sc.frame_set(f); bpy.context.view_layer.update()
    r = R[nombre]; w = r.matrix_world.translation
    return Vector((w.x / S, w.z / S, -w.y / S)), r.matrix_world.to_euler().z

def dentro(c, st):
    a, b, z0, z1 = LIM[st]; return a < c.x < b and z0 < c.z < z1

def orbitar(c, t, grados):
    v = c - t; a = math.radians(grados)
    return t + Vector((v.x * math.cos(a) + v.z * math.sin(a), v.y, -v.x * math.sin(a) + v.z * math.cos(a)))

def base_toma(pl, i, f):
    """Devuelve (cámara, objetivo) en coordenadas de diseño para el inicio de la toma."""
    st = set_de_linea(i)
    if isinstance(pl, str): c, t = (Vector(p) for p in PLANOS[pl]); return c, t
    if "nombre" in pl: c, t = (Vector(p) for p in PLANOS[pl["nombre"]]); return c, t
    tipo = pl.get("tipo", "actor")
    if tipo == "inserto":
        h = INS_ALTO.get(i); w = INS_ANCHO.get(i, 14)
        t = Vector(PUNTOS[pl.get("escenario", "inserto")]) + Vector((0, pl.get("alto", (h / 2 + 1.5) if h else 8), 0))
        a = math.radians(pl.get("angulo", 15))
        dist = max(pl.get("dist", 0), (max(w, (h or 10) * .56) / .58) * 1.3 + 4) if (h or "dist" not in pl) else pl["dist"]
        return t + Vector((math.sin(a) * dist, pl.get("elev", 3), math.cos(a) * dist)), t
    if tipo == "detalle":
        t = punto3(pl["punto"], i) + Vector((0, pl.get("alto", 0), 0))
        a0 = math.radians(pl.get("angulo", 0)); dist = pl.get("dist", 9); mejor = None
        for esc_ in (1.0, .7, .5):   # el ángulo pedido primero; si algo tapa el punto, prueba otros y se acerca
            for giro in (0, 30, -30, 60, -60, 100, -100):
                a = a0 + math.radians(giro); c = t + Vector((math.sin(a) * dist * esc_, pl.get("elev", 1.5), math.cos(a) * dist * esc_))
                lib = despeje(c, [t], None, f)
                if lib >= .999: return c, t
                if mejor is None: mejor = c
        return mejor, t
    if tipo == "sobre_hombro":
        pa, _ = actor_en(pl["desde"], f)
        tb = actor_en(pl["hacia"], f)[0] + Vector((0, gente.CARA_Y, 0)) if pl["hacia"] in R else punto3(pl["hacia"], i)
        ha = pa + Vector((0, gente.CARA_Y, 0)); v = (tb - ha); v.y = 0; v.normalize()
        lado = Vector((v.z, 0, -v.x)) * pl.get("lado", 1)
        return ha - v * 15 + lado * 7 + Vector((0, 3.5, 0)), tb
    if "actor" in pl:
        pos, rot = actor_en(pl["actor"], f)
        if "angulo" in pl: rot = math.radians(pl["angulo"])
        enc = pl.get("encuadre", "cuerpo")
        cy = (gente.CARA_Y if pl["actor"] not in EMUS else 22) * R[pl["actor"]].scale[0]
        dist, alto, mira = {"cara": (26, cy + 1, cy), "bolsillo": (19, cy - 6, cy - 7), "cuerpo": (44, cy - 6, cy - 9), "pies": (20, 2.5, 3)}[enc]
        t = Vector((pos.x, mira, pos.z))
        if tipo == "contrapicado": dist, alto, mira = pl.get("dist", 30), 3, pl.get("mira", cy - 3); t = Vector((pos.x, mira, pos.z))
        if pl["actor"] in ALTO: t.y += pos.y; alto += pos.y   # actor en el aire (cae): la cámara sube con él
        if pl["actor"] not in EMUS:   # acostado, sentado en el suelo o cayendo: se encuadra donde está su cabeza de verdad
            pts_ = puntos_de(pl["actor"], f)
            if len(pts_) >= 2:
                dy_ = pts_[0].y - (cy + (pos.y if pl["actor"] in ALTO else 0))
                if abs(dy_) > 4:
                    ref_ = pts_[0] if enc == "cara" else pts_[1]
                    alto += dy_; t = Vector((ref_.x, t.y + dy_, ref_.z))
                    if pl["actor"] not in ALTO: alto = max(alto, 6.0); t.y = max(t.y, 1.5)   # nunca bajo el suelo ni la nieve
    else:   # contrapicado sobre un punto
        t = punto3(pl["punto"], i); rot = math.radians(pl.get("angulo", 0)); dist, alto = pl.get("dist", 34), 3
    actor_ = pl.get("actor") if "actor" in pl else None
    objetivos = puntos_de(actor_, f) + [t] if actor_ else [t]
    mejor = None
    for esc_ in (1.0, .75, .55):   # si todo está tapado, la cámara se acerca
        for giro in (0, 40, -40, 80, -80, 130, -130, 180):
            a = rot + math.radians(giro); d_ = dist * esc_
            c = Vector((t.x + math.sin(a) * d_, alto, t.z + math.cos(a) * d_)) + Vector((math.cos(a), 0, -math.sin(a))) * d_ * .15
            if not dentro(c, st): continue
            lib = despeje(c, objetivos, actor_, f)
            if lib >= .999: return c, t
            if mejor is None or lib > mejor[0]: mejor = (lib, c)
    return (mejor[1] if mejor else c), t

def puntos_de(actor, f):
    """Cara, pecho y cadera del actor en el cuadro f (centros de sus mallas), en coordenadas de diseño."""
    sc.frame_set(f); bpy.context.view_layer.update(); r = R[actor]; pref = r.name[:-4] + "_"; out = []
    for parte in ("cabeza", "torso", "pierna.L"):
        o = bpy.data.objects.get(pref + parte)
        if o is None: continue
        w = sum((o.matrix_world @ Vector(c_) for c_ in o.bound_box), Vector()) / 8
        out.append(Vector((w.x / S, w.z / S, -w.y / S)))
    return out

def despeje(c, objetivos, actor, f):
    """Fracción de objetivos que la cámara ve sin nada en medio (lo que choca con el propio actor no cuenta)."""
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); o = V(*c); libres = 0
    propio = R.get(actor) if actor else None
    for p in objetivos:
        v = V(*p) - o; d = v.length
        if d < 1e-4: continue
        ok, _l, _n, _i, ob, _m = sc.ray_cast(dg, o, v.normalized(), distance=max(d - .04, .01))
        if not ok or (propio is not None and ob is not None and (ob == propio or ob.parent == propio)): libres += 1
    return libres / max(len(objetivos), 1)

def aplicar_mov(c, t, mov, cant, fase):
    if mov == "acerca": return c + (t - c) * cant * fase, t
    if mov == "aleja": return c + (t - c) * cant * (1 - fase), t
    if mov == "orbita": return orbitar(c, t, cant * (fase - .5)), t
    if mov == "sube": return c + Vector((0, cant * fase, 0)), t + Vector((0, cant * .35 * fase, 0))
    if mov == "baja": return c + Vector((0, cant * (1 - fase), 0)), t + Vector((0, cant * .35 * (1 - fase), 0))
    if mov == "lateral":
        v = t - c; lado = Vector((v.z, 0, -v.x)).normalized() * cant * (fase - .5)
        return c + lado, t + lado * .6
    return c + (t - c) * .04 * fase, t   # "quieta": deriva mínima para no congelar

# movimiento por defecto con el doble de recorrido (los Shorts más vistos nunca dejan la cámara tranquila)
DEF_MOV = {"detalle": ("acerca", .45), "contrapicado": ("orbita", 45), "sobre_hombro": ("lateral", 9), "inserto": ("orbita", 60),
           "actor": ("acerca", .4), "plano": ("acerca", .35), "primera_persona": ("quieta", 0), "sigue": ("quieta", 0)}
CUADRO_A_CUADRO = ("primera_persona", "sigue")   # cámaras calculadas en cada cuadro (sin empujón inicial)
OJOS = (0, gente.CARA_Y + .6, -1.5)   # punto de vista dentro de la cabeza, un poco atrás (diseño, en reposo): así entran sus manos; la cabeza se oculta

def _diseno(w): return Vector((w.x / S, w.z / S, -w.y / S))

def punto_hueso(nombre, hueso, p_rest):
    """Dónde está ahora (escena ya en su cuadro) un punto del actor en reposo p_rest (diseño), pegado a un hueso."""
    r = R[nombre]; pb = r.pose.bones[hueso]
    return _diseno(r.matrix_world @ pb.matrix @ (pb.bone.matrix_local.inverted() @ V(*p_rest)))

def centro_torso(nombre):
    o = bpy.data.objects.get(f"{nombre}_torso")
    if o is None: return _diseno(R[nombre].matrix_world.translation) + Vector((0, 14, 0))
    return _diseno(sum((o.matrix_world @ Vector(c_) for c_ in o.bound_box), Vector()) / 8)

def ref_pos(ref, i, f_=None):
    """Punto de diseño de una referencia: punto del set ("set:punto" o "punto"), [x, y, z] del set de la toma,
    actor (centro del torso), objeto del set o accesorio. Con f_ lee la posición animada en ese cuadro."""
    if isinstance(ref, (list, tuple)): return Vector(punto3(list(ref), i))
    st_ = set_de_linea(i)
    if f"{st_}:{ref}" in PUNTOS: return Vector(PUNTOS[f"{st_}:{ref}"])
    if ref in PUNTOS: return Vector(PUNTOS[ref])
    ob_ = R.get(ref) or OBJ.get(ref) or PROPS_VIVOS.get(ref)
    if ob_ is None: raise ValueError(f"Referencia desconocida: {ref}")
    if f_ is not None: sc.frame_set(f_); bpy.context.view_layer.update()
    return centro_torso(ref) if ref in R else _diseno(ob_.matrix_world.translation)

def camara_actor(pl, i, ini, fin, tipo, mov, cant):
    """Cámara de cada cuadro [(f, cam, objetivo)]: en los ojos del actor (primera_persona) o siguiéndolo (sigue)."""
    nombre = pl["actor"]; crudo = []
    for f_ in range(ini, fin + 1):
        sc.frame_set(f_); bpy.context.view_layer.update()
        if tipo == "primera_persona":
            c = punto_hueso(nombre, "cabeza", OJOS)
            if pl.get("mira") is None: t = punto_hueso(nombre, "cabeza", (0, OJOS[1], 40))
            elif isinstance(pl["mira"], str) and pl["mira"] in R: t = punto_hueso(pl["mira"], "cabeza", (0, gente.CARA_Y, 0))
            else: t = ref_pos(pl["mira"], i)
            t = t - Vector((0, math.tan(math.radians(pl.get("inclina", 18))) * (t - c).length, 0))   # mira un poco abajo: se ven sus manos
            crudo.append((f_, c, t))
        else:   # mira entre el pecho y la cara: entra la cabeza aunque el cuerpo gire
            crudo.append((f_, centro_torso(nombre).lerp(punto_hueso(nombre, "cabeza", (0, gente.CARA_Y, 0)), .45), R[nombre].matrix_world.to_euler().z))
    if tipo == "primera_persona": return crudo
    a = math.radians(pl["angulo"]) if "angulo" in pl else crudo[0][2]; dist = pl.get("dist", 30); out = []
    for k_, (f_, _p, _r) in enumerate(crudo):   # media móvil de 5 cuadros: sigue sin temblar con los giros del cuerpo
        vec_ = [p_ for _f, p_, _r2 in crudo[max(0, k_ - 2):k_ + 3]]; t = sum(vec_, Vector()) / len(vec_)
        c = t + Vector((math.sin(a) * dist, pl.get("elev", 0), math.cos(a) * dist))
        c, t = aplicar_mov(c, t, mov, cant, (f_ - ini) / max(1, fin - ini)); out.append((f_, c, t))
    return out

def ocultar_cabeza(nombre, ini, fin):
    """Cabeza, sombrero y pelo del actor con escala 0 solo de ini a fin (no tapan la cámara en primera persona)."""
    for o in R[nombre].children:
        if o.type != "MESH" or o.parent_type != "BONE" or o.parent_bone != "cabeza": continue
        s0 = tuple(o.scale)
        for f_, s_ in ((ini - 1, s0), (ini, (0, 0, 0)), (fin, (0, 0, 0)), (fin + 1, s0)):
            if f_ >= 1: o.scale = s_; o.keyframe_insert("scale", frame=f_)
        o.scale = s0; efectos._interp(o, "scale", "CONSTANT")
EMPUJON = .16    # cada toma arranca un poco más lejos y "entra" en 6 frames
PUNCH = set()    # frames donde termina el empujón (esa curva se suaviza)
RECORTADAS = set()   # cuadros de tomas cuyo empujón se recortó por chocar con algo
LENTE_ABIERTA = g.get("lente_abierta"); ROLL_AUTO = g.get("roll_auto", False); ROLLS = []
keys = []   # (frame, cam, tgt, interp_salida)
cortes = []
tomas = []
for n, i in enumerate(idx_h):
    pl = L[i]["escena"]["plano"]
    ini = B if n == 0 else F(T[i]["t0"]) - 2
    fin = (F(T[idx_h[n + 1]]["t0"]) - 3) if n + 1 < len(idx_h) else C - 1
    tipo = pl.get("tipo", "actor") if isinstance(pl, dict) else "plano"
    mov, cant = (pl.get("mov"), pl.get("cantidad")) if isinstance(pl, dict) else (None, None)
    dm = DEF_MOV.get(tipo, ("acerca", .22))
    mov = mov or dm[0]; cant = cant if cant is not None else dm[1]
    if tipo in CUADRO_A_CUADRO: cuadros_cam = camara_actor(pl, i, ini, fin, tipo, mov, cant); c0, t0 = cuadros_cam[0][1], cuadros_cam[0][2]
    else: c0, t0 = base_toma(pl, i, ini)
    trans = pl.get("transicion", "corte") if isinstance(pl, dict) else "corte"
    lente = pl.get("lente", 50 if tipo == "detalle" else 24 if tipo == "primera_persona" else 35) if isinstance(pl, dict) else 35
    fst = pl.get("f", 1.6 if tipo == "detalle" else 8.0 if tipo == "primera_persona" else 2.8) if isinstance(pl, dict) else 2.8
    if LENTE_ABIERTA and lente > LENTE_ABIERTA and tipo not in CUADRO_A_CUADRO and not (isinstance(pl, dict) and pl.get("lente_fija")):   # gran angular: misma figura, más perspectiva
        c0 = t0 + (c0 - t0) * (LENTE_ABIERTA / lente); lente = LENTE_ABIERTA
    if isinstance(pl, dict) and pl.get("fg"):   # objeto en primer plano, solo durante esta toma
        fg_ = pl["fg"]; dir_ = (t0 - c0).normalized(); der_ = dir_.cross(Vector((0, 1, 0))).normalized(); arr_ = der_.cross(dir_)
        pos_ = c0 + dir_ * fg_.get("dist", 12) + der_ * fg_.get("x", 0) + arr_ * fg_.get("y", -6)
        SET_ACT = set_de_linea(i); pf_ = cargar_prop(fg_["prop"]); es_f = fg_.get("escala", 1.0); kscale(pf_, 0, 1)
        if ini > 2: kscale(pf_, 0, ini - 1)
        kscale(pf_, es_f, ini); kscale(pf_, es_f, fin); kscale(pf_, 0, fin + 1)
        pf_.location = V(*pos_); pf_.rotation_euler[2] = math.radians(fg_.get("rot", 20))
    # inclinación de cámara: una de cada tres tomas, o la que pida el guion
    r0_ = pl.get("roll") if isinstance(pl, dict) and "roll" in pl else (rnd.choice((-1, 1)) * rnd.uniform(3, 7) if ROLL_AUTO and n % 3 == 1 else 0.0)
    ROLLS.append((ini, fin, r0_, r0_ * .55))
    tomas.append((ini, fin, lente, fst))
    if tipo in CUADRO_A_CUADRO:   # una llave por cuadro, sin empujón
        if tipo == "primera_persona": ocultar_cabeza(pl["actor"], ini, fin)
        keys.extend((f_, c_, t_, "LINEAR") for f_, c_, t_ in cuadros_cam)
        if n > 0 and trans == "corte": cortes.append(ini)
        continue
    pasos = 4 if mov == "orbita" else 1
    if fin - ini > 14 and (not isinstance(pl, dict) or pl.get("empujon", True)):
        cs, ts_ = aplicar_mov(c0, t0, mov, cant, 0.0)
        tiro = (cs - ts_) * EMPUJON
        # si al retroceder la cámara atravesaría una pared, un árbol o un actor, retrocede solo hasta antes de chocar
        sc.frame_set(ini); dg_ = bpy.context.evaluated_depsgraph_get(); o_w = V(*cs); dir_w = V(*(cs + tiro)) - o_w; lar_ = dir_w.length
        if lar_ > 1e-6:
            hit_, loc_, *_x = sc.ray_cast(dg_, o_w, dir_w.normalized(), distance=lar_ + 2 * S)
            if hit_:
                tiro *= max(0.0, ((loc_ - o_w).length - 2 * S) / lar_); RECORTADAS.update(range(ini, ini + 8))
        keys.append((ini, cs + tiro, ts_, "BEZIER"))   # empujón inicial
        ini_mov = ini + 6; PUNCH.add(ini)
    else:
        ini_mov = ini
    for k in range(pasos + 1):
        fase = k / pasos; fk = ini_mov + int((fin - ini_mov) * fase)
        if mov == "orbita" or k in (0, pasos):
            # las tomas de actor siguen al actor (mismo ángulo, se desplazan con él)
            cc, tt = aplicar_mov(c0, t0, mov, cant, fase)
            if isinstance(pl, dict) and "actor" in pl and k > 0:
                p0, _ = actor_en(pl["actor"], ini); p1, _ = actor_en(pl["actor"], fk)
                dlt = Vector((p1.x - p0.x, 0, p1.z - p0.z)); cc = cc + dlt; tt = tt + dlt
            keys.append((fk, cc, tt, "LINEAR"))
    if n > 0 and trans == "corte": cortes.append(ini)

keys.sort(key=lambda k: k[0])
for f, c, t, _ in keys:
    cam.location = V(*c); tgt.location = V(*t)
    cam.keyframe_insert("location", frame=f); tgt.keyframe_insert("location", frame=f)
for (ini, fin, lente, fst) in tomas:
    cam.data.lens = lente; cam.data.keyframe_insert("lens", frame=ini)
    cam.data.dof.aperture_fstop = fst; cam.data.dof.keyframe_insert("aperture_fstop", frame=ini)

if any(abs(r_[2]) > .01 for r_ in ROLLS):   # el giro se aplica después de apuntar la cámara, sobre su propio eje
    roll_ob = bpy.data.objects.new("roll_cam", None); sc.collection.objects.link(roll_ob)
    cr_ = cam.constraints.new("COPY_ROTATION"); cr_.target = roll_ob; cr_.mix_mode = "AFTER"; cr_.owner_space = "WORLD"; cr_.target_space = "WORLD"
    for ini_, fin_, ra_, rb_ in ROLLS:
        roll_ob.rotation_euler[2] = math.radians(ra_); roll_ob.keyframe_insert("rotation_euler", index=2, frame=ini_)
        roll_ob.rotation_euler[2] = math.radians(rb_); roll_ob.keyframe_insert("rotation_euler", index=2, frame=fin_)
    for c_ in gente._fcurves(roll_ob):
        for kp_ in c_.keyframe_points: kp_.interpolation = "LINEAR"

def fcurves(idb):
    ad = idb.animation_data
    if not ad or not ad.action: return []
    act = ad.action; out = []
    for layer in getattr(act, "layers", []):
        for strip in layer.strips:
            for cb in strip.channelbags: out += list(cb.fcurves)
    return out or list(getattr(act, "fcurves", []))
# ojo: en Blender 5 la cámara y sus datos (lente) comparten la misma acción; filtrar por canal
for ob in (cam, tgt):
    for fc in fcurves(ob):
        if fc.data_path != "location": continue
        kp = fc.keyframe_points
        for a_, b_ in zip(kp[:-1], kp[1:]):
            if int(b_.co[0]) in cortes: a_.interpolation = "CONSTANT"
            elif int(a_.co[0]) in PUNCH: a_.interpolation = "BEZIER"; a_.easing = "EASE_OUT"; a_.handle_right_type = "AUTO_CLAMPED"
            else: a_.interpolation = "LINEAR"
for fc in fcurves(cam.data):
    if fc.data_path in ("lens", "dof.aperture_fstop"):
        for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"

# ---------------------------------------------------------------- efectos de efectos.py (después de la cámara)
NUBES_FIN = {}   # último cuadro con nubes subiendo, por objeto: tomas seguidas no se pisan las llaves

def padre_de(nombre, hueso="cuerpo"):
    if nombre in R: return (R[nombre], hueso)
    return OBJ.get(nombre) or PROPS_VIVOS.get(nombre)

def efecto_alk(k, fa, i, a, f):
    e = a["efecto"]; st_ = set_de_linea(i); ini_t, fin_t = tomas[idx_h.index(i)][:2]; semilla = 500 + k
    f0, f1 = f if isinstance(f, tuple) else (f, frame_de(i, 1.0))
    if f0 <= frame_de(i, 0.0): f0 = ini_t      # desde el corte
    if f1 >= frame_de(i, 1.0) - 1: f1 = fin_t  # hasta el último cuadro de la toma
    f0 = max(1, f0); f1 = max(f0 + 1, f1)
    donde = lambda defecto=None: ref_pos(a.get("donde", defecto), i, f0)
    if e == "fuego":
        padre = padre_de(a["pegado_a"], a.get("hueso", "cuerpo")) if a.get("pegado_a") else None
        sc.frame_set(f0); bpy.context.view_layer.update()
        p = donde() if a.get("donde") else ref_pos(a["pegado_a"], i, f0) + Vector(a.get("ajuste", (0, 0, 0)))
        efectos.fuego(tuple(p), f0, f1, COL_FX, escala=a.get("escala", 1.0), seed=semilla, padre=padre, humo=a.get("humo", True), luz=a.get("luz", True))
        SFX.append((f0, "chisporroteo", min(f1 - f0, 120)))
    elif e == "trazadoras":
        desde_ = lambda ff: tuple(ref_pos(a["desde"], i, ff)); hacia_ = lambda ff: tuple(ref_pos(a["a"], i, ff))
        for fd in efectos.trazadoras(desde_, hacia_, f0, f1, COL_FX, seed=semilla, color=a.get("color", "#ffe9a0"),
                                     dispersion=a.get("dispersion", 3.0), grosor=a.get("grosor", 1.0))[::2]: SFX.append((fd, "disparo", 6))
    elif e == "humo":
        if a.get("quien"):   # sale de su boca y sigue a su cabeza
            sc.frame_set(f0); bpy.context.view_layer.update()
            p = punto_hueso(a["quien"], "cabeza", (0, gente.CARA_Y - 1.6, gente.CAB / 2 + .5))
            efectos.humo(tuple(p), f0, f1, COL_FX, seed=semilla, padre=(R[a["quien"]], "cabeza"), fino=True, rumbo=R[a["quien"]].matrix_world.to_euler().z)
        else: efectos.humo(tuple(donde()), f0, f1, COL_FX, escala=a.get("escala", 1.0), seed=semilla, color=a.get("color", "#8c8c8c"))
    elif e == "nieve_cae":
        efectos.nieve_cae(tuple(donde()), f0, f1, COL_FX, radio=a.get("radio", 45), alto=a.get("alto", 55), n=a.get("n", 110), seed=semilla)
    elif e == "gas":
        efectos.gas(tuple(donde()), f0, f1, COL_FX, escala=a.get("escala", 1.0), seed=semilla, color=a.get("color", "#8fe04a")); SFX.append((f0, "polvo", f1 - f0))
    elif e == "chorro":
        efectos.chorro(tuple(donde()), a.get("dir", (1, 0, 0)), f0, f1, COL_FX, vel=a.get("vel", 2.4), seed=semilla, color=a.get("color", "#c8f05a"),
                       grosor=a.get("grosor", 1.0)); SFX.append((f0, "burbujas", f1 - f0))
    elif e == "ramas":
        d0 = a.get("donde", "aterriza_cielo"); dest = a.get("a")
        if dest is None and isinstance(d0, str) and d0.endswith("_cielo"): dest = d0[:-6]
        p0 = ref_pos(d0, i); p1 = ref_pos(dest, i) if dest is not None else Vector((p0.x, 0, p0.z))
        if a.get("quien") in R:   # el actor cae por el camino de las ramas
            r_ = R[a["quien"]]; prev_ = [gente._valor(r_, "location", c_, f0 - 1, r_.location[c_]) for c_ in range(3)]
            r_.location = prev_; r_.keyframe_insert("location", frame=max(1, f0 - 1))
            for q_ in range(9):
                u_ = q_ / 8; r_.location = V(*p0.lerp(p1, u_ * u_)); r_.keyframe_insert("location", frame=f0 + int((f1 - f0) * u_))
            efectos._interp(r_, "location", "CONSTANT", desde=f0 - 1, hasta=f0 - 1); efectos._interp(r_, "location", "LINEAR", desde=f0, hasta=f1 - 1)
        for fk, pk in efectos.ramas(tuple(p0), tuple(p1), f0, f1, COL_FX, n=a.get("n", 5), seed=semilla,
                                    rotas=OBJ.get("ramas_rotas") if a.get("ramas_set", True) else None, ventana=(ini_t, fin_t)):
            SFX.append((fk, "aterriza", 6)); SFX.append((fk, "polvo", 10))
    elif e == "explosion_grande":
        p = donde(); esc = a.get("escala")
        if esc is None:   # lejos de la cámara se ve más grande, para que se lea
            sc.frame_set(f0); esc = max(1.0, min(8.0, (_diseno(cam.matrix_world.translation) - p).length / 70))
        efectos.explosion_grande(tuple(p), f0, COL_FX, escala=esc, seed=semilla)
        SFX.extend([(f0, "explosion", 20), (f0 + 3, "explosion", 20), (f0 + 6, "chisporroteo", 40)])
    elif e == "nubes_suben":
        ob_ = OBJ.get(a.get("objeto", "nubes_caida"))
        if ob_ is not None and not any(c_.name == f"SET_{st_}" for c_ in ob_.users_collection): ob_ = None   # es de otro set
        if a.get("donde"): p = donde()
        elif f"{st_}:caida" in PUNTOS: p = Vector(PUNTOS[f"{st_}:caida"])
        elif ob_ is not None: p = _diseno(ob_.matrix_world.translation)
        elif isinstance(L[i]["escena"].get("plano"), dict) and L[i]["escena"]["plano"].get("actor") in R:   # alrededor del que cae
            sc.frame_set(f0); bpy.context.view_layer.update(); p = centro_torso(L[i]["escena"]["plano"]["actor"])
        else: p = Vector((OFF[st_], 40, 0))
        clave_ = ob_.name if ob_ is not None else None
        efectos.nubes_suben(f0, f1, COL_FX, objeto=ob_, pos=tuple(p), alto=min(400, a.get("alto", 180)),   # la capa de nubes del set aguanta ~400 periodo=a.get("periodo", 45), seed=semilla,
                            lineas=a.get("lineas", True), antes=NUBES_FIN.get(clave_, -99) < f0 - 2)
        if clave_: NUBES_FIN[clave_] = f1
        SFX.append((f0, "polvo", f1 - f0))
    elif e == "ruta":
        pts_ = [ref_pos(a["desde"], i)] + [ref_pos(q_, i) for q_ in a.get("por", [])] + [ref_pos(a["a"], i)]
        efectos.ruta([tuple(q_) for q_ in pts_], f0, f1, COL_FX, color=a.get("color", "#ffd23f"), seed=semilla, grosor=a.get("grosor", .8), alto=a.get("alto", .8))
        SFX.append((f0, "aparece", 8))
    elif e == "flecha":
        efectos.flecha(tuple(donde()), f0, f1, COL_FX, dire=a.get("dir", (0, -1, 0)), largo=a.get("largo", 10), color=a.get("color", "#ffd23f"), seed=semilla)
        SFX.append((f0, "aparece", 8))

for k_d, (fa, i, a, f, st_d) in enumerate(DIFERIDOS):
    marcar_fx(); SET_ACT = st_d; efecto_alk(k_d, fa, i, a, f)
marcar_fx()

# ---------------------------------------------------------------- luz que sigue al guion (azul en la explicación)
sol = bpy.data.objects["sol_calido"].data; bgs = sc.world.node_tree.nodes["Background"].inputs["Strength"]
def kluz(f, noche):
    sol.color = (.56, .69, 1.0) if noche else (1.0, .823, .604); sol.energy = 3.0 if noche else 6.0; bgs.default_value = .36 if noche else .55
    sol.keyframe_insert("color", frame=f); sol.keyframe_insert("energy", frame=f); bgs.keyframe_insert("default_value", frame=f)
def kluz_val(f, v):
    sol.color, sol.energy, bgs.default_value = v
    sol.keyframe_insert("color", frame=f); sol.keyframe_insert("energy", frame=f); bgs.keyframe_insert("default_value", frame=f)
LUZ_DIA = ((1.0, .823, .604), 6.0, .55); LUZ_NOCHE = ((.56, .69, 1.0), 3.0, .36)
PALETA = {   # cada lugar con su color: la luz separa las escenas (referencia RicksClips)
    "pueblo_maine": ((.72, .84, 1.0), 5.5, .75), "salon_clases": ((1.0, .78, .48), 6.5, .6), "fabrica_telas": ((1.0, .62, .3), 7.5, .5), "fabrica_papel": ((1.0, .55, .34), 7.5, .55),
    "oficina_marina": ((.92, .86, .72), 6.5, .65), "barco_marina": ((1.0, .95, .82), 7.5, .8), "camarote_radio": ((.32, .46, 1.0), 3.5, .42), "planta_raytheon": ((1.0, .74, .42), 7.0, .6),
    "azotea_radar": ((1.0, .82, .6), 8.0, .85), "ceremonia_marina": ((1.0, .88, .62), 7.5, .7), "cocina_1967": ((1.0, .78, .8), 7.0, .85), "oficina_raytheon": ((1.0, .7, .42), 6.5, .55), "cocina_1947": ((1.0, .9, .72), 7.0, .7),
    # Alkemade
    "cielo_noche": ((.45, .55, 1.0), 2.6, .3), "torreta_cola": ((.5, .6, 1.0), 3.0, .32), "bosque_nieve": ((.55, .68, 1.0), 3.2, .38),
    "hospital_meschede": ((.9, .95, 1.0), 5.5, .6), "campo_prisioneros": ((.85, .88, .95), 5.5, .65), "fabrica_quimica": ((.85, 1.0, .7), 6.5, .6)}
prevv = None
for i in idx_h:
    noche_ = L[i]["escena"].get("noche", L[i]["tramo"] == "explicacion" and set_de_linea(i) != "corte_ciencia")
    val_ = LUZ_NOCHE if noche_ else PALETA.get(set_de_linea(i), LUZ_DIA) if g.get("paleta") else (LUZ_NOCHE if noche_ else LUZ_DIA)
    f0 = F(T[i]["t0"]) - 2
    if prevv is None: kluz_val(1, val_)
    elif val_ != prevv: kluz_val(f0 - 1, prevv); kluz_val(f0, val_)
    prevv = val_

# ---------------------------------------------------------------- parpadeos y vida
NEU = gente.CARAS.index("neutral")
for nombre, r in R.items():
    fc = next(c for c in fcurves(r) if c.data_path == '["expresion"]')
    for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"
    f = B + rnd.randint(15, 50)
    while f < C:
        if all(round(fc.evaluate(x)) == NEU for x in range(f - 1, f + 4)):
            gente.kexp(r, "parpadeo", f); gente.kexp(r, "neutral", f + 2)
        f += rnd.randint(55, 130)
    for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"
    gente.vida(r, seed=rnd.randint(0, 999))
for c in fcurves(cam):
    if c.data_path == "location": m = c.modifiers.new("NOISE"); m.strength = .03; m.scale = 28; m.phase = rnd.random() * 100   # cámara en mano

# ---------------------------------------------------------------- sonido ambiente por toma y registro de efectos
for n, i in enumerate(idx_h):
    ini, fin = tomas[n][0], tomas[n][1]
    if set_de_linea(i) == "laboratorio_1945" and ZUMBIDO_DESDE and fin > ZUMBIDO_DESDE:
        SFX.append((max(ini, ZUMBIDO_DESDE), "zumbido", fin - max(ini, ZUMBIDO_DESDE)))
    if n > 0 and set_de_linea(i) != set_de_linea(idx_h[n - 1]): SFX.append((ini - 6, "transicion", 14))
info_tomas = []
for n, i in enumerate(idx_h):
    e = L[i]["escena"]
    info_tomas.append({"ini": tomas[n][0], "fin": tomas[n][1], "texto": e.get("texto"), "etiqueta": e.get("etiqueta"),
                       "año": e.get("año"), "grado": e.get("grado"), "icono": e.get("icono"), **({"hud": e["hud"]} if e.get("hud") else {})})
json.dump({"fps": FPS, "eventos": sorted(SFX), "cortes": cortes, "tomas": [t[:2] for t in tomas], "info_tomas": info_tomas},
          open(os.path.join(OUTDIR, "..", "sfx.json"), "w"), indent=0)

# ---------------------------------------------------------------- ajustes de render según la calidad
sc.frame_start, sc.frame_end = B, C - 1
sc.render.fps = FPS; sc.render.use_motion_blur = True; sc.render.image_settings.file_format = "PNG"
try: sc.render.motion_blur_position = "START"   # sin "fantasmas" del plano anterior en los cortes
except Exception: pass
sc.render.resolution_percentage = {"final": 100, "prueba": 50, "borrador": 25}[CALIDAD]
sc.eevee.taa_render_samples = {"final": 32, "prueba": 16, "borrador": 4}[CALIDAD]
if CALIDAD == "borrador":   # solo para juzgar ritmo y acciones: lo más rápido posible
    sc.render.use_motion_blur = False
    if hasattr(sc.eevee, "use_raytracing"): sc.eevee.use_raytracing = False
    sc.render.image_settings.compression = 0
os.makedirs(OUTDIR, exist_ok=True)
SALIDA = os.path.normpath(os.path.join(OUTDIR, ".."))
print("EMPUJON_RECORTADO", len(RECORTADAS) // 8, "tomas")

# ---------------------------------------------------------------- control automático de cada toma
def qa_escena(numeros):
    """Por toma: atravesamientos (cajas de cada pieza) y encuadre (rayos desde la cámara)."""
    from collections import Counter
    from bpy_extras.object_utils import world_to_camera_view as w2c
    vl = bpy.context.view_layer
    def caja(o):
        ms = [o.matrix_world @ Vector(c) for c in o.bound_box]
        return tuple(min(p[k] for p in ms) / S for k in range(3)), tuple(max(p[k] for p in ms) / S for k in range(3))
    def choque(a, b):   # hundimiento mínimo entre dos cajas; <= 0 si no se tocan
        return min(min(a[1][k], b[1][k]) - max(a[0][k], b[0][k]) for k in range(3))
    def centro(o): return sum((o.matrix_world @ Vector(c) for c in o.bound_box), Vector()) / 8
    partes = {n_: [o for o in bpy.data.objects if o.type == "MESH" and o.parent == r_] for n_, r_ in R.items()}
    ACTOR_DE = {o.name: n_ for n_, ls in partes.items() for o in ls}
    sc.frame_set(1); vl.update(); fijos = {}
    for st_ in {set_de_linea(idx_h[n]) for n in numeros}:
        col_ = bpy.data.collections.get(f"SET_{st_}"); fijos[st_] = []
        if not col_: continue
        for o in col_.all_objects:
            if o.type != "MESH" or "cascaron" in o.name or "baldosa" in o.name: continue
            c_ = caja(o); d_ = [c_[1][k] - c_[0][k] for k in range(3)]
            if max(d_) > 70 or c_[1][2] < 1.2: continue   # paredes enormes y piso
            fijos[st_].append((o.name, c_, ((c_[0][0] + c_[1][0]) / 2, (c_[0][1] + c_[1][1]) / 2)))
    COLS_, FILS_ = 7, 12; salida = {}
    for n in numeros:
        i = idx_h[n]; st_ = set_de_linea(i); ini_, fin_ = tomas[n][0], tomas[n][1]; peores = {}; enc = {}
        pl_ = L[i]["escena"].get("plano"); actor_pl = pl_.get("actor") if isinstance(pl_, dict) and pl_.get("actor") in R else None
        pov_ = actor_pl if isinstance(pl_, dict) and pl_.get("tipo") == "primera_persona" else None   # la cámara está en su cabeza
        act_ = [a_ for a_ in R if SET_DE.get(a_) == st_]
        sujetos = [actor_pl] if actor_pl else list(dict.fromkeys(a["quien"] for a in L[i]["escena"].get("acciones", []) if a.get("quien") in R and SET_DE[a["quien"]] == st_ and a.get("hace") != "oculta"))
        acc_ = L[i]["escena"].get("acciones", []); SIN_CUERPO = {"cara", "suelta", "agarra", "oculta", "muestra", "gira", "mira", "brazos_abajo", "habla"}
        deben = [] if pov_ else [actor_pl] if actor_pl else ([] if any(k_ in a for a in acc_ for k_ in ("efecto", "aparece", "flujo", "gira_objeto", "abre", "cae_objeto", "vuela", "muestra_objeto", "oculta_objeto")) else
                                             list(dict.fromkeys(a["quien"] for a in acc_ if a.get("quien") in sujetos and a.get("hace") not in SIN_CUERPO)))   # toma de un efecto: no exige ver a nadie
        cuadros = sorted({ini_, min(ini_ + 3, fin_), (ini_ + fin_) // 2, fin_}); vistos, presentes, bloqueador = Counter(), Counter(), {}
        for f_ in sorted(set(range(ini_, fin_, 4)) | {fin_} | set(cuadros)):
            sc.frame_set(f_); vl.update()
            vis_ = [a_ for a_ in act_ if R[a_].scale[0] > .05]
            cajas_ = {a_: [(p.name.replace(a_ + "_", ""), caja(p)) for p in partes[a_]] for a_ in vis_}
            for a_ in vis_:
                pa_ = R[a_].matrix_world.translation / S
                for d_, pn_ in colision.choques_propios(R[a_], S, llevados=[l_ for l_ in LLEVADOS.get(a_, []) if l_[1] and l_[1][0].matrix_world.to_scale()[0] > .001]):   # consigo mismo y con lo que carga
                    if d_ > peores.get((a_, "(sí mismo)"), (0,))[0]: peores[(a_, "(sí mismo)")] = (round(d_, 1), f_, pn_, False)
                for nom_, c_, cen_ in fijos[st_]:
                    if abs(cen_[0] - pa_.x) > 34 or abs(cen_[1] - pa_.y) > 34: continue
                    for pn_, ca_ in cajas_[a_]:
                        d_ = choque(ca_, c_)
                        if d_ > .9 and d_ > peores.get((a_, nom_), (0,))[0]: peores[(a_, nom_)] = (round(d_, 1), f_, pn_, False)
                for b_ in vis_:
                    if b_ <= a_ or (R[b_].matrix_world.translation / S - pa_).length > 26: continue
                    obb_a = {p.name.replace(a_ + "_", ""): colision.obb(p, S) for p in partes[a_]}; obb_b = {p.name.replace(b_ + "_", ""): colision.obb(p, S) for p in partes[b_]}
                    for pn_, ca_ in cajas_[a_]:
                        for pm_, cb_ in cajas_[b_]:
                            if choque(ca_, cb_) <= .9: continue
                            d_ = colision.hundimiento(obb_a[pn_], obb_b[pm_])   # cajas giradas: la caja recta exagera los brazos
                            if d_ > .9 and d_ > peores.get((a_, b_), (0,))[0]: peores[(a_, b_)] = (round(d_, 1), f_, f"{pn_}/{pm_}", True)
            if f_ not in cuadros: continue
            # encuadre: rayos desde la cámara por todo el cuadro
            dg_ = bpy.context.evaluated_depsgraph_get(); mw_ = cam.matrix_world; o_ = mw_.translation; rot_ = mw_.to_3x3()
            d_tg = (tgt.matrix_world.translation - o_).length / S; tr, br, bl, tl = [Vector(v) for v in cam.data.view_frame(scene=sc)]
            cerca, dmin, pegado = Counter(), {}, 0; umbral = max(2.5, d_tg * .45); total = COLS_ * FILS_
            for jj in range(FILS_):
                iz_, de_ = tl.lerp(bl, (jj + .5) / FILS_), tr.lerp(br, (jj + .5) / FILS_)
                for ii in range(COLS_):
                    ok_, loc_, _n, _i, ob_, _m = sc.ray_cast(dg_, o_, (rot_ @ iz_.lerp(de_, (ii + .5) / COLS_)).normalized(), distance=500 * S)
                    if not ok_: continue
                    dd_ = (loc_ - o_).length / S; clave_ = ACTOR_DE.get(ob_.name, ob_.name)
                    if dd_ < 2.5 and not (pov_ and ACTOR_DE.get(ob_.name) == pov_): pegado += 1   # en primera persona sus manos están cerca
                    if dd_ < umbral: cerca[clave_] += 1; dmin[clave_] = min(dd_, dmin.get(clave_, 1e9))
            if pegado / total >= .5: enc[("camara_pegada", "")] = max(enc.get(("camara_pegada", ""), (0, 0)), (round(pegado / total * 100), f_))
            for clave_, c_ in cerca.items():
                if c_ / total >= .35 and clave_ != actor_pl:   # solo se le perdona llenar el cuadro a quien la toma encuadra
                    enc[("tapa_cuadro", clave_)] = max(enc.get(("tapa_cuadro", clave_), (0, 0)), (round(c_ / total * 100), f_))
            if f_ != ini_:   # ¿se ve a quien la toma debe mostrar?
                for a_ in deben:
                    if R[a_].scale[0] <= .05: continue
                    presentes[a_] += 1
                    pz_ = bpy.data.objects.get(f"{a_}_cabeza") or bpy.data.objects.get(f"{a_}_torso")
                    if not pz_: continue
                    p_ = centro(pz_); co_ = w2c(sc, cam, p_)
                    if not (0 <= co_.x <= 1 and 0 <= co_.y <= 1 and co_.z > 0): bloqueador.setdefault(a_, "fuera de cuadro"); continue
                    v_ = p_ - o_; ok_, _l, _n, _i, ob_, _m = sc.ray_cast(dg_, o_, v_.normalized(), distance=max(v_.length - .02, .01))
                    if not ok_ or ACTOR_DE.get(ob_.name) == a_: vistos[a_] += 1
                    else: bloqueador[a_] = ACTOR_DE.get(ob_.name, ob_.name)
        filas_e = [{"problema": k_[0], "de": k_[1], "pct": v_[0], "frame": v_[1]} for k_, v_ in enc.items()]
        mirados = [a_ for a_ in deben if presentes[a_]]
        if mirados and not any(vistos[a_] for a_ in mirados):
            filas_e.append({"problema": "no_se_ve_el_sujeto", "de": ", ".join(f"{a_} ({bloqueador.get(a_, '?')})" for a_ in mirados[:3]), "pct": 0, "frame": (ini_ + fin_) // 2})
        filas_c = sorted(({"actor": k_[0], "con": k_[1], "hundido": v_[0], "frame": v_[1], "parte": v_[2], "entre_actores": v_[3]} for k_, v_ in peores.items()), key=lambda x: -x["hundido"])
        salida[str(n)] = {"set": st_, "clipping": filas_c, "encuadre": filas_e}
    return salida

qa_pedidas = os.environ.get("QA_TOMAS", "-")
if qa_pedidas != "-":
    numeros_ = list(range(len(idx_h))) if qa_pedidas == "todas" else [int(x) for x in qa_pedidas.split(",") if x]
    json.dump(qa_escena(numeros_), open(os.path.join(SALIDA, "qa_nuevo.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print("QA_OK", len(numeros_), "tomas revisadas")

if os.environ.get("CONSTRUIR"):   # guarda la escena armada: los renders la abren sin reconstruirla
    meta_ = {"B": B, "C": C, "off": OFF, "colecciones": {st_: f"SET_{st_}" for st_ in SETS_USADOS}, "props": PROP_SET, "fx": FX_SET,
             "actores": {n_: {"set": SET_DE[n_], "objetos": [r_.name] + [o.name for o in r_.children_recursive]} for n_, r_ in R.items()}}
    json.dump(meta_, open(os.path.join(SALIDA, "escena_meta.json"), "w", encoding="utf-8"), ensure_ascii=False)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(SALIDA, "escena.blend"), compress=False)
    print("ESCENA_OK", B, C - 1); sys.stdout.flush(); os._exit(0)

sc.render.filepath = os.path.join(OUTDIR, "f_"); bpy.ops.render.render(animation=True)
print("HISTORIA_OK", B, C - 1)
