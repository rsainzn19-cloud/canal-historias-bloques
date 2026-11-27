"""Arma hojas de contacto con PIL (python normal): python hojas_v7.py"""
import os, glob
from PIL import Image, ImageDraw
D = r"D:\CanalNoticias\pipeline\salida\pruebas_v7\acciones"; FR = os.path.join(D, "frames")
esc = .5
def hoja(nombre, vistas, n):
    ims = []
    for v in vistas:
        fila = []
        for i in range(n):
            p = os.path.join(FR, f"{nombre}_{v}_{i}.png")
            if os.path.exists(p): fila.append(Image.open(p).convert("RGB"))
        if fila: ims.append(fila)
    if not ims: return
    w, h = int(540 * esc), int(960 * esc)
    sh = Image.new("RGB", (w * max(len(f) for f in ims), h * len(ims)), "white")
    for y, fila in enumerate(ims):
        for x, im in enumerate(fila): sh.paste(im.resize((w, h), Image.LANCZOS), (x * w, y * h))
    ImageDraw.Draw(sh).text((4, 4), nombre, fill="black")
    sh.save(os.path.join(D, f"hoja_{nombre}.png"))
nombres = sorted({os.path.basename(p).rsplit("_", 2)[0] for p in glob.glob(os.path.join(FR, "*.png"))})
for n in nombres:
    hoja(n, ("frente", "lado", "atras"), 5)
print(nombres)

# hoja de trajes: una fila por traje, columnas frente/lado/atras
tr = sorted({os.path.basename(p)[:-len("_frente_0.png")] for p in glob.glob(os.path.join(FR, "traje_*_frente_0.png"))})
if tr:
    w, h = int(540 * esc), int(960 * esc); half = len(tr) // 2 + len(tr) % 2
    for parte, lista in enumerate((tr[:half], tr[half:])):
        sh = Image.new("RGB", (w * 3 * len(lista) // 1, h), "white")
        for j, n in enumerate(lista):
            for i, v in enumerate(("frente", "lado", "atras")):
                sh.paste(Image.open(os.path.join(FR, f"{n}_{v}_{i}.png")).convert("RGB").resize((w, h)), ((j * 3 + i) * w, 0))
        sh.save(os.path.join(D, f"hoja_trajes_{parte + 1}.png")); print(lista)
