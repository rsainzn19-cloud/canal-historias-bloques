"""Presentador showman con cabeza de tele retro (CRT). Personaje original, por fichas de configuración.
Uso: set PRESENTADOR_VARIANTE=<n> y  blender --background --factory-startup --python construir_presentador.py
Para crear una variante nueva, agrega una ficha en FICHAS.
"""
import os, sys, math
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import voxel_lib as vx
from voxel_lib import mat, front_mat, glow

BASE = dict(W=15, H=12, caja="#8a5a35", frente=None, brillo=False, layout="panel", marco="#2b2622",
            antena="conejo", metal="#c8ccd4", perilla="#d9a441", traje="#1f8a8a", solapa="#16696a",
            camisa="#f3ead8", corbata="#ffd23f", pantalon="#23324a", guante="#f6f4ee", zapato="#2a1f18",
            extras=(), hue=None, nombre="")
FICHAS = {
    "1": dict(nombre="Madera retro", frente="#efe3c8"),
    "2": dict(nombre="Showman rojo", caja="#e0592a", brillo=True, layout="centro", marco="#f3ead8", metal="#e8c25a",
              perilla="#2a2a2e", traje="#26305e", solapa="#e8c25a", corbata="#d8343f", pantalon="#1b2244", extras=("letrero",)),
    "3": dict(nombre="Portátil menta", caja="#7fd3c0", antena="tele", perilla="#3a4150", traje="#ff7a1a", solapa="#f3ead8",
              corbata="#f3ead8", pantalon="#3a4150", extras=("asa",)),
    "4": dict(nombre="Rojo con perillas", caja="#e0592a", brillo=True, metal="#e8c25a", perilla="#e8c25a",
              traje="#26305e", solapa="#e8c25a", corbata="#ffd23f", pantalon="#1b2244", extras=("panel_crema",)),
    "5": dict(nombre="Sombrero de copa", caja="#8a5a35", frente="#efe3c8", traje="#b8282f", solapa="#1a1a1e", camisa="#f6f4ee",
              corbata="#1a1a1e", pantalon="#1a1a1e", extras=("sombrero",)),
    "6": dict(nombre="Terminal fósforo", caja="#2f3136", brillo=True, frente="#3a3d44", marco="#15161a", metal="#8a8f99",
              perilla="#7cff9b", traje="#5a5f6a", solapa="#3a3d44", corbata="#4fd16f", pantalon="#2a2c31", hue=.34),
    "7": dict(nombre="Pastel kawaii", caja="#f39bb6", frente="#fbe3ea", layout="centro", marco="#fbe3ea", metal="#ffd23f",
              perilla="#8e7cc3", traje="#8e7cc3", solapa="#b9a8e8", corbata="#ffd23f", pantalon="#5b4b8a", extras=("estrella", "blandito")),
    "8": dict(nombre="Pantalla gigante", W=18, H=13, caja="#f2c230", brillo=True, layout="centro", marco="#1a1a1e", metal="#1a1a1e",
              perilla="#1a1a1e", traje="#1a1a1e", solapa="#f2c230", corbata="#f2c230", pantalon="#1a1a1e", extras=("letrero",)),
    "9": dict(nombre="Caricatura de los 30", caja="#f4f1ea", frente="#f4f1ea", marco="#1a1a1e", metal="#1a1a1e", perilla="#1a1a1e",
              traje="#1a1a1e", solapa="#f4f1ea", camisa="#f4f1ea", corbata="#d8343f", pantalon="#1a1a1e", hue=(.5, 0.0), extras=("bn",)),
}
VAR = os.environ.get("PRESENTADOR_VARIANTE", "1")
F = dict(BASE, **FICHAS[VAR])
F["frente"] = F["frente"] or F["caja"]
W, H = F["W"], F["H"]

vx.escena_limpia("PRESENTADOR")
C = vx.coll("PRESENTADOR")
rig = vx.Rig("TV_rig", [
    ("raiz", (0, 0, 0), (0, 0, -6), None),
    ("cuerpo", (0, 6, 0), (0, 13.5, 0), "raiz"),
    ("cabeza", (0, 13.5, 0), (0, 13.5 + H, 0), "cuerpo"),
    ("brazo.L", (5.6, 13, 0), (5.6, 5, 0), "cuerpo"),
    ("brazo.R", (-5.6, 13, 0), (-5.6, 5, 0), "cuerpo"),
    ("pierna.L", (2.2, 6, 0), (2.2, .2, 0), "cuerpo"),
    ("pierna.R", (-2.2, 6, 0), (-2.2, .2, 0), "cuerpo"),
], C)
rig.prop("expresion", 0, 0, 31, "Estado de la pantalla (ver texturas/visor_estados.png)")
rig.prop("antena", 2.0, 0.0, 10.0, "Brillo de la luz ON AIR")
tally = glow("glow_onair", "#ff3b3b", 2.0)
rig.drive(vx.sock(tally.node_tree.nodes["Principled BSDF"], "Emission Strength"), "default_value", "a", {"a": "antena"})

# ---------------------------------------------------------------- cuerpo
for side, sx in (("L", 1), ("R", -1)):
    rig.part(f"pierna.{side}", f"pierna.{side}", 3, 6, 3, sx * 2.2, 3, 0, mat(F["pantalon"]))
    rig.part(f"pierna.{side}", f"zapato.{side}", 3.6, 1.4, 4.4, sx * 2.2, .7, .5, mat(F["zapato"], .04, .4))
    rig.part(f"brazo.{side}", f"manga.{side}", 2.6, 6.4, 2.6, sx * 5.6, 9.8, 0, mat(F["traje"]))
    rig.part(f"brazo.{side}", f"guante.{side}", 2.8, 2.2, 2.8, sx * 5.6, 5.5, 0, mat(F["guante"], .03))
def f_saco(cv):
    cv.noise(F["traje"], 0, 0, 9, 8)
    cv.P(F["camisa"], 3, 0, 3, 2); cv.P(F["camisa"], 4, 2)
    for x, y in ((2, 0), (2, 1), (3, 2), (6, 0), (6, 1), (5, 2)): cv.P(F["solapa"], x, y)
    cv.P("#e8c25a" if "bn" not in F["extras"] else "#f4f1ea", 4, 4); cv.P("#e8c25a" if "bn" not in F["extras"] else "#f4f1ea", 4, 6)
rig.part("cuerpo", "saco", 8.4, 7.5, 5.4, 0, 9.75, 0, {"front": front_mat(f"tx_saco_{VAR}", 9, 8, f_saco), "*": mat(F["traje"])})
for sx in (1, -1):
    rig.part("cuerpo", f"mono.{sx}", 1.6, 1.4, .6, sx * 1.1, 12.9, 2.95, mat(F["corbata"]))
rig.part("cuerpo", "mono_nudo", .8, .9, .8, 0, 12.9, 3.0, mat(F["corbata"]))
# micrófono: sale hacia adelante del puño; al levantar el brazo apunta a la pantalla
rig.part("brazo.R", "mic_mango", 1.0, 1.0, 4.2, -5.6, 5.5, 2.6, mat("#2a2a2e", .03, .35))
def f_rejilla(cv):
    cv.noise("#9aa1aa", 0, 0, 4, 4, .04)
    for j in range(4):
        for i in range(4):
            if (i + j) % 2: cv.P("#5a6068", i, j)
rig.part("brazo.R", "mic_cabeza", 2.4, 2.4, 2.4, -5.6, 5.5, 5.6, front_mat("tx_rejilla", 4, 4, f_rejilla, .3))

# ---------------------------------------------------------------- cabeza CRT
y0, yc, ztop = 13.5, 13.5 + H / 2, 13.5 + H
rough = .45 if F["brillo"] else .8
rig.part("cabeza", "tele_caja", W, H, 10, 0, yc, .5, {"front": mat(F["frente"], .06, rough), "*": mat(F["caja"], .07, rough)})
rig.part("cabeza", "tele_tubo", W * .73, H * .75, 4, 0, yc, -6.5, mat(F["caja"], .07, rough))
rig.part("cabeza", "tele_tubo2", W * .47, H * .46, 2.5, 0, yc, -9.6, mat(F["caja"], .07, rough))
if F["layout"] == "panel":
    sw = W * .61; sxc = -W / 2 + .9 + sw / 2; px = W / 2 - 2.3
    rig.part("cabeza", "marco", sw + 1.2, H * .67, .3, sxc, yc + .1, 5.65, mat(F["marco"], .03))
    rig.visor("cabeza", "pantalla", sw, H * .55, .5, sxc, yc + .1, 5.95, hue=F["hue"])
    if "panel_crema" in F["extras"]:
        rig.part("cabeza", "panel", 3.8, H * .8, .2, px, yc - .2, 5.55, mat("#f3ead8", .04))
    for k, yy in enumerate((yc + 2.7, yc - .5)):
        rig.part("cabeza", f"perilla.{k}", 2.0, 2.0, 1.0, px, yy, 6.0, mat(F["perilla"], .05, .35))
        rig.part("cabeza", f"perilla_marca.{k}", .4, .9, .3, px, yy + .4, 6.6, mat("#2b2622"))
    def f_parlante(cv):
        cv.noise("#2b2622", 0, 0, 6, 6, .03)
        for j in (1, 3, 5): cv.P("#6b5a4a", 0, j, 6, 1)
    rig.part("cabeza", "parlante", 3.0, 3.0, .2, px, yc - 3.7, 5.6, front_mat(f"tx_parlante_{VAR}", 6, 6, f_parlante))
else:
    rig.part("cabeza", "marco", W * .83, H * .77, .3, 0, yc + .3, 5.65, mat(F["marco"], .03))
    rig.visor("cabeza", "pantalla", W * .71, H * .62, .5, 0, yc + .3, 5.95, hue=F["hue"])
    for sx in (1, -1):
        rig.part("cabeza", f"perilla_top.{sx}", 1.6, 1.2, 1.6, sx * W * .3, ztop + .6, 2.5, mat(F["perilla"], .04, .35))
if "letrero" in F["extras"]:
    rig.part("cabeza", "letrero", 4.0, .9, .2, 0, y0 + 1.1, 5.6, glow("glow_letrero", "#ffd23f", 2.5))

metal = mat(F["metal"], .04, .3)
def punta(base, ang, L):
    return (base[0] + math.sin(math.radians(ang)) * L, base[1] + math.cos(math.radians(ang)) * L, base[2])
if F["antena"] == "conejo":
    off = 3.2 if "sombrero" in F["extras"] else .6
    rig.part("cabeza", "antena_base", 3.0 + off * 1.6, 1.0, 2.2, 0, ztop + .5, -.5, mat("#2b2622"))
    for side, sx in (("L", 1), ("R", -1)):
        ang, L = 28 * sx, 8; base = (sx * off, ztop + .9, -.5)
        rig.rod("cabeza", f"antena.{side}", base, L, .6, ang, metal)
        tip_m = tally if side == "L" else metal
        if "estrella" in F["extras"] and side == "R": tip_m = glow("glow_estrella", "#ffd23f", 3)
        rig.part("cabeza", f"antena_punta.{side}", 1.3, 1.3, 1.3, *punta(base, ang, L), tip_m)
else:
    base = (W / 2 - 1.5, ztop, -3.5)
    rig.rod("cabeza", "antena", base, 10, .6, 18, metal)
    rig.part("cabeza", "antena_punta", 1.3, 1.3, 1.3, *punta(base, 18, 10), tally)
if "asa" in F["extras"]:
    for sx in (1, -1): rig.part("cabeza", f"asa_poste.{sx}", 1.0, 2.0, 1.2, sx * 4, ztop + 1, 0, mat("#3a4150"))
    rig.part("cabeza", "asa", 9.0, 1.0, 1.2, 0, ztop + 2.5, 0, mat("#3a4150"))
if "sombrero" in F["extras"]:
    rig.part("cabeza", "sombrero_ala", 9.0, .6, 8.0, -1.0, ztop + .3, .5, mat("#1a1a1e", .03, .4), rot=(0, -8, 0))
    rig.part("cabeza", "sombrero_copa", 6.0, 5.0, 5.4, -1.3, ztop + 3.1, .5, mat("#1a1a1e", .03, .4), rot=(0, -8, 0))
    rig.part("cabeza", "sombrero_cinta", 6.1, 1.0, 5.5, -1.1, ztop + 1.3, .5, mat("#b8282f"), rot=(0, -8, 0))
if "blandito" in F["extras"]:
    for ob in C.all_objects:
        if ob.type == "MESH":
            bv = ob.modifiers.new("blandito", "BEVEL"); bv.width = .012; bv.segments = 2; bv.limit_method = "ANGLE"

vx.set_estandar(cam_pos=(15, 18, 48), cam_obj=(0, 15, -1))
vx.guardar(os.path.join(vx.ROOT, f"PRESENTADOR_{VAR}.blend"))
print("PRESENTADOR_OK", VAR, F["nombre"])
