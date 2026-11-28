"""Funciones de animación de NEXO con las reglas de canales/historia/BIBLIA.md (§8, antes BIBLIA_ANIMACION.md).

Se importa dentro de Blender (con NEXO.blend abierto):
    import sys; sys.path.append(r"D:\\CanalNoticias\\blender\\scripts"); import nexo_anim as na

Convenciones medidas en el rig:
  cabeza.x  +  = mira hacia abajo        cabeza.y  = gira (izq/der)       cabeza.z = ladea
  cuerpo.x  +  = se inclina hacia adelante
  brazo.L.z -  = levanta hacia afuera    brazo.R.z + = levanta hacia afuera
  brazo.*.x -  = levanta hacia adelante
  raiz loc.z   = salto (metros)
"""
import bpy, json, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
EX = {v: int(k) for k, v in json.load(open(os.path.join(HERE, "..", "texturas", "visor_estados.json"))).items()}
TRAJES = {"sin": 0, "traje": 1, "impermeable": 2, "chef": 3, "laboratorio": 4, "deportes": 5, "detective": 6, "astronauta": 7}

rig = bpy.data.objects["NEXO_rig"]
pb = rig.pose.bones

def _key_prop(name, value, f):
    rig[name] = value; rig.keyframe_insert(f'["{name}"]', frame=f)

def expresion(f, nombre):
    """Cambio de cara en 1 frame (constante)."""
    _key_prop("expresion", EX[nombre] if isinstance(nombre, str) else int(nombre), f)

def traje(f, nombre):
    _key_prop("traje", TRAJES[nombre] if isinstance(nombre, str) else int(nombre), f)

def antena(f, valor):
    _key_prop("antena", float(valor), f)

def rot(f, bone, x=None, y=None, z=None):
    r = pb[bone].rotation_euler
    for i, v in enumerate((x, y, z)):
        if v is not None:
            r[i] = v; pb[bone].keyframe_insert("rotation_euler", index=i, frame=f)

def salto(f, alto):
    pb["raiz"].location[1] = 0
    # raiz apunta hacia -Y en el diseño; su eje local Y es horizontal, así que el salto va en Z del objeto
    rig.location.z = alto; rig.keyframe_insert("location", index=2, frame=f)

def parpadeo(f, vuelve="neutral"):
    """2 frames, como en la referencia."""
    expresion(f, "parpadeo"); expresion(f + 2, vuelve)

def hablar(f0, f1, seed=1):
    """Boca cada 2-4 frames con 4 formas; termina en neutral."""
    rng = random.Random(seed); f = f0; last = None
    while f < f1:
        m = rng.choice([x for x in ("habla_0", "habla_1", "habla_2", "habla_3", "habla_2", "habla_1") if x != last])
        expresion(f, m); last = m; f += rng.choice((2, 3, 3, 4))
    expresion(f1, "neutral")

def toma(f, nueva, cabeza_final=-.18, brazos=None):
    """Anticipación de 3 frames (cabeza baja), cambio de cara en 1 frame y tirón hacia atrás.
    brazos: ángulo de levantamiento lateral en radianes (None = sin cambio)."""
    rot(f, "cabeza", x=0.0)
    rot(f + 3, "cabeza", x=.12)
    expresion(f + 3, nueva)
    rot(f + 6, "cabeza", x=cabeza_final - .06)
    rot(f + 9, "cabeza", x=cabeza_final)
    if brazos is not None:
        rot(f + 3, "brazo.L", z=-.08); rot(f + 3, "brazo.R", z=.08)
        rot(f + 6, "brazo.L", z=-brazos); rot(f + 6, "brazo.R", z=brazos)

def mirada(f, lado, giro=.18):
    """Los ojos saltan primero y la cabeza los sigue 4 frames después."""
    expresion(f, {"izq": "mira_izq", "der": "mira_der", "centro": "neutral"}[lado])
    rot(f, "cabeza", y=0 if lado != "centro" else None)
    rot(f + 4, "cabeza", y={"izq": giro, "der": -giro, "centro": 0}[lado])

def constante():
    """Las propiedades de control (expresión, traje, antena) nunca se interpolan."""
    ad = rig.animation_data
    if not ad or not ad.action: return
    fcs = []
    act = ad.action
    if hasattr(act, "fcurves"):
        fcs = list(act.fcurves)
    else:  # acciones por capas (Blender 4.4+)
        for layer in act.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    fcs += list(cb.fcurves)
    for fc in fcs:
        if fc.data_path.startswith('["'):
            for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"
