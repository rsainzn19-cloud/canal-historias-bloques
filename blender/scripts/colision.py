"""Choques exactos entre cajas giradas (separación de ejes). Lo usan el control automático y las pruebas de poses.
    caja = colision.obb(objeto, S)   # centro, ejes y medias medidas en unidades de diseño
    colision.hundimiento(a, b)       # cuánto se atraviesan; 0 si no se tocan
"""
from mathutils import Vector

def obb(o, S):
    m = o.matrix_world; cs = [m @ Vector(c) for c in o.bound_box]
    c = sum(cs, Vector()) / 8 / S; ejes, med = [], []
    for k in (4, 3, 1):   # bound_box: 0 es la esquina mínima; 4, 3 y 1 son sus vecinas en x, y, z
        e = (cs[k] - cs[0]) / S; l = e.length
        ejes.append(e / l if l > 1e-6 else Vector((0, 0, 0))); med.append(l / 2)
    return c, ejes, med

def hundimiento(a, b):
    ca, ea, ma = a; cb, eb, mb = b; t = cb - ca; menor = 1e9
    prueba = list(ea) + list(eb) + [x.cross(y) for x in ea for y in eb]
    for eje in prueba:
        l = eje.length
        if l < 1e-4: continue
        u = eje / l
        ra = sum(abs(ea[i].dot(u)) * ma[i] for i in range(3)); rb = sum(abs(eb[i].dot(u)) * mb[i] for i in range(3))
        d = ra + rb - abs(t.dot(u))
        if d <= 0: return 0.0
        menor = min(menor, d)
    return menor

GRUPOS_BRAZO = ("brazo.L", "brazo.R")

def partes_del_rig(r):
    """{parte: (nombre corto, hueso)}: solo mallas pegadas directamente a un hueso del personaje."""
    prefijo = r.name[:-4] + "_" if r.name.endswith("_rig") else r.name + "_"
    return [(o, o.name.replace(prefijo, ""), o.parent_bone) for o in r.children if o.type == "MESH" and o.parent_type == "BONE"]

def _sin_hombro(r, hueso, caja, S, cuanto=3.2):
    """Recorta la punta del brazo que sale del hombro: ese contacto con el cuello y el torso es normal en un brazo rígido."""
    c, ejes, med = caja; i = max(range(3), key=lambda k: med[k])
    if med[i] <= cuanto: return caja
    hombro = (r.matrix_world @ r.pose.bones[hueso].head) / S
    sentido = 1 if ejes[i].dot(c - hombro) >= 0 else -1
    med2 = list(med); med2[i] -= cuanto / 2
    return c + ejes[i] * sentido * (cuanto / 2), ejes, med2

def choques_propios(r, S, tolerancia=.6, llevados=()):
    """Brazos contra cabeza, torso y el otro brazo; piernas entre sí; objetos que carga contra el cuerpo."""
    ps = []
    for o, n, h in partes_del_rig(r):
        caja = obb(o, S)
        ps.append((n, h, _sin_hombro(r, h, caja, S) if n.startswith("brazo.") else caja))
    salida = []
    for i, (n1, h1, c1) in enumerate(ps):
        for n2, h2, c2 in ps[i + 1:]:
            pares = {h1, h2}
            if pares & set(GRUPOS_BRAZO):
                if h1 == h2 or "raiz" in pares or pares & {"pierna.L", "pierna.R"}: continue
                tol = 1.3 if "cuerpo" in pares else tolerancia
            elif pares == {"pierna.L", "pierna.R"}: tol = tolerancia
            else: continue
            d = hundimiento(c1, c2)
            if d > tol: salida.append((round(d, 2), f"{n1}/{n2}"))
    for nombre, ob_lista, hueso_mano in llevados:
        for ob in ob_lista:
            cb = obb(ob, S)
            for n, h, c in ps:
                if h == hueso_mano or (hueso_mano == "cuerpo" and h in GRUPOS_BRAZO and n.startswith("mano")): continue
                d = hundimiento(cb, c)
                if d > tolerancia: salida.append((round(d, 2), f"{nombre}/{n}"))
    return salida
