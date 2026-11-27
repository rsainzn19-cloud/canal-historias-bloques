"""Postproceso PS1: color de 15 bits con tramado Bayer 4x4, escalado con vecino más cercano y, opcional, una tele CRT.
Uso: python -I ps1_post.py
"""
import os, glob
import numpy as np
from PIL import Image

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "renders", "ps1")
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], dtype=np.float32) / 16 - .5

def ps1(img):
    a = np.asarray(img.convert("RGB"), dtype=np.float32)
    h, w, _ = a.shape
    th = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w][..., None]
    step = 255 / 31                                   # 5 bits por canal = 15 bits
    q = np.floor(np.clip(a + th * step, 0, 255) / step + .5) * step
    return Image.fromarray(np.clip(q, 0, 255).astype(np.uint8))

def crt(img):
    a = np.asarray(img, dtype=np.float32)
    h, w, _ = a.shape
    a[1::3] *= .55; a[2::3] *= .8                     # líneas de barrido
    yy, xx = np.mgrid[0:h, 0:w]
    vig = 1 - .35 * (((xx / w - .5) ** 2 + (yy / h - .5) ** 2) * 2.2)
    a *= vig[..., None]
    sh = np.roll(a[..., 0], 1, axis=1); a[..., 0] = .7 * a[..., 0] + .3 * sh   # leve sangrado de color
    return Image.fromarray(np.clip(a * 1.12, 0, 255).astype(np.uint8))

for p in sorted(glob.glob(os.path.join(D, "raw_*.png"))):
    name = os.path.basename(p)[4:-4]
    base = ps1(Image.open(p))
    big = base.resize((base.width * 3, base.height * 3), Image.NEAREST)
    big.save(os.path.join(D, f"ps1_{name}.png"))
    crt(big).save(os.path.join(D, f"ps1crt_{name}.png"))
    print("ok", name, base.size)
