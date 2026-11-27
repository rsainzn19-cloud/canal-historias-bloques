"""Renders de una variante N.E.K.O.: frente, lado y espalda.
Uso: blender --background NEKO_A.blend --python render_variantes.py -- A
"""
import bpy, os, sys
from mathutils import Vector
V_ = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "X"
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
OUT = os.path.join(ROOT, "renders", "neko"); os.makedirs(OUT, exist_ok=True)
S = 1 / 16
def V(x, y, z): return Vector((x * S, -z * S, y * S))
sc = bpy.context.scene; rig = bpy.data.objects["NEXO_rig"]; cam = bpy.data.objects["cam_short"]
tgt = bpy.data.objects["cam_objetivo"]; tgt.location = V(0, 15, -2)
pb = rig.pose.bones
pb["brazo.L"].rotation_euler.z = -.3; pb["brazo.R"].rotation_euler.z = .3
sc.render.resolution_percentage = 40
if hasattr(sc.eevee, "taa_render_samples"): sc.eevee.taa_render_samples = 24
for view, loc, ex in (("frente", (15, 17, 46), 28), ("lado", (48, 17, -6), 29), ("espalda", (-26, 20, -42), 0)):
    cam.location = V(*loc); rig["expresion"] = ex
    bpy.context.view_layer.update()
    sc.render.filepath = os.path.join(OUT, f"{V_}_{view}.png")
    bpy.ops.render.render(write_still=True)
print("VARIANTE_OK", V_)
