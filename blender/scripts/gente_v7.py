"""Acciones v7 para las personas de bloques (contrato: D:\\CanalNoticias\\pipeline\\CONTRATO_V7.md).
    import gente_v7; gente_v7.ACCIONES["leer"](rig, 10, 70)          # fn(r, f0, f1, **a)
Parametros comunes: cara="feliz" (cambia la cara en f0), vuelve=True/False (al final regresa a neutro).
Signos (probados): brazo x<0 = adelante/arriba; brazo.L y>0 y brazo.R y<0 = hacia el centro (con el brazo al frente);
brazo.L z<0 y brazo.R z>0 = hacia afuera (con el brazo abajo/arriba); pierna x<0 = adelante; cabeza x>0 = mira abajo;
cuerpo x>0 = se inclina adelante. Solo sienta/levanta tocan la cadera (cuerpo.location).
"""
import math
import bpy
from mathutils import Euler, Vector, Matrix
import gente
from gente import k, sostener, mover, kexp, _valor, _sostener_obj, _bob
from voxel_lib import S, V

PIERNA = gente.PIERNA
NEU = {"brazo.L": (0, 0, -.06), "brazo.R": (0, 0, .06), "cabeza": (0, 0, 0), "cuerpo": (0, 0, 0),
       "pierna.L": (0, 0, 0), "pierna.R": (0, 0, 0)}
_LOC = 'pose.bones["cuerpo"].location'

# ---------------------------------------------------------------- utilidades
def _t(r, bone, fi, pts):
    """Sostiene el valor actual en fi y luego pasa por pts = [(frame, x, y, z), ...] (None = no tocar ese eje)."""
    pts = [tuple(p) + (None,) * (4 - len(p)) for p in pts]
    ejes = sorted({i for p in pts for i, v in enumerate(p[1:]) if v is not None})
    sostener(r, bone, fi, ejes); prev = fi
    for p in pts:
        f = max(int(p[0]), prev + 1); prev = f; k(r, bone, f, *p[1:])

def _neutro(r, f0, f1, bones):
    for b in bones: mover(r, b, f0, f1, *NEU[b])

def _hundido(r, f):   # cuanto bajo la cadera (unidades de diseño) en el frame f
    return -_valor(r, _LOC, 1, f, 0.0) * 16

def _sbob(r, f):
    _bob(r, f, _valor(r, _LOC, 1, f, 0.0))

def _ang(r, f, alto_mano=12.5):
    """Angulo del brazo (positivo) para que la mano llegue a la altura alto_mano; considera si esta sentado."""
    c = (gente.HOMBRO - _hundido(r, f) - alto_mano) / 10.5
    return math.acos(max(.15, min(.97, c)))

def _ciclos(a, b, periodo):
    n = max(1, round((b - a) / periodo)); return n, (b - a) / n

def _lado(lado):   # signo de "hacia el centro" en y, nombre del hueso
    return (1 if lado == "L" else -1), f"brazo.{lado}"

def _apunta(r, lado, x, y, z):
    """Ángulos del brazo para que la mano quede hacia (x, y, z) del cuerpo (x+ = izquierda del personaje, y arriba, z al frente).
    Referencias: cabeza x±3.5, y 21-28, z±3.5; torso x±3.5, y 10.5-21, z±1.75; hombros x±5.25, y 21; del hombro a la mano hay 9.
    Un brazo es recto y rígido: para no cruzar la cabeza, la mano debe llegar por delante o por fuera de ella."""
    b = r.pose.bones[f"brazo.{lado}"].bone
    local = (b.matrix_local.to_3x3().inverted() @ (V(x, y, z) - b.head_local)).normalized()
    e = Vector((0, 1, 0)).rotation_difference(local).to_euler("XYZ", Euler((-1.6, 0, 0)))   # siempre por el lado de enfrente
    return e.x, e.y, e.z

# ---------------------------------------------------------------- acciones
def operar(r, f0, f1, ciclo=14, esfuerzo=1.0, **a):
    """Maquina: palancas con brazos alternos. a: ciclo (frames por vaiven), esfuerzo (amplitud)."""
    T = f1 - f0; ready = f0 + max(4, round(T * .18)); e = esfuerzo
    for lado in "LR":
        s, b = _lado(lado); mover(r, b, f0, ready, x=-.95, y=.08 * s, z=0)
    mover(r, "cuerpo", f0, ready, x=.12); mover(r, "cabeza", f0 + 2, ready + 2, x=.22)
    n, per = _ciclos(ready, f1, ciclo)
    for j in range(2 * n):
        t = round(ready + (j + 1) * per / 2); push_L = (j % 2 == 0)
        k(r, "brazo.L", t, x=-.95 - .22 * e if push_L else -.95 + .25 * e)
        k(r, "brazo.R", t, x=-.95 + .25 * e if push_L else -.95 - .22 * e)
        k(r, "cuerpo", t, x=.12 + .04 * e * (1 if push_L else -1), z=.04 * e * (1 if push_L else -1))

def teclear(r, f0, f1, patron="... --- ...  -.-. --.-", alto_mano=12.5, **a):
    """Morse con la mano R (puntos cortos, rayas largas), cabeza atenta. a: patron, alto_mano."""
    T = f1 - f0; ready = f0 + max(4, round(T * .2)); ag = _ang(r, f0, alto_mano)
    mover(r, "brazo.R", f0, ready, x=-ag, y=-.15, z=0)
    mover(r, "brazo.L", f0, ready, x=-ag * .9, y=.05, z=0)
    mover(r, "cuerpo", f0, ready, x=.1); mover(r, "cabeza", f0 + 2, ready + 2, x=.3, z=.06)
    t = ready + 3; i = 0
    while t < f1 - 4:
        ch = patron[i % len(patron)]; i += 1
        if ch == " ": t += 6; continue
        d = 2 if ch == "." else 5
        if t + d + 3 > f1: break
        k(r, "brazo.R", t, x=-ag - .12); k(r, "brazo.R", t + 1, x=-ag + .04)
        k(r, "cabeza", t + 1, x=.33)
        k(r, "brazo.R", t + 1 + d, x=-ag - .1); k(r, "cabeza", t + 1 + d, x=.3)
        t += d + 4

def leer(r, f0, f1, pasa=True, **a):
    """Brazos al frente sosteniendo un libro, cabeza baja, ojos que barren y pasa pagina. a: pasa (bool)."""
    T = f1 - f0; t1 = f0 + max(3, round(T * .15)); t2 = f0 + max(5, round(T * .26))
    for lado, sx in (("L", 1), ("R", -1)):
        _t(r, f"brazo.{lado}", f0, [(t1, *_apunta(r, lado, sx * 4.8, 15.9, 7.6)), (t2, *_apunta(r, lado, sx * 4.8, 15.2, 7.4))])
    mover(r, "cuerpo", f0, t2, x=.05); _t(r, "cabeza", f0 + 3, [(t2 + 3, .26)])   # baja la vista sin esconder la cara
    t = t2 + 10; sg = 1
    while t + 11 < f1:
        _t(r, "cabeza", t - 1, [(t + 10, None, .1 * sg)]); sg = -sg; t += 22
    if pasa:
        t = t2 + 16; quieta, pasando = _apunta(r, "R", -4.8, 15.2, 7.4), _apunta(r, "R", -3.0, 16.2, 7.8)
        while t + 10 < f1:
            k(r, "brazo.R", t, *quieta); k(r, "brazo.R", t + 4, *pasando); k(r, "brazo.R", t + 9, *quieta); t += 44

def firmar(r, f0, f1, alto_mano=12.5, **a):
    """Mano R escribe sobre la mesa (trazos pequenos que avanzan, floritura final); L sujeta el papel."""
    T = f1 - f0; ready = f0 + max(4, round(T * .2)); ag = _ang(r, f0, alto_mano)
    mover(r, "brazo.R", f0, ready, x=-ag, y=-.15, z=0); mover(r, "brazo.L", f0, ready, x=-ag, y=.05, z=0)
    mover(r, "cuerpo", f0, ready, x=.12); mover(r, "cabeza", f0 + 2, ready + 2, x=.4, z=-.05)
    fin = f1 - 9; t = ready + 3; n = 0; total = max(1, (fin - t) // 6)
    while t + 6 <= fin:
        prog = n / total
        k(r, "brazo.R", t, x=-ag + .03 * (1 if n % 2 else -1), y=-.15 + .1 * prog + .05 * (1 if n % 2 else -1))
        n += 1; t += 6
    k(r, "brazo.R", f1 - 4, x=-ag - .25, y=-.15); k(r, "brazo.R", f1, x=-ag - .08, y=-.15)

def sellar(r, f0, f1, alto_mano=12.5, vuelve=True, **a):
    """Brazo R sube (anticipacion), golpea el sello EXACTO a mitad del tramo, presiona y se suelta."""
    T = f1 - f0; m = f0 + T // 2; ag = _ang(r, f0, alto_mano); ph = max(3, round(T * .14))
    _t(r, "brazo.R", f0, [(f0 + max(2, round(T * .1)), -.3, -.12, 0), (m - 5, -1.85, -.12), (m - 2, -1.95),
                          (m, -ag), (m + ph, -ag + .04), (m + ph + 4, -ag - .5),
                          (f1, 0 if vuelve else -ag - .4, -0 if vuelve else -.12, .06 if vuelve else None)])
    s, b = _lado("L"); _t(r, b, f0, [(m - 6, -ag * .8, .12, 0)])
    _t(r, "cuerpo", f0, [(m - 5, -.06), (m, .2), (m + ph, .17), (f1, 0 if vuelve else .08)])
    _t(r, "cabeza", f0, [(m - 5, -.1), (m, .3), (m + ph + 4, .2), (f1, 0 if vuelve else .15)])

def levanta_mano(r, f0, f1, lado="R", saluda=True, ciclo=10, **a):
    """Levanta la mano (R por defecto) y saluda moviendola de lado a lado. a: lado, saluda, ciclo."""
    T = f1 - f0; zs = 1 if lado == "R" else -1; b = f"brazo.{lado}"; sx = -zs   # sx: de qué lado del cuerpo está el brazo
    t2 = f0 + max(6, round(T * .28)); t3 = t2 + 5
    arriba, fuera, dentro = _apunta(r, lado, sx * 8.6, 29.6, 1.2), _apunta(r, lado, sx * 11.2, 28.6, 1.2), _apunta(r, lado, sx * 7.2, 29.8, 1.2)
    _t(r, b, f0, [(f0 + 4, .15, 0, zs * .06), (t2, *arriba), (t3, *arriba)])
    _t(r, "cuerpo", f0, [(f0 + 4, .04), (t2, -.04), (t3 + 6, 0)]); _t(r, "cabeza", f0 + 3, [(t3, None, None, -zs * .05)])   # la cabeza se aleja del brazo
    if saluda:
        n, per = _ciclos(t3, f1, ciclo)
        for j in range(2 * n):
            k(r, b, round(t3 + (j + 1) * per / 2), *(fuera if j % 2 == 0 else dentro))
        k(r, b, f1, *arriba)

def saludo(r, f0, f1, **a):
    """Saludo militar: toma de aire, la mano R sube seca a la frente y se mantiene."""
    T = f1 - f0; t2 = f0 + max(6, round(T * .2))
    _t(r, "brazo.R", f0, [(f0 + 3, .1, 0, .06), (t2, *_apunta(r, "R", -4.5, 27.4, 6.6))])   # por delante de la esquina de la frente, sin cruzar la cabeza
    _t(r, "cuerpo", f0, [(f0 + 3, -.05), (t2 + 2, -.04)]); _t(r, "cabeza", f0, [(f0 + 3, -.08), (t2 + 2, -.05)])
    mover(r, "brazo.L", f0, t2, x=0, z=-.02)

def aplaude(r, f0, f1, ciclo=9, x=-1.1, **a):
    """Aplauso repetido: manos al frente se separan y chocan. a: ciclo, x (altura del brazo)."""
    T = f1 - f0; ready = f0 + max(4, round(T * .15))
    alto = 21 - 9 * math.cos(-x); abre = {l: _apunta(r, l, sx * 5.0, alto, 7.6) for l, sx in (("L", 1), ("R", -1))}; cierra = {l: _apunta(r, l, sx * 2.4, alto, 7.8) for l, sx in (("L", 1), ("R", -1))}
    for lado in "LR": mover(r, f"brazo.{lado}", f0, ready, *abre[lado])
    n, per = _ciclos(ready, f1, ciclo)
    for j in range(n):
        tc = round(ready + (j + .5) * per); ta = round(ready + (j + 1) * per)
        k(r, "brazo.L", tc, *cierra["L"]); k(r, "brazo.R", tc, *cierra["R"]); k(r, "cabeza", tc, x=.07)
        k(r, "brazo.L", ta, *abre["L"]); k(r, "brazo.R", ta, *abre["R"]); k(r, "cabeza", ta, x=.01)

def carga(r, f0, f1, peso=1.0, ciclo=26, **a):
    """Se agacha a levantar, brazos al frente cargando, se echa atras y tambalea. a: peso, ciclo."""
    T = f1 - f0; t1 = f0 + round(T * .2); t2 = f0 + round(T * .38)
    for lado in "LR":
        s, b = _lado(lado)
        _t(r, b, f0, [(t1, -.55, .06 * s, 0), (t2, -1.3, .08 * s, 0)])
    _t(r, "cuerpo", f0, [(t1, .3), (t2, -.14 * peso)]); _t(r, "cabeza", f0, [(t1, .3), (t2 + 2, .15)])
    sostener(r, "pierna.L", f0, (0,)); sostener(r, "pierna.R", f0, (0,))
    n, per = _ciclos(t2, f1, ciclo); sg = 1
    for j in range(2 * n):
        t = round(t2 + (j + 1) * per / 2)
        k(r, "cuerpo", t, x=-.14 * peso + .03 * sg, z=.07 * peso * sg)
        k(r, "pierna.L", t, x=.1 * sg); k(r, "pierna.R", t, x=-.1 * sg); sg = -sg

def come(r, f0, f1, ciclo=30, mastica=True, **a):
    """Mano R lleva la comida a la boca; muerde (cabeza baja), mastica con la cara y baja. a: ciclo, mastica."""
    s, b = _lado("R"); up = _apunta(r, "R", -4.5, 24.0, 8.0); dn = _apunta(r, "R", -6.0, 14.0, 6.2)   # la mano llega por delante de la boca
    mover(r, "brazo.L", f0, f0 + 8, x=-.3, y=.0, z=-.06); mover(r, "cuerpo", f0, f0 + 8, x=.03)
    n, per = _ciclos(f0, f1, ciclo); sostener(r, b, f0, (0, 1, 2)); sostener(r, "cabeza", f0, (0,))
    for j in range(n):
        c = f0 + j * per
        k(r, b, round(c + per * .3), *up); k(r, "cabeza", round(c + per * .3), x=.1)
        k(r, b, round(c + per * .5), *up); k(r, "cabeza", round(c + per * .46), x=.16)
        k(r, "cabeza", round(c + per * .55), x=.13)
        k(r, b, round(c + per * .75), *dn); k(r, "cabeza", round(c + per * .75), x=.06)
        k(r, b, round(c + per), *dn)
        if mastica:
            for q in range(3):
                kexp(r, "habla_1", round(c + per * (.58 + q * .08))); kexp(r, "neutral", round(c + per * (.62 + q * .08)))

def abanica(r, f0, f1, ciclo=8, **a):
    """Se abanica la cara con la mano R (vaiven rapido), cabeza ligeramente atras, L en el pecho. a: ciclo."""
    T = f1 - f0; ready = f0 + max(5, round(T * .2))
    a_, b_ = _apunta(r, "R", -7.4, 25.2, 5.8), _apunta(r, "R", -5.8, 26.0, 6.8)
    mover(r, "brazo.R", f0, ready, *a_); mover(r, "brazo.L", f0, ready, x=-.3, y=0, z=-.06)
    mover(r, "cabeza", f0 + 2, ready + 2, x=-.08, z=.08); mover(r, "cuerpo", f0, ready, x=-.03)
    n, per = _ciclos(ready, f1, ciclo)
    for j in range(2 * n):
        k(r, "brazo.R", round(ready + (j + 1) * per / 2), *(b_ if j % 2 == 0 else a_))

def _escala(r, f0, f1, bajando, alto, paso, vuelve):
    T = f1 - f0; _sostener_obj(r, f0)
    z0 = r.location.z; dz = (-alto if bajando else alto) * S
    n = max(2, round(alto / paso)); lim = f1 - (round(T * .18) if bajando or vuelve else 0)
    per = (lim - f0) / n
    for b in ("pierna.L", "pierna.R"): sostener(r, b, f0, (0,))
    for b in ("brazo.L", "brazo.R"): sostener(r, b, f0, (0, 1))
    _t(r, "cuerpo", f0, [(f0 + 4, .1 if not bajando else .06)]); _t(r, "cabeza", f0, [(f0 + 4, -.3 if not bajando else .3)])
    for i in range(n):
        ta = round(f0 + i * per); tb = round(f0 + (i + 1) * per); tm = ta + round(.6 * (tb - ta))
        za = z0 + dz * i / n; zb = z0 + dz * (i + 1) / n
        r.location.z = za + .75 * (zb - za); r.keyframe_insert("location", index=2, frame=tm)
        r.location.z = zb; r.keyframe_insert("location", index=2, frame=tb)
        mov, otra = ("pierna.L", "pierna.R") if i % 2 == 0 else ("pierna.R", "pierna.L")
        brz, brp = ("brazo.R", "brazo.L") if i % 2 == 0 else ("brazo.L", "brazo.R")
        yo = lambda b: -.26 * (1 if b.endswith("L") else -1)   # manos separadas, a los lados del riel (no tapan la cara)
        if not bajando:
            k(r, mov, tm, x=-.85); k(r, otra, tm, x=.12); k(r, mov, tb, x=-.25); k(r, otra, tb, x=0)
            k(r, brz, tm, x=-2.5, y=yo(brz)); k(r, brp, tm, x=-1.5, y=yo(brp)); k(r, brz, tb, x=-2.3, y=yo(brz)); k(r, brp, tb, x=-1.3, y=yo(brp))
        else:
            k(r, mov, tm, x=-.15); k(r, otra, tm, x=-.7); k(r, mov, tb, x=-.1); k(r, otra, tb, x=-.3)
            k(r, brz, tm, x=-2.4, y=yo(brz)); k(r, brp, tm, x=-1.8, y=yo(brp)); k(r, brz, tb, x=-2.1, y=yo(brz)); k(r, brp, tb, x=-1.9, y=yo(brp))
    if bajando or vuelve:
        _neutro(r, lim, f1, ["pierna.L", "pierna.R", "brazo.L", "brazo.R", "cuerpo", "cabeza"])

def sube_escalera(r, f0, f1, alto=20, paso=5, vuelve=False, **a):
    """Sube el objeto en Y `alto` unidades (peldanos cada `paso`); piernas y brazos alternan. Final: agarrado."""
    _escala(r, f0, f1, False, alto, paso, vuelve)

def baja(r, f0, f1, alto=None, paso=5, **a):
    """Baja de espaldas a la escalera hasta el suelo (o `alto` unidades); termina de pie en neutro."""
    _sostener_obj(r, f0)
    alto = alto if alto is not None else max(2 * paso * .6, r.location.z / S)
    _escala(r, f0, f1, True, alto, paso, True)

def entrega(r, f0, f1, lado="R", alto=-1.45, vuelve=True, **a):
    """Brazo (R) al frente para entregar, se queda un momento y vuelve. a: lado, alto."""
    T = f1 - f0; s, b = _lado(lado); z = -.06 if lado == "L" else .06
    t2 = f0 + max(5, round(T * .3)); t3 = f0 + round(T * .62)
    _t(r, b, f0, [(f0 + 3, .15, 0, z), (t2, alto, .05 * s, 0), (t3, alto + .05, .05 * s, 0),
                  (f1, 0 if vuelve else alto, 0 if vuelve else .05 * s, z if vuelve else 0)])
    _t(r, "cuerpo", f0, [(f0 + 3, -.03), (t2, .1), (f1, 0 if vuelve else .08)]); _t(r, "cabeza", f0 + 2, [(t2 + 2, .12), (f1, 0 if vuelve else .1)])

def recibe(r, f0, f1, peso=True, trae=False, **a):
    """Dos manos al frente, abiertas; si peso, ceden al recibir. a: peso (bool), trae (acerca al pecho)."""
    T = f1 - f0; t1 = f0 + max(4, round(T * .2)); t2 = f0 + round(T * .3)
    for lado in "LR":
        s, b = _lado(lado); pts = [(t1, -1.35, .08 * s, 0), (t2, -1.2, .08 * s, 0)]
        if peso: pts += [(f0 + round(T * .6), -1.03), (f0 + round(T * .7), -1.18)]
        if trae: pts += [(f1, -.85, .2 * s)]
        _t(r, b, f0, pts)
    _t(r, "cabeza", f0 + 2, [(t2 + 3, .2)]); _t(r, "cuerpo", f0, [(t2, .04)])

def extiende_mano(r, f0, f1, lado="R", **a):
    """Mano (R) al frente, abierta, esperando que la estrechen, con rebotes de impaciencia. a: lado."""
    T = f1 - f0; s, b = _lado(lado); t1 = f0 + max(4, round(T * .22)); t2 = f0 + max(6, round(T * .34))
    _t(r, b, f0, [(f0 + 2, .1, 0, None), (t1, -1.45, .05 * s, 0), (t2, -1.3, .05 * s, 0)])
    _t(r, "cuerpo", f0, [(t2, .06)]); _t(r, "cabeza", f0 + 2, [(t2 + 2, .05, None, .06)])
    t = t2 + 12
    while t + 8 < f1:
        k(r, b, t, x=-1.36); k(r, b, t + 4, x=-1.28); k(r, b, t + 8, x=-1.3); t += 20

def arrulla(r, f0, f1, ciclo=32, **a):
    """Brazos en cuna (L mas alto, manos casi juntas), mece de lado a lado con el cuerpo y la cabeza. a: ciclo."""
    T = f1 - f0; ready = f0 + max(5, round(T * .2))   # las manos sujetan los extremos del bulto, sin cruzarse sobre él
    mover(r, "brazo.L", f0, ready, *_apunta(r, "L", 5.9, 13.2, 5.3)); mover(r, "brazo.R", f0, ready, *_apunta(r, "R", -5.9, 13.2, 5.3))
    mover(r, "cuerpo", f0, ready, x=.03, z=0); mover(r, "cabeza", f0 + 2, ready + 3, x=.3, z=0)
    n, per = _ciclos(ready, f1, ciclo); sg = 1
    for j in range(2 * n):
        t = round(ready + (j + 1) * per / 2)
        k(r, "cuerpo", t, z=.06 * sg); k(r, "cabeza", t + 3, z=.08 * sg); sg = -sg

def cabizbajo(r, f0, f1, **a):
    """Toma aire, suspira y se desploma: cabeza y hombros caidos, brazos sueltos."""
    T = f1 - f0; t2 = f0 + max(8, round(T * .45)); t3 = f0 + max(11, round(T * .65))
    _t(r, "cuerpo", f0, [(f0 + 3, -.04), (t2, .15), (t3, .12)])
    _t(r, "cabeza", f0, [(f0 + 3, -.06), (t2 + 2, .52), (t3 + 4, .42)])
    for lado in "LR":
        s, b = _lado(lado); _t(r, b, f0, [(f0 + 3, -.1), (t2 + 3, .12, 0, -.03 if lado == "L" else .03), (t3 + 5, .1)])

def sienta(r, f0, f1, alto=7, **a):
    """Baja la cadera hasta `alto` (asiento) y dobla las piernas para que los pies sigan en el piso. a: alto."""
    T = f1 - f0; alto = min(alto, 10.4); d = (PIERNA - alto) / 16
    ang = math.acos(alto / PIERNA); am = math.acos(((PIERNA + alto) / 2) / PIERNA)
    t1 = f0 + round(T * .25); tm = f0 + round(T * .45); t2 = f0 + round(T * .72)
    _sbob(r, f0); _bob(r, t1, _valor(r, _LOC, 1, t1, 0.0)); _bob(r, tm, -d * .45); _bob(r, t2, -d - .008); _bob(r, f1, -d)
    for p in ("pierna.L", "pierna.R"): _t(r, p, f0, [(tm, -am), (t2, -ang), (f1, -ang)])
    _t(r, "cuerpo", f0, [(t1, .22), (t2, .02), (f1, 0)])
    for lado in "LR":
        s, b = _lado(lado); _t(r, b, f0, [(t1, -.4, None, None), (f1, -.55, .18 * s, 0)])
    _t(r, "cabeza", f0, [(t1, .1), (f1, 0)])

def levanta(r, f0, f1, **a):
    """Se inclina, se empuja con las manos en las rodillas y se pone de pie recto."""
    T = f1 - f0; t1 = f0 + round(T * .2); tm = f0 + round(T * .4); t2 = f0 + round(T * .65)
    h0 = PIERNA - _hundido(r, f0); am = math.acos(min(1.0, ((PIERNA + h0) / 2) / PIERNA))
    _sbob(r, f0); _bob(r, t1, _valor(r, _LOC, 1, t1, 0.0)); _bob(r, tm, _valor(r, _LOC, 1, f0, 0.0) * .5); _bob(r, t2, 0); _bob(r, f1, 0)
    for p in ("pierna.L", "pierna.R"): _t(r, p, f0, [(tm, -am), (t2, 0), (f1, 0)])
    _t(r, "cuerpo", f0, [(t1, .28), (t2, .12), (f1 - 2, -.03), (f1, 0)])
    for lado in "LR":
        s, b = _lado(lado); _t(r, b, f0, [(t1, -.3, .1 * s, None), (t2, -.2), (f1, 0, 0, -.06 if lado == "L" else .06)])
    _t(r, "cabeza", f0, [(t1, .1), (f1, 0)])

def pone(r, f0, f1, alto_mano=12.5, vuelve=True, **a):
    """Mano R baja hacia el frente, deja algo sobre la mesa, suelta y se retira."""
    T = f1 - f0; ag = _ang(r, f0, alto_mano)
    t1 = f0 + round(T * .25); t2 = f0 + round(T * .5); t3 = f0 + round(T * .64); t4 = f0 + round(T * .78)
    _t(r, "brazo.R", f0, [(t1, -1.0, -.12, 0), (t2, -ag, -.12), (t3, -ag + .02), (t4, -ag - .25),
                          (f1, 0 if vuelve else -ag - .25, 0 if vuelve else -.12, .06 if vuelve else None)])
    _t(r, "cuerpo", f0, [(t2, .15), (f1, 0 if vuelve else .08)]); _t(r, "cabeza", f0 + 2, [(t2, .25), (f1, 0 if vuelve else .18)])

_PROPIAS = {"sellar", "sube_escalera", "baja", "entrega", "sienta", "levanta", "pone"}
_VUELVE = {"sellar", "entrega", "pone"}

def _env(nombre, fn):
    def g(r, f0, f1, **a):
        cara = a.pop("cara", None); vuelve = a.pop("vuelve", nombre in _VUELVE)
        if cara: kexp(r, cara, f0)
        if nombre in _PROPIAS: return fn(r, f0, f1, vuelve=vuelve, **a)
        if vuelve:
            ret = min(10, max(5, round((f1 - f0) * .2))); fn(r, f0, f1 - ret, **a)
            _neutro(r, f1 - ret, f1, ["brazo.L", "brazo.R", "cabeza", "cuerpo"] + (["pierna.L", "pierna.R"] if nombre == "carga" else []))
        else: fn(r, f0, f1, **a)
    g.__name__ = nombre; g.__doc__ = fn.__doc__
    return g

ACCIONES = {n: _env(n, f) for n, f in dict(
    operar=operar, teclear=teclear, leer=leer, firmar=firmar, sellar=sellar, levanta_mano=levanta_mano, saludo=saludo,
    aplaude=aplaude, carga=carga, come=come, abanica=abanica, sube_escalera=sube_escalera, baja=baja, entrega=entrega,
    recibe=recibe, extiende_mano=extiende_mano, arrulla=arrulla, cabizbajo=cabizbajo, sienta=sienta, levanta=levanta,
    pone=pone).items()}

# ====================================================================== Alkemade (contrato: pipeline/CONTRATO_ALKEMADE.md)
# Cuerpo entero: se anima el hueso "raiz" (padre de todo el esqueleto). Su espacio en reposo es el del actor, asi que no pelea
# con kpos/caminar/girar (que mueven el objeto). Solo los desplazamientos grandes (voltereta_atras, clavado) mueven el objeto,
# con llave de sosten. Regla de direccion: antes del movimiento grande hay anticipacion en sentido contrario, el momento clave
# cae en `clave` (fraccion del tramo, ~0.35) y despues un pequeno rebote que se asienta.
_RR, _RL = 'pose.bones["raiz"].rotation_euler', 'pose.bones["raiz"].location'
GRUPO_RAIZ = ("brazo.L", "brazo.R", "pierna.L", "pierna.R", "cuerpo", "cabeza")

def _tf(f0, f1, u):
    return int(round(f0 + (f1 - f0) * u))

def _clave(f0, f1, clave, minimo=.1, maximo=.9):
    return _tf(f0, f1, max(minimo, min(maximo, clave)))

def _raiz_sostener(r, f):
    pb = r.pose.bones["raiz"]
    for i in range(3):
        pb.rotation_euler[i] = _valor(r, _RR, i, f, pb.rotation_euler[i]); pb.keyframe_insert("rotation_euler", index=i, frame=f)
        pb.location[i] = _valor(r, _RL, i, f, pb.location[i]); pb.keyframe_insert("location", index=i, frame=f)

def _raiz_rot(r, f):
    return [_valor(r, _RR, i, f, 0.0) for i in range(3)]

def _raiz(r, f, rot=(0, 0, 0), pivote=(0, 14, 0), destino=None):
    """Llave del cuerpo entero: rot en radianes (ejes de Blender, orden XYZ: x+ = de bruces, x- = de espaldas,
    z = gira sobre el eje vertical, y = de costado) alrededor de `pivote` (diseno, cuerpo en reposo), dejando ese punto
    en `destino` (diseno, espacio del actor; por defecto no se mueve). El hueso raiz esta en reposo sin giro."""
    R = Euler(rot, "XYZ").to_matrix()
    pb = r.pose.bones["raiz"]; pb.rotation_euler = tuple(rot); pb.location = V(*(destino or pivote)) - R @ V(*pivote)
    pb.keyframe_insert("rotation_euler", frame=f); pb.keyframe_insert("location", frame=f)

def _desplaza(r, f0, pts):
    """Mueve el objeto: pts = [(frame, dx, dy, dz)] = desplazamiento desde su posicion en f0 (diseno, ejes del actor)."""
    _sostener_obj(r, f0)
    base = Vector([_valor(r, "location", i, f0, r.location[i]) for i in range(3)])
    M = Matrix.Rotation(_valor(r, "rotation_euler", 2, f0, r.rotation_euler[2]), 3, "Z")
    for f, dx, dy, dz in pts:
        r.location = base + M @ V(dx, dy, dz); r.keyframe_insert("location", frame=f)

def _sostener_todo(r, f, huesos=GRUPO_RAIZ):
    for b in huesos: sostener(r, b, f)
    _sbob(r, f)

def _pose(r, f, d):
    """d = {hueso: (x, y, z)}: llaves directas (ya con sosten previo)."""
    for b, v in d.items(): k(r, b, f, *v)

def _por_lado(L, R):
    return {"brazo.L": L, "brazo.R": R}

# ---------------------------------------------------------------- caida, voltereta, acostado
def cae(r, f0, f1, giro=180, a_cabeza=False, aleteo=True, **a):
    """Caida libre: cuerpo horizontal boca abajo, brazos y piernas abiertos, girando lento sobre el eje vertical.
    a: giro (grados en total), a_cabeza (empieza de cabeza y se va aplanando), aleteo (brazos y piernas tiemblan con el viento)."""
    T = f1 - f0; t1 = f0 + max(3, min(8, round(T * .12)))
    _raiz_sostener(r, f0); _sostener_todo(r, f0)
    abre = {"brazo.L": (.25, 0, -1.75), "brazo.R": (.25, 0, 1.75), "pierna.L": (.3, 0, -.38), "pierna.R": (.3, 0, .38),
            "cuerpo": (-.12, 0, 0), "cabeza": (-.55, 0, 0)}
    _pose(r, t1, abre); _bob(r, t1, 0)
    z0 = _raiz_rot(r, f0)[2]; dz = math.radians(giro)
    x_ini, x_fin = (2.55, 1.66) if a_cabeza else (1.62, 1.6)
    n = max(2, T // 4)
    for j in range(n + 1):
        u = j / n; f = _tf(t1, f1, u)
        px = x_ini + (x_fin - x_ini) * min(1.0, u / .6) ** .8 if a_cabeza else x_fin
        if j == 0 and not a_cabeza: px = x_ini
        _raiz(r, f, (px, .1 * math.sin(u * 5.3), z0 + dz * u))
    if aleteo:
        sg = 1; f = t1 + 5
        while f < f1 - 3:
            for b, v in abre.items():
                if b in ("cuerpo", "cabeza"): continue
                s = 1 if b.endswith("L") else -1
                k(r, b, f, x=v[0] + .1 * sg, z=v[2] - .1 * sg * s)
            sg = -sg; f += 5
        _pose(r, f1, {b: v for b, v in abre.items() if b.startswith(("brazo", "pierna"))})

def voltereta_atras(r, f0, f1, salida=(0, -40, -30), clave=.3, **a):
    """Sentado, se inclina adelante (anticipacion), se avienta de espaldas en `clave` y sale girando hacia atras y abajo.
    a: salida=(dx, dy, dz) desplazamiento total en ejes del actor (z- = hacia su espalda), clave (0..1)."""
    T = f1 - f0; tk = _clave(f0, f1, clave, .15, .6); ta = max(f0 + 2, tk - max(3, round(T * .12)))
    hund = _hundido(r, f0); piv = (0, PIERNA - hund + 3.5, 0)
    _raiz_sostener(r, f0); _sostener_todo(r, f0)
    _pose(r, ta, {"cuerpo": (.2, 0, 0), "cabeza": (.18, 0, 0), "brazo.L": (-.3, 0, -.3), "brazo.R": (-.3, 0, .3)})   # se encoge adelante
    _raiz_sostener(r, tk - 1)
    _pose(r, tk + 2, {"cuerpo": (-.25, 0, 0), "cabeza": (-.4, 0, 0)})
    for l, sx in (("L", 1), ("R", -1)):                                                   # los brazos se abren hacia afuera, nunca se juntan
        k(r, f"brazo.{l}", tk + 2, *_apunta(r, l, sx * 10, 20, 8)); k(r, f"brazo.{l}", tk + 8, *_apunta(r, l, sx * 14, 26, 2))
    fin = -(math.pi + .9); n = max(3, (f1 - tk) // 3); pts = []
    for j in range(1, n + 1):
        u = j / n; f = _tf(tk, f1, u); s = u ** 1.25
        _raiz(r, f, (fin * s, 0, 0), piv)
        pts.append((f, salida[0] * u, salida[1] * u * u, salida[2] * (1 - (1 - u) ** 2)))
    _desplaza(r, tk, pts)
    for l, sx in (("L", 1), ("R", -1)): k(r, f"brazo.{l}", f1, *_apunta(r, l, sx * 13, 24, -3))
    k(r, "cabeza", f1, x=-.3)

def _pose_acostado(r, f, alto, mira=0.0):
    _raiz(r, f, (-math.pi / 2, 0, 0), (0, 14, 0), (0, alto + 1.75, 0)); _bob(r, f, 0)
    _pose(r, f, {"brazo.L": (0, 0, -.06), "brazo.R": (0, 0, .06), "pierna.L": (0, 0, -.03), "pierna.R": (0, 0, .03),
                 "cuerpo": (0, 0, 0), "cabeza": (.22, mira, 0)})

def acostado(r, f0, f1, alto=0, mira=0.0, transicion=0, **a):
    """Queda acostado boca arriba, con el centro del cuerpo sobre su punto y la cabeza hacia su -Z local.
    a: alto (altura de la superficie: 0 suelo, ~9 cama), mira (giro de la cabeza, rad), transicion (frames para acostarse; 0 = ya esta)."""
    r["alto_suelo"] = alto
    if transicion <= 0:
        fh = max(1, f0 - 1); _raiz_sostener(r, fh); _sostener_todo(r, fh); _pose_acostado(r, f0, alto)
    else:
        t2 = min(f1, f0 + transicion); tm = _tf(f0, t2, .45)
        _raiz_sostener(r, f0); _sostener_todo(r, f0)
        _raiz(r, tm, (-.7, 0, 0), (0, 8, 0), (0, max(6, alto + 5), 4)); k(r, "cabeza", tm, x=.35)
        _pose_acostado(r, t2, alto); _raiz(r, t2 + 2 if t2 + 2 <= f1 else t2, (-math.pi / 2, 0, 0), (0, 14, 0), (0, alto + 1.75, 0))
    if mira:
        tg = max(f0 + transicion + 2, _tf(f0, f1, .4)); _t(r, "cabeza", tg, [(tg + 8, .22, mira)])

def despierta(r, f0, f1, alto=None, clave=.35, **a):
    """Acostado con los ojos cerrados; en `clave` abre los ojos (mira arriba) y despues se incorpora a medias:
    sentado en el suelo, piernas al frente y manos atras. a: alto (si no, el de `acostado`), clave (0..1)."""
    alto = r.get("alto_suelo", 0) if alto is None else alto
    T = f1 - f0; tk = _clave(f0, f1, clave, .1, .6)
    if _raiz_rot(r, f0)[0] > -1.2:   # no estaba acostado: lo acuesta ya
        fh = max(1, f0 - 1); _raiz_sostener(r, fh); _sostener_todo(r, fh); _pose_acostado(r, f0, alto)
    _raiz_sostener(r, f0); _sostener_todo(r, f0)
    kexp(r, "dormido", f0); kexp(r, "parpadeo", tk - 3); kexp(r, "dormido", tk - 2); kexp(r, "neutral", tk)
    kexp(r, "parpadeo", tk + 5); kexp(r, "neutral", tk + 7)
    ts = tk + max(6, round(T * .14)); te = f1 - max(3, round(T * .08))
    tm = _tf(ts, te, .5); hip = (0, alto + 1.75, 3.5); piv = (0, PIERNA, 0)
    k(r, "cabeza", ts - 4, x=.5)                                                          # anticipacion: levanta la cabeza primero
    for b, s in (("brazo.L", 1), ("brazo.R", -1)): k(r, b, ts - 2, x=.35, z=-.1 * s)        # y apoya los codos
    _raiz(r, ts, (-math.pi / 2, 0, 0), piv, hip)
    _raiz(r, tm, (-1.0, 0, 0), piv, hip); _pose(r, tm, {"pierna.L": (-(math.pi / 2 - 1.0), 0, -.05), "pierna.R": (-(math.pi / 2 - 1.0), 0, .05)})
    for b, s in (("brazo.L", 1), ("brazo.R", -1)): k(r, b, tm, x=.75, z=-.12 * s)
    _raiz(r, te, (-.48, 0, 0), piv, hip); _pose(r, te, {"pierna.L": (-(math.pi / 2 - .48), 0, -.05), "pierna.R": (-(math.pi / 2 - .48), 0, .05)})  # se pasa un poco
    _raiz(r, f1, (-.6, 0, 0), piv, hip); _pose(r, f1, {"pierna.L": (-(math.pi / 2 - .6), 0, -.05), "pierna.R": (-(math.pi / 2 - .6), 0, .05)})
    for b, s in (("brazo.L", 1), ("brazo.R", -1)): k(r, b, f1, x=.9, z=-.15 * s)
    k(r, "pierna.L", ts, x=0); k(r, "pierna.R", ts, x=0); k(r, "cabeza", tm, x=.45); k(r, "cabeza", f1, x=.42); k(r, "cuerpo", f1, x=0)

def de_pie(r, f0, f1, **a):
    """Vuelve a estar de pie y derecho (deshace acostado, despierta, cae, cargado...)."""
    _raiz_sostener(r, f0); _sostener_todo(r, f0)
    tm = _tf(f0, f1, .6); _raiz(r, tm, (0, 0, 0), (0, 0, 0), (0, 1.0, 0)); _raiz(r, f1, (0, 0, 0))
    _neutro(r, tm, f1, ["pierna.L", "pierna.R", "brazo.L", "brazo.R", "cuerpo", "cabeza"]); _bob(r, f1, 0)

# ---------------------------------------------------------------- manos a la boca, disparar
def fuma(r, f0, f1, ciclo=44, clave=.3, **a):
    """Mano R lleva el cigarro a la boca (anticipacion: baja un poco antes), chupa, lo baja y exhala (cara habla_1); repite.
    El primer jalon cae en `clave`. Termina con el cigarro abajo y cara feliz. a: ciclo, clave."""
    T = f1 - f0; tk = _clave(f0, f1, clave, .12, .7)
    boca, abajo, dip = _apunta(r, "R", -4.0, 23.0, 10.0), _apunta(r, "R", -6.3, 14.8, 6.2), _apunta(r, "R", -6.4, 13.2, 5.2)
    _t(r, "brazo.R", f0, [(max(f0 + 2, tk - 12), *abajo), (tk - 7, *dip)])
    mover(r, "brazo.L", f0, f0 + 8, x=-.15, y=0, z=-.06); sostener(r, "cabeza", f0, (0, 1, 2)); sostener(r, "cuerpo", f0, (0,))
    t = tk
    while t + 18 <= f1:
        k(r, "brazo.R", t, *boca); k(r, "cabeza", t, x=.06); k(r, "cuerpo", t, x=.02); kexp(r, "parpadeo", t + 1)
        k(r, "brazo.R", t + 6, *boca); kexp(r, "neutral", t + 7)
        k(r, "brazo.R", t + 12, *abajo); k(r, "cabeza", t + 12, x=-.14); k(r, "cuerpo", t + 12, x=-.03); kexp(r, "habla_1", t + 12)
        k(r, "cabeza", t + 18, x=-.04); kexp(r, "feliz", t + 18)
        nxt = t + ciclo
        if nxt + 18 > f1: break
        k(r, "brazo.R", nxt - 6, *dip); t = nxt
    k(r, "brazo.R", f1, *abajo); kexp(r, "feliz", f1)

def silba(r, f0, f1, ciclo=16, clave=.3, **a):
    """Silbato en la mano R a la boca. Antes del primer soplido inhala (se echa atras, cabeza arriba); en `clave` sopla
    (cara de mejillas: sorpresa) y repite pitazos. Al final baja la mano al pecho. a: ciclo, clave."""
    T = f1 - f0; tk = _clave(f0, f1, clave, .15, .7)
    boca, pecho = _apunta(r, "R", -3.6, 22.8, 10.0), _apunta(r, "R", -6.0, 16.5, 6.8)
    _t(r, "brazo.R", f0, [(max(f0 + 3, tk - 9), *boca)])
    mover(r, "brazo.L", f0, f0 + 6, x=-.12, y=0, z=-.06)
    _t(r, "cuerpo", f0, [(tk - 4, -.07), (tk, .07), (tk + 3, .04)]); _t(r, "cabeza", f0, [(tk - 4, -.16), (tk, .1), (tk + 3, .06)])
    t = tk; fin = f1 - max(6, round(T * .1))
    while t + ciclo <= fin + 2:
        kexp(r, "sorpresa", t); kexp(r, "neutral", t + round(ciclo * .6))
        k(r, "cuerpo", t + 1, x=.08); k(r, "cabeza", t + 1, x=.12); k(r, "brazo.R", t + 1, *boca)
        k(r, "cuerpo", t + round(ciclo * .6), x=-.04); k(r, "cabeza", t + round(ciclo * .6), x=-.1)   # toma aire
        t += ciclo
    k(r, "brazo.R", fin, *boca); k(r, "brazo.R", f1, *pecho); k(r, "cuerpo", f1, x=0); k(r, "cabeza", f1, x=.02); kexp(r, "neutral", fin)

def dispara(r, f0, f1, clave=.3, rafaga=12, pausa=8, alto=7, **a):
    """Sentado, las dos manos en las manijas al frente. Anticipacion: se afianza (se inclina hacia las manijas); en `clave`
    empiezan las rafagas: sacudidas de retroceso cada 2 frames. Si no estaba sentado, se sienta (`alto`). a: clave, rafaga, pausa."""
    T = f1 - f0
    if _hundido(r, f0) < 1: ACCIONES["sienta"](r, f0, f0 + max(6, round(T * .18)), alto=alto)
    tk = _clave(f0, f1, clave, .2, .7); tg = max(f0 + 3, tk - max(4, round(T * .12)))
    agarra = {l: _apunta(r, l, sx * 2.9, 16.4, 8.8) for l, sx in (("L", 1), ("R", -1))}
    atras = {l: _apunta(r, l, sx * 2.9, 16.9, 7.7) for l, sx in (("L", 1), ("R", -1))}
    for l in "LR": _t(r, f"brazo.{l}", f0, [(tg, *agarra[l])])
    _t(r, "cuerpo", f0, [(tg, .1), (tk - 1, .17)]); _t(r, "cabeza", f0, [(tg, .16), (tk - 1, .22)])
    t = tk; sg = 1
    while t + 4 <= f1 - 3:
        fin_r = min(t + rafaga, f1 - 4)
        while t + 2 <= fin_r:
            for l in "LR": k(r, f"brazo.{l}", t, *(atras[l] if sg > 0 else agarra[l]))
            k(r, "cuerpo", t, x=.08 if sg > 0 else .16, z=.02 * sg); k(r, "cabeza", t, x=.12 if sg > 0 else .2, y=.03 * sg)
            sg = -sg; t += 2
        for l in "LR": k(r, f"brazo.{l}", t, *agarra[l])
        k(r, "cuerpo", t, x=.15, z=0); k(r, "cabeza", t, x=.2, y=0); sg = 1; t += pausa
    for l in "LR": k(r, f"brazo.{l}", f1, *agarra[l])
    k(r, "cuerpo", f1, x=.14, z=0); k(r, "cabeza", f1, x=.2, y=0)

# ---------------------------------------------------------------- lo cargan, descarga, clavado
def cargado(r, f0, f1, entre=None, alto=3.0, clave=.3, ciclo=16, **a):
    """Lo llevan entre dos: brazos sobre los hombros de los cargadores, cuerpo inclinado, pies en el aire y vaiven.
    Anticipacion: se hunde un poco antes de que lo levanten en `clave`. a: entre=(actorA, actorB) (abre los brazos a su
    distancia), alto (cuanto se despega del suelo), ciclo (vaiven)."""
    T = f1 - f0; tk = _clave(f0, f1, clave, .15, .6); ta = max(f0 + 2, tk - max(3, round(T * .12)))
    d = 9.5
    if entre:
        obs = [bpy.data.objects.get(n if n.endswith("_rig") else f"{n}_rig") or bpy.data.objects.get(n) for n in entre]
        if all(obs):
            pa, pb = [Vector([_valor(o, "location", i, f0, o.location[i]) for i in range(3)]) for o in obs]
            d = max(7.5, min(14.0, (pa - pb).length / 2 / S))
    piv = (0, 21, 0)
    _raiz_sostener(r, f0); _sostener_todo(r, f0)
    _raiz(r, ta, (.05, 0, 0), piv, (0, 21 - .8, 0))                                      # se deja caer un poco
    hombros = {l: _apunta(r, l, sx * (d + 1.5), 18.0, -6.0) for l, sx in (("L", 1), ("R", -1))}   # por detras del cuello de cada cargador
    for l in "LR": _t(r, f"brazo.{l}", f0, [(ta, *hombros[l])])
    _pose(r, ta, {"cabeza": (.4, 0, 0), "cuerpo": (0, 0, 0)}); _bob(r, ta, 0)
    _raiz(r, tk, (.2, 0, 0), piv, (0, 21 + alto + .7, 0)); _raiz(r, tk + 5, (.18, 0, 0), piv, (0, 21 + alto, 0))
    _pose(r, tk + 2, {"pierna.L": (.35, 0, -.04), "pierna.R": (-.12, 0, .04), "cabeza": (.3, 0, 0)})
    n, per = _ciclos(tk + 5, f1, ciclo); sg = 1
    for j in range(2 * n):
        t = round(tk + 5 + (j + 1) * per / 2)
        _raiz(r, t, (.18, .04 * sg, 0), piv, (0, 21 + alto + .5 * sg, 0))
        k(r, "pierna.L", t, x=.35 + .12 * sg); k(r, "pierna.R", t, x=-.12 - .12 * sg); k(r, "cabeza", t + 2, x=.3 + .05 * sg); sg = -sg

def descarga(r, f0, f1, clave=.3, **a):
    """Descarga electrica: se congela 3 frames antes de `clave`, salta a una pose rigida de brazos abiertos y tiembla;
    al final queda aturdido con los brazos a medio bajar. a: clave."""
    T = f1 - f0; tk = _clave(f0, f1, clave, .1, .7)
    _raiz_sostener(r, f0); _sostener_todo(r, f0); _sostener_todo(r, tk - 3)
    rig_ = {"brazo.L": (-.15, 0, -1.25), "brazo.R": (-.15, 0, 1.25), "pierna.L": (0, 0, -.12), "pierna.R": (0, 0, .12),
            "cuerpo": (-.08, 0, 0), "cabeza": (-.15, 0, 0)}
    _pose(r, tk, rig_); kexp(r, "asustado", tk)
    fin = f1 - max(6, round(T * .15)); t = tk + 1; sg = 1
    while t < fin:
        for b, (x, y, z) in rig_.items():
            if b.startswith("brazo"): k(r, b, t, x=x + .07 * sg, z=z + (.1 if b.endswith("L") else -.1) * sg)
            elif b == "cuerpo": k(r, b, t, z=.05 * sg)
            elif b == "cabeza": k(r, b, t, x=x + .05 * sg, y=.1 * sg)
        _raiz(r, t, (0, 0, 0), (0, 0, 0), (0, .35 if sg > 0 else 0, 0))
        if (t - tk) % 3 == 0: kexp(r, "sorpresa" if sg > 0 else "asustado", t)
        sg = -sg; t += 1
    _raiz(r, fin, (0, 0, 0)); _pose(r, fin, rig_)
    _pose(r, f1, {"brazo.L": (-.08, 0, -.55), "brazo.R": (-.08, 0, .55), "cabeza": (.15, 0, .05), "cuerpo": (.04, 0, 0),
                  "pierna.L": (0, 0, -.06), "pierna.R": (0, 0, .06)}); kexp(r, "sorpresa", f1 - 2)

def clavado(r, f0, f1, clave=.35, **kw):
    """Se agacha y echa los brazos atras (anticipacion); en `clave` salta de cabeza hacia adelante y abajo con los brazos
    sobre la cabeza y termina de cabeza (pies arriba). a=(dx, dy, dz): desplazamiento del actor en sus ejes; al final la
    coronilla queda en (posicion + a). Ej.: barril de alto 15 a 20 al frente -> a=(0, 4, 20)."""
    dx, dy, dz = kw.get("a", (0, 0, 24))
    T = f1 - f0; tk = _clave(f0, f1, clave, .2, .6); ta = max(f0 + 2, tk - max(4, round(T * .15)))
    _raiz_sostener(r, f0); _sostener_todo(r, f0)
    _pose(r, ta, {"cuerpo": (.45, 0, 0), "cabeza": (.25, 0, 0), "brazo.L": (.9, 0, -.1), "brazo.R": (.9, 0, .1),
                  "pierna.L": (-.45, 0, 0), "pierna.R": (-.45, 0, 0)})
    _raiz(r, ta, (.12, 0, 0), (0, 0, 0), (0, -.9, 0)); _raiz(r, tk - 1, (.15, 0, 0), (0, 0, 0), (0, -.9, 0))   # se agacha
    arriba = {l: _apunta(r, l, sx * 6.4, 30.5, 3.4) for l, sx in (("L", 1), ("R", -1))}
    for l in "LR": k(r, f"brazo.{l}", tk + 2, *arriba[l])
    _pose(r, tk + 2, {"cuerpo": (.1, 0, 0), "cabeza": (-.12, 0, 0), "pierna.L": (.12, 0, -.03), "pierna.R": (.12, 0, .03)})
    k(r, "cabeza", tk + 8, x=.15)
    tf = f1 - max(3, round(T * .06)); n = max(3, (tf - tk) // 2); pts = []
    h = 6 + .25 * math.hypot(dx, dz)
    for j in range(1, n + 1):
        u = j / n; f = _tf(tk, tf, u)
        _raiz(r, f, (.15 + (math.pi + .12 - .15) * u ** 1.1, 0, 0))
        pts.append((f, dx * u, dy * u + h * 4 * u * (1 - u), dz * u))
    _desplaza(r, tk, pts); _raiz(r, f1, (math.pi, 0, 0))
    for l in "LR": k(r, f"brazo.{l}", f1, *arriba[l])

# ---------------------------------------------------------------- gestos
def golpea_manga(r, f0, f1, lado="L", ciclo=8, clave=.3, **a):
    """La manga de `lado` se quema: levanta ese brazo al frente y la otra mano lo golpea repetido (anticipacion: la mano
    sube antes del primer golpe, que cae en `clave`). a: lado ("L"|"R"), ciclo, clave."""
    T = f1 - f0; tk = _clave(f0, f1, clave, .15, .7); sx = 1 if lado == "L" else -1; otro = "R" if lado == "L" else "L"
    quema, quema2, alza, pega = _manos_golpe(r, lado)
    for b in (f"brazo.{lado}", f"brazo.{otro}"): sostener(r, b, f0)
    _por_fuera(r, lado, max(f0 + 2, tk - 12)); k(r, f"brazo.{lado}", max(f0 + 4, tk - 7), *quema)
    k(r, f"brazo.{otro}", max(f0 + 4, tk - 5), *alza); k(r, f"brazo.{otro}", tk, *pega)
    _t(r, "cabeza", f0, [(max(f0 + 3, tk - 6), .12, .22 * sx)]); _t(r, "cuerpo", f0, [(tk, .06, None, .04 * sx)])
    n, per = _ciclos(tk, f1 - 3, ciclo)
    for j in range(n):
        t = tk + j * per
        k(r, f"brazo.{otro}", round(t + per * .5), *alza); k(r, f"brazo.{otro}", round(t + per), *pega)
        k(r, f"brazo.{lado}", round(t + per * .5), *quema2); k(r, f"brazo.{lado}", round(t + per), *quema)   # sacude el brazo
    k(r, f"brazo.{otro}", f1, *pega); k(r, f"brazo.{lado}", f1, *quema)

def _manos_golpe(r, lado):
    """Brazo `lado` al frente (la manga) y la otra mano que le pega en la muneca, con la geometria del aplauso:
    las dos manos se juntan al frente del pecho, sin cruzar el brazo frente al cuello."""
    sx = 1 if lado == "L" else -1; otro = "R" if lado == "L" else "L"; al = 15.9
    return (_apunta(r, lado, sx * 2.8, al - 1.4, 8.0), _apunta(r, lado, sx * 3.8, al - 2.4, 7.4),
            _apunta(r, otro, -sx * 5.8, al + 2.2, 8.0), _apunta(r, otro, -sx * 1.1, al + .2, 8.6))

def _por_fuera(r, lado, f):
    """Llave intermedia con la mano al frente y por fuera: de ahi el brazo puede ir al centro sin barrer el torso."""
    sx = 1 if lado == "L" else -1; k(r, f"brazo.{lado}", f, *_apunta(r, lado, sx * 7.0, 15.0, 7.0))

def revisa(r, f0, f1, clave=.15, **a):
    """Se revisa: mira y toca un brazo, luego el otro, y al final se palpa los muslos inclinado (sirve de pie o sentado).
    a: clave (cuando empieza a revisar)."""
    T = f1 - f0; tk = _clave(f0, f1, clave, .05, .4); seg = (f1 - tk) / 3
    sostener(r, "cabeza", f0); sostener(r, "cuerpo", f0, (0,))
    for b in ("brazo.L", "brazo.R"): sostener(r, b, f0)
    k(r, "cabeza", max(f0 + 2, tk - 3), x=.1)                                              # anticipacion: baja la vista
    for i, lado in enumerate("LR"):
        sx = 1 if lado == "L" else -1; otro = "R" if lado == "L" else "L"; t0 = tk + i * seg
        ext, _q2, lejos, toca = _manos_golpe(r, lado)
        if i == 0: _por_fuera(r, lado, round(t0 + seg * .05)); _por_fuera(r, otro, round(t0 + seg * .08))
        k(r, f"brazo.{lado}", round(t0 + seg * .2), *ext); k(r, f"brazo.{otro}", round(t0 + seg * .2), *lejos)
        k(r, "cabeza", round(t0 + seg * .25), x=.04, y=.05 * sx, z=-.2 * sx)   # ladea la cabeza hacia el brazo (girarla la mete en el brazo que palpa)
        for q, u in enumerate((.42, .58, .74)):
            k(r, f"brazo.{otro}", round(t0 + seg * u), *(toca if q % 2 == 0 else lejos))
        k(r, f"brazo.{otro}", round(t0 + seg * .9), *lejos)
    t0 = tk + 2 * seg
    muslo = {l: _apunta(r, l, sx * 4.0, 12.6, 5.2) for l, sx in (("L", 1), ("R", -1))}
    arriba = {l: _apunta(r, l, sx * 4.4, 14.2, 5.6) for l, sx in (("L", 1), ("R", -1))}
    for l in "LR": k(r, f"brazo.{l}", round(t0 + seg * .25), *muslo[l])
    k(r, "cuerpo", round(t0 + seg * .25), x=.22); k(r, "cabeza", round(t0 + seg * .25), x=.48, y=0)
    for q, u in enumerate((.45, .6, .75, .9)):
        for l in "LR": k(r, f"brazo.{l}", round(t0 + seg * u), *(arriba[l] if q % 2 == 0 else muslo[l]))
    for l in "LR": k(r, f"brazo.{l}", f1, *muslo[l])
    k(r, "cuerpo", f1, x=.18); k(r, "cabeza", f1, x=.42)

def niega(r, f0, f1, veces=3, clave=.25, **a):
    """Niega con la cabeza: pequena anticipacion (gira un poco al lado contrario), sacudidas que empiezan en `clave`
    y se apagan, y se asienta al centro. a: veces, clave."""
    T = f1 - f0; tk = _clave(f0, f1, clave, .1, .6); fin = f1 - max(3, round(T * .12))
    per = max(4, (fin - tk) / (2 * veces))
    _t(r, "cabeza", f0, [(tk - 2, .06, -.08)])
    sostener(r, "cuerpo", f0, (2,))
    for j in range(2 * veces):
        amp = .38 * (1 - .45 * j / (2 * veces)); s = 1 if j % 2 == 0 else -1
        k(r, "cabeza", round(tk + j * per + per / 2), y=amp * s); k(r, "cuerpo", round(tk + j * per + per / 2), z=.025 * s)
    k(r, "cabeza", fin, x=.05, y=-.05); k(r, "cabeza", f1, x=.04, y=0); k(r, "cuerpo", f1, z=0)

def rie(r, f0, f1, ciclo=6, clave=.2, **a):
    """Rie con los hombros (cara risa): se acomoda (anticipacion), en `clave` echa la cabeza atras y los hombros suben
    y bajan repetido; se calma y queda sonriendo. a: ciclo, clave."""
    T = f1 - f0; tk = _clave(f0, f1, clave, .08, .5); fin = f1 - max(5, round(T * .15))
    for b in ("brazo.L", "brazo.R"): sostener(r, b, f0, (0, 2))
    _t(r, "cabeza", f0, [(tk - 2, .1)]); _t(r, "cuerpo", f0, [(tk - 2, .05)])
    kexp(r, "risa", tk); k(r, "cabeza", tk + 2, x=-.24); k(r, "cuerpo", tk + 2, x=-.06)
    t = tk + 2; sg = 1
    while t + ciclo / 2 < fin:
        t += ciclo / 2; ti = round(t)
        k(r, "brazo.L", ti, x=-.05, z=-.06 - (.16 if sg > 0 else 0)); k(r, "brazo.R", ti, x=-.05, z=.06 + (.16 if sg > 0 else 0))
        k(r, "cuerpo", ti, x=-.06 + .05 * sg); k(r, "cabeza", ti, x=-.2 + .07 * sg); sg = -sg
    _pose(r, fin, {"brazo.L": (0, 0, -.06), "brazo.R": (0, 0, .06), "cuerpo": (.02, 0, 0), "cabeza": (.06, 0, 0)})
    k(r, "cabeza", f1, x=0); k(r, "cuerpo", f1, x=0); kexp(r, "feliz", fin)

_NUEVAS_ALK = dict(cae=cae, voltereta_atras=voltereta_atras, acostado=acostado, despierta=despierta, fuma=fuma, silba=silba,
                   dispara=dispara, cargado=cargado, descarga=descarga, clavado=clavado, golpea_manga=golpea_manga,
                   revisa=revisa, niega=niega, rie=rie, de_pie=de_pie)
_PROPIAS.update({"cae", "voltereta_atras", "acostado", "despierta", "cargado", "clavado", "de_pie", "descarga"})
ACCIONES.update({n: _env(n, f) for n, f in _NUEVAS_ALK.items()})