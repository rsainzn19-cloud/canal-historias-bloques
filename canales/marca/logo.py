"""Logo de la marca "Voxel How": una lupa en vector plano con un cubo isométrico dentro.

- La lupa y el cubo son iguales en los 4 canales; solo cambia el color primario de cada canal.
- El cubo se ve desde una esquina (3 caras visibles), sin texturas y **sin contorno**: su forma
  sale solo del sombreado, con tres tonos planos del color del canal (arriba claro, izquierda el
  color tal cual, derecha oscuro). Elegido por el colaborador el 2026-11-29.
- Pensado para foto de perfil: todo cabe dentro del círculo con el que recortan YouTube,
  Instagram, Facebook y TikTok.

Uso (desde la raíz del repo):
    .venv\\Scripts\\python.exe -I canales\\marca\\logo.py            # SVG + PNG 1024 de cada canal
    .venv\\Scripts\\python.exe -I canales\\marca\\logo.py --tam 800
    .venv\\Scripts\\python.exe -I canales\\marca\\logo.py --idiomas es en pt de

Salida:
- canales/marca/logos/voxelhow_<canal>.svg/.png y revision_logos.png (hoja con el recorte circular
  a tamaño grande y a 40/88 px).
- **Foto de perfil** en la carpeta de cada canal: canales/<canal>/foto_perfil.svg/.png (1200 px).
  El logo va en un círculo y, fuera del círculo, un cuadrado de un tono algo más oscuro del mismo
  color: si al subirla el recorte queda un poco grande o movido, asoma ese tono y no un borde
  blanco. revision_perfiles.png en logos/ simula un recorte bien hecho y dos mal hechos.
- **Versión por idioma** (opción B, elegida 2026-11-29): el código del idioma (ES, PT, DE…)
  impreso en grueso en la cara izquierda del cubo, en isométrico, con la fuente Anton, en un tono
  mucho más oscuro (o más claro) del mismo color. El inglés es la versión por defecto: sin código.
  --idiomas es en pt de dibuja esas versiones en la hoja logos/revision_idiomas.png (no escribe
  nada en las carpetas de los canales).
Los PNG no entran en git; los SVG sí.
"""
import argparse
import math
import os

import sys

import cairo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python -I no añade la carpeta
from glifos import FuenteTTF, caja_texto, traza_texto  # noqa: E402

AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(AQUI, "logos")

# Color primario por canal (2026-11-28; cámbialo aquí). Es el fondo y el color del cubo.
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

TINTA = "#1B1E2B"   # aro y mango
LENTE = "#FFF7E8"   # cristal de la lupa
BRILLO = "#FFFFFF"  # reflejo del cristal

# Sombreado del cubo: sin contorno, los saltos entre caras tienen que ser marcados.
CARA_CLARA = 0.50   # arriba: el color mezclado con blanco
CARA_OSCURA = 0.34  # derecha: el color mezclado con negro

# Geometría en un lienzo de 1000 × 1000 (se escala al tamaño pedido).
CENTRO_LUPA = 408.0   # x = y; deja la lupa y el mango centrados en diagonal
R_EXT = 255.0         # radio exterior del aro
ARO = 52.0            # grosor del aro
CUBO = 150.0          # del centro del cubo a cada vértice
ESCALA = 1.10         # tamaño de toda la lupa respecto al lienzo

# Foto de perfil: radio del círculo del logo (lienzo de 1000) y cuánto se oscurece el cuadrado de fuera.
CANALES_DIR = os.path.dirname(AQUI)
R_PERFIL = 440.0
BORDE_OSCURO = 0.15   # el color del canal mezclado con este tanto de negro
TAM_PERFIL = 1200     # px; el círculo queda en ~1056 px, por encima de los 800 que pide YouTube

# Código de idioma en la cara izquierda del cubo.
FUENTE_ANTON = os.path.join(CANALES_DIR, "ciencia", "codigo", "fuentes", "Anton-Regular.ttf")
COD_ANCHO = 0.74      # ancho máximo del código, en fracción de la arista del cubo
COD_ALTO = 0.56       # alto máximo
COD_GROSOR = 0.008    # trazo fino alrededor de cada letra: engorda sin cerrar los huecos
COD_ESPACIO = 0.08    # separación extra entre letras, en fracción del cuadratín
IDIOMA_BASE = "en"    # el inglés es la foto por defecto: sin código
COD_OSCURO = 0.68     # tono oscuro del código: el color del canal mezclado con este tanto de negro
COD_CLARO = 0.82      # tono claro: mezclado con este tanto de blanco
_fuente = None


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def mezcla(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def fuente_codigo():
    """Anton (OFL), la fuente de los rótulos, leída del .ttf (ver glifos.py). Si falta, None."""
    global _fuente
    if _fuente is None:
        _fuente = FuenteTTF(FUENTE_ANTON) if os.path.exists(FUENTE_ANTON) else False
        if not _fuente:
            print("Aviso: falta Anton (canales/ciencia/codigo/fuentes/README.md); uso Impact.")
    return _fuente or None


def luminancia(c):
    lin = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contraste(a, b):
    la, lb = sorted((luminancia(a), luminancia(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def color_codigo(c):
    """Un tono mucho más oscuro o más claro del mismo color: el que más contraste dé sobre la cara."""
    oscuro, claro = mezcla(c, (0, 0, 0), COD_OSCURO), mezcla(c, (1, 1, 1), COD_CLARO)
    return max((oscuro, claro), key=lambda t: contraste(t, c))


def codigo_en_cara(cr, idioma, c, cx, cy, s):
    """Escribe el código en la cara izquierda del cubo, en su plano isométrico."""
    texto = idioma.upper()
    k = s * math.cos(math.radians(30))
    cr.save()
    cr.translate(cx - k / 2, cy + s / 4)  # centro de la cara izquierda
    # eje x a lo largo de la arista superior de la cara (30° hacia abajo), eje y vertical
    cr.transform(cairo.Matrix(math.cos(math.radians(30)), 0.5, 0, 1, 0, 0))
    fuente = fuente_codigo()
    if fuente:
        x0, y0, x1, y1 = caja_texto(fuente, texto, COD_ESPACIO)
        esc = min(COD_ANCHO * s / (x1 - x0), COD_ALTO * s / (y1 - y0))
        traza_texto(cr, fuente, texto, -(x0 + x1) / 2 * esc, (y0 + y1) / 2 * esc, esc, COD_ESPACIO)
    else:
        cr.select_font_face("Impact", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
        cr.set_font_size(100)
        ext = cr.text_extents(texto)
        cr.set_font_size(100 * min(COD_ANCHO * s / ext.width, COD_ALTO * s / ext.height))
        ext = cr.text_extents(texto)
        cr.move_to(-ext.width / 2 - ext.x_bearing, -ext.height / 2 - ext.y_bearing)
        cr.text_path(texto)
    cr.set_source_rgb(*color_codigo(c))
    cr.fill_preserve()
    cr.set_line_width(COD_GROSOR * s)
    cr.set_line_join(cairo.LINE_JOIN_ROUND)
    cr.stroke()
    cr.restore()


def rect_redondeado(cr, x0, y0, x1, y1, r):
    cr.new_sub_path()
    cr.arc(x1 - r, y0 + r, r, -math.pi / 2, 0)
    cr.arc(x1 - r, y1 - r, r, 0, math.pi / 2)
    cr.arc(x0 + r, y1 - r, r, math.pi / 2, math.pi)
    cr.arc(x0 + r, y0 + r, r, math.pi, 3 * math.pi / 2)
    cr.close_path()


def poligono(cr, puntos):
    cr.move_to(*puntos[0])
    for p in puntos[1:]:
        cr.line_to(*p)
    cr.close_path()


def dibuja(cr, canal, idioma=None):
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

    # Cubo isométrico visto desde una esquina, sin contorno.
    s = CUBO
    k = s * math.cos(math.radians(30))
    arriba, centro, abajo = (cx, cy - s), (cx, cy), (cx, cy + s)
    sup_izq, sup_der = (cx - k, cy - s / 2), (cx + k, cy - s / 2)
    inf_izq, inf_der = (cx - k, cy + s / 2), (cx + k, cy + s / 2)
    c = rgb(fondo)
    claro, medio, oscuro = mezcla(c, (1, 1, 1), CARA_CLARA), c, mezcla(c, (0, 0, 0), CARA_OSCURA)
    # Primero el hexágono entero, para que no asome una línea del cristal entre caras.
    poligono(cr, (arriba, sup_der, inf_der, abajo, inf_izq, sup_izq))
    cr.set_source_rgb(*medio)
    cr.fill()
    for puntos, color in (
        ((arriba, sup_der, centro, sup_izq), claro),
        ((sup_izq, centro, abajo, inf_izq), medio),
        ((centro, sup_der, inf_der, abajo), oscuro),
    ):
        poligono(cr, puntos)
        cr.set_source_rgb(*color)
        cr.fill()
    if idioma and idioma != IDIOMA_BASE:
        codigo_en_cara(cr, idioma, c, cx, cy, s)


def dibuja_perfil(cr, canal, idioma=None):
    """Cuadrado de un tono más oscuro y, dentro, el logo entero recortado en un círculo."""
    cr.set_source_rgb(*mezcla(rgb(CANALES[canal]), (0, 0, 0), BORDE_OSCURO))
    cr.paint()
    cr.save()
    cr.arc(500, 500, R_PERFIL, 0, 2 * math.pi)
    cr.clip()
    cr.translate(500, 500)
    cr.scale(2 * R_PERFIL / 1000, 2 * R_PERFIL / 1000)
    cr.translate(-500, -500)
    dibuja(cr, canal, idioma)
    cr.restore()


def imagen_perfil(canal, tam, idioma=None):
    png = cairo.ImageSurface(cairo.FORMAT_ARGB32, tam, tam)
    cr = cairo.Context(png)
    cr.scale(tam / 1000, tam / 1000)
    dibuja_perfil(cr, canal, idioma)
    return png


def genera_perfil(canal, tam, idioma=None):
    nombre = f"foto_perfil_{idioma}" if idioma else "foto_perfil"
    base = os.path.join(CANALES_DIR, canal, nombre)
    svg = cairo.SVGSurface(base + ".svg", tam, tam)
    cr = cairo.Context(svg)
    cr.scale(tam / 1000, tam / 1000)
    dibuja_perfil(cr, canal, idioma)
    svg.finish()
    png = imagen_perfil(canal, tam, idioma)
    png.write_to_png(base + ".png")
    return png


def circulo_perfil(cr, imagen, tam, x, y, d):
    """La foto de perfil recortada justo por el círculo del logo, como la muestra la plataforma."""
    cr.save()
    cr.arc(x + d / 2, y + d / 2, d / 2, 0, 2 * math.pi)
    cr.clip()
    f = d / (2 * R_PERFIL / 1000 * tam)
    cr.translate(x + d / 2, y + d / 2)
    cr.scale(f, f)
    cr.translate(-tam / 2, -tam / 2)
    patron = cairo.SurfacePattern(imagen)
    patron.set_filter(cairo.FILTER_GOOD)
    cr.set_source(patron)
    cr.paint()
    cr.restore()


def hoja_idiomas(imagenes, idiomas, tam):
    """Una fila por canal, una columna por idioma: el círculo grande y, al lado, a 88 px."""
    lado, margen, izq = 220, 24, 130
    celda = lado + 10 + 88 + margen
    ancho = izq + len(idiomas) * celda + margen
    alto = 44 + len(CANALES) * (lado + margen) + margen
    hoja = cairo.ImageSurface(cairo.FORMAT_ARGB32, ancho, alto)
    cr = cairo.Context(hoja)
    cr.set_source_rgb(0.93, 0.93, 0.93)
    cr.paint()
    cr.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(20)
    cr.set_source_rgb(*rgb(TINTA))
    for j, idioma in enumerate(idiomas):
        cr.move_to(izq + j * celda + lado / 2 - 12, 32)
        cr.show_text(idioma.upper())
    for i, canal in enumerate(CANALES):
        y = 44 + margen + i * (lado + margen)
        cr.set_source_rgb(*rgb(TINTA))
        cr.move_to(margen, y + lado / 2)
        cr.show_text(NOMBRES[canal])
        for j, idioma in enumerate(idiomas):
            x = izq + j * celda
            circulo_perfil(cr, imagenes[(canal, idioma)], tam, x, y, lado)
            circulo_perfil(cr, imagenes[(canal, idioma)], tam, x + lado + 10, y + (lado - 88) / 2, 88)
    ruta = os.path.join(SALIDA, "revision_idiomas.png")
    hoja.write_to_png(ruta)
    return ruta


def hoja_perfiles(perfiles, tam):
    """Fila 1: la foto tal cual. Filas 2-4: el círculo que recorta la plataforma, bien colocado,
    demasiado grande y movido, para ver que fuera del logo nunca asoma blanco."""
    lado, margen, izq = 260, 26, 200
    cols = len(CANALES)
    recortes = (
        ("la foto", None),
        ("recorte justo", (0.0, 0.0, 2 * R_PERFIL / 1000)),
        ("recorte grande", (0.0, 0.0, 0.97)),
        ("recorte movido", (0.035, -0.03, 0.90)),
    )
    ancho = izq + cols * (lado + margen)
    alto = 40 + len(recortes) * (lado + margen) + margen
    hoja = cairo.ImageSurface(cairo.FORMAT_ARGB32, ancho, alto)
    cr = cairo.Context(hoja)
    cr.set_source_rgb(1, 1, 1)  # fondo blanco: así se vería un borde blanco si lo hubiera
    cr.paint()
    cr.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(20)
    cr.set_source_rgb(*rgb(TINTA))
    for j, canal in enumerate(CANALES):
        cr.move_to(izq + j * (lado + margen) + 8, 30)
        cr.show_text(NOMBRES[canal])
    for i, (rotulo, recorte) in enumerate(recortes):
        y = 40 + margen + i * (lado + margen)
        cr.set_source_rgb(*rgb(TINTA))
        cr.move_to(margen, y + lado / 2)
        cr.show_text(rotulo)
        for j, canal in enumerate(CANALES):
            x = izq + j * (lado + margen)
            cr.save()
            if recorte is None:
                cr.rectangle(x, y, lado, lado)
                cr.clip()
                cr.translate(x, y)
                cr.scale(lado / tam, lado / tam)
            else:
                dx, dy, frac = recorte  # centro desplazado y lado del recorte, en fracción de la foto
                cr.arc(x + lado / 2, y + lado / 2, lado / 2, 0, 2 * math.pi)
                cr.clip()
                f = lado / (frac * tam)
                cr.translate(x + lado / 2, y + lado / 2)
                cr.scale(f, f)
                cr.translate(-tam * (0.5 + dx), -tam * (0.5 + dy))
            patron = cairo.SurfacePattern(perfiles[canal])
            patron.set_filter(cairo.FILTER_GOOD)
            cr.set_source(patron)
            cr.paint()
            cr.restore()
    ruta = os.path.join(SALIDA, "revision_perfiles.png")
    hoja.write_to_png(ruta)
    return ruta


def genera(canal, tam):
    base = os.path.join(SALIDA, f"voxelhow_{canal}")
    svg = cairo.SVGSurface(base + ".svg", tam, tam)
    cr = cairo.Context(svg)
    cr.scale(tam / 1000, tam / 1000)
    dibuja(cr, canal)
    svg.finish()
    png = cairo.ImageSurface(cairo.FORMAT_ARGB32, tam, tam)
    cr = cairo.Context(png)
    cr.scale(tam / 1000, tam / 1000)
    dibuja(cr, canal)
    png.write_to_png(base + ".png")
    return png


def circulo(cr, imagen, tam, x, y, d):
    """Pinta la imagen recortada en círculo, como la muestran las plataformas."""
    cr.save()
    cr.arc(x + d / 2, y + d / 2, d / 2, 0, 2 * math.pi)
    cr.clip()
    cr.translate(x, y)
    cr.scale(d / tam, d / tam)
    patron = cairo.SurfacePattern(imagen)
    patron.set_filter(cairo.FILTER_GOOD)
    cr.set_source(patron)
    cr.paint()
    cr.restore()


def hoja_revision(imagenes, tam):
    """Una columna por canal: el recorte circular grande y, debajo, a 88 y 40 px."""
    lado, margen, rotulo = 300, 30, 40
    cols = len(CANALES)
    ancho = cols * lado + (cols + 1) * margen
    alto = rotulo + lado + 2 * margen + 88 + margen
    hoja = cairo.ImageSurface(cairo.FORMAT_ARGB32, ancho, alto)
    cr = cairo.Context(hoja)
    cr.set_source_rgb(0.93, 0.93, 0.93)
    cr.paint()
    cr.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(22)
    cr.set_source_rgb(*rgb(TINTA))
    for j, canal in enumerate(CANALES):
        x = margen + j * (lado + margen)
        cr.move_to(x + 10, margen + 10)
        cr.show_text(NOMBRES[canal])
        circulo(cr, imagenes[canal], tam, x, rotulo + margen, lado)
        y = rotulo + lado + 2 * margen
        circulo(cr, imagenes[canal], tam, x + 60, y, 88)
        circulo(cr, imagenes[canal], tam, x + 170, y + 24, 40)
    ruta = os.path.join(SALIDA, "revision_logos.png")
    hoja.write_to_png(ruta)
    return ruta


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tam", type=int, default=1024, help="lado en píxeles (YouTube pide 800 o más)")
    ap.add_argument("--idiomas", nargs="*", default=[],
                    help="códigos ISO 639-1 (es en pt de…) para la hoja logos/revision_idiomas.png")
    args = ap.parse_args()
    os.makedirs(SALIDA, exist_ok=True)
    imagenes = {c: genera(c, args.tam) for c in CANALES}
    print(hoja_revision(imagenes, args.tam))
    perfiles = {c: genera_perfil(c, TAM_PERFIL) for c in CANALES}
    print(hoja_perfiles(perfiles, TAM_PERFIL))
    if args.idiomas:
        por_idioma = {(c, i): imagen_perfil(c, TAM_PERFIL, i) for c in CANALES for i in args.idiomas}
        print(hoja_idiomas(por_idioma, args.idiomas, TAM_PERFIL))


if __name__ == "__main__":
    main()
