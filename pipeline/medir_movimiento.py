"""Control de calidad de la animación: busca saltos bruscos y congelamientos en una secuencia de frames.
Uso: python -I medir_movimiento.py <carpeta_frames> <desde> <hasta> [salida.json]
- salto: el cambio entre dos frames es mucho mayor que el de sus vecinos (pop, corte no deseado, teletransporte)
- congelado: 4+ frames casi idénticos (la referencia nunca deja la imagen totalmente quieta)
"""
import sys, os, json
import numpy as np
from PIL import Image

carpeta, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
out = sys.argv[4] if len(sys.argv) > 4 else os.path.join(carpeta, "..", "movimiento.json")
prev, d = None, []
for f in range(a, b + 1):
    p = os.path.join(carpeta, f"f_{f:04d}.png")
    im = np.asarray(Image.open(p).convert("L").resize((135, 240)), dtype=np.float32)
    if prev is not None: d.append(float(np.abs(im - prev).mean()))
    prev = im
d = np.array(d)
med = np.median(d)
saltos = []
cortes = set()
sfx = os.path.join(carpeta, "..", "sfx.json")
if os.path.exists(sfx):   # los cortes de toma son intencionales: no cuentan como saltos
    for c in json.load(open(sfx))["cortes"]: cortes |= {c - 1, c, c + 1}
for i in range(2, len(d) - 2):
    if a + i + 1 in cortes or a + i in cortes: continue
    vec = np.median(np.r_[d[i - 2:i], d[i + 1:i + 3]])
    if d[i] > max(4 * vec, 6):
        saltos.append({"frame": a + i + 1, "cambio": round(float(d[i]), 1), "vecinos": round(float(vec), 1)})
cong, run = [], 0
for i, x in enumerate(d):
    if x < .15: run += 1
    else:
        if run >= 3: cong.append({"desde": a + i - run + 1, "frames": run + 1})
        run = 0
res = {"frames": [a, b], "cambio_mediano": round(float(med), 2), "saltos": saltos, "congelados": cong,
       "cambio_por_frame": [round(float(x), 2) for x in d]}
json.dump(res, open(out, "w"), indent=1)
print(f"mediana {med:.2f} | saltos {len(saltos)} | congelados {len(cong)}")
for s in saltos: print("SALTO", s)
for c in cong: print("CONGELADO", c)
