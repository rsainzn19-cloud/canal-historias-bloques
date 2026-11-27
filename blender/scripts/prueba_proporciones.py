"""Comparación de proporciones: reparto del microondas y la guerra del emú con cuerpo tipo Minecraft."""
import os, sys, math
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import bpy
import voxel_lib as vx, gente, sets
from voxel_lib import V
vx.escena_limpia("PROPORCIONES"); G = vx.coll("GENTE"); C = vx.coll("SET")
sets.laboratorio_1945(C)
looks = [
    ("spencer", dict(piel="#e8b48f", pelo="#6b5646", estilo_pelo="calvo", camisa="#f4f1ea", corbata="#26305e", pantalon="#4a4a52", bata=True), "curioso"),
    ("colega", dict(piel="#c98e66", pelo="#2a1d14", estilo_pelo="raya", camisa="#9fc3e0", corbata="#8a2a2a", pantalon="#3a3f48"), "sorpresa"),
    ("mayor", dict(uniforme="australiano_1932", sombrero="slouch", bigote=True, piel="#d9a27a", pelo="#5a4632"), "molesto"),
    ("chef", dict(piel="#f0c4a0", pelo="#2a1d14", camisa="#f6f4ee", pantalon="#5a5f6a", sombrero="chef", bigote=True, delantal=True), "feliz"),
    ("vendedor", dict(piel="#8a5a3a", pelo="#3a2a1c", camisa="#4a4f5c", corbata="#d8343f", sombrero="fedora"), "risa"),
]
for k, (n, lk, cara) in enumerate(looks):
    r = gente.persona(n, lk, G, x=-20 + k * 10, z=2, rot_y=0); r["expresion"] = gente.CARAS.index(cara)
    r.pose.bones["brazo.L"].rotation_euler.z = -.12; r.pose.bones["brazo.R"].rotation_euler.z = .12
gente.emu("emu", G, x=31, z=-2, rot_y=-40)
cam, tgt = vx.set_estandar(cam_pos=(4, 18, 80), cam_obj=(4, 14, 0), lens=40)
bpy.data.objects["piso"].hide_render = True
sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1600, 900, 70
cam.data.dof.use_dof = False
sc.render.filepath = os.path.join(vx.ROOT, "renders", "historia", "proporciones_minecraft.png"); bpy.ops.render.render(write_still=True)
cam.location = V(-14, 25, 24); tgt.location = V(-15, 23.5, 2); cam.data.lens = 50
sc.render.resolution_x, sc.render.resolution_y = 900, 900
sc.render.filepath = os.path.join(vx.ROOT, "renders", "historia", "proporciones_cara.png"); bpy.ops.render.render(write_still=True)
print("PROP_OK")
