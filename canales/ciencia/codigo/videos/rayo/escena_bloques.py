"""Variante "bloques" del vídeo 'rayo' (PRUEBA de estilo, 2026-11-28).

Pedida por el colaborador: un aspecto de mundo de bloques, más cerca de la biblia
original del canal de historia, con el MISMO ritmo, los mismos eventos en el beat,
las mismas cámaras, los mismos textos y la misma tipografía (Anton).

Cómo funciona: reutiliza todo escena.py (línea de tiempo, cámaras, textos,
cuentas, tarjetas) y sustituye solo las funciones que DIBUJAN objetos por
versiones hechas de cubos (biblioteca/bloques.py). Importar este módulo activa
la variante; build.py lo usa con `python -I build.py bloques`.
"""
import math
import random

import cairo

import escena as E
import linea_tiempo as L
from biblioteca import bloques as BL
from biblioteca import curvas as C
from biblioteca import formas as F
from biblioteca.paleta import (TINTA, PAPEL, MORADO, CIELO, AMARILLO, ROJO, AZUL,
                               VERDE, mezcla)

W, H = E.W, E.H

NUBE_BLANCA = mezcla(PAPEL, MORADO, 0.05)
NUBE_BAJA = mezcla(PAPEL, MORADO, 0.30)
HOJAS = mezcla(VERDE, TINTA, 0.18)
TIERRA_HONDA = mezcla(BL.TIERRA, TINTA, 0.25)
GRAUPEL = mezcla(PAPEL, TINTA, 0.10)

# ---------------------------------------------------------------- objetos fijos
# Nube: 14 x 6 cubos de 60 px, centrada en (540, 830); la base queda en y ≈ 1010.
NUBE_TAM = 60
NUBE_CELDAS = BL.mapa([
    "...XXXX.XXX...",
    ".XXXXXXXXXXXX.",
    "XXXXXXXXXXXXXX",
    "XXXXXXXXXXXXXX",
    "GGGGGGGGGGGGGG",
    ".GGGGGGGGGGGG.",
], {"X": NUBE_BLANCA, "G": NUBE_BAJA})
NUBE_ORIGEN = (-7 * NUBE_TAM, -3 * NUBE_TAM)
NUBE_CENTRO = (540, 830)

# Colinas: la lejana (capa de fondo) y la de delante, con hierba arriba y tierra debajo.
LEJOS, LEJOS_X0, LEJOS_Y0 = BL.terreno(
    [(-300, 1560), (120, 1440), (420, 1500), (700, 1420), (1000, 1480), (1400, 1440)],
    -320, 1420, 1360, 80, 6, [E.COLINA_LEJOS])
SUELO, SUELO_X0, SUELO_Y0 = BL.terreno(
    [(-200, 1640), (200, 1580), (560, 1560), (900, 1590), (1300, 1650)],
    -270, 1350, 1500, 60, 9, [VERDE, BL.TIERRA, BL.TIERRA, TIERRA_HONDA])

ARBOL_TRONCO = BL.mapa(["X", "X", "X"], {"X": BL.MADERA})
ARBOL_HOJAS = BL.mapa([".XXX.", "XXXXX", "XXXXX", "XXXXX"], {"X": HOJAS})

CASA_FILAS = ["..RR..", ".RRRR.", "RRRRRR", ".WWWW.", ".WYWD.", ".WWWD."]

# Rayos como escaleras de cubos
RAYO_TAM = 32
RAYO_CELDAS = BL.celdas_de_linea(E.RAYO, RAYO_TAM)
_n = len(RAYO_CELDAS)
RAYO_GRUESO = list(RAYO_CELDAS) + [(c + 1, f) for i, (c, f) in enumerate(RAYO_CELDAS)
                                   if i < _n * 0.55 and (c + 1, f) not in RAYO_CELDAS]
LIDER_TAM = 22
LIDER_CELDAS = BL.celdas_de_linea(E.RAYO, LIDER_TAM)
LEJOS_TAM = 26
RAYO_LEJOS_CELDAS = BL.celdas_de_linea(E.RAYO_LEJOS, LEJOS_TAM)


def _ramitas():
    rnd = random.Random(5)
    out = []
    paso = max(1, len(LIDER_CELDAS) // 7)
    for i in range(paso, len(LIDER_CELDAS) - 2, paso):
        c, f = LIDER_CELDAS[i]
        lado = rnd.choice((-1, 1))
        rama = []
        for j in range(1, rnd.randint(3, 5)):
            rama.append((c + lado * j, f + j // 2 + 1))
        out.append((i, rama))
    return out


RAMITAS = _ramitas()


# ---------------------------------------------------------------- piezas
def insignia(ctx, x, y, signo, r=30, escala=1.0, k=1.0):
    """Carga: cubo rojo con '+' o azul con '−' (barras dibujadas, no tipografía)."""
    if escala <= 0.01:
        return
    lado = 1.75 * r * escala
    BL.cubo(ctx, x, y, lado, ROJO if signo == "+" else AZUL, escala_linea=k)
    a, g = lado * 0.30, lado * 0.09
    ctx.save()
    ctx.set_source_rgb(*PAPEL)
    ctx.rectangle(x - a, y - g, 2 * a, 2 * g)
    ctx.fill()
    if signo == "+":
        ctx.rectangle(x - g, y - a, 2 * g, 2 * a)
        ctx.fill()
    ctx.restore()


def sol(ctx, x, y, r, B):
    """Sol de bloques: un cubo amarillo con 8 cubitos alrededor que laten."""
    lat = C.latido(B, 0.06)
    for i in range(8):
        a = i * math.pi / 4
        d = r * 1.55 * lat
        BL.cubo(ctx, x + math.cos(a) * d, y + math.sin(a) * d, r * 0.42, AMARILLO, grosor=4)
    BL.cubo(ctx, x, y, r * 1.5, AMARILLO, grosor=5)


def _tarjeta(ctx, B, b_in, b_out, y, h):
    s = E.escala_texto(B, b_in, b_out)
    if s <= 0:
        return 0.0
    ctx.save()
    ctx.translate(W / 2, y)
    ctx.scale(s, s)
    BL.losa(ctx, -14, 10, 900, h, PAPEL, fondo=28, escala_linea=s)
    ctx.restore()
    return s


# ---------------------------------------------------------------- EXTERIOR
def dibuja_exterior(ctx, B):
    cx, cy, z, giro = E.cam_exterior(B)
    k = z
    fl = E.destello(B)
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *mezcla(E.CIELO_ALTO, PAPEL, fl * 0.8))
    g.add_color_stop_rgb(1, *mezcla(MORADO, PAPEL, fl * 0.8))
    ctx.set_source(g)
    ctx.paint()

    # fondo (parallax 0.6): lluvia en trazos rectos y colinas lejanas de bloques
    zf = 1 + (z - 1) * 0.6
    ctx.save()
    E.camara(ctx, cx, cy, zf, giro)
    rnd = random.Random(3)
    ctx.set_line_cap(cairo.LINE_CAP_BUTT)
    for i in range(70):
        x0 = round(rnd.uniform(-200, 1300) / 12) * 12
        v = rnd.uniform(0.9, 1.3)
        y0 = (rnd.uniform(0, 2000) + B * 160 * v) % 2100 - 100
        if y0 > 1500:
            continue
        F.linea(ctx, [(x0, y0), (x0, y0 + 48)], mezcla(MORADO, CIELO, 0.55), 8, escala_linea=zf)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    BL.cubos(ctx, LEJOS, LEJOS_X0, LEJOS_Y0, 80, escala_linea=zf, semilla=1, var=0.03)
    ctx.restore()

    # capa media: nube de bloques y rayos
    ctx.save()
    E.camara(ctx, cx, cy, z, giro)
    bob = 6 * math.sin(B * math.pi / 4)
    lat = C.latido(B, 0.012)
    ctx.save()
    ctx.translate(NUBE_CENTRO[0], NUBE_CENTRO[1] + bob)
    ctx.scale(lat, lat)
    BL.cubos(ctx, NUBE_CELDAS, NUBE_ORIGEN[0], NUBE_ORIGEN[1], NUBE_TAM, escala_linea=k * lat, semilla=2)
    ctx.restore()
    _rayos(ctx, B, k)
    ctx.restore()

    # delante (parallax 1.15): suelo de bloques, árbol y casa
    zc = 1 + (z - 1) * 1.15
    ctx.save()
    E.camara(ctx, cx, cy, zc, giro)
    BL.cubos(ctx, SUELO, SUELO_X0, SUELO_Y0, 60, escala_linea=zc, semilla=3)
    _arbol(ctx, B, zc)
    _casa(ctx, B, zc)
    ctx.restore()

    E._cargas_exterior(ctx, B, cx, cy, z, giro, bob)
    _anillo_sonido(ctx, B)


def _arbol(ctx, B, k):
    x, y = E.ARBOL[0], 1560
    aplasta = 0.0
    for b0 in (0, L.GOLPE_2, 96):
        d = B - b0
        if 0 <= d < 1:
            aplasta = max(aplasta, math.sin(d * math.pi * 2) * math.exp(-d * 4) * 0.12)
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(1 + aplasta, (1 - aplasta) * C.latido(B, 0.015))
    BL.cubos(ctx, ARBOL_TRONCO, -20, -120, 40, escala_linea=k, semilla=4)
    BL.cubos(ctx, ARBOL_HOJAS, -100, -280, 40, escala_linea=k, semilla=5)
    ctx.restore()


def _casa(ctx, B, k):
    luz = AMARILLO if (B % 4) < 2 or B > 80 else mezcla(AMARILLO, PAPEL, 0.3)
    celdas = BL.mapa(CASA_FILAS, {"R": ROJO, "W": PAPEL, "Y": luz, "D": MORADO})
    BL.cubos(ctx, celdas, E.CASA[0] - 120, 1320, 40, escala_linea=k, semilla=6)


def _rayos(ctx, B, k):
    vis = False
    d0 = B % 96
    if d0 < 1.75 and not (0.25 <= d0 < 0.375 or 1.0 <= d0 < 1.125):
        vis = True
    if L.GOLPE_2 <= B < 64:
        d = B - L.GOLPE_2
        parp = any(0 <= B - p < 0.125 for p in L.PARPADEO)
        vis = not parp
        if d < 0.75 and 0.25 <= d < 0.375:
            vis = False
    if vis:
        celdas = [(c, f, AMARILLO) for c, f in RAYO_GRUESO]
        BL.cubos(ctx, celdas, 0, 0, RAYO_TAM, escala_linea=k, semilla=7, var=0.02)
    # líder escalonado: un escalón de cubos por corchea
    if L.LIDER[0] <= B < L.GOLPE_2:
        paso = int((B - L.LIDER[0]) * 2)
        sub = C.sale(((B - L.LIDER[0]) * 2) % 1 / 0.5)
        frac = min(0.82, (paso + sub) / 8 * 0.82)
        n = max(1, int(len(LIDER_CELDAS) * frac))
        celdas = [(c, f, CIELO) for c, f in LIDER_CELDAS[:n]]
        for i, rama in RAMITAS:
            if i < n:
                celdas += [(c, f, CIELO) for c, f in rama]
        BL.cubos(ctx, celdas, 0, 0, LIDER_TAM, escala_linea=k, semilla=8, var=0.02)
        if B >= L.SERPENTINA:
            s = C.sale(C.tramo(B, L.SERPENTINA, L.GOLPE_2))
            p0 = E.RAYO[-1]
            p1 = (p0[0] + (E.RAYO[-2][0] - p0[0]) * s, p0[1] + (E.RAYO[-2][1] - p0[1]) * s)
            celdas = [(c, f, ROJO) for c, f in BL.celdas_de_linea([p0, p1], LIDER_TAM)]
            BL.cubos(ctx, celdas, 0, 0, LIDER_TAM, escala_linea=k, semilla=9, var=0.02)
    d = B - L.DESTELLO
    if 0 <= d < 0.75 and not (0.25 <= d < 0.375):
        celdas = [(c, f, AMARILLO) for c, f in RAYO_LEJOS_CELDAS]
        BL.cubos(ctx, celdas, 0, 0, LEJOS_TAM, escala_linea=k, semilla=10, var=0.02)


def _anillo_sonido(ctx, B):
    """El sonido del rayo lejano viaja hacia la casa (80 -> 86) como arcos de bloques."""
    d = B - L.DESTELLO
    if not (0 <= d < 6.5):
        return
    x0, y0 = E.RAYO_LEJOS[-1]
    objetivo = math.hypot(E.CASA[0] - x0, E.CASA[1] - y0) + 160
    r = objetivo * min(1.0, d / 6.0)
    esc = 1.0 if d < 6 else max(0.0, 1 - (d - 6) / 0.5)   # se encoge al llegar
    if esc <= 0.02:
        return
    rej = 24
    for rr in (r, r - 70):
        if rr <= 20:
            continue
        n = int(rr * 1.28 * math.pi / 20) + 2
        pts = [(x0 + rr * math.cos(math.pi * 0.82 + math.pi * 1.28 * i / n),
                y0 + rr * math.sin(math.pi * 0.82 + math.pi * 1.28 * i / n)) for i in range(n + 1)]
        celdas = list(dict.fromkeys(BL.celdas_de_linea(pts, rej)))
        if esc < 1.0:
            # al llegar a la casa el arco se deshace desde los extremos
            quita = int(len(celdas) * (1 - esc) / 2)
            celdas = celdas[quita:len(celdas) - quita]
        BL.cubos(ctx, [(c, f, PAPEL) for c, f in celdas], 0, 0, rej, semilla=13, var=0.02)


# ---------------------------------------------------------------- INTERIOR
HIELO = BL.mapa([
    "...X...",
    ".X.X.X.",
    "..XXX..",
    "XXXCXXX",
    "..XXX..",
    ".X.X.X.",
    "...X...",
], {"X": CIELO, "C": PAPEL})
GRUMO_FILAS = [".XXX.", "XXXXX", "XXXXX", "XXXXX", ".XXX."]
TROZOS_NUBE = BL.mapa([".XX.", "XXXX", "XXXX", ".XX."], {"X": NUBE_BLANCA})


def _flecha_bloques(ctx, x, y_base, y_punta, tam, rgb):
    """Flecha gorda hacia arriba hecha de cubos: punta escalonada (2-4-6-8-10) y fuste de 4."""
    largo = y_base - y_punta
    if largo < tam * 0.5:
        return
    punta = ["....XX....", "...XXXX...", "..XXXXXX..", ".XXXXXXXX.", "XXXXXXXXXX"]
    filas = punta[:max(1, min(5, int(largo // tam)))]
    filas += ["...XXXX..."] * int(max(0, largo - 5 * tam) // tam)
    celdas = BL.mapa(filas, {"X": rgb})
    BL.cubos(ctx, celdas, x - 5 * tam, y_punta, tam, semilla=11)


def dibuja_interior(ctx, B):
    ctx.set_source_rgb(*NUBE_BLANCA)
    ctx.paint()
    lat = C.latido(B)
    zin = 1 + 1.6 * (1 - C.sale(C.tramo(B, 16, 17.5)))
    rnd = random.Random(9)
    ctx.save()
    ctx.translate(W / 2, H / 2)
    ctx.scale(zin, zin)
    ctx.translate(-W / 2, -H / 2)
    # motas de hielo: cuadraditos que suben
    for i in range(46):
        x = rnd.uniform(0, W)
        y = (rnd.uniform(0, H) - B * 40 * rnd.uniform(0.6, 1.2)) % (H + 100) - 50
        t = rnd.uniform(10, 16)
        F.figura(ctx, F.poligono([(x - t / 2, y - t / 2), (x + t / 2, y - t / 2),
                                  (x + t / 2, y + t / 2), (x - t / 2, y + t / 2)]),
                 CIELO, grosor=4, sombra=False)
    # aire que sube: flechas de cubos
    sal = 1 - C.entra(C.tramo(B, 23.5, 24.25))
    for j, (x, yb) in enumerate(((250, 1500), (540, 1350), (830, 1500))):
        s = C.suave(C.tramo(B, L.FLECHAS + 0.5 * j, L.FLECHAS + 0.5 * j + 1.5))
        if s <= 0.01 or sal <= 0.01:
            continue
        sube = 60 * math.sin(B * math.pi / 2 + j)
        y0 = yb + sube
        y1 = y0 - 520 * s * sal
        _flecha_bloques(ctx, x, y0, y1, 22, MORADO)
    ctx.restore()

    for i in range(4):
        _hielo(ctx, B, i, lat)
        _graupel(ctx, B, i, lat)
    # chispas de cubitos en cada choque
    for i, t in enumerate(L.CHOQUES):
        d = B - t
        if 0 <= d < 0.8:
            P = E.PUNTOS_CHOQUE[i]
            for a in range(7):
                ang = a * 2 * math.pi / 7 + i
                r = 30 + 120 * C.sale(d / 0.8)
                tam = 26 * (1 - C.entra(d / 0.8))
                BL.cubo(ctx, P[0] + math.cos(ang) * r, P[1] + math.sin(ang) * r, tam, AMARILLO, grosor=5)
    # trozos de nube en los bordes (parallax rápido)
    ctx.save()
    zf = 1 + 3.0 * (1 - C.sale(C.tramo(B, 16, 17.5)))
    ctx.translate(W / 2, H / 2)
    ctx.scale(zf, zf)
    ctx.translate(-W / 2, -H / 2)
    for (x, y, r, fase) in ((-40, 300, 150, 0), (1120, 520, 170, 1), (-60, 1560, 190, 2),
                            (1130, 1780, 170, 3), (1100, 1180, 120, 4)):
        yy = y + 14 * math.sin(B * math.pi / 4 + fase)
        tam = r / 2
        BL.cubos(ctx, TROZOS_NUBE, x - 2 * tam, yy - 2 * tam, tam, escala_linea=zf, semilla=12 + fase)
    ctx.restore()


def _hielo(ctx, B, i, lat):
    b_in = L.CRISTALES[i]
    if B < b_in:
        return
    x, y = E._kf_mixto(B, E._claves_hielo(i))
    x += 8 * math.sin(B * 1.3 + i)
    esc = E.pop_obj(B, b_in) * lat
    desaparece = 1 - C.entra(C.tramo(B, L.FUERA_INT, L.FUERA_INT + 1))
    e = esc * desaparece
    if e > 0.01:
        ctx.save()
        ctx.translate(x, y)
        ctx.rotate(0.14 * math.sin(B * math.pi / 2 + i))
        ctx.scale(e, e)
        BL.cubos(ctx, HIELO, -3.5 * 22, -3.5 * 22, 22, escala_linea=e, semilla=20 + i, grosor=6)
        ctx.restore()
    if B >= L.CARGA_MAS[i]:
        ee = E.pop_obj(B, L.CARGA_MAS[i]) * lat
        off = (58, -58) if B < L.FUERA_INT else (58 * desaparece, -58 * desaparece)
        insignia(ctx, x + off[0], y + off[1], "+", r=34, escala=ee)


def _graupel(ctx, B, i, lat):
    b_in = L.GRAUPEL[i]
    if B < b_in:
        return
    x, y = E._kf_mixto(B, E._claves_graupel(i))
    x += 8 * math.sin(B * 1.1 + i * 2)
    esc = E.pop_obj(B, b_in) * lat
    desaparece = 1 - C.entra(C.tramo(B, L.FUERA_INT, L.FUERA_INT + 1))
    e = esc * desaparece
    if e > 0.01:
        rnd = random.Random(i)
        escarcha = {(rnd.randint(0, 4), rnd.randint(0, 4)) for _ in range(4)}
        celdas = [(c, f, CIELO if (c, f) in escarcha else GRAUPEL)
                  for c, f, _ in BL.mapa(GRUMO_FILAS, {"X": GRAUPEL})]
        ctx.save()
        ctx.translate(x, y)
        ctx.rotate(0.12 * math.sin(B * math.pi / 2 + i * 2))
        ctx.scale(e, e)
        BL.cubos(ctx, celdas, -2.5 * 34, -2.5 * 34, 34, escala_linea=e, semilla=30 + i)
        ctx.restore()
    if B >= L.CARGA_MENOS[i]:
        ee = E.pop_obj(B, L.CARGA_MENOS[i]) * lat
        off = (66, 58) if B < L.FUERA_INT else (66 * desaparece, 58 * desaparece)
        insignia(ctx, x + off[0], y + off[1], "−", r=34, escala=ee)


# ---------------------------------------------------------------- AIRE
def dibuja_aire(ctx, B):
    ctx.set_source_rgb(*MORADO)
    ctx.paint()
    lat = C.latido(B)
    z = 1 - 0.45 * C.entra(C.tramo(B, L.FUERA_AIRE, 80))
    ctx.save()
    ctx.translate(W / 2, H / 2)
    ctx.scale(z, z)
    ctx.translate(-W / 2, -H / 2)
    # ondas de sonido: marcos cuadrados que se abren
    ctx.set_line_join(cairo.LINE_JOIN_MITER)
    for b0 in [L.ESTALLIDO] + [L.GIRO_1 + k for k in range(7)]:
        d = B - b0
        if 0 <= d < 2.5:
            r = 200 + 900 * C.sale(d / 2.5)
            g = 30 * (1 - d / 2.5)
            for col, ancho in ((TINTA, g + 14), (PAPEL, g)):
                ctx.new_path()
                ctx.rectangle(W / 2 - r, H / 2 - r, 2 * r, 2 * r)
                ctx.set_source_rgb(*col)
                ctx.set_line_width(ancho)
                ctx.stroke()
    # moléculas de aire: cubos que se calientan (azul -> rojo) y salen disparados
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
                BL.cubo(ctx, x, y, 72 * lat, col, escala_linea=z, semilla=40 + fila)
    # el canal del rayo: columna escalonada de cubos amarillos
    ancho = 360 * (1 - 0.35 * C.suave(C.tramo(B, 74, 79)))
    tam = 60
    n_ancho = max(2, int(round(ancho / tam)))
    celdas = []
    for f in range(-1, 34):
        y = f * tam
        desvio = 1 if (int(y // 170) % 2) else 0
        c0 = int(round((W / 2 - n_ancho * tam / 2) / tam)) + desvio
        celdas += [(c0 + i, f, AMARILLO) for i in range(n_ancho)]
    BL.cubos(ctx, celdas, 0, 0, tam, escala_linea=z, semilla=50, var=0.03)
    ctx.restore()


# ---------------------------------------------------------------- activar la variante
def activar():
    E.insignia = insignia
    E.sol = sol
    E._tarjeta = _tarjeta
    E.dibuja_exterior = dibuja_exterior
    E._arbol = _arbol
    E._casa = _casa
    E._rayos = _rayos
    E._anillo_sonido = _anillo_sonido
    E.dibuja_interior = dibuja_interior
    E._hielo = _hielo
    E._graupel = _graupel
    E.dibuja_aire = dibuja_aire


activar()   # al importar (también en los procesos hijos del render en paralelo)


def frame_bytes(i):
    return E.frame_bytes(i)


def frame_beat(B):
    return E.frame_beat(B)
