"""Prueba de estilo PS1: render crudo a baja resolución, sin antialiasing ni desenfoque.
Uso: blender --background PRESENTADOR_9.blend --python render_ps1.py
El postproceso (15 bits, tramado, escalado y CRT) lo hace ps1_post.py.
"""
import bpy, os, math
from mathutils import Vector
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
OUT = os.path.join(ROOT, "renders", "ps1"); os.makedirs(OUT, exist_ok=True)
S = 1 / 16
def V(x, y, z): return Vector((x * S, -z * S, y * S))
sc = bpy.context.scene; rig = bpy.data.objects["TV_rig"]; cam = bpy.data.objects["cam_short"]; tgt = bpy.data.objects["cam_objetivo"]
pb = rig.pose.bones
# --- ajustes PS1
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 320, 568, 100
sc.render.filter_size = 0.0                       # sin suavizado de píxeles
if hasattr(sc.eevee, "taa_render_samples"): sc.eevee.taa_render_samples = 16   # sin ruido; a 320 px igual queda pixelado
for o in bpy.data.objects:                         # sombras duras, como el sombreado simple de la PS1
    if o.type == "LIGHT":
        if o.data.type == "SUN": o.data.angle = 0.0
        else: o.data.shadow_soft_size = 0.0 if hasattr(o.data, "shadow_soft_size") else 0
for a in ("use_raytracing", "use_gtao"):
    if hasattr(sc.eevee, a):
        try: setattr(sc.eevee, a, False)
        except Exception: pass
cam.data.dof.use_dof = False
cam.data.lens = 30                                # gran angular, típico de cámara de juego
sc.view_settings.view_transform = "Standard"
# --- pose y NEKO
pb["brazo.R"].rotation_euler = (math.radians(-78), 0, math.radians(-12))
pb["brazo.L"].rotation_euler = (0, 0, math.radians(-75))
pb["cabeza"].rotation_euler = (math.radians(-6), 0, math.radians(5))
with bpy.data.libraries.load(os.path.join(ROOT, "NEKO_C_bn.blend"), link=False) as (src, dst):
    dst.collections = ["NEXO"]
nc = dst.collections[0]; sc.collection.children.link(nc)
neko = next(o for o in nc.all_objects if o.type == "ARMATURE")
neko.location = V(15, 0, 2); neko.scale = (.72, .72, .72); neko.rotation_euler = (0, 0, math.radians(18))
neko["expresion"] = 28; neko.pose.bones["brazo.L"].rotation_euler.z = math.radians(-140)
def shot(name, cam_loc, tgt_loc, ex):
    cam.location = V(*cam_loc); tgt.location = V(*tgt_loc); rig["expresion"] = ex
    bpy.context.view_layer.update()
    sc.render.filepath = os.path.join(OUT, f"raw_{name}.png"); bpy.ops.render.render(write_still=True)
shot("duo", (12, 22, 62), (6.5, 13, 0), 28)
shot("kino", (8, 21, 34), (0, 18, 0), 11)
shot("neko", (26, 14, 30), (15, 11, 2), 28)
print("PS1_OK")
