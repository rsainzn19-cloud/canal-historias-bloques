"""Audita las curvas de animación de una escena (corre en Blender).
Uso: blender --background <escena.blend> --python auditar_curvas.py -- <salida.json>
Detecta:
- deriva: dos keys consecutivas con valores distintos separadas por más de 45 frames (movimiento lento sin motivo)
- rebote: la curva se pasa más de un 15 % del valor de sus keys entre ellas (overshoot de Bézier)
- choque: keys del mismo canal a menos de 2 frames con valores muy distintos (pop)
"""
import bpy, sys, json

out = sys.argv[sys.argv.index("--") + 1]
def fcurves(idb):
    ad = idb.animation_data
    if not ad or not ad.action: return []
    act = ad.action; res = []
    for layer in getattr(act, "layers", []):
        for strip in layer.strips:
            for cb in strip.channelbags: res += list(cb.fcurves)
    return res or list(getattr(act, "fcurves", []))

hall = {"deriva": [], "rebote": [], "choque": []}
for ob in bpy.data.objects:
    for fc in fcurves(ob):
        if fc.data_path.startswith('["') or fc.data_path == "scale": continue
        kps = fc.keyframe_points
        for a, b in zip(kps[:-1], kps[1:]):
            fa, va = a.co; fb, vb = b.co; dv = abs(vb - va)
            canal = f"{ob.name}.{fc.data_path}[{fc.array_index}]"
            if fb - fa > 45 and dv > .05:
                hall["deriva"].append({"canal": canal, "desde": int(fa), "hasta": int(fb), "cambio": round(dv, 3)})
            if fb - fa < 2 and dv > .3:
                hall["choque"].append({"canal": canal, "frame": int(fa), "cambio": round(dv, 3)})
            if b.interpolation != "CONSTANT" and a.interpolation != "CONSTANT" and fb - fa > 2:
                lo, hi = min(va, vb), max(va, vb); marg = max(.15 * (hi - lo), .02)
                ext = [fc.evaluate(fa + (fb - fa) * k / 10) for k in range(1, 10)]
                if min(ext) < lo - marg or max(ext) > hi + marg:
                    hall["rebote"].append({"canal": canal, "desde": int(fa), "hasta": int(fb)})
json.dump(hall, open(out, "w"), indent=1, ensure_ascii=False)
print("AUDITORIA", {k: len(v) for k, v in hall.items()})
