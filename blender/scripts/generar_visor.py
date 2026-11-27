"""Genera el atlas de expresiones del visor de NEXO.

Salida:
  texturas/visor_atlas.png    atlas 8x4 celdas de 26x16 px (lo usa Blender)
  texturas/visor_estados.png  hoja ampliada con número y nombre de cada estado (para humanos)
  texturas/visor_estados.json índice -> nombre

Uso: python -I generar_visor.py
"""
import json, os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "texturas")
os.makedirs(OUT, exist_ok=True)

CW, CH, COLS, ROWS = 26, 16, 8, 4
CYAN, HI, PK = "#5ff4ff", "#e8feff", "#ff8fc4"
LEDC = {"angry": "#ff7a3d", "sad": "#7fb0ff", "love": "#ff7ab8", "alert": "#ff3b3b", "money": "#6cff8a"}
DOLLAR = ["..X..", ".XXXX", "X.X..", ".XXX.", "..X.X", "XXXX.", "..X.."]

# (nombre, expresion, parámetros)  — el orden define el índice
STATES = [
    ("neutral", "neutral", {}),
    ("mira_izq", "neutral", {"gx": -2}),
    ("mira_der", "neutral", {"gx": 2}),
    ("parpadeo", "neutral", {"blink": True}),
    ("habla_0", "talk", {"mouth": 0}),
    ("habla_1", "talk", {"mouth": 1}),
    ("habla_2", "talk", {"mouth": 2}),
    ("habla_3", "talk", {"mouth": 3}),
    ("sorpresa", "surprise", {}),
    ("panico_a", "panic", {"k": 0}),
    ("panico_b", "panic", {"k": 1}),
    ("feliz", "happy", {}),
    ("risa", "laugh", {}),
    ("esceptico", "skeptical", {}),
    ("enojado", "angry", {}),
    ("triste", "sad", {"k": 0}),
    ("triste_lagrima", "sad", {"k": 4}),
    ("amor", "love", {}),
    ("alerta_on", "alert", {"k": 0}),
    ("alerta_off", "alert", {"k": 1}),
    ("dinero", "money", {}),
    ("glitch_a", "glitch", {"k": 1}),
    ("glitch_b", "glitch", {"k": 4}),
    ("glitch_c", "glitch", {"k": 2}),
    ("apagado", "boot", {"k": 0}),
    ("enciende_linea", "boot", {"k": 8}),
    ("enciende_ojos", "boot", {"k": 13}),
    ("enciende_listo", "boot", {"k": 20}),
    ("gato_feliz", "cat_happy", {}),
    ("gato_omega", "cat_omega", {}),
    ("procesando", "loading", {}),
    ("confirmado", "check", {}),
]
assert len(STATES) <= COLS * ROWS


class Canvas:
    def __init__(self, img, ox, oy):
        self.d = ImageDraw.Draw(img); self.ox, self.oy = ox, oy

    def P(self, c, x, y, w=1, h=1):
        if w <= 0 or h <= 0: return
        x0, y0 = self.ox + x, self.oy + y
        self.d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=c)

    def ring(self, c, x, y, w, h):
        self.P(c, x, y, w, 1); self.P(c, x, y + h - 1, w, 1); self.P(c, x, y, 1, h); self.P(c, x + w - 1, y, 1, h)


def base(cv):
    cv.P("#050a10", 0, 0, CW, CH)
    for j in range(CH):
        for i in range(CW):
            if (i + j) % 2 == 0: cv.P("#0a1820", i, j)


def led(cv, e, gx=0, k=0, mouth=0, blink=False):
    """Puerto 1:1 de ledDraw() de la página de casting."""
    C = LEDC.get(e, CYAN); P = cv.P; ring = cv.ring

    def eyes(y=3, h=5):
        P(C, 5 + gx, y, 4, h); P(C, 17 + gx, y, 4, h)
        hx = 3 if gx > 0 else 0
        P(HI, 5 + gx + hx, y); P(HI, 17 + gx + hx, y)

    def arcs():
        for o in (0, 12):
            P(C, 4 + o, 6); P(C, 5 + o, 5); P(C, 6 + o, 4, 2, 1); P(C, 8 + o, 5); P(C, 9 + o, 6)

    def smile():
        P(C, 10, 11); P(C, 11, 12, 4, 1); P(C, 15, 11)

    if e == "surprise":
        ring(C, 4, 2, 6, 6); ring(C, 16, 2, 6, 6); P(HI, 6, 4, 2, 2); P(HI, 18, 4, 2, 2); ring(C, 11, 10, 4, 4)
    elif e == "panic":
        j = k % 2
        ring(C, 4, 2, 6, 6); ring(C, 16, 2, 6, 6); P(HI, 6 + j, 4); P(HI, 18 - j, 5)
        P(C, 4, 1, 3, 1); P(C, 7, 0, 3, 1); P(C, 16, 0, 3, 1); P(C, 19, 1, 3, 1)
        ring(C, 9, 10, 8, 5); P(HI, 10, 11, 6, 1)
    elif e == "happy":
        arcs(); P(C, 9, 11); P(C, 10, 12, 6, 1); P(C, 16, 11)
    elif e == "laugh":
        arcs(); P(C, 8, 10, 10, 1); P(C, 9, 11, 8, 1); P(C, 10, 12, 6, 1); P(C, 11, 13, 4, 1)
        P(PK, 2, 9, 2, 1); P(PK, 22, 9, 2, 1)
    elif e == "skeptical":
        P(C, 4, 6, 6, 1); P(C, 17 + gx, 3, 4, 5); P(HI, 17 + gx, 3); P(C, 16, 1, 6, 1)
        P(C, 10, 13, 2, 1); P(C, 12, 12, 2, 1); P(C, 14, 11, 2, 1)
    elif e == "angry":
        P(C, 5, 4, 4, 3); P(C, 17, 4, 4, 3)
        for x, y in [(4, 1), (5, 1), (6, 2), (7, 2), (8, 3), (9, 3), (16, 3), (17, 3), (18, 2), (19, 2), (20, 1), (21, 1)]: P(C, x, y)
        ring(C, 9, 11, 8, 3)
        for x in (11, 13, 15): P(C, x, 11, 1, 3)
    elif e == "sad":
        P(C, 5, 5, 4, 3); P(C, 17, 5, 4, 3)
        for x, y in [(4, 3), (5, 3), (6, 2), (7, 2), (8, 1), (9, 1), (16, 1), (17, 1), (18, 2), (19, 2), (20, 3), (21, 3)]: P(C, x, y)
        P(C, 10, 13); P(C, 11, 12, 4, 1); P(C, 15, 13); P("#d6ebff", 6, 8 + (k % 7))
    elif e == "love":
        def heart(x, y):
            P(C, x + 1, y); P(C, x + 3, y); P(C, x, y + 1, 5, 1); P(C, x + 1, y + 2, 3, 1); P(C, x + 2, y + 3)
        heart(4, 3); heart(17, 3); smile(); P("#ffc2de", 2, 9, 2, 1); P("#ffc2de", 22, 9, 2, 1)
    elif e == "alert":
        if k % 2 == 0: ring(C, 0, 0, 26, 16)
        P(C, 12, 2, 2, 8); P(C, 12, 12, 2, 2)
    elif e == "money":
        for gx0 in (4, 17):
            for j, row in enumerate(DOLLAR):
                for i, ch in enumerate(row):
                    if ch == "X": P(C, gx0 + i, 2 + j)
        P(C, 10, 12, 6, 1); P(C, 9, 11); P(C, 16, 11)
    elif e == "glitch":
        s = (k * 7919) % 97
        if k % 3 != 2:
            off = (s % 5) - 2
            P("#ff3bd0", 6 + off, 3, 4, 5); P("#ff3bd0", 18 + off, 3, 4, 5)
            P(C, 5 + off, 3, 4, 5); P(C, 17 + off, 3, 4, 5); P(C, 0, (s % 14) + 1, 26, 1)
        else:
            for i in range(18):
                a, b = (s * 31 + i * 53) % 26, (s * 17 + i * 29) % 16
                P(C if i % 3 else "#ff3bd0", a, b)
    elif e == "boot":
        if k < 6: pass
        elif k < 12:
            w = min(24, (k - 5) * 4); P(C, 13 - w // 2, 7, w, 1)
        elif k < 16:
            h = min(5, k - 11); P(C, 5, 8 - h, 4, h); P(C, 17, 8 - h, 4, h)
        else:
            eyes(); smile()
    elif e in ("cat_happy", "cat_omega"):
        if e == "cat_happy": arcs()
        else: eyes()
        for x in (9, 12, 15): P(C, x, 11)          # boca ω
        for x in (10, 11, 13, 14): P(C, x, 12)
        P(PK, 2, 9, 2, 1); P(PK, 22, 9, 2, 1)
    elif e == "loading":                            # frase firma "Procesando..."
        ring(C, 3, 5, 20, 5); P(C, 5, 7, 10, 1); P(HI, 5, 7, 2, 1)
        for x in (9, 12, 15): P(C, x, 12)
    elif e == "check":
        G = "#6cff8a"
        for i, (x, y) in enumerate([(7, 8), (8, 9), (9, 10), (10, 11), (11, 10), (12, 9), (13, 8), (14, 7), (15, 6), (16, 5), (17, 4), (18, 3)]):
            P(G, x, y, 1, 2)
    else:  # neutral / talk
        if blink:
            P(C, 5 + gx, 6, 4, 1); P(C, 17 + gx, 6, 4, 1)
        else:
            eyes()
        if e == "talk":
            H = [[1, 1, 1, 1, 1, 1], [1, 2, 3, 2, 2, 1], [2, 3, 4, 4, 3, 2], [3, 4, 3, 4, 4, 3]][mouth]
            for i, h in enumerate(H): P(C, 10 + i, 12 - (h - 1) // 2, 1, h)
        else:
            P(C, 11, 12, 4, 1)


atlas = Image.new("RGB", (CW * COLS, CH * ROWS), "#050a10")
for idx, (name, e, kw) in enumerate(STATES):
    cv = Canvas(atlas, (idx % COLS) * CW, (idx // COLS) * CH)
    base(cv); led(cv, e, **kw)
for idx in range(len(STATES), COLS * ROWS):  # celdas libres = apagado
    base(Canvas(atlas, (idx % COLS) * CW, (idx // COLS) * CH))
atlas.save(os.path.join(OUT, "visor_atlas.png"))

# hoja para humanos
S = 8
font = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 15)
sheet = Image.new("RGB", (COLS * (CW * S + 12) + 12, ROWS * (CH * S + 34) + 12), "#0d111d")
d = ImageDraw.Draw(sheet)
for idx, (name, _, _) in enumerate(STATES):
    cell = atlas.crop(((idx % COLS) * CW, (idx // COLS) * CH, (idx % COLS + 1) * CW, (idx // COLS + 1) * CH)).resize((CW * S, CH * S), Image.NEAREST)
    x = 12 + (idx % COLS) * (CW * S + 12); y = 12 + (idx // COLS) * (CH * S + 34)
    sheet.paste(cell, (x, y)); d.text((x, y + CH * S + 6), f"{idx}  {name}", fill="#eef0f6", font=font)
sheet.save(os.path.join(OUT, "visor_estados.png"))
json.dump({i: n for i, (n, _, _) in enumerate(STATES)}, open(os.path.join(OUT, "visor_estados.json"), "w"), indent=1, ensure_ascii=False)
print("estados:", len(STATES))
