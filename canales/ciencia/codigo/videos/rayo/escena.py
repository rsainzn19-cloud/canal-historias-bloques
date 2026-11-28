"""Dibujo de cada frame del vídeo 'rayo'. Todo en función del beat B (float).

Escenas (beats):
  EXTERIOR  0-16   tormenta sobre una colina; rayo; gancho; título; zoom a la nube
  INTERIOR  16-38  dentro de la nube: aire que sube, hielo y graupel chocan y se cargan
  EXTERIOR  38-64  nube cargada, suelo +, voltios, líder, golpe de retorno, 50,000 °F, zoom al canal
  AIRE      64-80  el aire junto al canal se calienta, estalla -> TRUENO
  EXTERIOR  80-96  rayo lejano, cuenta 1-2-3, llega el trueno, regla 3 s ≈ 1 km, recarga, gancho
"""
import math
import random

import cairo

import linea_tiempo as L
from biblioteca import curvas as C
from biblioteca import formas as F
from biblioteca import texto as T
from biblioteca.grano import superficie_grano
from biblioteca.paleta import (TINTA, PAPEL, MORADO, CIELO, AMARILLO, ROJO, AZUL,
                               VERDE, mezcla)

W, H = 1080, 1920
R = L.R
_GRANO = None

CIELO_ALTO = mezcla(MORADO, TINTA, 0.35)      # el único degradado: el cielo
COLINA_LEJOS = mezcla(MORADO, TINTA, 0.22)

NUBE = (540, 860, 820, 440)                   # cx, cy, w, h (mundo exterior)
RAYO = [(560, 1000), (602, 1068), (574, 1118), (640, 1196), (614, 1246),
        (680, 1322), (658, 1372), (720, 1446)]
RAYO_LEJOS = [(800, 990), (850, 1070), (830, 1120), (900, 1200), (885, 1250), (950, 1330),
              (940, 1380), (990, 1470)]   # cae lejos, a la derecha; la casa está a la izquierda
ARBOL = (720, 1520)
CASA = (300, 1640)
MAS_NUBE = [(380, 700), (480, 660), (600, 660), (700, 700)]
MENOS_NUBE = [(390, 920), (490, 950), (600, 950), (700, 920)]
MAS_SUELO = [(160, 1700), (470, 1660), (880, 1690), (1000, 1760)]


def grano():
    global _GRANO
    if _GRANO is None:
        _GRANO = superficie_grano(W, H, opacidad=0.032)
    return _GRANO


# ---------------------------------------------------------------- utilidades
def kf(B, claves, ease=C.suave):
    """Interpolación por tramos de claves [(beat, valor_o_tupla), ...]."""
    if B <= claves[0][0]:
        return claves[0][1]
    for (b0, v0), (b1, v1) in zip(claves, claves[1:]):
        if B <= b1:
            s = ease(C.tramo(B, b0, b1))
            if isinstance(v0, tuple):
                return tuple(a + (b - a) * s for a, b in zip(v0, v1))
            return v0 + (v1 - v0) * s
    return claves[-1][1]


def escala_texto(B, b_in, b_out, dur_in=0.5, dur_out=0.25):
    """Pop 0 -> 110 % -> 100 % en b_in; salida limpia (encoge) en b_out."""
    if B < b_in or B >= b_out + dur_out:
        return 0.0
    s = C.pop((B - b_in) / dur_in)
    if B >= b_out:
        s *= 1 - C.entra((B - b_out) / dur_out)
    return s


def pop_obj(B, b_in, dur=0.5):
    if B < b_in:
        return 0.0
    return C.rebote(C.tramo(B, b_in, b_in + dur), 2.2)


def insignia(ctx, x, y, signo, r=30, escala=1.0, k=1.0):
    """Carga: círculo rojo con '+' o azul con '−' (dibujado, no tipografía)."""
    if escala <= 0.01:
        return
    r *= escala
    F.figura(ctx, F.circulo(x, y, r), ROJO if signo == "+" else AZUL, escala_linea=k)
    ctx.save()
    ctx.set_source_rgb(*PAPEL)
    a, g = r * 0.55, r * 0.17
    F.rect_redondo(x - a, y - g, 2 * a, 2 * g, g)(ctx)
    ctx.fill()
    if signo == "+":
        F.rect_redondo(x - g, y - a, 2 * g, 2 * a, g)(ctx)
        ctx.fill()
    ctx.restore()


def sol(ctx, x, y, r, B):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(B * 0.15)
    for i in range(8):
        a = i * math.pi / 4
        F.figura(ctx, F.poligono([(math.cos(a - 0.2) * r * 1.15, math.sin(a - 0.2) * r * 1.15),
                                  (math.cos(a) * r * 1.65, math.sin(a) * r * 1.65),
                                  (math.cos(a + 0.2) * r * 1.15, math.sin(a + 0.2) * r * 1.15)]),
                 AMARILLO, grosor=5, sombra=False)
    F.figura(ctx, F.circulo(0, 0, r), AMARILLO)
    ctx.restore()


def camara(ctx, cx, cy, z, giro=0.0):
    ctx.translate(W / 2, H / 2)
    ctx.scale(z, z)
    ctx.rotate(giro)
    ctx.translate(-cx, -cy)


def a_pantalla(px, py, cx, cy, z, giro=0.0):
    dx, dy = px - cx, py - cy
    c, s = math.cos(giro), math.sin(giro)
    return W / 2 + z * (c * dx - s * dy), H / 2 + z * (s * dx + c * dy)


def destello(B):
    """Cuánto se aclara el cielo (cambio de color plano, sin brillo)."""
    v = 0.0
    for b0, f in ((0, 1.0), (L.GOLPE_2, 1.0), (L.DESTELLO, 0.55), (96, 1.0)):
        d = B - b0
        if 0 <= d < 1.0:
            if b0 in (0, L.GOLPE_2, 96) and 0.25 <= d < 0.375:   # parpadeo
                continue
            v = max(v, f * (1 - C.sale(d / 1.0)))
    return v


# ---------------------------------------------------------------- EXTERIOR
def cam_exterior(B):
    if B < 8:
        return 540, 960, 1 + 0.03 * C.suave(B / 8), 0.0
    if B < 16:
        s = C.tramo(B, 8, 16)
        e = s ** 2.2
        z = math.exp(math.log(1.03) + (math.log(11) - math.log(1.03)) * e)
        return 540, 960 + (860 - 960) * C.suave(min(1, s * 1.6)), z, 0.0
    if B < 41:
        s = C.sale(C.tramo(B, 38, 41))
        z = math.exp(math.log(11) * (1 - s))
        return 540, 860 + 100 * s, z, 0.0
    if B < 60:
        return 540, 960, 1 + 0.03 * C.suave(C.tramo(B, 41, 52)), 0.0
    if B < 64:
        s = C.tramo(B, 60, 64)
        e = s ** 2.0
        z = math.exp(math.log(1.03) + (math.log(15) - math.log(1.03)) * e)
        px, py = 647, 1284
        giro = math.atan2(680 - 614, 1322 - 1246) * C.suave(s)
        q = C.suave(min(1, s * 1.5))
        return 540 + (px - 540) * q, 960 + (py - 960) * q, z, giro
    if B < 82:
        s = C.sale(C.tramo(B, 80, 82))
        return 540, 960, 2.4 + (1 - 2.4) * s, 0.0
    return 540, 960, 1.0, 0.0


def dibuja_exterior(ctx, B):
    cx, cy, z, giro = cam_exterior(B)
    k = z
    fl = destello(B)
    # cielo con el único degradado suave
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *mezcla(CIELO_ALTO, PAPEL, fl * 0.8))
    g.add_color_stop_rgb(1, *mezcla(MORADO, PAPEL, fl * 0.8))
    ctx.set_source(g)
    ctx.paint()

    # capa de fondo (parallax 0.6): lluvia y colinas lejanas
    zf = 1 + (z - 1) * 0.6
    ctx.save()
    camara(ctx, cx, cy, zf, giro)
    rnd = random.Random(3)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(70):
        x0 = rnd.uniform(-200, 1300)
        v = rnd.uniform(0.9, 1.3)
        y0 = (rnd.uniform(0, 2000) + B * 160 * v) % 2100 - 100
        if y0 > 1500:
            continue
        F.linea(ctx, [(x0, y0), (x0 - 18, y0 + 58)], mezcla(MORADO, CIELO, 0.55), 5, escala_linea=zf)
    F.figura(ctx, F.poligono([(-300, 1560), (120, 1440), (420, 1500), (700, 1420), (1000, 1480),
                              (1400, 1440), (1400, 2200), (-300, 2200)]),
             COLINA_LEJOS, sombra=False, escala_linea=zf)
    ctx.restore()

    # capa media: nube, rayo
    ctx.save()
    camara(ctx, cx, cy, z, giro)
    ncx, ncy, nw, nh = NUBE
    bob = 6 * math.sin(B * math.pi / 4)
    lat = C.latido(B, 0.012)
    ctx.save()
    ctx.translate(ncx, ncy + bob)
    ctx.scale(lat, lat)
    F.nube_union(ctx, 0, 0, nw, nh, PAPEL, escala_linea=k * lat)
    ctx.restore()
    _rayos(ctx, B, k)
    ctx.restore()

    # capa frontal (parallax 1.15): colina, árbol, casa
    zc = 1 + (z - 1) * 1.15
    ctx.save()
    camara(ctx, cx, cy, zc, giro)
    F.figura(ctx, F.poligono([(-200, 1640), (200, 1580), (560, 1560), (900, 1590),
                              (1300, 1650), (1300, 2300), (-200, 2300)]), VERDE, escala_linea=zc)
    _arbol(ctx, B, zc)
    _casa(ctx, B, zc)
    ctx.restore()

    _cargas_exterior(ctx, B, cx, cy, z, giro, bob)
    _anillo_sonido(ctx, B)


def _arbol(ctx, B, k):
    x, y = ARBOL
    aplasta = 0.0
    for b0 in (0, L.GOLPE_2, 96):
        d = B - b0
        if 0 <= d < 1:
            aplasta = max(aplasta, math.sin(d * math.pi * 2) * math.exp(-d * 4) * 0.12)
    sx, sy = 1 + aplasta, 1 - aplasta
    ctx.save()
    ctx.translate(x, y + 40)
    ctx.scale(sx, sy * C.latido(B, 0.015))
    F.figura(ctx, F.rect_redondo(-16, -110, 32, 120, 8), TINTA, escala_linea=k)
    for dx, dy, r in ((-42, -120, 52), (40, -125, 50), (0, -165, 62)):
        F.figura(ctx, F.circulo(dx, dy, r), VERDE, escala_linea=k)
    ctx.restore()


def _casa(ctx, B, k):
    x, y = CASA
    F.figura(ctx, F.rect_redondo(x - 80, y - 90, 160, 110, 10), PAPEL, escala_linea=k)
    F.figura(ctx, F.poligono([(x - 105, y - 82), (x, y - 170), (x + 105, y - 82)]), ROJO, escala_linea=k)
    luz = AMARILLO if (B % 4) < 2 or B > 80 else mezcla(AMARILLO, PAPEL, 0.3)
    F.figura(ctx, F.rect_redondo(x - 50, y - 60, 40, 40, 6), luz, sombra=False, grosor=5, escala_linea=k)
    F.figura(ctx, F.rect_redondo(x + 14, y - 50, 40, 70, 6), MORADO, sombra=False, grosor=5, escala_linea=k)


def _rayos(ctx, B, k):
    # rayo del gancho (beat 0) y golpe de retorno (52-64, momento congelado)
    vis = False
    d0 = B % 96
    if d0 < 1.75 and not (0.25 <= d0 < 0.375 or 1.0 <= d0 < 1.125):
        vis = True    # el rayo del gancho dura ~0,9 s con dos parpadeos
    if L.GOLPE_2 <= B < 64:
        d = B - L.GOLPE_2
        parp = any(0 <= B - p < 0.125 for p in L.PARPADEO)
        vis = not parp
        if d < 0.75 and 0.25 <= d < 0.375:
            vis = False
    if vis:
        ancho = 46 * (1 + 0.06 * math.exp(-((B % 1) * 6)))
        F.figura(ctx, F.zigzag_rayo(RAYO, ancho), AMARILLO, escala_linea=k)
    # líder escalonado (invisible en la realidad; aquí dibujado para verlo)
    if L.LIDER[0] <= B < L.GOLPE_2:
        paso = int((B - L.LIDER[0]) * 2)
        sub = C.sale(((B - L.LIDER[0]) * 2) % 1 / 0.5)
        frac = min(0.82, (paso + sub) / 8 * 0.82)
        pts = F.parcial(RAYO, frac)
        F.linea(ctx, pts, TINTA, 24, escala_linea=k)
        F.linea(ctx, pts, CIELO, 11, escala_linea=k)
        # ramitas
        rnd = random.Random(5)
        for i, p in enumerate(pts[1:-1]):
            dx = rnd.choice((-1, 1)) * rnd.uniform(30, 60)
            q = [(p[0], p[1]), (p[0] + dx, p[1] + 40), (p[0] + dx * 1.4, p[1] + 70)]
            F.linea(ctx, q, TINTA, 17, escala_linea=k)
            F.linea(ctx, q, CIELO, 7, escala_linea=k)
        # serpentina que sube del árbol
        if B >= L.SERPENTINA:
            s = C.sale(C.tramo(B, L.SERPENTINA, L.GOLPE_2))
            p0 = RAYO[-1]
            p1 = (p0[0] + (RAYO[-2][0] - p0[0]) * s, p0[1] + (RAYO[-2][1] - p0[1]) * s)
            F.linea(ctx, [p0, p1], TINTA, 24, escala_linea=k)
            F.linea(ctx, [p0, p1], ROJO, 11, escala_linea=k)
    # rayo lejano de la cuenta
    d = B - L.DESTELLO
    if 0 <= d < 0.75 and not (0.25 <= d < 0.375):
        F.figura(ctx, F.zigzag_rayo(RAYO_LEJOS, 30), AMARILLO, escala_linea=k)


def _cargas_exterior(ctx, B, cx, cy, z, giro, bob):
    """Insignias de carga en la nube y el suelo (tamaño fijo en pantalla)."""
    def pos(p, capa=1.0):
        zz = 1 + (z - 1) * capa
        return a_pantalla(p[0], p[1] + (bob if capa == 1.0 else 0), cx, cy, zz, giro)

    lat = C.latido(B)
    # 1) llegada desde el interior (38-40.5): mezcla de posición de pantalla
    if 38 <= B < 52:
        w = C.suave(C.tramo(B, 38, 40.5))
        for i in range(4):
            a = _pos_int_final("hielo", i)
            b = pos(MAS_NUBE[i])
            insignia(ctx, a[0] + (b[0] - a[0]) * w, a[1] + (b[1] - a[1]) * w, "+",
                     r=34 + (26 - 34) * w, escala=lat)
            a = _pos_int_final("graupel", i)
            b = pos(MENOS_NUBE[i])
            insignia(ctx, a[0] + (b[0] - a[0]) * w, a[1] + (b[1] - a[1]) * w, "−",
                     r=34 + (26 - 34) * w, escala=lat)
        for i, b0 in enumerate(L.SUELO_MAS):
            x, y = pos(MAS_SUELO[i], 1.15)
            insignia(ctx, x, y, "+", r=26, escala=pop_obj(B, b0) * lat)
    # 2) el golpe las neutraliza (52-53): encogen
    if 52 <= B < 53:
        s = 1 - C.entra(C.tramo(B, 52, 52.5))
        for i in range(4):
            insignia(ctx, *pos(MAS_NUBE[i]), "+", r=26, escala=s)
            insignia(ctx, *pos(MENOS_NUBE[i]), "−", r=26, escala=s)
            insignia(ctx, *pos(MAS_SUELO[i], 1.15), "+", r=26, escala=s)
    # 3) recarga al final (92-96) que sigue en el beat 0 del bucle
    if B >= 92 or B < 0.5:
        Bw = B if B >= 92 else B + 96
        fin = 1 - C.entra(C.tramo(Bw, 96, 96.5))
        for j, b0 in enumerate(L.RECARGA_MAS):
            for i in (2 * j, 2 * j + 1):
                insignia(ctx, *pos(MAS_NUBE[i]), "+", r=26, escala=pop_obj(Bw, b0) * fin * lat)
        for j, b0 in enumerate(L.RECARGA_MENOS):
            for i in (2 * j, 2 * j + 1):
                insignia(ctx, *pos(MENOS_NUBE[i]), "−", r=26, escala=pop_obj(Bw, b0) * fin * lat)


def _anillo_sonido(ctx, B):
    """El sonido del rayo lejano viaja hacia la casa (80 -> 86)."""
    d = B - L.DESTELLO
    if 0 <= d < 6.5:
        x0, y0 = RAYO_LEJOS[-1]
        objetivo = math.hypot(CASA[0] - x0, CASA[1] - y0) + 160
        r = objetivo * min(1.0, d / 6.0)
        grosor = 24 if d < 6 else 24 * (1 - (d - 6) / 0.5)
        for rr in (r, r - 40, r - 80):
            if rr <= 0 or grosor <= 0:
                continue
            ctx.new_path()
            ctx.arc(x0, y0, rr, math.pi * 0.82, math.pi * 2.1)
            ctx.set_source_rgb(*TINTA)
            ctx.set_line_width(grosor + 8)
            ctx.stroke()
            ctx.arc(x0, y0, rr, math.pi * 0.82, math.pi * 2.1)
            ctx.set_source_rgb(*PAPEL)
            ctx.set_line_width(grosor * 0.4)
            ctx.stroke()


# ---------------------------------------------------------------- INTERIOR
PUNTOS_CHOQUE = [(330, 960), (740, 820), (380, 1300), (760, 1220)]
FILA_ARRIBA = [(190, 700), (420, 640), (660, 640), (890, 700)]
FILA_ABAJO = [(190, 1400), (420, 1460), (660, 1460), (890, 1400)]
D_TOQUE = (58, -58)


def _claves_hielo(i):
    P = PUNTOS_CHOQUE[i]
    t = L.CHOQUES[i]
    ini = (P[0] - D_TOQUE[0] - 140, P[1] - D_TOQUE[1] + 220)
    toque = (P[0] - D_TOQUE[0], P[1] - D_TOQUE[1])
    rebota = (P[0] - 110, P[1] - 90)
    sube0 = L.SUBE_HIELO + 0.25 * i
    return [(L.CRISTALES[i], ini), (t, toque), (t + 0.6, rebota), (sube0, rebota),
            (sube0 + 1.5, FILA_ARRIBA[i])]


def _claves_graupel(i):
    P = PUNTOS_CHOQUE[i]
    t = L.CHOQUES[i]
    ini = (P[0] + D_TOQUE[0] + 150, P[1] + D_TOQUE[1] - 240)
    toque = (P[0] + D_TOQUE[0], P[1] + D_TOQUE[1])
    rebota = (P[0] + 110, P[1] + 100)
    baja0 = L.BAJA_GRAUPEL + 0.25 * i
    return [(L.GRAUPEL[i], ini), (t, toque), (t + 0.6, rebota), (baja0, rebota),
            (baja0 + 1.5, FILA_ABAJO[i])]


def _pos_int_final(tipo, i):
    return FILA_ARRIBA[i] if tipo == "hielo" else FILA_ABAJO[i]


def _kf_mixto(B, claves):
    """Llegada al choque con suave; rebote con overshoot; resto suave."""
    if B <= claves[0][0]:
        return claves[0][1]
    for j, ((b0, v0), (b1, v1)) in enumerate(zip(claves, claves[1:])):
        if B <= b1:
            ease = C.rebote if j in (1, 3) else C.suave
            if j == 0:
                ease = lambda s: C.suave(s) ** 1.3  # se acelera hacia el choque
            s = ease(C.tramo(B, b0, b1))
            return tuple(a + (b - a) * s for a, b in zip(v0, v1))
    return claves[-1][1]


def dibuja_interior(ctx, B):
    ctx.set_source_rgb(*PAPEL)
    ctx.paint()
    lat = C.latido(B)
    # entrada: continúa el zoom (todo crece desde el centro en 16-17)
    zin = 1 + 1.6 * (1 - C.sale(C.tramo(B, 16, 17.5)))
    # fondo: motas de hielo que suben (parallax lento)
    rnd = random.Random(9)
    ctx.save()
    ctx.translate(W / 2, H / 2)
    ctx.scale(zin, zin)
    ctx.translate(-W / 2, -H / 2)
    for i in range(46):
        x = rnd.uniform(0, W)
        y = (rnd.uniform(0, H) - B * 40 * rnd.uniform(0.6, 1.2)) % (H + 100) - 50
        F.figura(ctx, F.circulo(x, y, rnd.uniform(5, 9)), CIELO, grosor=4, sombra=False)
    # flechas de aire que sube (se dibujan 16-18, se van en 36)
    sal = 1 - C.entra(C.tramo(B, 23.5, 24.25))
    for j, (x, yb) in enumerate(((250, 1500), (540, 1350), (830, 1500))):
        s = C.suave(C.tramo(B, L.FLECHAS + 0.5 * j, L.FLECHAS + 0.5 * j + 1.5))
        if s <= 0.01 or sal <= 0.01:
            continue
        sube = 60 * math.sin(B * math.pi / 2 + j)          # suben y bajan con el compás
        y0 = yb + sube
        y1 = y0 - 520 * s * sal
        F.figura(ctx, F.flecha(x, y0, x, y1, ancho=46, punta=90), MORADO)
    ctx.restore()

    # partículas
    for i in range(4):
        _hielo(ctx, B, i, lat)
        _graupel(ctx, B, i, lat)
    # chispas en cada choque
    for i, t in enumerate(L.CHOQUES):
        d = B - t
        if 0 <= d < 0.8:
            P = PUNTOS_CHOQUE[i]
            for a in range(7):
                ang = a * 2 * math.pi / 7 + i
                r = 30 + 120 * C.sale(d / 0.8)
                tam = 22 * (1 - C.entra(d / 0.8))
                F.figura(ctx, F.estrella(P[0] + math.cos(ang) * r, P[1] + math.sin(ang) * r,
                                         tam, tam * 0.45, 4, ang), AMARILLO, grosor=5, sombra=False)
    # nubecillas de primer plano en los bordes (parallax rápido)
    ctx.save()
    zf = 1 + 3.0 * (1 - C.sale(C.tramo(B, 16, 17.5)))
    ctx.translate(W / 2, H / 2)
    ctx.scale(zf, zf)
    ctx.translate(-W / 2, -H / 2)
    for (x, y, r, fase) in ((-40, 300, 150, 0), (1120, 520, 170, 1), (-60, 1560, 190, 2),
                            (1130, 1780, 170, 3), (1100, 1180, 120, 4)):
        yy = y + 14 * math.sin(B * math.pi / 4 + fase)
        F.figura(ctx, F.circulo(x, yy, r), PAPEL)
    ctx.restore()


def _hielo(ctx, B, i, lat):
    b_in = L.CRISTALES[i]
    if B < b_in:
        return
    x, y = _kf_mixto(B, _claves_hielo(i))
    x += 8 * math.sin(B * 1.3 + i)
    esc = pop_obj(B, b_in) * lat
    desaparece = 1 - C.entra(C.tramo(B, L.FUERA_INT, L.FUERA_INT + 1))
    esc_cuerpo = esc * desaparece
    if esc_cuerpo > 0.01:
        F.figura(ctx, F.estrella(x, y, 78 * esc_cuerpo, 42 * esc_cuerpo, 6, B * 0.3 + i), CIELO)
        F.figura(ctx, F.hexagono(x, y, 24 * esc_cuerpo, B * 0.3 + i), PAPEL, grosor=6, sombra=False)
    if B >= L.CARGA_MAS[i]:
        e = pop_obj(B, L.CARGA_MAS[i]) * lat
        off = (58, -58) if B < L.FUERA_INT else (58 * desaparece, -58 * desaparece)
        insignia(ctx, x + off[0], y + off[1], "+", r=34, escala=e)


def _graupel(ctx, B, i, lat):
    b_in = L.GRAUPEL[i]
    if B < b_in:
        return
    x, y = _kf_mixto(B, _claves_graupel(i))
    x += 8 * math.sin(B * 1.1 + i * 2)
    esc = pop_obj(B, b_in) * lat
    desaparece = 1 - C.entra(C.tramo(B, L.FUERA_INT, L.FUERA_INT + 1))
    e2 = esc * desaparece
    if e2 > 0.01:
        F.figura(ctx, F.grumo(x, y, 86 * e2, semilla=i, giro=B * 0.2), PAPEL)
        rnd = random.Random(i)
        for _ in range(4):
            a = rnd.uniform(0, 6.28) + B * 0.2
            rr = rnd.uniform(14, 46) * e2
            F.figura(ctx, F.circulo(x + math.cos(a) * rr, y + math.sin(a) * rr, 10 * e2), CIELO,
                     grosor=4, sombra=False)
    if B >= L.CARGA_MENOS[i]:
        e = pop_obj(B, L.CARGA_MENOS[i]) * lat
        off = (66, 58) if B < L.FUERA_INT else (66 * desaparece, 58 * desaparece)
        insignia(ctx, x + off[0], y + off[1], "−", r=34, escala=e)


# ---------------------------------------------------------------- AIRE
def dibuja_aire(ctx, B):
    ctx.set_source_rgb(*MORADO)
    ctx.paint()
    lat = C.latido(B)
    # al final la escena se aleja (78-80) hacia el exterior
    z = 1 - 0.45 * C.entra(C.tramo(B, L.FUERA_AIRE, 80))
    ctx.save()
    ctx.translate(W / 2, H / 2)
    ctx.scale(z, z)
    ctx.translate(-W / 2, -H / 2)
    # ondas de sonido: anillos que salen en el estallido y en cada beat del giro
    salidas = [L.ESTALLIDO] + [L.GIRO_1 + k for k in range(7)]
    for b0 in salidas:
        d = B - b0
        if 0 <= d < 2.5:
            r = 200 + 900 * C.sale(d / 2.5)
            g = 30 * (1 - d / 2.5)
            ctx.new_path()
            ctx.arc(W / 2, H / 2, r, 0, 2 * math.pi)
            ctx.set_source_rgb(*TINTA)
            ctx.set_line_width(g + 14)
            ctx.stroke()
            ctx.arc(W / 2, H / 2, r, 0, 2 * math.pi)
            ctx.set_source_rgb(*PAPEL)
            ctx.set_line_width(g)
            ctx.stroke()
    # moléculas de aire
    expande = 0.0
    if B >= L.ESTALLIDO:
        expande = 150 * C.rebote(C.tramo(B, L.ESTALLIDO, L.ESTALLIDO + 1.5), 1.4)
    for lado in (-1, 1):
        for j in range(3):
            off = 250 + j * 125
            calor_b = L.CALOR[min(j + 1, len(L.CALOR) - 1)]
            caliente = C.suave(C.tramo(B, calor_b, calor_b + 0.5))
            col = mezcla(CIELO, ROJO, caliente)
            for fila in range(15):
                y = 40 + fila * 135 + (67 if j % 2 else 0)
                vib = (6 + 14 * caliente) * math.sin(B * math.pi * 2 + fila * 1.7 + j)
                onda = 0.0
                if B >= L.GIRO_1:
                    onda = 26 * math.sin((B - L.GIRO_1) * 2 * math.pi - j * 0.9)
                x = W / 2 + lado * (off + expande * (1 - 0.38 * j) + onda * (1 - 0.3 * j)) + vib * lado * 0.6
                F.figura(ctx, F.circulo(x, y, 40 * lat), col)
    # el canal del rayo (vertical tras el giro de cámara), se enfría al final
    ancho = 360 * (1 - 0.35 * C.suave(C.tramo(B, 74, 79)))
    col = AMARILLO
    pts = []
    for fila in range(13):
        y = -40 + fila * 170
        dx = (-1) ** fila * 26
        pts.append((W / 2 + dx, y))
    F.figura(ctx, F.zigzag_rayo(pts, ancho), col)
    ctx.restore()


# ---------------------------------------------------------------- TEXTOS
def textos(ctx, B):
    # gancho: entra en 94 (final del bucle) y se queda hasta 8
    Bw = B + 96 if B < L.GANCHO_FUERA else B
    s = escala_texto(Bw, L.GANCHO, L.GANCHO_FUERA + 96)
    T.pon(ctx, "HOTTER THAN\nTHE [AMARILLO:SUN]", 176, W / 2, 300, s)
    s = escala_texto(B, L.SUB_5X, L.GANCHO_FUERA)
    if s > 0:
        w, h = T.medida("~5× ITS SURFACE", 84)
        T.pon(ctx, "~5× ITS SURFACE", 84, W / 2 + 42, 545, s)
        e = pop_obj(B, L.SUB_5X + 1) * C.latido(B, 0.04) * min(1.0, s / 1.0)
        if e > 0.01:
            ctx.save()
            ctx.translate(W / 2 - w / 2 - 20, 545)
            ctx.scale(e, e)
            sol(ctx, 0, 0, 38, B)
            ctx.restore()
    T.pon(ctx, "HOW DOES\n[AMARILLO:LIGHTNING] FORM?", 136, W / 2, 310,
          escala_texto(B, L.TITULO, L.TITULO_FUERA))
    # interior
    T.pon(ctx, "[MORADO:RISING] AIR", 100, W / 2, 300, escala_texto(B, L.ETQ_AIRE, 19.75))
    T.pon(ctx, "[CIELO:ICE CRYSTALS]", 96, W / 2, 250, escala_texto(B, L.ETQ_HIELO, 23.75))
    T.pon(ctx, "+ SOFT HAIL (GRAUPEL)", 76, W / 2, 365, escala_texto(B, L.ETQ_GRAUPEL, 23.75))
    T.pon(ctx, "THEY [AMARILLO:COLLIDE]...", 110, W / 2, 300, escala_texto(B, L.ETQ_CHOCAN, 27.75))
    T.pon(ctx, "...AND SWAP\n[AMARILLO:CHARGE]", 110, W / 2, 300, escala_texto(B, L.ETQ_CARGA, 31.75))
    T.pon(ctx, "LIGHT ICE [ROJO:+] RISES", 92, W / 2, 250, escala_texto(B, L.SUBE_HIELO, 35.75))
    T.pon(ctx, "HEAVY HAIL [AZUL:−] SINKS", 92, W / 2, 370, escala_texto(B, L.BAJA_GRAUPEL, 35.75))
    # exterior cargado
    T.pon(ctx, "THE GROUND\nTURNS [ROJO:+]", 110, W / 2, 300, escala_texto(B, L.ETQ_SUELO, 43.75))
    _tarjeta_voltios(ctx, B)
    T.pon(ctx, "A SPARK [CIELO:ZIGZAGS] DOWN", 96, W / 2, 300, escala_texto(B, L.LIDER[0], 51.75))
    _tarjeta_temp(ctx, B)
    # aire
    T.pon(ctx, "HEATED IN MILLIONTHS\nOF A SECOND", 96, W / 2, 300, escala_texto(B, L.ETQ_CALOR, 67.75))
    T.pon(ctx, "...SO IT [ROJO:EXPLODES]\nOUTWARD", 104, W / 2, 300, escala_texto(B, L.ETQ_ESTALLA, 71.75))
    T.pon(ctx, "THAT BLAST IS", 112, W / 2, 270, escala_texto(B, L.GIRO_1, L.FUERA_AIRE))
    s = escala_texto(B, L.GIRO_2, L.FUERA_AIRE, dur_in=0.6)
    T.pon(ctx, "[AMARILLO:THUNDER!]", 250, W / 2, 470, s * C.latido(B, 0.035))
    # cuenta
    T.pon(ctx, "SEE A FLASH?\n[AMARILLO:COUNT!]", 120, W / 2, 300, escala_texto(B, L.DESTELLO, 87.75))
    for n, b0 in enumerate(L.CUENTA):
        s = escala_texto(B, b0, b0 + 1.75)
        if n == 2 and B >= b0:   # el "3" se aplasta con el trueno
            d = B - b0
            s *= 1 + 0.12 * math.sin(d * math.pi * 3) * math.exp(-d * 2)
        T.pon(ctx, str(n + 1), 300, W / 2, 1270, s)
    _tarjeta_regla(ctx, B)


def _tarjeta(ctx, B, b_in, b_out, y, h):
    s = escala_texto(B, b_in, b_out)
    if s <= 0:
        return 0.0
    ctx.save()
    ctx.translate(W / 2, y)
    ctx.scale(s, s)
    F.figura(ctx, F.rect_redondo(-470, -h / 2, 940, h, 36), PAPEL)
    ctx.restore()
    return s


def _cuenta(B, b0, pasos, objetivo):
    k = min(pasos, int(max(0, B - b0) * 2) + 1)
    return objetivo * C.suave(k / pasos)


def _tarjeta_voltios(ctx, B):
    b0, fuera = L.VOLTIOS, 47.75
    s = _tarjeta(ctx, B, b0, fuera, 330, 400)
    if s <= 0:
        return
    v = int(round(_cuenta(B, b0, 5, 1_000_000_000), -6))
    T.pon(ctx, "UP TO", 72, W / 2, 330 - 125 * s, s, color=PAPEL)
    T.pon(ctx, f"[AMARILLO:{v:,}]", 140, W / 2, 330, s)
    T.pon(ctx, "VOLTS", 84, W / 2, 330 + 130 * s, s)


def _tarjeta_temp(ctx, B):
    b0, fuera = L.TEMP, 61.75
    s = _tarjeta(ctx, B, b0, fuera, 330, 380)
    if s <= 0:
        return
    v = int(round(_cuenta(B, b0, 5, 50_000), -3))
    T.pon(ctx, f"[ROJO:~{v:,}°F]", 170, W / 2, 300, s * C.latido(B, 0.02))
    T.pon(ctx, "ABOUT 27,800 °C", 66, W / 2, 330 + 120 * s, escala_texto(B, L.TEMP_C, fuera))


def _tarjeta_regla(ctx, B):
    s = _tarjeta(ctx, B, L.REGLA_KM, L.REGLA_FUERA, 330, 330)
    if s <= 0:
        return
    T.pon(ctx, "3 SECONDS ≈ [AMARILLO:1 KM]", 100, W / 2, 330 - 62 * s, s)
    T.pon(ctx, "5 SECONDS ≈ [AMARILLO:1 MILE]", 100, W / 2, 330 + 70 * s,
          escala_texto(B, L.REGLA_MILLA, L.REGLA_FUERA))


# ---------------------------------------------------------------- FRAME
def dibuja(ctx, B):
    B = B % 96
    if 16 <= B < 38:
        dibuja_interior(ctx, B)
    elif 64 <= B < 80:
        dibuja_aire(ctx, B)
    else:
        dibuja_exterior(ctx, B)
    textos(ctx, B)
    ctx.set_source_surface(grano(), 0, 0)
    ctx.paint()


def frame_bytes(i):
    sup, ctx = F.lienzo(W, H)
    dibuja(ctx, R.beat_de_frame(i))
    sup.flush()
    return bytes(sup.get_data())


def frame_beat(B):
    sup, ctx = F.lienzo(W, H)
    dibuja(ctx, B)
    sup.flush()
    return bytes(sup.get_data())
