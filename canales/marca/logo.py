"""Logo de la marca "Voxel How": una lupa en vector plano con un cubo isométrico dentro.

- La lupa y el cubo son iguales en los 4 canales; solo cambia el color primario de fondo.
- El cubo se ve desde una esquina (3 caras visibles), sin texturas: cada cara es un color plano.
- Pensado para foto de perfil: todo cabe dentro del círculo con el que recortan YouTube,
  Instagram, Facebook y TikTok.

Uso (desde la raíz del repo):
    .venv\\Scripts\\python.exe -I canales\\marca\\logo.py            # SVG + PNG 1024 de cada canal y variante
    .venv\\Scripts\\python.exe -I canales\\marca\\logo.py --tam 800

Salida: canales/marca/logos/voxelhow_<canal>_<variante>.svg/.png y revision_logos.png
(hoja con el recorte circular, para comparar). Los PNG no entran en git; los SVG sí.
"""
import argparse
import math
import os

import cairo

AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(AQUI, "logos")

# Color primario de fondo por canal (propuesta 2026-11-28; cámbialo aquí).
CANALES = {
    "historia": "#F5B700",        # amarillo
    "que_pasaria_si": "#E0332B",  # rojo
    "salud": "#22A447",           # verde
    "ciencia": "#2563EB",         # azul (Fun Fact)
}
NOMBRES = {
    "historia": "History",
    "que_pasaria_si": "What if",
    "salud": "Health",
    "ciencia": "Fun Fact",
}

TINTA = "#1B1E2B"   # aro, mango y contornos
LENTE = "#FFF7E8"   # cristal de la lupa
BRILLO = "#FFFFFF"  # reflejo del cristal

# Variantes del cubo: "color" = tonos del color del canal; "blanco" = neutro, igual en todos.
VARIANTES = ("color", "blanco")

# Geometría en un lienzo de 1000 × 1000 (se escala al tamaño pedido).
CENTRO_LUPA = 408.0   # x = y; deja la lupa y el mango centrados en diagonal
R_EXT = 255.0         # radio exterior del aro
ARO = 52.0            # grosor del aro
CUBO = 142.0          # del centro del cubo a cada vértice
ESCALA = 1.10        # tamaño de toda la lupa respecto al lienzo (1 = el de arriba)
CONTORNO = 13.0       # contorno del cubo


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def mezcla(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def caras_cubo(base, variante):
    if variante == "blanco":
        return rgb("#FFFFFF"), rgb("#D9DDE6"), rgb("#A7AEBE")
    c = rgb(base)
    return mezcla(c, (1, 1, 1), 0.45), c, mezcla(c, (0, 0, 0), 0.30)


def rect_redondeado(cr, x0, y0, x1, y1, r):
    cr.new_sub_path()
    cr.arc(x1 - r, y0 + r, r, -math.pi / 2, 0)
    cr.arc(x1 - r, y1 - r, r, 0, math.pi / 2)
    cr.arc(x0 + r, y1 - r, r, math.pi / 2, math.pi)
    cr.arc(x0 + r, y0 + r, r, math.pi, 3 * math.pi / 2)
    cr.close_path()


def dibuja(cr, canal, variante):
    fondo = CANALES[canal]
    cr.set_source_rgb(*rgb(fondo))
    cr.paint()
    cr.translate(500, 500)
    cr.scale(ESCALA, ESCALA)
    cr.translate(-500, -500)
    cx = cy = CENTRO_LUPA
    r_in = R_EXT - ARO

    # Mango a 45°, hacia abajo a la derecha: casquillo ancho y mango redondeado.
    cr.save()
    cr.translate(cx, cy)
    cr.rotate(math.pi / 4)
    cr.set_source_rgb(*rgb(TINTA))
    rect_redondeado(cr, R_EXT - 16, -58, R_EXT + 58, 58, 14)
    cr.fill()
    rect_redondeado(cr, R_EXT + 40, -46, R_EXT + 262, 46, 46)
    cr.fill()
    cr.restore()

    # Cristal y aro.
    cr.arc(cx, cy, r_in, 0, 2 * math.pi)
    cr.set_source_rgb(*rgb(LENTE))
    cr.fill()
    cr.arc(cx, cy, r_in + ARO / 2, 0, 2 * math.pi)
    cr.set_line_width(ARO)
    cr.set_source_rgb(*rgb(TINTA))
    cr.stroke()

    # Reflejo: un arco corto arriba a la izquierda.
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.arc(cx, cy, r_in - 32, math.radians(198), math.radians(246))
    cr.set_line_width(20)
    cr.set_source_rgb(*rgb(BRILLO))
    cr.stroke()

    # Cubo isométrico visto desde una esquina.
    s = CUBO
    k = s * math.cos(math.radians(30))
    arriba = (cx, cy - s)
    sup_izq, sup_der = (cx - k, cy - s / 2), (cx + k, cy - s / 2)
    centro = (cx, cy)
    inf_izq, inf_der = (cx - k, cy + s / 2), (cx + k, cy + s / 2)
    abajo = (cx, cy + s)
    claro, medio, oscuro = caras_cubo(fondo, variante)
    caras = (
        ((arriba, sup_der, centro, sup_izq), claro),
        ((sup_izq, centro, abajo, inf_izq), medio),
        ((centro, sup_der, inf_der, abajo), oscuro),
    )
    cr.set_line_join(cairo.LINE_JOIN_ROUND)
    cr.set_line_width(CONTORNO)
    for puntos, color in caras:
        cr.move_to(*puntos[0])
        for p in puntos[1:]:
            cr.line_to(*p)
        cr.close_path()
        cr.set_source_rgb(*color)
        cr.fill_preserve()
        cr.set_source_rgb(*rgb(TINTA))
        cr.stroke()


def genera(canal, variante, tam):
    base = os.path.join(SALIDA, f"voxelhow_{canal}_{variante}")
    svg = cairo.SVGSurface(base + ".svg", tam, tam)
    cr = cairo.Context(svg)
    cr.scale(tam / 1000, tam / 1000)
    dibuja(cr, canal, variante)
    svg.finish()
    png = cairo.ImageSurface(cairo.FORMAT_ARGB32, tam, tam)
    cr = cairo.Context(png)
    cr.scale(tam / 1000, tam / 1000)
    dibuja(cr, canal, variante)
    png.write_to_png(base + ".png")
    return png


def hoja_revision(imagenes, tam):
    """Una fila por variante, una columna por canal, con el recorte circular de perfil."""
    lado, margen, rotulo = 300, 30, 40
    cols, filas = len(CANALES), len(VARIANTES)
    ancho = cols * lado + (cols + 1) * margen + 140
    alto = filas * (lado + rotulo) + (filas + 1) * margen + rotulo + 120
    hoja = cairo.ImageSurface(cairo.FORMAT_ARGB32, ancho, alto)
    cr = cairo.Context(hoja)
    cr.set_source_rgb(0.93, 0.93, 0.93)
    cr.paint()
    cr.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(22)
    cr.set_source_rgb(*rgb(TINTA))
    for j, canal in enumerate(CANALES):
        x = 140 + margen + j * (lado + margen)
        cr.move_to(x + 10, margen + 22)
        cr.show_text(NOMBRES[canal])
    for i, variante in enumerate(VARIANTES):
        y = rotulo + margen + i * (lado + rotulo + margen)
        cr.set_source_rgb(*rgb(TINTA))
        cr.move_to(margen, y + lado / 2)
        cr.show_text(f"cubo {variante}")
        for j, canal in enumerate(CANALES):
            x = 140 + margen + j * (lado + margen)
            cr.save()
            cr.arc(x + lado / 2, y + lado / 2, lado / 2, 0, 2 * math.pi)
            cr.clip()
            cr.translate(x, y)
            cr.scale(lado / tam, lado / tam)
            cr.set_source_surface(imagenes[(canal, variante)], 0, 0)
            cr.paint()
            cr.restore()
    # Fila final: tamaño real de avatar en comentarios (40 px) y en la lista de canales (88 px).
    y = alto - 110
    cr.set_source_rgb(*rgb(TINTA))
    cr.move_to(margen, y + 50)
    cr.show_text("40 / 88 px")
    x = 140 + margen
    for variante in VARIANTES:
        for canal in CANALES:
            for d in (40, 88):
                cr.save()
                cr.arc(x + d / 2, y + 44, d / 2, 0, 2 * math.pi)
                cr.clip()
                cr.translate(x, y + 44 - d / 2)
                cr.scale(d / tam, d / tam)
                patron = cairo.SurfacePattern(imagenes[(canal, variante)])
                patron.set_filter(cairo.FILTER_GOOD)
                cr.set_source(patron)
                cr.paint()
                cr.restore()
                x += d + 12
        x += 30
    ruta = os.path.join(SALIDA, "revision_logos.png")
    hoja.write_to_png(ruta)
    return ruta


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tam", type=int, default=1024, help="lado en píxeles (YouTube pide 800 o más)")
    args = ap.parse_args()
    os.makedirs(SALIDA, exist_ok=True)
    imagenes = {(c, v): genera(c, v, args.tam) for c in CANALES for v in VARIANTES}
    print(hoja_revision(imagenes, args.tam))


if __name__ == "__main__":
    main()
