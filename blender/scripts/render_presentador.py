"""Renders de una variante del presentador: frente, lado y junto a NEKO (asistente).
Uso: blender --background PRESENTADOR_1.blend --python render_presentador.py -- 1
"""
import bpy, os, sys, math
from mathutils import Vector
VAR = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "X"
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
OUT = os.path.join(ROOT, "renders", "presentador"); os.makedirs(OUT, exist_ok=True)
S = 1 / 16
def V(x, y, z): return Vector((x * S, -z * S, y * S))
sc = bpy.context.scene; rig = bpy.data.objects["TV_rig"]; cam = bpy.data.objects["cam_short"]; tgt = bpy.data.objects["cam_objetivo"]
pb = rig.pose.bones
sc.render.resolution_percentage = 40
if hasattr(sc.eevee, "taa_render_samples"): sc.eevee.taa_render_samples = 24
def shot(name, cam_loc, tgt_loc, ex):
    cam.location = V(*cam_loc); tgt.location = V(*tgt_loc); rig["expresion"] = ex
    bpy.context.view_layer.update()
    sc.render.filepath = os.path.join(OUT, f"{VAR}_{name}.png"); bpy.ops.render.render(write_still=True)
# pose de showman: micrófono frente a la pantalla, brazo libre abierto
pb["brazo.R"].rotation_euler = (math.radians(-78), 0, math.radians(-12))
pb["brazo.L"].rotation_euler = (0, 0, math.radians(-50))
pb["cabeza"].rotation_euler = (math.radians(-6), 0, math.radians(5))
shot("frente", (15, 18, 48), (0, 15, -1), 11)
shot("lado", (50, 18, -6), (0, 15, -1), 6)
# NEKO como asistente: se trae desde NEKO_C.blend
with bpy.data.libraries.load(os.path.join(ROOT, os.environ.get("NEKO_ARCHIVO", "NEKO_C.blend")), link=False) as (src, dst):
    dst.collections = ["NEXO"]
neko_col = dst.collections[0]; sc.collection.children.link(neko_col)
neko = next(o for o in neko_col.all_objects if o.type == "ARMATURE")
neko.location = V(15, 0, 2); neko.scale = (.72, .72, .72); neko.rotation_euler = (0, 0, math.radians(18))
neko["expresion"] = 28
npb = neko.pose.bones
npb["brazo.L"].rotation_euler.z = math.radians(-140)   # saluda
pb["brazo.L"].rotation_euler = (0, 0, math.radians(-75))  # el presentador lo señala
shot("con_neko", (14, 20, 84), (6.5, 13, 0), 28)
print("RENDER_PRESENTADOR_OK", VAR)
