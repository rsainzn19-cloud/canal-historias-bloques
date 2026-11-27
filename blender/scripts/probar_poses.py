"""Mide y fotografía cada acción de personaje: brazos contra cabeza, torso y el otro brazo, y lo que carga contra el cuerpo.
  blender --background --factory-startup --python probar_poses.py -- medir [fotos]
Salida: pipeline/salida/pruebas_v7/poses/ (medicion.json y p_<accion>_<vista>.png)."""
import sys, os, json, math
sys.path.insert(0, r"D:\CanalNoticias\blender\scripts")
import bpy
from mathutils import Matrix
import voxel_lib as vx, gente, gente_v7, colision
from voxel_lib import V, S

OUT = r"D:\CanalNoticias\pipeline\salida\pruebas_v7\poses"; os.makedirs(OUT, exist_ok=True)
PROPS = r"D:\CanalNoticias\blender\PROPS.blend"
FOTOS = "fotos" in sys.argv
T = {"marinero": dict(uniforme="marinero", sombrero="marinero", piel="#e8b48f", pelo="#6b4a2f"),
     "oficial": dict(uniforme="almirante", sombrero="oficial", pelo="#8a8a8a", bigote=True),
     "overol": dict(uniforme="overol", camisa="#c9503c", pelo="#4a3020", piel="#c58c66"),
     "vestido": dict(vestido=True, camisa="#7b4fa6", estilo_pelo="largo", pelo="#3a2414"),
     "raya": dict(estilo_pelo="raya", pelo="#8a6a4a", camisa="#e9e2cf", pantalon="#4a4a52"),
     "calvo": dict(estilo_pelo="calvo", pelo="#6b5646", camisa="#f4f1ea", corbata="#26305e", bata=True),
     "audifonos": dict(uniforme="marinero", audifonos=True, pelo="#2a1a10")}
# (acción, parámetros, traje, sentado, objeto llevado (prop, pos, rot3, escala))
BEBE = ("bebe", (-3.9, 15.0, 4.6), (0, 78, 0), .9); LIBRO = ("libro_abierto", (0, 15.6, 7.0), (-52, 0, 0), 1.0)
C = [("saludo", {}, "marinero", False, None), ("saludo", {}, "oficial", False, None), ("levanta_mano", {}, "raya", False, None), ("levanta_mano", {}, "marinero", False, None),
     ("arrulla", {}, "vestido", False, BEBE), ("leer", {}, "marinero", True, LIBRO), ("come", {}, "calvo", False, None), ("abanica", {}, "calvo", False, None), ("aplaude", {}, "marinero", False, None),
     ("operar", {}, "overol", False, None), ("teclear", {}, "audifonos", True, None), ("firmar", {}, "raya", False, None), ("sellar", {}, "oficial", True, None), ("carga", {}, "overol", False, None),
     ("entrega", {}, "oficial", False, None), ("recibe", {}, "raya", False, None), ("extiende_mano", {}, "calvo", False, None), ("pone", {}, "calvo", False, None), ("sube_escalera", {"alto": 15}, "raya", False, None)]
VISTAS = {"frente": ((8, 17, 40), (0, 17, 2)), "lado": ((46, 18, 6), (0, 17, 4)), "picado": ((-22, 40, 30), (0, 17, 2))}

def poner_objeto(r, prop, pos, rot3, escala):
    with bpy.data.libraries.load(PROPS, link=False) as (src, dst): dst.collections = [f"prop_{prop}"]
    c = dst.collections[0]; bpy.context.scene.collection.children.link(c); p = next(o for o in c.objects if o.type == "EMPTY")
    hb = r.data.bones["cuerpo"]; p.parent = r; p.parent_type = "BONE"; p.parent_bone = "cuerpo"
    p.matrix_parent_inverse = (hb.matrix_local @ Matrix.Translation((0, hb.length, 0))).inverted()
    p.location = V(*pos); p.rotation_euler = tuple(math.radians(a) for a in rot3); p.scale = (escala,) * 3
    return [o for o in c.objects if o.type == "MESH"]

res = {}; sc = None
for acc, kw, traje, sentado, obj in C:
    vx.escena_limpia("T"); vx._mats.clear(); col = vx.coll("Set")
    cam, tgt = vx.set_estandar(col, cam_pos=VISTAS["frente"][0], cam_obj=VISTAS["frente"][1], lens=40); cam.data.dof.use_dof = False
    sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = 360, 640; sc.render.resolution_percentage = 100; sc.render.image_settings.file_format = "PNG"; sc.eevee.taa_render_samples = 6
    r = gente.persona("p", T[traje], col, 0, 0)
    gente.kpos(r, 1, 0, 0, rot=0); gente.kexp(r, "neutral", 1)
    for bn in ("cabeza", "cuerpo", "brazo.L", "brazo.R"): gente.k(r, bn, 1, x=0, y=0, z=0)
    if sentado: gente_v7.ACCIONES["sienta"](r, 1, 9)
    gente_v7.ACCIONES[acc](r, 12, 72, **kw); gente.vida(r, seed=3)
    llev = [(obj[0], poner_objeto(r, *obj), "cuerpo")] if obj else []
    peor = {}
    for f in range(12, 74, 2):
        sc.frame_set(f); bpy.context.view_layer.update()
        for d, p in colision.choques_propios(r, S, llevados=llev):
            if d > peor.get(p, (0, 0))[0]: peor[p] = (d, f)
    clave = f"{acc}_{traje}"; res[clave] = sorted(((d, p, f) for p, (d, f) in peor.items()), reverse=True)[:5]
    print("POSE", clave, "OK" if not res[clave] else res[clave], flush=True)
    if FOTOS:
        for vista, (cp, co) in VISTAS.items():
            sc.frame_set(50); cam.location = V(*cp); tgt.location = V(*co); bpy.context.view_layer.update()
            sc.render.filepath = os.path.join(OUT, f"p_{clave}_{vista}.png"); bpy.ops.render.render(write_still=True)
json.dump(res, open(os.path.join(OUT, "medicion.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("FIN", len(res))
