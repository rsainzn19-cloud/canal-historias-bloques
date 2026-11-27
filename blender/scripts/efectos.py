"""Efectos de la historia de Alkemade (contrato: pipeline/CONTRATO_ALKEMADE.md, bloque C).
El motor (pipeline/animar_historia.py) los llama desde las acciones {"efecto": ...}.
Todo va en coordenadas de diseño (1 = 1/16 m, Y arriba, Z hacia la cámara) y en frames.

Los efectos en bucle (fuego, humo, nieve, chorro, nubes) cuelgan de un Empty raíz que aparece y desaparece con su
escala (interpolación constante). Sus piezas se animan con pocas llaves y un modificador Cycles: una toma larga no
multiplica las llaves. Los saltos del ciclo caen en ,75 de frame para que el desenfoque de movimiento no deje rayas.

Efectos: fuego, trazadoras, humo, nieve_cae, gas, chorro, ramas, explosion_grande, nubes_suben, ruta, flecha.
"""
import math, random
import bpy
from mathutils import Vector, Matrix
import voxel_lib as vx
from voxel_lib import V, S, mat, glow

# ---------------------------------------------------------------- utilidades
def _fcs(idb, path=None):
    ad = idb.animation_data
    if not ad or not ad.action: return []
    act = ad.action; out = []
    for layer in getattr(act, "layers", []):
        for strip in layer.strips:
            for cb in strip.channelbags: out += list(cb.fcurves)
    out = out or list(getattr(act, "fcurves", []))
    return [c for c in out if path is None or c.data_path == path]

def _interp(idb, path, tipo, desde=None, hasta=None):
    for c in _fcs(idb, path):
        for kp in c.keyframe_points:
            if (desde is None or kp.co[0] >= desde - .01) and (hasta is None or kp.co[0] <= hasta + .01): kp.interpolation = tipo

def _ciclico(ob, path):
    """Repite sin fin el tramo de llaves de esa propiedad (modificador Cycles), con interpolación lineal."""
    for c in _fcs(ob, path):
        for kp in c.keyframe_points: kp.interpolation = "LINEAR"
        if not any(m.type == "CYCLES" for m in c.modifiers): c.modifiers.new("CYCLES")

def _kloc(ob, f, p): ob.location = V(*p); ob.keyframe_insert("location", frame=f)

def _ksc(ob, f, s):
    ob.scale = tuple(s) if isinstance(s, (tuple, list)) else (s, s, s); ob.keyframe_insert("scale", frame=f)

def _ventana(ob, f0, f1, s=1.0):
    """Escala 0 fuera de [f0, f1] y s dentro, con cambios secos."""
    llaves = {1: 0.0}
    llaves[max(1, f0 - 1)] = 0.0; llaves[max(1, f0)] = s; llaves[max(1, f1)] = s; llaves[max(1, f1) + 1] = 0.0
    for f in sorted(llaves): _ksc(ob, f, llaves[f])
    _interp(ob, "scale", "CONSTANT")

def raiz(nombre, pos, col, f0, f1, padre=None, s=1.0):
    """Empty raíz en pos (diseño), visible de f0 a f1. padre: objeto, o (rig, hueso) para seguir un hueso.
    El llamador debe dejar la escena en el frame f0 para que el padre esté en su lugar al emparentar."""
    e = bpy.data.objects.new(nombre, None); col.objects.link(e); e.location = V(*pos)
    if padre is not None:
        try:
            if isinstance(padre, tuple):
                rig, hueso = padre; pb = rig.pose.bones[hueso]
                mb = rig.matrix_world @ pb.matrix @ Matrix.Translation((0, pb.length, 0))
                inv = mb.inverted(); e.parent = rig; e.parent_type = "BONE"; e.parent_bone = hueso; e.matrix_parent_inverse = inv
            else:
                inv = padre.matrix_world.inverted(); e.parent = padre; e.matrix_parent_inverse = inv
        except (ValueError, KeyError):   # padre sin escala (aún no aparece): el efecto queda fijo en pos
            e.parent = None
    _ventana(e, f0, f1, s)
    return e

def _cubo(nombre, m, col, padre=None, lado=1.0):
    """Cubo de 1 unidad en el origen; su tamaño real lo da la escala (en unidades de diseño)."""
    ob = vx.box(nombre, 1, 1, 1, 0, 0, 0, m, col)
    if padre is not None: ob.parent = padre
    ob.scale = (lado, lado, lado)
    return ob

def _hacia(direccion_diseno):
    """Rotación que lleva el eje X local a la dirección dada (en diseño)."""
    d = V(*direccion_diseno)
    if d.length < 1e-9: d = Vector((1, 0, 0))
    return Vector((1, 0, 0)).rotation_difference(d.normalized()).to_euler()

def _luz(nombre, pos, col, padre, color, llaves, ruido=0.0, r0=None, r1=None):
    """Luz puntual con llaves de energía [(frame, watts)] (constantes) y parpadeo opcional entre r0 y r1."""
    ld = bpy.data.lights.new(nombre, "POINT"); ld.color = color; ld.shadow_soft_size = .3
    try: ld.use_shadow = False   # la luz del efecto no necesita sombras (más rápido)
    except AttributeError: pass
    lo = bpy.data.objects.new(nombre, ld); col.objects.link(lo); lo.location = V(*pos)
    if padre is not None: lo.parent = padre; lo.location = V(*pos)
    for f, w in sorted(llaves): ld.energy = w; ld.keyframe_insert("energy", frame=f)
    _interp(ld, "energy", "CONSTANT")
    if ruido and r0 is not None:
        for c in _fcs(ld, "energy"):
            m = c.modifiers.new("NOISE"); m.strength = ruido; m.scale = 2.5; m.phase = random.random() * 50
            m.use_restricted_range = True; m.frame_start = r0; m.frame_end = r1
    return lo

def _contorno(objs, f0, f1):
    """Contorno oscuro (legible sobre cualquier fondo en el celular)."""
    import sets
    sets.contorno(objs, f0, f1, color="#141418", grosor=.05)

# ---------------------------------------------------------------- fuego
_FUEGO = (("#ffd21a", 1.6), ("#ff9a0a", 1.5), ("#ff5a06", 1.4), ("#d81e0e", 1.3))   # fuerza baja y tonos saturados: con más, la vista lo lava a crema/rosa

def fuego(pos, f0, f1, col, escala=1.0, seed=1, padre=None, humo=True, luz=True):
    """Llamas de bloques en bucle entre f0 y f1. El núcleo es bajo y amarillo; el borde, alto y rojo.
    Con padre (objeto o (rig, hueso)), las llamas lo siguen. Devuelve el Empty raíz."""
    rnd = random.Random(seed); e = escala
    R_ = raiz(f"fuego{seed}", pos, col, f0, f1, padre)
    mats = [glow(f"glow_fuego{k}", c, s) for k, (c, s) in enumerate(_FUEGO)]
    n = int(min(44, max(10, 18 * e ** .7)))
    for k in range(n):
        capa = rnd.random()
        m = mats[min(3, int(capa * 4))]
        ang = rnd.uniform(0, 2 * math.pi); rad = (.35 + capa) * 2.4 * e * rnd.uniform(.3, 1)
        x, z = math.cos(ang) * rad, math.sin(ang) * rad
        alto = (5 + 10 * max(0.0, 1 - rad / (3.4 * e))) * e * rnd.uniform(.8, 1.25)
        lado = rnd.uniform(1.4, 2.6) * e * (1.15 - capa * .4)
        ob = _cubo(f"llama{seed}_{k}", m, col, R_); ob.rotation_euler[2] = rnd.uniform(0, 1.5)
        P = rnd.randint(9, 16); b = f0 + rnd.randrange(P) + .75
        _kloc(ob, b, (x, 0, z)); _kloc(ob, b + P, (x * .45 + rnd.uniform(-1, 1) * e, alto, z * .45 + rnd.uniform(-1, 1) * e))
        _ksc(ob, b, lado * .7); _ksc(ob, b + P * .35, lado); _ksc(ob, b + P, 0)
        _ciclico(ob, "location"); _ciclico(ob, "scale")
    if humo:   # unos bloques de humo oscuro arriba de las llamas
        oscuros = [mat(c, .05) for c in ("#4a4446", "#6a6462")]
        for k in range(max(3, int(5 * e))):
            ob = _cubo(f"llama_humo{seed}_{k}", oscuros[k % 2], col, R_); ob.rotation_euler[2] = rnd.uniform(0, 1.5)
            P = rnd.randint(26, 36); b = f0 + rnd.randrange(P) + .75; x, z = rnd.uniform(-1.5, 1.5) * e, rnd.uniform(-1.5, 1.5) * e
            _kloc(ob, b, (x, 7 * e, z)); _kloc(ob, b + P, (x + rnd.uniform(1, 3) * e, 20 * e, z + rnd.uniform(-1.5, 1.5) * e))
            _ksc(ob, b, 1.2 * e); _ksc(ob, b + P * .5, 2.8 * e); _ksc(ob, b + P, 0)
            _ciclico(ob, "location"); _ciclico(ob, "scale")
    if luz:
        w = 500 * e
        _luz(f"luz_fuego{seed}", (0, 6 * e, 0), col, R_, (1.0, .55, .22), [(1, 0), (max(1, f0 - 1), 0), (f0, w), (f1, w), (f1 + 1, 0)],
             ruido=w * .35, r0=f0, r1=f1)
    return R_

# ---------------------------------------------------------------- trazadoras
def trazadoras(desde, a, f0, f1, col, seed=2, color="#ffb52e", cada=2, rafaga=5, pausa=7, dispersion=3.0, grosor=1.0):
    """Ráfagas de balas de luz. desde y a: funciones frame -> (x, y, z) de diseño (pueden moverse).
    Devuelve los frames de cada disparo (para el sonido)."""
    rnd = random.Random(seed); m = glow(f"glow_traza_{color}", color, 4); mfog = glow("glow_fogonazo", "#ffe27a", 4)
    grosor *= 1.8   # se leen en el celular
    disparos = []; f = f0; k = 0
    while f < f1:
        for j in range(rafaga):
            fs = f + j * cada
            if fs >= f1: break
            p0 = Vector(desde(fs)); p1 = Vector(a(fs)) + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * dispersion
            d = p1 - p0; L = d.length
            if L < 1: continue
            viaje = max(3, min(10, int(L / 22))); largo = max(3, min(16, L * .14))
            ob = vx.box(f"traza{seed}_{k}", largo, .35 * grosor, .35 * grosor, 0, 0, 0, m, col); k += 1
            ob.rotation_euler = _hacia(tuple(d))
            _ventana(ob, fs, fs + viaje)
            _kloc(ob, fs, tuple(p0 + d.normalized() * largo / 2)); _kloc(ob, fs + viaje, tuple(p1))
            _interp(ob, "location", "LINEAR")
            disparos.append(fs)
        p = desde(f)   # fogonazo en la boca del arma durante la ráfaga
        fl = _cubo(f"fogonazo{seed}_{k}", mfog, col); fl.location = V(*p); fl.rotation_euler = (.4, .3, .7)
        _ventana(fl, f, min(f1, f + rafaga * cada - 1), 2.2 * grosor)
        f += rafaga * cada + pausa + rnd.randint(-2, 3)
    return disparos

# ---------------------------------------------------------------- humo
def humo(pos, f0, f1, col, escala=1.0, seed=3, padre=None, fino=False, color="#8c8c8c", rumbo=0.0):
    """Columna de humo gris en bucle. fino=True: hilo de humo claro (cigarro, sale de la boca); rumbo = giro en Z
    (radianes) de quien fuma, para que el humo salga hacia su frente."""
    rnd = random.Random(seed); e = escala
    R_ = raiz(f"humo{seed}", pos, col, f0, f1, padre)
    tonos = [mat(c, .06) for c in (("#d8d8dc", "#bdbdc2", "#ececf0") if fino else (color, "#6e6e72", "#a8a8ac"))]
    n = 9 if fino else int(min(30, max(8, 14 * e)))
    for k in range(n):
        if fino: l0, l1, alto, P, abre = .3, 1.0, rnd.uniform(6, 10), rnd.randint(28, 40), 1.4
        else: l0, l1, alto, P, abre = 2.5 * e, 6.5 * e, rnd.uniform(30, 45) * e, rnd.randint(55, 85), 5 * e
        ob = _cubo(f"humo{seed}_{k}", tonos[k % 3], col, R_); ob.rotation_euler = (0, 0, rnd.uniform(0, 1.5))
        b = f0 + rnd.randrange(P) + .75
        x0, z0 = rnd.uniform(-.3, .3) * abre, rnd.uniform(-.3, .3) * abre
        if fino:   # el hilo sale hacia adelante y a un lado (según hacia dónde mira): no tapa los ojos
            bx, by = rnd.uniform(3, 4.5) * abre, -rnd.uniform(1.5, 3) * abre; cr, sr = math.cos(rumbo), math.sin(rumbo)
            dx, dz = cr * bx - sr * by, -(sr * bx + cr * by)
        else: dx, dz = rnd.uniform(-.2, 1) * abre, rnd.uniform(-.6, .6) * abre   # el viento lo lleva un poco hacia +x
        _kloc(ob, b, (x0, 0, z0)); q = .75 if fino else .4   # el hilo de cigarro se aparta pronto de la cara
        _kloc(ob, b + P * .5, (x0 + dx * q + rnd.uniform(-.3, .3) * abre, alto * .5, z0 + dz * q))
        _kloc(ob, b + P, (x0 + dx, alto, z0 + dz))
        _ksc(ob, b, l0); _ksc(ob, b + P * .6, l1); _ksc(ob, b + P, 0)
        _ciclico(ob, "location"); _ciclico(ob, "scale")
    return R_

# ---------------------------------------------------------------- nieve
def nieve_cae(pos, f0, f1, col, radio=45, alto=55, n=110, seed=4, viento=1.5):
    """Copos que caen alrededor de pos (desde alto hasta el suelo de pos), en bucle."""
    rnd = random.Random(seed)
    R_ = raiz(f"nieve{seed}", pos, col, f0, f1)
    m = glow("glow_nieve", "#e8f0ff", .8)
    for k in range(n):
        r = radio * math.sqrt(rnd.random()); ang = rnd.uniform(0, 2 * math.pi); x, z = math.cos(ang) * r, math.sin(ang) * r
        lado = rnd.uniform(.5, .85); ob = _cubo(f"copo{seed}_{k}", m, col, R_); ob.rotation_euler = (rnd.random(), rnd.random(), rnd.random())
        P = rnd.randint(70, 120); b = f0 + rnd.randrange(P) + .75; y0 = alto * rnd.uniform(.8, 1.1); sw = rnd.uniform(1.5, 3) * rnd.choice((-1, 1))
        _kloc(ob, b, (x, y0, z)); _kloc(ob, b + P * .5, (x + sw + viento * .5, y0 * .5, z + sw * .3)); _kloc(ob, b + P, (x + viento, -1, z))
        _ksc(ob, b, 0); _ksc(ob, b + P * .08, lado); _ksc(ob, b + P, lado)
        _ciclico(ob, "location"); _ciclico(ob, "scale")
    return R_

# ---------------------------------------------------------------- gas
def gas(pos, f0, f1, col, escala=1.0, seed=5, color="#8fe04a"):
    """Nube verde que crece: los bloques salen del centro y se abren hasta ~65 % del tramo; luego respira."""
    rnd = random.Random(seed); e = escala
    R_ = raiz(f"gas{seed}", pos, col, f0, f1)
    ms = [glow(f"glow_gas_{c}", c, .5) for c in (color, "#6fc23a", "#b8f06a")]
    n = int(min(40, max(10, 22 * e))); crece = f0 + max(8, int((f1 - f0) * .65))
    for k in range(n):
        q = k / n; fs = f0 + int((crece - f0) * q ** .8)
        r = (2 + 12 * q) * e * rnd.uniform(.6, 1.1); ang = rnd.uniform(0, 2 * math.pi)
        x, z = math.cos(ang) * r, math.sin(ang) * r; y = rnd.uniform(0, 8) * e + q * 6 * e
        lado = rnd.uniform(3.5, 7) * e
        ob = _cubo(f"gas{seed}_{k}", ms[k % 3], col, R_); ob.rotation_euler = (rnd.uniform(-.3, .3), rnd.uniform(-.3, .3), rnd.uniform(0, 1.5))
        _ksc(ob, 1, 0); _ksc(ob, max(2, fs), 0); _ksc(ob, fs + 10, lado); _ksc(ob, max(f1, fs + 11), lado * 1.25)
        _kloc(ob, max(2, fs), (x * .4, y * .5, z * .4)); _kloc(ob, max(f1, fs + 11), (x * 1.25, y + 4 * e, z * 1.25))
    return R_

# ---------------------------------------------------------------- chorro
def chorro(pos, dire, f0, f1, col, vel=2.4, n=24, seed=6, color="#c8f05a", grosor=1.0, vida=16, g=.09):
    """Chorro de líquido que sale de pos hacia dire (diseño), con caída por gravedad, en bucle."""
    rnd = random.Random(seed); R_ = raiz(f"chorro{seed}", pos, col, f0, f1)
    d = Vector(dire); d = d.normalized() if d.length > 1e-6 else Vector((1, 0, 0))
    ms = [glow(f"glow_chorro_{color}", color, 1.2), mat("#f4ffe0", .03)]
    for k in range(n):
        s = rnd.uniform(.9, 1.5) * grosor; ob = _cubo(f"gota{seed}_{k}", ms[0] if k % 5 else ms[1], col, R_, s)
        v = d * vel * rnd.uniform(.85, 1.1) + Vector((rnd.uniform(-.1, .1), rnd.uniform(-.1, .1), rnd.uniform(-.1, .1)))
        b = f0 + k * vida / n + .75
        for j in range(5):
            t = vida * j / 4; p = v * t + Vector((0, -.5 * g * t * t, 0)); _kloc(ob, b + t, tuple(p))
        _ksc(ob, b, s); _ksc(ob, b + vida - 1, s * .8); _ksc(ob, b + vida, 0)
        _ciclico(ob, "location"); _ciclico(ob, "scale")
    return R_

# ---------------------------------------------------------------- ramas
def _puf(pos, f, col, seed, n=8, color="#f4f8ff", lado=1.6):
    """Nubecita de bloques que se abre y se desvanece (nieve que cae de una rama, polvo)."""
    rnd = random.Random(seed); m = mat(color, .03)
    for k in range(n):
        ob = _cubo(f"puf{seed}_{k}", m, col); p = Vector(pos)
        _ksc(ob, 1, 0); _ksc(ob, max(2, f - 1), 0); _ksc(ob, f, lado * rnd.uniform(.6, 1))
        _ksc(ob, f + 12, lado * rnd.uniform(1.6, 2.4)); _ksc(ob, f + 20, 0)
        _kloc(ob, f, tuple(p)); _kloc(ob, f + 20, tuple(p + Vector((rnd.uniform(-4, 4), rnd.uniform(-5, 1), rnd.uniform(-4, 4)))))

def ramas(desde, a, f0, f1, col, n=5, seed=7, rotas=None, ventana=None):
    """Ramas de pino entre desde (arriba) y a (abajo): al paso de algo que cae, cada una se dobla y suelta su punta
    y su nieve. rotas: Empty del set (ramas_rotas) cuyos hijos también se doblan. ventana=(fa, fb): cuándo se ven
    las ramas propias (por defecto la toma). Devuelve [(frame, (x, y, z))] de cada rama que se rompe."""
    rnd = random.Random(seed); p0, p1 = Vector(desde), Vector(a)
    fa, fb = ventana or (f0 - 2, f1 + 40)
    R_ = raiz(f"ramas{seed}", (0, 0, 0), col, fa, fb)
    madera, aguja, blanco = mat("#5a3a22", .06), mat("#2f5a32", .08), mat("#f4f8ff", .03)
    rotas_out = []
    for k in range(n):
        t = (k + .6) / (n + .2); fk = f0 + int((f1 - f0) * math.sqrt(t))   # lo que cae va cada vez más rápido
        c = p0.lerp(p1, t); c.y = max(c.y, p1.y + 6)
        ang = rnd.uniform(0, 2 * math.pi); dx, dz = math.cos(ang), math.sin(ang); largo = rnd.uniform(11, 15)
        piv = c - Vector((dx, 0, dz)) * largo * .55
        yaw = math.atan2(-dz, dx)   # dirección en ejes de Blender (diseño z -> Blender -y)
        pv = bpy.data.objects.new(f"rama{seed}_{k}", None); col.objects.link(pv); pv.parent = R_; pv.location = V(*piv)
        pv.rotation_euler = (0, 0, yaw); pv.keyframe_insert("rotation_euler", index=1, frame=max(1, fk - 1))
        for ff, grados in ((fk + 2, 38), (fk + 6, 18), (fk + 10, 26)):   # se dobla, rebota y queda vencida
            pv.rotation_euler[1] = math.radians(grados); pv.keyframe_insert("rotation_euler", index=1, frame=ff)
        def pieza(nom, w, h, d, x, y, m, padre):
            ob = vx.box(nom, w, h, d, 0, 0, 0, m, col); ob.parent = padre; ob.location = Vector((x * S, 0, y * S)); return ob
        pieza(f"rama{seed}_{k}_palo", largo * .55, 1.1, 1.1, largo * .27, 0, madera, pv)
        for j in range(2):
            pieza(f"rama{seed}_{k}_ag{j}", 3.2, 1.4, 5 - j, largo * (.18 + j * .2), -.4, aguja, pv)
        pieza(f"rama{seed}_{k}_nieve", largo * .45, .6, 3, largo * .3, 1, blanco, pv)
        # punta: se desprende y cae girando
        pt = bpy.data.objects.new(f"rama{seed}_{k}_punta", None); col.objects.link(pt); pt.parent = R_
        pt.rotation_euler = (0, 0, yaw); base = c + Vector((dx, 0, dz)) * largo * .2
        pieza(f"rama{seed}_{k}_punta_palo", largo * .45, .9, .9, 0, 0, madera, pt)
        pieza(f"rama{seed}_{k}_punta_ag", largo * .4, 1.4, 4, 0, -.4, aguja, pt)
        pieza(f"rama{seed}_{k}_punta_nieve", largo * .35, .6, 2.6, 0, .9, blanco, pt)
        _kloc(pt, max(1, fk), tuple(base)); vy = .4
        y = base.y; xx, zz = base.x, base.z; ff = fk
        while y > p1.y + 1 and ff < fk + 40:
            ff += 2; vy -= .35; y = max(p1.y + 1, y + vy * 2); xx += dx * .8; zz += dz * .8
            _kloc(pt, ff, (xx, y, zz))
        pt.keyframe_insert("rotation_euler", frame=max(1, fk))
        pt.rotation_euler = (rnd.uniform(1, 2.5), rnd.uniform(-1, 1), yaw + rnd.uniform(-1, 1)); pt.keyframe_insert("rotation_euler", frame=ff)
        _puf(tuple(c), fk, col, seed * 100 + k)
        rotas_out.append((fk, tuple(c)))
    if rotas is not None:   # ramas del set: se doblan según su altura
        for ch in rotas.children:
            y = ch.matrix_world.translation.z / S
            t = max(0.0, min(1.0, (p0.y - y) / max(1e-6, p0.y - p1.y))); fk = f0 + int((f1 - f0) * math.sqrt(t))
            r0 = ch.rotation_euler[0]; ch.keyframe_insert("rotation_euler", index=0, frame=max(1, fk - 1))
            for ff, dr in ((fk + 2, -.6), (fk + 6, -.28), (fk + 10, -.38)):
                ch.rotation_euler[0] = r0 + dr; ch.keyframe_insert("rotation_euler", index=0, frame=ff)
    return rotas_out

# ---------------------------------------------------------------- explosión grande
def explosion_grande(pos, f, col, escala=1.0, seed=8, luz=True):
    """Versión grande de sets.explotar: destello, bola de fuego, trozos que vuelan y humo que sube."""
    rnd = random.Random(seed); e = escala; p = Vector(pos)
    fl = _cubo(f"destello{seed}", glow("glow_destello", "#fffbe6", 25), col)
    fl.location = V(*p); _ksc(fl, 1, 0); _ksc(fl, max(2, f - 1), 0); _ksc(fl, f, 10 * e); _ksc(fl, f + 2, 14 * e); _ksc(fl, f + 5, 0)
    _interp(fl, "scale", "CONSTANT", hasta=f - 1)
    def esfera():
        while True:
            v = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)))
            if .05 < v.length <= 1: return v.normalized()
    mats = [glow(f"glow_fuego{k}", c, s) for k, (c, s) in enumerate(_FUEGO)]
    for k in range(int(min(40, 22 * e ** .5))):   # bola de fuego
        d = esfera(); fa = f + rnd.randint(0, 2); lado = rnd.uniform(5, 9) * e
        ob = _cubo(f"bola{seed}_{k}", mats[k % 4], col); ob.rotation_euler = (rnd.random(), rnd.random(), rnd.random())
        _ksc(ob, 1, 0); _ksc(ob, max(1, fa - 1), 0); _ksc(ob, fa + 4, lado); _ksc(ob, fa + 12, lado * .7); _ksc(ob, fa + rnd.randint(16, 24), 0)
        _interp(ob, "scale", "CONSTANT", hasta=fa - 1)
        _kloc(ob, fa, tuple(p + d * rnd.uniform(0, 4) * e)); _kloc(ob, fa + 14, tuple(p + d * rnd.uniform(8, 16) * e + Vector((0, 4 * e, 0))))
    oscuros = [mat(c, .06) for c in ("#2a2a2e", "#4a3a2a", "#5a5a5e")]
    for k in range(int(min(60, 36 * e ** .5))):   # trozos con parábola
        d = esfera(); lado = rnd.uniform(.8, 2) * e
        ob = _cubo(f"trozo_g{seed}_{k}", mats[2] if k % 6 == 0 else oscuros[k % 3], col)
        _ksc(ob, 1, 0); _ksc(ob, max(1, f - 1), 0); _ksc(ob, f, lado); _interp(ob, "scale", "CONSTANT")
        v = d * rnd.uniform(.9, 2.0) * e ** .6; v.y = abs(v.y) * .8 + .3; x, y, z = p; ff = f; g = .12 * e ** .6
        for _ in range(14):
            _kloc(ob, ff, (x, y, z)); ff += 2; v.y -= g * 2; x += v.x * 2; y += v.y * 2; z += v.z * 2
        ob.keyframe_insert("rotation_euler", frame=f); ob.rotation_euler = (rnd.uniform(-6, 6), rnd.uniform(-6, 6), rnd.uniform(-6, 6)); ob.keyframe_insert("rotation_euler", frame=ff)
        _ksc(ob, ff, lado); _ksc(ob, ff + 3, 0)
    for k in range(int(min(18, 12 * e ** .5))):   # humo que queda y sube
        fa = f + rnd.randint(6, 14); d = esfera(); d.y = abs(d.y); lado = rnd.uniform(4, 7) * e; fin = f + rnd.randint(70, 95)
        ob = _cubo(f"humo_g{seed}_{k}", oscuros[k % 3], col); ob.rotation_euler = (0, 0, rnd.uniform(0, 1.5))
        _ksc(ob, 1, 0); _ksc(ob, fa, 0); _ksc(ob, fa + 20, lado); _ksc(ob, fin - 15, lado * 1.2); _ksc(ob, fin, 0)
        _kloc(ob, fa, tuple(p + d * rnd.uniform(2, 8) * e)); _kloc(ob, fin, tuple(p + d * rnd.uniform(8, 14) * e + Vector((0, 25 * e, 0))))
    if luz:
        w = 6000 * e * e
        lo = _luz(f"luz_explosion{seed}", tuple(p), col, None, (1.0, .7, .35), [(1, 0), (max(1, f - 1), 0), (f, w), (f + 6, w * .4), (f + 20, 0)])
        _interp(lo.data, "energy", "BEZIER", desde=f)
    return [f]

# ---------------------------------------------------------------- nubes que suben (sensación de caída)
def nubes_suben(f0, f1, col, objeto=None, pos=(0, 0, 0), alto=180, periodo=45, seed=9, lineas=True, n=16, radio=(28, 110), antes=True):
    """Con objeto (Empty de nubes del set): lo sube en Y en bucle entre f0 y f1 y lo deja como estaba.
    antes=False: no pone la llave de sostén en f0-1 (otra toma de nubes termina justo antes).
    Sin objeto: arma nubes de bloques alrededor de pos que suben en bucle.
    lineas=True: rayas de viento que pasan rápido cerca de pos."""
    rnd = random.Random(seed)
    if objeto is not None:
        z0 = objeto.location[2]
        c = next((c for c in _fcs(objeto, "location") if c.array_index == 2), None)
        if c is not None and len(c.keyframe_points): z0 = c.evaluate(f0 - 1)
        A = alto * S; marcas = []
        def k(f, z, tipo):
            objeto.location[2] = z; objeto.keyframe_insert("location", index=2, frame=f); marcas.append((f, tipo))
        if antes: k(f0 - 1, z0, "CONSTANT")
        f = f0
        while f <= f1:
            k(f, z0 - A / 2, "LINEAR")
            fin = min(f + periodo - 1, f1)
            k(fin, z0 - A / 2 + A * (fin - f + 1) / periodo, "CONSTANT")
            f += periodo
        k(f1 + 1, z0, "CONSTANT")
        c = next((c for c in _fcs(objeto, "location") if c.array_index == 2), None)
        tipos = dict(marcas)
        for kp in c.keyframe_points:
            t = tipos.get(int(round(kp.co[0])))
            if t: kp.interpolation = t
        R_ = None
    else:
        R_ = raiz(f"nubes{seed}", pos, col, f0, f1)
        blancas = [glow(f"glow_nube{k}", c, .3) for k, c in enumerate(("#e8ecf4", "#cfd8ea", "#f4f6fb"))]
        for k in range(n):
            cl = bpy.data.objects.new(f"nube{seed}_{k}", None); col.objects.link(cl); cl.parent = R_
            r = rnd.uniform(*radio); ang = rnd.uniform(0, 2 * math.pi); x, z = math.cos(ang) * r, math.sin(ang) * r
            for j in range(rnd.randint(3, 5)):
                pz = vx.box(f"nube{seed}_{k}_{j}", rnd.uniform(10, 26), rnd.uniform(5, 9), rnd.uniform(10, 22), 0, 0, 0, blancas[j % 3], col)
                pz.parent = cl; pz.location = V(rnd.uniform(-9, 9), rnd.uniform(-2, 2), rnd.uniform(-7, 7))
            b = f0 + rnd.randrange(periodo) + .75
            _kloc(cl, b, (x, -alto / 2, z)); _kloc(cl, b + periodo, (x, alto / 2, z))
            _ksc(cl, b, 0); _ksc(cl, b + periodo * .15, 1); _ksc(cl, b + periodo * .85, 1); _ksc(cl, b + periodo, 0)
            _ciclico(cl, "location"); _ciclico(cl, "scale")
    if lineas:   # rayas de viento
        RL = raiz(f"viento{seed}", pos, col, f0, f1)
        m = glow("glow_viento", "#f4f8ff", 1.6)
        for k in range(26):
            r = rnd.uniform(7, 30); ang = rnd.uniform(0, 2 * math.pi); x, z = math.cos(ang) * r, math.sin(ang) * r
            ob = vx.box(f"viento{seed}_{k}", .25, rnd.uniform(5, 9), .25, 0, 0, 0, m, col); ob.parent = RL
            P = rnd.randint(7, 11); b = f0 + rnd.randrange(P) + .75
            _kloc(ob, b, (x, -40, z)); _kloc(ob, b + P, (x, 40, z))
            _ciclico(ob, "location")
    return R_

# ---------------------------------------------------------------- diagramas en el mundo: ruta y flecha
def _punta(nombre, m, col, padre, plana=True, ancho=3.6, grueso=.8):
    """Punta de flecha de bloques apuntando a +X local, con la punta en el origen."""
    piezas = []
    for j, w in enumerate((ancho, ancho * .66, ancho * .33)):
        x = -1.2 * (2.5 - j)
        ob = vx.box(f"{nombre}_{j}", 1.2, grueso if plana else w, w, 0, 0, 0, m, col); ob.parent = padre
        ob.location = Vector((x * S, 0, 0)); piezas.append(ob)
    return piezas

def ruta(puntos, f0, f1, col, color="#ffd23f", seed=10, grosor=.8, raya=2.5, hueco=1.5, alto=.8):
    """Línea punteada de bloques brillantes que se dibuja sola de f0 a ~60 % del tramo, con punta de flecha al final.
    puntos: [(x, y, z), ...] de diseño. Se queda hasta f1. Devuelve el frame en que termina de dibujarse."""
    pts = [Vector(p) + Vector((0, alto, 0)) for p in puntos]
    R_ = raiz(f"ruta{seed}", (0, 0, 0), col, f0, f1)
    m = glow(f"glow_ruta_{color}", color, 1.8)
    tramos = [(a, b) for a, b in zip(pts[:-1], pts[1:]) if (b - a).length > 1e-6]
    total = sum((b - a).length for a, b in tramos) or 1.0
    f_fin = f0 + max(6, int((f1 - f0) * .6)); paso = raya + hueco; s = 0.0; k = 0; objs = []
    for a, b in tramos:
        d = b - a; L = d.length; u = d / L; t = 0.0
        while t + raya * .5 < L:
            largo = min(raya, L - t); c = a + u * (t + largo / 2)
            ob = vx.box(f"ruta{seed}_{k}", largo, grosor, grosor, 0, 0, 0, m, col); ob.parent = R_; k += 1
            ob.location = V(*c); ob.rotation_euler = _hacia(tuple(u))
            fs = f0 + int((f_fin - f0) * (s + t) / total)
            _ksc(ob, 1, 0); _ksc(ob, max(2, fs - 1), 0); _ksc(ob, fs + 2, 1.35); _ksc(ob, fs + 4, 1)
            _interp(ob, "scale", "CONSTANT", hasta=fs - 1); objs.append(ob)
            t += paso
        s += L
    a, b = tramos[-1] if tramos else (pts[0], pts[0] + Vector((1, 0, 0)))
    pe = bpy.data.objects.new(f"ruta{seed}_punta", None); col.objects.link(pe); pe.parent = R_
    pe.location = V(*(b + (b - a).normalized() * 2.4)); pe.rotation_euler = _hacia(tuple(b - a))
    objs += _punta(f"ruta{seed}_punta", m, col, pe, plana=True, ancho=4.2, grueso=grosor)
    _ksc(pe, 1, 0); _ksc(pe, max(2, f_fin - 1), 0); _ksc(pe, f_fin + 3, 1.4); _ksc(pe, f_fin + 6, 1)
    _interp(pe, "scale", "CONSTANT", hasta=f_fin - 1)
    _contorno(objs, f0, f1)
    return f_fin

def flecha(pos, f0, f1, col, dire=(0, -1, 0), largo=10, color="#ffd23f", seed=11, grueso=1.6, vaiven=1.6):
    """Flecha gruesa de bloques que apunta a pos desde el lado contrario de dire, aparece con 'pop' y va y viene
    a lo largo de dire mientras se ve."""
    d = Vector(dire); d = d.normalized() if d.length > 1e-6 else Vector((0, -1, 0))
    R_ = raiz(f"flecha{seed}", (0, 0, 0), col, f0, f1)
    m = glow(f"glow_flecha_{color}", color, 1.8)
    pv = bpy.data.objects.new(f"flecha{seed}_eje", None); col.objects.link(pv); pv.parent = R_
    pv.rotation_euler = _hacia(tuple(d))
    objs = _punta(f"flecha{seed}_punta", m, col, pv, plana=False, ancho=grueso * 3.2)
    cola = max(2.0, largo - 3.6)
    ob = vx.box(f"flecha{seed}_cola", cola, grueso, grueso, 0, 0, 0, m, col); ob.parent = pv
    ob.location = Vector(((-3.6 - cola / 2) * S, 0, 0)); objs.append(ob)
    punta = Vector(pos) - d * 1.5   # la punta queda justo antes del sitio
    b = f0 + .75; P = 14
    _kloc(pv, b, tuple(punta - d * vaiven)); _kloc(pv, b + P / 2, tuple(punta)); _kloc(pv, b + P, tuple(punta - d * vaiven))
    for c in _fcs(pv, "location"):
        for kp in c.keyframe_points: kp.interpolation = "BEZIER"
        c.modifiers.new("CYCLES")
    _ksc(pv, 1, 0); _ksc(pv, max(2, f0 - 1), 0); _ksc(pv, f0 + 3, 1.3); _ksc(pv, f0 + 6, .92); _ksc(pv, f0 + 8, 1)
    _interp(pv, "scale", "CONSTANT", hasta=f0 - 1)
    _contorno(objs, f0, f1)
    return R_
