"""Renders de prueba de NEXO: expresiones con pose y los 8 trajes.
Uso: blender --background NEXO.blend --python render_prueba.py
"""
import bpy, os, json, math
from mathutils import Vector

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
OUT = os.path.join(ROOT, "renders", "prueba"); os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene; rig = bpy.data.objects["NEXO_rig"]; pb = rig.pose.bones
report = {}

# 1) drivers
bad = []
for ob in list(bpy.data.objects) + list(bpy.data.materials):
    ad = getattr(ob, "animation_data", None) or (ob.node_tree.animation_data if getattr(ob, "node_tree", None) else None)
    if not ad: continue
    for fc in ad.drivers:
        if not fc.driver.is_valid: bad.append(f"{ob.name}:{fc.data_path}")
report["drivers_invalidos"] = bad

# 2) ejes: qué rotación saca el brazo hacia afuera y qué rotación baja la cabeza
def tail_world(name):
    bpy.context.view_layer.update(); return rig.matrix_world @ pb[name].tail
def probe(bone, axis, val):
    rest = tail_world(bone).copy(); r = pb[bone].rotation_euler; old = r.copy()
    setattr(r, axis, val); now = tail_world(bone).copy(); pb[bone].rotation_euler = old; bpy.context.view_layer.update()
    return now - rest
report["brazoL_z+"] = list(map(lambda v: round(v, 3), probe("brazo.L", "z", 1.0)))
report["brazoL_y+"] = list(map(lambda v: round(v, 3), probe("brazo.L", "y", 1.0)))
report["cabeza_x+"] = list(map(lambda v: round(v, 3), probe("cabeza", "x", .4)))
# signo para levantar brazo.L hacia +X
dz = probe("brazo.L", "z", 1.0).x; dy = probe("brazo.L", "y", 1.0).x
ARM_AX = "z" if abs(dz) >= abs(dy) else "y"
ARM_SG = 1 if (dz if ARM_AX == "z" else dy) > 0 else -1
dR = probe("brazo.R", ARM_AX, 1.0).x; ARM_SG_R = 1 if dR < 0 else -1
HEAD_DOWN = 1 if probe("cabeza", "x", .4).z < 0 and probe("cabeza", "x", .4).y < 0 else -1
report["arm_axis"] = [ARM_AX, ARM_SG, ARM_SG_R]; report["head_down_sign"] = HEAD_DOWN

def pose(arms_up=0.0, head_pitch=0.0, head_roll=0.0, lean=0.0, armR_fwd=0.0):
    for b in pb: b.rotation_euler = (0, 0, 0); b.location = (0, 0, 0)
    setattr(pb["brazo.L"].rotation_euler, ARM_AX, ARM_SG * (arms_up + .08))
    setattr(pb["brazo.R"].rotation_euler, ARM_AX, ARM_SG_R * (arms_up + .08))
    if armR_fwd: pb["brazo.R"].rotation_euler.x = -armR_fwd if True else armR_fwd
    pb["cabeza"].rotation_euler.x = HEAD_DOWN * head_pitch
    pb["cabeza"].rotation_euler.z = head_roll
    pb["cuerpo"].rotation_euler.x = HEAD_DOWN * lean

r = sc.render; r.resolution_percentage = 40
if hasattr(sc, "eevee") and hasattr(sc.eevee, "taa_render_samples"): sc.eevee.taa_render_samples = 16
r.image_settings.file_format = "PNG"

SHOTS = [
    ("encendido", 27, 0, dict()),
    ("habla", 6, 0, dict(armR_fwd=.8)),
    ("sorpresa", 8, 0, dict(arms_up=2.4, head_pitch=-.2)),
    ("enojado", 14, 0, dict(head_pitch=.15, lean=.1)),
    ("glitch", 21, 0, dict(head_roll=.2, arms_up=.6)),
    ("amor", 17, 0, dict(head_roll=.15)),
]
for t in range(8):
    SHOTS.append((f"traje_{t}", 11 if t else 0, t, dict(arms_up=.3)))
done = []
for name, ex, tr, kw in SHOTS:
    rig["expresion"] = ex; rig["traje"] = tr; pose(**kw)
    rig.update_tag(); bpy.context.view_layer.update()
    sc.frame_set(1)
    r.filepath = os.path.join(OUT, f"{name}.png")
    bpy.ops.render.render(write_still=True)
    done.append(name)
report["renders"] = done
json.dump(report, open(os.path.join(OUT, "reporte.json"), "w"), indent=1)
print("PRUEBA_OK", json.dumps(report))
