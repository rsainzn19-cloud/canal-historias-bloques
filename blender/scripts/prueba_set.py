"""Prueba visual de un set con personajes. Uso: blender --background --factory-startup --python prueba_set.py"""
import os, sys, math
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import bpy
import voxel_lib as vx
import gente, sets
from voxel_lib import V

vx.escena_limpia("PRUEBA_SET")
C = vx.coll("SET"); G = vx.coll("GENTE")
info = sets.laboratorio_1945(C)
sp = gente.persona("spencer", dict(piel="#e8b48f", pelo="#6b5646", estilo_pelo="calvo", camisa="#f4f1ea", corbata="#26305e",
                                   pantalon="#4a4a52", bata=True), G, x=-5, z=-3, rot_y=-25)
co = gente.persona("colega", dict(piel="#c98e66", pelo="#2a1d14", estilo_pelo="raya", camisa="#9fc3e0", corbata="#8a2a2a",
                                  pantalon="#3a3f48"), G, x=8, z=2, rot_y=-35)
sp["expresion"] = gente.CARAS.index("curioso"); co["expresion"] = gente.CARAS.index("cara_huevo")
co.pose.bones["brazo.R"].rotation_euler.x = -1.2
info["objetos"]["tubo"].data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 6
with bpy.data.libraries.load(os.path.join(vx.ROOT, "PROPS.blend"), link=False) as (src, dst):
    dst.collections = ["prop_bolsa_palomitas", "prop_tetera", "prop_microondas_antiguo"]
for c in dst.collections: bpy.context.scene.collection.children.link(c)
bpy.data.objects["prop_bolsa_palomitas"].location = V(-7, 12, -12)
bpy.data.objects["prop_tetera"].location = V(-1, 12, -13)
bpy.data.objects["prop_microondas_antiguo"].location = V(22, 0, -6)
cam, tgt = vx.set_estandar(cam_pos=(10, 27, 74), cam_obj=(-2, 13, -10))
for n in ("piso",): bpy.data.objects[n].hide_render = True       # el set ya tiene su propio piso
sc = bpy.context.scene; sc.render.resolution_percentage = 40
out = os.path.join(vx.ROOT, "renders", "historia"); os.makedirs(out, exist_ok=True)
for nombre, (c, t) in (("general", info["planos"]["lab_general"]), ("magnetron", info["planos"]["magnetron"]), ("caras", ((2, 21, 34), (2, 19, -1)))):
    cam.location = V(*c); tgt.location = V(*t); bpy.context.view_layer.update()
    sc.render.filepath = os.path.join(out, f"prueba_{nombre}.png"); bpy.ops.render.render(write_still=True)
print("SET_OK")
