"""Vista previa del set campo_1932 con emús, un soldado, la camioneta y la ametralladora."""
import os, sys, math
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import bpy
import voxel_lib as vx, gente, sets
from voxel_lib import V
vx.escena_limpia("PRUEBA_CAMPO")
C = vx.coll("SET"); G = vx.coll("GENTE")
info = sets.campo_1932(C)
m = gente.persona("mayor", dict(uniforme="australiano_1932", sombrero="slouch", bigote=True, piel="#e8b48f", pelo="#6b5646"), G, x=10, z=8, rot_y=-30)
s = gente.persona("soldado", dict(uniforme="australiano_1932", sombrero="slouch", piel="#d9a27a"), G, x=18, z=4, rot_y=-50)
m["expresion"] = gente.CARAS.index("molesto")
for k in range(9):
    e = gente.emu(f"emu{k}", G, x=-30 + (k % 3) * 9, z=-22 + (k // 3) * 8, rot_y=40 * k, escala=.9 + (k % 3) * .08)
    if k == 4: e["expresion"] = gente.CARAS.index("curioso")
with bpy.data.libraries.load(os.path.join(vx.ROOT, "PROPS.blend"), link=False) as (src, dst):
    dst.collections = ["prop_camion_1932", "prop_ametralladora"]
for c in dst.collections: bpy.context.scene.collection.children.link(c)
bpy.data.objects["prop_camion_1932"].location = V(30, 0, 14); bpy.data.objects["prop_camion_1932"].rotation_euler[2] = math.radians(-70)
bpy.data.objects["prop_ametralladora"].location = V(6, 0, 4); bpy.data.objects["prop_ametralladora"].rotation_euler[2] = math.radians(-120)
cam, tgt = vx.set_estandar(cam_pos=(15, 34, 120), cam_obj=(0, 8, -20))
bpy.data.objects["piso"].hide_render = True
sc = bpy.context.scene; sc.render.resolution_percentage = 40
out = os.path.join(vx.ROOT, "renders", "historia"); os.makedirs(out, exist_ok=True)
for nombre, c_, t_ in (("general", (15, 34, 120), (0, 8, -20)), ("emus", (-15, 14, 8), (-22, 13, -16)), ("mayor", (16, 20, 34), (10, 18, 8))):
    cam.location = V(*c_); tgt.location = V(*t_); bpy.context.view_layer.update()
    sc.render.filepath = os.path.join(out, f"campo_{nombre}.png"); bpy.ops.render.render(write_still=True)
print("CAMPO_OK")
