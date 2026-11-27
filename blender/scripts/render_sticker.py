"""Viñeta de NEKO (PNG transparente) para la esquina de la pantalla durante sus explicaciones.
Uso: blender --background NEKO_C_bn.blend --python render_sticker.py"""
import bpy, os
from mathutils import Vector
S = 1 / 16
def V(x, y, z): return Vector((x * S, -z * S, y * S))
sc = bpy.context.scene
for o in bpy.data.objects:
    if o.name in ("piso",) or o.name.startswith("pared"): o.hide_render = True
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
rig["expresion"] = 30   # procesando
cam = bpy.data.objects["cam_short"]; tgt = bpy.data.objects["cam_objetivo"]
cam.location = V(6, 20, 30); tgt.location = V(0, 19, 0); cam.data.dof.use_dof = False
sc.render.film_transparent = True
sc.render.resolution_x = sc.render.resolution_y = 512; sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
out = os.path.join(os.path.dirname(bpy.data.filepath), "texturas", "neko_sticker.png")
sc.render.filepath = out; bpy.ops.render.render(write_still=True)
print("STICKER_OK", out)
