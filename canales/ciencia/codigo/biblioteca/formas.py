"""Formas vectoriales con el estilo del canal (biblia §5):
relleno plano, contorno grueso oscuro con uniones redondas, sombra plana
desplazada en color tinta (nunca difuminada). Todo con pycairo."""
import math
import cairo

from .paleta import TINTA

GROSOR = 7.0              # px a 1080 de ancho (biblia: 6-8 px)
SOMBRA = (7.0, 9.0)       # desplazamiento de la sombra plana


def lienzo(ancho=1080, alto=1920):
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, ancho, alto)
    ctx = cairo.Context(sup)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    return sup, ctx


def figura(ctx, trazo, relleno, contorno=TINTA, grosor=GROSOR, sombra=True,
           alfa=1.0, escala_linea=None):
    """Dibuja una figura: `trazo(ctx)` construye el camino (sin rellenar).
    El grosor del contorno se mantiene constante en pantalla aunque haya zoom
    (escala_linea = zoom actual del contexto, para compensar)."""
    if alfa <= 0.001:
        return
    k = 1.0 / escala_linea if escala_linea else 1.0
    if sombra:
        ctx.save()
        ctx.translate(SOMBRA[0] * k, SOMBRA[1] * k)
        trazo(ctx)
        ctx.set_source_rgba(*contorno, alfa)
        ctx.fill_preserve()
        ctx.set_line_width(grosor * k)
        ctx.stroke()
        ctx.restore()
    trazo(ctx)
    if relleno is not None:
        ctx.set_source_rgba(*relleno, alfa)
        ctx.fill_preserve()
    ctx.set_source_rgba(*contorno, alfa)
    ctx.set_line_width(grosor * k)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.stroke()


# ---------- constructores de caminos ----------
def circulo(x, y, r):
    def t(ctx):
        ctx.new_path()
        ctx.arc(x, y, max(r, 0.01), 0, 2 * math.pi)
        ctx.close_path()
    return t


def rect_redondo(x, y, w, h, r):
    def t(ctx):
        ctx.new_path()
        rr = min(r, w / 2, h / 2)
        ctx.arc(x + w - rr, y + rr, rr, -math.pi / 2, 0)
        ctx.arc(x + w - rr, y + h - rr, rr, 0, math.pi / 2)
        ctx.arc(x + rr, y + h - rr, rr, math.pi / 2, math.pi)
        ctx.arc(x + rr, y + rr, rr, math.pi, 3 * math.pi / 2)
        ctx.close_path()
    return t


def poligono(puntos, cerrado=True):
    def t(ctx):
        ctx.new_path()
        ctx.move_to(*puntos[0])
        for p in puntos[1:]:
            ctx.line_to(*p)
        if cerrado:
            ctx.close_path()
    return t


def nube(cx, cy, w, h):
    """Nube de cúmulo 'recortada en papel': base plana redondeada + bultos."""
    bultos = [(-0.36, 0.10, 0.26), (-0.14, -0.18, 0.32), (0.14, -0.26, 0.36),
              (0.38, -0.02, 0.27), (0.0, 0.08, 0.34), (-0.42, 0.24, 0.16),
              (0.44, 0.22, 0.17)]

    def t(ctx):
        ctx.new_path()
        for bx, by, br in bultos:
            ctx.new_sub_path()
            ctx.arc(cx + bx * w, cy + by * h, br * w * 0.62, 0, 2 * math.pi)
        # base (sin new_path, para no borrar los bultos)
        x, y, ww, hh, r = cx - 0.46 * w, cy + 0.02 * h, 0.92 * w, 0.30 * h, 0.15 * h
        ctx.new_sub_path()
        ctx.arc(x + ww - r, y + r, r, -math.pi / 2, 0)
        ctx.arc(x + ww - r, y + hh - r, r, 0, math.pi / 2)
        ctx.arc(x + r, y + hh - r, r, math.pi / 2, math.pi)
        ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
        ctx.close_path()
    return t


def nube_union(ctx, cx, cy, w, h, relleno, escala_linea=None, sombra=True):
    """Una nube como UNA sola silueta: contorno exterior solamente.
    Truco: sombra + contorno grueso de todos los bultos, luego relleno encima."""
    k = 1.0 / escala_linea if escala_linea else 1.0
    tr = nube(cx, cy, w, h)
    ctx.save()
    ctx.set_fill_rule(cairo.FILL_RULE_WINDING)
    if sombra:
        ctx.save()
        ctx.translate(SOMBRA[0] * k, SOMBRA[1] * k)
        tr(ctx)
        ctx.set_source_rgb(*TINTA)
        ctx.set_line_width(GROSOR * 2 * k)
        ctx.stroke_preserve()
        ctx.fill()
        ctx.restore()
    tr(ctx)
    ctx.set_source_rgb(*TINTA)
    ctx.set_line_width(GROSOR * 2 * k)
    ctx.stroke_preserve()
    ctx.set_source_rgb(*relleno)
    ctx.fill()
    ctx.restore()


def hexagono(x, y, r, giro=0.0):
    pts = [(x + r * math.cos(giro + i * math.pi / 3),
            y + r * math.sin(giro + i * math.pi / 3)) for i in range(6)]
    return poligono(pts)


def estrella(x, y, r_ext, r_int, puntas=6, giro=0.0):
    pts = []
    for i in range(puntas * 2):
        r = r_ext if i % 2 == 0 else r_int
        a = giro + i * math.pi / puntas
        pts.append((x + r * math.cos(a), y + r * math.sin(a)))
    return poligono(pts)


def grumo(x, y, r, semilla=0, giro=0.0):
    """Bolita irregular (granizo blando / graupel)."""
    import random
    rnd = random.Random(semilla)
    n = 9
    radios = [r * (0.86 + 0.22 * rnd.random()) for _ in range(n)]

    def t(ctx):
        ctx.new_path()
        pts = [(x + radios[i] * math.cos(giro + 2 * math.pi * i / n),
                y + radios[i] * math.sin(giro + 2 * math.pi * i / n)) for i in range(n)]
        # curva suave por los puntos (Catmull-Rom -> Bézier)
        for i in range(n):
            p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
            if i == 0:
                ctx.move_to(*p1)
            c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
            c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
            ctx.curve_to(*c1, *c2, *p2)
        ctx.close_path()
    return t


def flecha(x0, y0, x1, y1, ancho=26, punta=58):
    """Flecha gruesa de x0,y0 a x1,y1 (como polígono)."""
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy) or 1
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    bx, by = x1 - ux * punta, y1 - uy * punta
    a = ancho / 2
    pts = [(x0 + nx * a, y0 + ny * a), (bx + nx * a, by + ny * a),
           (bx + nx * a * 2.3, by + ny * a * 2.3), (x1, y1),
           (bx - nx * a * 2.3, by - ny * a * 2.3), (bx - nx * a, by - ny * a),
           (x0 - nx * a, y0 - ny * a)]
    return poligono(pts)


def zigzag_rayo(puntos, ancho):
    """Rayo como polígono grueso alrededor de una polilínea."""
    izq, der = [], []
    n = len(puntos)
    for i, (x, y) in enumerate(puntos):
        if i < n - 1:
            dx, dy = puntos[i + 1][0] - x, puntos[i + 1][1] - y
        else:
            dx, dy = x - puntos[i - 1][0], y - puntos[i - 1][1]
        L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L, dx / L
        a = ancho * (1.0 - 0.55 * i / max(n - 1, 1)) / 2
        izq.append((x + nx * a, y + ny * a))
        der.append((x - nx * a, y - ny * a))
    return poligono(izq + der[::-1])


def linea(ctx, puntos, color, grosor, alfa=1.0, escala_linea=None):
    k = 1.0 / escala_linea if escala_linea else 1.0
    ctx.new_path()
    ctx.move_to(*puntos[0])
    for p in puntos[1:]:
        ctx.line_to(*p)
    ctx.set_source_rgba(*color, alfa)
    ctx.set_line_width(grosor * k)
    ctx.stroke()


def parcial(puntos, t):
    """Primer tramo (fracción t por longitud) de una polilínea: dibujo 'draw-on'."""
    if t <= 0:
        return puntos[:1]
    if t >= 1:
        return list(puntos)
    segs = [math.hypot(puntos[i + 1][0] - puntos[i][0], puntos[i + 1][1] - puntos[i][1])
            for i in range(len(puntos) - 1)]
    objetivo = sum(segs) * t
    out = [puntos[0]]
    for i, s in enumerate(segs):
        if objetivo <= s:
            f = objetivo / s if s else 0
            out.append((puntos[i][0] + (puntos[i + 1][0] - puntos[i][0]) * f,
                        puntos[i][1] + (puntos[i + 1][1] - puntos[i][1]) * f))
            return out
        objetivo -= s
        out.append(puntos[i + 1])
    return out
