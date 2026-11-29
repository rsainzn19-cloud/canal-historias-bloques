"""Contornos vectoriales de letras sacados directamente de un .ttf (TrueType), sin instalar nada.

Por qué: pycairo en Windows (cairo 1.18, DirectWrite) solo ve fuentes instaladas en el sistema y,
si no la encuentra, cambia en silencio a Arial. Leer las curvas del archivo da la letra exacta
(Anton) y, en el SVG, trazos vectoriales de verdad.

Solo lo necesario para rótulos cortos: tablas head, maxp, hhea, hmtx, cmap (formato 4), loca y
glyf con glifos simples (las mayúsculas latinas lo son). Sin kerning.
"""
import struct


class FuenteTTF:
    def __init__(self, ruta):
        with open(ruta, "rb") as f:
            self.d = d = f.read()
        num = struct.unpack(">H", d[4:6])[0]
        self.tablas = {}
        for i in range(num):
            tag, _, off, lon = struct.unpack(">4sIII", d[12 + 16 * i:28 + 16 * i])
            self.tablas[tag.decode("latin-1")] = (off, lon)
        head = self.tablas["head"][0]
        self.unidades = struct.unpack(">H", d[head + 18:head + 20])[0]
        self.loca_larga = struct.unpack(">h", d[head + 50:head + 52])[0] == 1
        self.num_glifos = struct.unpack(">H", d[self.tablas["maxp"][0] + 4:self.tablas["maxp"][0] + 6])[0]
        hhea = self.tablas["hhea"][0]
        self.num_metricas = struct.unpack(">H", d[hhea + 34:hhea + 36])[0]
        self._cmap = self._lee_cmap()

    def _lee_cmap(self):
        d, base = self.d, self.tablas["cmap"][0]
        n = struct.unpack(">H", d[base + 2:base + 4])[0]
        sub = None
        for i in range(n):
            plat, cod, off = struct.unpack(">HHI", d[base + 4 + 8 * i:base + 12 + 8 * i])
            if (plat, cod) in ((3, 1), (0, 3), (0, 4)) and struct.unpack(">H", d[base + off:base + off + 2])[0] == 4:
                sub = base + off
                break
        if sub is None:
            raise ValueError("la fuente no tiene una tabla cmap de formato 4")
        segs = struct.unpack(">H", d[sub + 6:sub + 8])[0] // 2
        fin = sub + 14
        ini = fin + 2 * segs + 2
        delta = ini + 2 * segs
        rango = delta + 2 * segs
        return sub, segs, fin, ini, delta, rango

    def glifo_de(self, car):
        d = self.d
        _, segs, fin, ini, delta, rango = self._cmap
        c = ord(car)
        for i in range(segs):
            e = struct.unpack(">H", d[fin + 2 * i:fin + 2 * i + 2])[0]
            if e < c:
                continue
            s = struct.unpack(">H", d[ini + 2 * i:ini + 2 * i + 2])[0]
            if s > c:
                return 0
            dl = struct.unpack(">h", d[delta + 2 * i:delta + 2 * i + 2])[0]
            ro = struct.unpack(">H", d[rango + 2 * i:rango + 2 * i + 2])[0]
            if ro == 0:
                return (c + dl) & 0xFFFF
            pos = rango + 2 * i + ro + 2 * (c - s)
            g = struct.unpack(">H", d[pos:pos + 2])[0]
            return (g + dl) & 0xFFFF if g else 0
        return 0

    def avance(self, gid):
        hmtx = self.tablas["hmtx"][0]
        i = min(gid, self.num_metricas - 1)
        return struct.unpack(">H", self.d[hmtx + 4 * i:hmtx + 4 * i + 2])[0]

    def _rango_glifo(self, gid):
        loca = self.tablas["loca"][0]
        if self.loca_larga:
            a, b = struct.unpack(">II", self.d[loca + 4 * gid:loca + 4 * gid + 8])
        else:
            a, b = (2 * v for v in struct.unpack(">HH", self.d[loca + 2 * gid:loca + 2 * gid + 4]))
        return self.tablas["glyf"][0] + a, b - a

    def contornos(self, gid):
        """Lista de contornos; cada uno es una lista de (x, y, sobre_la_curva) en unidades de la fuente."""
        d = self.d
        off, lon = self._rango_glifo(gid)
        if lon == 0:
            return [], (0, 0, 0, 0)
        n, x0, y0, x1, y1 = struct.unpack(">hhhhh", d[off:off + 10])
        if n < 0:
            raise ValueError("glifo compuesto: no soportado (solo hacen falta mayúsculas latinas)")
        p = off + 10
        finales = struct.unpack(f">{n}H", d[p:p + 2 * n])
        p += 2 * n
        p += 2 + struct.unpack(">H", d[p:p + 2])[0]  # salta las instrucciones
        total = finales[-1] + 1
        banderas = []
        while len(banderas) < total:
            b = d[p]
            p += 1
            banderas.append(b)
            if b & 8:
                rep = d[p]
                p += 1
                banderas.extend([b] * rep)
        coords = []
        for corto, mismo in ((2, 16), (4, 32)):
            v, vals = 0, []
            for b in banderas:
                if b & corto:
                    dv = d[p]
                    p += 1
                    v += dv if b & mismo else -dv
                elif not b & mismo:
                    v += struct.unpack(">h", d[p:p + 2])[0]
                    p += 2
                vals.append(v)
            coords.append(vals)
        puntos = [(x, y, bool(b & 1)) for x, y, b in zip(coords[0], coords[1], banderas)]
        res, ini = [], 0
        for f in finales:
            res.append(puntos[ini:f + 1])
            ini = f + 1
        return res, (x0, y0, x1, y1)


def traza_contorno(cr, pts, x, y, esc):
    """Añade un contorno cuadrático de TrueType al trazado de cairo (curvas cúbicas equivalentes).
    (x, y) = origen de la letra; esc = unidades de fuente -> unidades del dibujo; el eje y se invierte."""
    def a(p):
        return x + p[0] * esc, y - p[1] * esc

    n = len(pts)
    # empieza en un punto sobre la curva (o en el punto medio implícito entre dos de control)
    k = next((i for i, p in enumerate(pts) if p[2]), None)
    if k is None:
        inicio = ((pts[0][0] + pts[1][0]) / 2, (pts[0][1] + pts[1][1]) / 2, True)
        orden = pts
    else:
        inicio = pts[k]
        orden = pts[k + 1:] + pts[:k + 1]
    cr.move_to(*a(inicio))
    actual, control = inicio, None
    for p in orden:
        if p[2]:
            if control is None:
                cr.line_to(*a(p))
            else:
                _cuadratica(cr, a(actual), a(control), a(p))
                control = None
            actual = p
        else:
            if control is not None:
                medio = ((control[0] + p[0]) / 2, (control[1] + p[1]) / 2, True)
                _cuadratica(cr, a(actual), a(control), a(medio))
                actual = medio
            control = p
    if control is not None:
        _cuadratica(cr, a(actual), a(control), a(inicio))
    cr.close_path()
    del n


def _cuadratica(cr, p0, c, p2):
    c1 = (p0[0] + 2 / 3 * (c[0] - p0[0]), p0[1] + 2 / 3 * (c[1] - p0[1]))
    c2 = (p2[0] + 2 / 3 * (c[0] - p2[0]), p2[1] + 2 / 3 * (c[1] - p2[1]))
    cr.curve_to(*c1, *c2, *p2)


def caja_texto(fuente, texto, espacio=0):
    """(x0, y0, x1, y1) del texto en unidades de la fuente (y hacia arriba).
    espacio = separación extra entre letras, en fracción del cuadratín."""
    x, cajas = 0, []
    for car in texto:
        g = fuente.glifo_de(car)
        _, (a, b, c, d) = fuente.contornos(g)
        cajas.append((x + a, b, x + c, d))
        x += fuente.avance(g) + espacio * fuente.unidades
    return (min(c[0] for c in cajas), min(c[1] for c in cajas),
            max(c[2] for c in cajas), max(c[3] for c in cajas))


def traza_texto(cr, fuente, texto, x, y, esc, espacio=0):
    """Añade el texto al trazado, con la línea base en y."""
    for car in texto:
        g = fuente.glifo_de(car)
        for cont in fuente.contornos(g)[0]:
            traza_contorno(cr, cont, x, y, esc)
        x += (fuente.avance(g) + espacio * fuente.unidades) * esc
