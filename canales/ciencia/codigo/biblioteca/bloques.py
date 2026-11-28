"""Estilo "bloques" (PRUEBA, 2026-11-28): objetos hechos de cubos, más cerca del
mundo de bloques del canal de historia, pero dibujado en 2D por código.

Cada cubo tiene cara frontal, cara de arriba (más clara) y cara derecha (más
oscura): una proyección oblicua con la profundidad hacia arriba-derecha. Encima
va el contorno grueso del canal alrededor de toda la silueta y costuras finas
entre bloques. Colores planos con una variación mínima por bloque (sin
texturas de píxeles: el "look v2" de texturas pixeladas está rechazado y la
biblia prohíbe el pixel art). Nada de assets, texturas ni fuentes de juegos.

Uso: `cubos(ctx, celdas, x0, y0, tam)` con celdas = [(col, fila, rgb), ...];
`mapa(filas, colores)` convierte un dibujo en texto en esa lista.
"""
import math

import cairo

from .formas import GROSOR
from .paleta import TINTA, PAPEL, _hex, mezcla

# Colores de PRUEBA solo para este estilo (la paleta del canal no está decidida).
TIERRA = _hex("#8A5A3C")     # tierra bajo la hierba
MADERA = _hex("#6B4A2F")     # troncos
BLANCO = (1.0, 1.0, 1.0)     # solo para aclarar la cara de arriba

FONDO = 0.34                 # profundidad del cubo (fracción del lado)
ACLARA_ARRIBA = 0.30
OSCURECE_LADO = 0.30


def mapa(filas, colores):
    """filas = ["..XX..", ".XXXX."]; colores = {"X": rgb}. Devuelve [(col, fila, rgb)]."""
    out = []
    for f, fila in enumerate(filas):
        for c, ch in enumerate(fila):
            if ch in colores:
                out.append((c, f, colores[ch]))
    return out


def _variacion(c, f, semilla, var):
    h = ((c * 73856093) ^ (f * 19349663) ^ ((semilla + 7) * 83492791)) & 0xFFFF
    return (h / 0xFFFF - 0.5) * 2 * var


def _cara(ctx, puntos):
    ctx.move_to(*puntos[0])
    for p in puntos[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def cubos(ctx, celdas, x0, y0, tam, fondo=FONDO, grosor=GROSOR, escala_linea=None,
          semilla=0, var=0.04, contorno=True, costura=2.2):
    """Dibuja un grupo de cubos como un solo objeto.
    (x0, y0) = esquina superior izquierda de la cara frontal de la celda (0, 0)."""
    if not celdas:
        return
    k = 1.0 / escala_linea if escala_linea else 1.0
    d = tam * fondo
    ocup = {(c, f) for c, f, _ in celdas}
    traseras, frentes = [], []
    for c, f, rgb in celdas:
        v = _variacion(c, f, semilla, var)
        base = mezcla(rgb, BLANCO, v) if v > 0 else mezcla(rgb, TINTA, -v)
        x, y = x0 + c * tam, y0 + f * tam
        frentes.append(([(x, y), (x + tam, y), (x + tam, y + tam), (x, y + tam)], base))
        if (c, f - 1) not in ocup:
            traseras.append(((c - f, f, 0), [(x, y), (x + d, y - d), (x + tam + d, y - d), (x + tam, y)],
                             mezcla(base, BLANCO, ACLARA_ARRIBA)))
        if (c + 1, f) not in ocup:
            traseras.append(((c - f, f, 1), [(x + tam, y), (x + tam + d, y - d),
                                             (x + tam + d, y + tam - d), (x + tam, y + tam)],
                             mezcla(base, TINTA, OSCURECE_LADO)))
    traseras.sort(key=lambda t: t[0])

    ctx.save()
    ctx.set_line_join(cairo.LINE_JOIN_MITER)
    ctx.set_line_cap(cairo.LINE_CAP_SQUARE)
    # 1) silueta: contorno grueso alrededor de todo el grupo
    if contorno:
        ctx.new_path()
        for _, pts, _c in traseras:
            _cara(ctx, pts)
        for pts, _c in frentes:
            _cara(ctx, pts)
        ctx.set_source_rgb(*TINTA)
        ctx.set_line_width(grosor * 2 * k)
        ctx.stroke_preserve()
        ctx.fill()
    # 2) caras de arriba y laterales (de atrás hacia delante), 3) caras frontales
    for pts, col in [(p, c) for _, p, c in traseras] + frentes:
        ctx.new_path()
        _cara(ctx, pts)
        ctx.set_source_rgb(*col)
        ctx.fill_preserve()
        ctx.set_source_rgb(*mezcla(col, TINTA, 0.55))
        ctx.set_line_width(costura * k)
        ctx.stroke()
    ctx.restore()


def cubo(ctx, x, y, lado, rgb, escala_linea=None, **kw):
    """Un cubo suelto con la cara frontal centrada en (x, y)."""
    if lado <= 0.5:
        return
    cubos(ctx, [(0, 0, rgb)], x - lado / 2, y - lado / 2, lado, escala_linea=escala_linea, **kw)


def losa(ctx, x, y, w, h, rgb, fondo=26, grosor=GROSOR, escala_linea=None):
    """Una caja grande (tarjeta) con la cara frontal centrada en (x, y)."""
    k = 1.0 / escala_linea if escala_linea else 1.0
    x0, y0 = x - w / 2, y - h / 2
    d = fondo
    arriba = [(x0, y0), (x0 + d, y0 - d), (x0 + w + d, y0 - d), (x0 + w, y0)]
    lado = [(x0 + w, y0), (x0 + w + d, y0 - d), (x0 + w + d, y0 + h - d), (x0 + w, y0 + h)]
    frente = [(x0, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0, y0 + h)]
    ctx.save()
    ctx.set_line_join(cairo.LINE_JOIN_MITER)
    ctx.new_path()
    for pts in (arriba, lado, frente):
        _cara(ctx, pts)
    ctx.set_source_rgb(*TINTA)
    ctx.set_line_width(grosor * 2 * k)
    ctx.stroke_preserve()
    ctx.fill()
    for pts, col in ((arriba, mezcla(rgb, BLANCO, ACLARA_ARRIBA)), (lado, mezcla(rgb, TINTA, OSCURECE_LADO)),
                     (frente, rgb)):
        ctx.new_path()
        _cara(ctx, pts)
        ctx.set_source_rgb(*col)
        ctx.fill_preserve()
        ctx.set_source_rgb(*mezcla(col, TINTA, 0.55))
        ctx.set_line_width(2.2 * k)
        ctx.stroke()
    ctx.restore()


def celdas_de_linea(puntos, tam):
    """Celdas (col, fila) de una rejilla de lado `tam` que recorre una polilínea,
    en orden y conectadas por los lados (los saltos en diagonal se vuelven escalón)."""
    out = []
    for (xa, ya), (xb, yb) in zip(puntos, puntos[1:]):
        n = max(1, int(math.hypot(xb - xa, yb - ya) / (tam / 4)))
        for i in range(n + 1):
            t = i / n
            c = int(math.floor((xa + (xb - xa) * t) / tam))
            f = int(math.floor((ya + (yb - ya) * t) / tam))
            if out and out[-1] == (c, f):
                continue
            if out and out[-1][0] != c and out[-1][1] != f:
                out.append((c, out[-1][1]))
            out.append((c, f))
    return out


def alto_en(puntos, x):
    """Altura y de una línea quebrada (borde superior de una colina) en la x dada."""
    if x <= puntos[0][0]:
        (xa, ya), (xb, yb) = puntos[0], puntos[1]
    elif x >= puntos[-1][0]:
        (xa, ya), (xb, yb) = puntos[-2], puntos[-1]
    else:
        for (xa, ya), (xb, yb) in zip(puntos, puntos[1:]):
            if xa <= x <= xb:
                break
    return ya + (yb - ya) * (x - xa) / ((xb - xa) or 1)


def terreno(borde, x_ini, x_fin, y_base, tam, filas, colores_por_prof):
    """Colina de columnas de cubos. colores_por_prof[i] = color de la fila i bajo
    la superficie (el último se repite). Devuelve (celdas, x0, y0) para `cubos`."""
    celdas = []
    ncol = int(math.ceil((x_fin - x_ini) / tam))
    for c in range(ncol):
        xc = x_ini + (c + 0.5) * tam
        tope = int(round((alto_en(borde, xc) - y_base) / tam))
        for f in range(max(0, tope), filas):
            prof = f - tope
            col = colores_por_prof[min(prof, len(colores_por_prof) - 1)]
            celdas.append((c, f, col))
    return celdas, x_ini, y_base
