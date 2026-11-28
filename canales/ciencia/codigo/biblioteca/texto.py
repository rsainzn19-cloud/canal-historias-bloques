"""Texto con contorno grueso (Anton) y sombra plana, como el resto del dibujo.

pycairo en Windows no carga un .ttf suelto, así que el texto se rasteriza con
Pillow (FreeType) a la escala exacta y se pega en el lienzo cairo. Se cachea
por (texto, tamaño, colores) para que cada frame sea barato.

Marcado de palabra clave: una palabra entre corchetes con nombre de acento,
p. ej. "HOTTER THAN THE [AMARILLO:SUN]". Saltos de línea con "\n".
"""
import os
import re
import numpy as np
import cairo
from PIL import Image, ImageDraw, ImageFont

from .paleta import TINTA, PAPEL, ACENTOS, a_rgb255

RUTA_FUENTE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                           "fuentes", "Anton-Regular.ttf")

_fuentes = {}
_cache = {}
_VIVOS = []


def fuente(tam):
    if tam not in _fuentes:
        if not os.path.exists(RUTA_FUENTE):
            raise FileNotFoundError(
                "Falta la fuente Anton. Ver canales/ciencia/codigo/fuentes/README.md")
        _fuentes[tam] = ImageFont.truetype(RUTA_FUENTE, tam)
    return _fuentes[tam]


_RX = re.compile(r"\[([A-Z]+):([^\]]+)\]|(\S+)")


def _trozos(linea, color_base):
    out = []
    for m in _RX.finditer(linea):
        if m.group(1):
            out.append((m.group(2), ACENTOS[m.group(1)]))
        else:
            out.append((m.group(3), color_base))
    return out


def _a_superficie(img):
    """Pillow RGBA -> cairo ImageSurface (ARGB32 premultiplicado)."""
    a = np.asarray(img, dtype=np.float32) / 255.0
    alfa = a[..., 3:4]
    rgb = a[..., :3] * alfa
    h, w = a.shape[:2]
    stride = cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_ARGB32, w)
    buf = np.zeros((h, stride // 4, 4), dtype=np.uint8)
    buf[:, :w, 0] = (rgb[..., 2] * 255 + 0.5).astype(np.uint8)
    buf[:, :w, 1] = (rgb[..., 1] * 255 + 0.5).astype(np.uint8)
    buf[:, :w, 2] = (rgb[..., 0] * 255 + 0.5).astype(np.uint8)
    buf[:, :w, 3] = (alfa[..., 0] * 255 + 0.5).astype(np.uint8)
    sup = cairo.ImageSurface.create_for_data(memoryview(buf), cairo.FORMAT_ARGB32, w, h, stride)
    _VIVOS.append(buf)  # mantener vivo el buffer de la superficie
    return sup


def bloque(texto, tam, color=PAPEL, contorno=TINTA, borde=None, sombra=None,
           interlineado=1.02, alinear="centro"):
    """Rasteriza un bloque de texto. Devuelve (superficie, ancho, alto)."""
    clave = (texto, tam, color, contorno, borde, sombra, interlineado, alinear)
    if clave in _cache:
        return _cache[clave]
    f = fuente(tam)
    borde = borde if borde is not None else max(4, int(tam * 0.075))
    sombra = sombra if sombra is not None else (max(3, int(tam * 0.05)), max(4, int(tam * 0.065)))
    lineas = [_trozos(l, color) for l in texto.split("\n")]
    esp = f.getlength(" ")
    anchos = [sum(f.getlength(p) for p, _ in l) + esp * (len(l) - 1) for l in lineas]
    asc, desc = f.getmetrics()
    alto_l = int(tam * interlineado)
    pad = borde + max(sombra) + 4
    W = int(max(anchos) + 2 * pad)
    H = int(alto_l * (len(lineas) - 1) + asc + desc + 2 * pad)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for pasada in ("sombra", "texto"):
        for i, l in enumerate(lineas):
            if alinear == "centro":
                x = pad + (max(anchos) - anchos[i]) / 2
            else:
                x = pad
            y = pad + i * alto_l
            for p, c in l:
                if pasada == "sombra":
                    d.text((x + sombra[0], y + sombra[1]), p, font=f,
                           fill=a_rgb255(contorno) + (255,), stroke_width=borde,
                           stroke_fill=a_rgb255(contorno) + (255,))
                else:
                    d.text((x, y), p, font=f, fill=a_rgb255(c) + (255,),
                           stroke_width=borde, stroke_fill=a_rgb255(contorno) + (255,))
                x += f.getlength(p) + esp
    res = (_a_superficie(img), W, H)
    _cache[clave] = res
    return res


def pon(ctx, texto, tam, x, y, escala=1.0, alfa=1.0, ancla=(0.5, 0.5), **kw):
    """Dibuja el bloque centrado (según `ancla`) en x,y con escala (para pop).
    Se rasteriza a tamaño 'tam' y se escala en cairo; para escalas <= 1.1 la
    nitidez se mantiene (el pop dura un instante)."""
    if escala <= 0.01 or alfa <= 0.01:
        return
    sup, W, H = bloque(texto, tam, **kw)
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(escala, escala)
    ctx.translate(-W * ancla[0], -H * ancla[1])
    ctx.set_source_surface(sup, 0, 0)
    ctx.get_source().set_filter(cairo.FILTER_GOOD)
    ctx.paint_with_alpha(alfa)
    ctx.restore()


def medida(texto, tam, **kw):
    _, W, H = bloque(texto, tam, **kw)
    return W, H
