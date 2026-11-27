"""Paso final: frames + audio + capa de textos -> MP4 vertical listo para subir, con control de calidad.
Uso: python -I montar.py <id>
Capa de textos (formato historia, estilo El Mexaverso):
  - título fijo arriba (guion["titulo_pantalla"])
  - línea de tiempo con el año de cada toma (escena["año"])
  - texto grande amarillo por toma (escena["texto"]) que aparece con "pop"
  - etiqueta tipo cinta (escena["etiqueta"])
  - subtítulo de UNA palabra al centro; las palabras clave (números y palabras de los textos) en amarillo
  - sepia en las tomas con escena["grado"] == "sepia"
  - HUD de caída (escena["hud"] = {"altura": [5500, 0], "unidad": "m", "velocidad": "190 km/h", "estado": "SIN PARACAÍDAS"}):
    contador de altura con flecha, velocidad y cinta roja, arriba a la izquierda
"""
import json, os, sys, glob, subprocess, re, unicodedata, math, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
# ffmpeg: variable FFMPEG_EXE, o el de winget (Gyan.FFmpeg), o el que esté en el PATH (ver SETUP.md)
FF = os.environ.get("FFMPEG_EXE") or next(iter(glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg*\*\bin\ffmpeg.exe"))), None) or shutil.which("ffmpeg")
FPS = 30
AMARILLO, BLANCO, OSCURO = "&H003FD2FF", "&H00FFFFFF", "&H001E1A1A"

def ts(t):
    h, r = divmod(max(t, 0), 3600); m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"

def norm(s):
    s = unicodedata.normalize("NFD", s.lower()); return re.sub(r"[^a-z0-9ñ]", "", "".join(c for c in s if unicodedata.category(c) != "Mn"))

def esc(s): return s.replace("{", "(").replace("}", ")").replace("\n", "\\N")

HEAD = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Palabra,Arial Black,72,&H00FFFFFF,&H00FFFFFF,&H001E1A1A,&H90000000,1,0,0,0,100,100,0,0,1,6,3,5,40,40,0,1
Style: Texto,Arial Black,76,&H003FD2FF,&H003FD2FF,&H001E1A1A,&H90000000,1,0,0,0,100,100,0,0,1,8,5,5,60,60,0,1
Style: Titulo,Arial Black,74,&H003FD2FF,&H003FD2FF,&H001E1A1A,&H90000000,1,0,0,0,100,100,1,0,1,8,4,8,40,40,0,1
Style: Icono,Arial,10,&H003F34D8,&H003F34D8,&H001E1A1A,&H90000000,0,0,0,0,100,100,0,0,1,9,5,5,0,0,0,1
Style: Etiqueta,Arial Black,40,&H00FFFFFF,&H00FFFFFF,&H003F34D8,&H003F34D8,1,0,0,0,100,100,2,0,3,10,0,5,60,60,0,1
Style: Kino,Arial Black,100,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,1,0,0,0,100,100,0,0,1,8,3,2,50,50,400,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

ICONOS = {   # dibujos vectoriales ASS centrados en (0,0)
    "x": ("&H003F34D8", "m -150 -110 l -110 -150 l 0 -40 l 110 -150 l 150 -110 l 40 0 l 150 110 l 110 150 l 0 40 l -110 150 l -150 110 l -40 0"),
    "check": ("&H004FC94F", "m -160 0 l -110 -50 l -40 20 l 120 -140 l 170 -90 l -40 120"),
}

HUD_ESTILOS = """Style: HudNum,Arial Black,112,&H00FFFFFF,&H00FFFFFF,&H001E1A1A,&H90000000,1,0,0,0,100,100,0,0,1,9,5,4,40,40,0,1
Style: HudSub,Arial Black,54,&H00FFFFFF,&H00FFFFFF,&H001E1A1A,&H90000000,1,0,0,0,100,100,0,0,1,6,3,4,40,40,0,1
Style: HudCinta,Arial Black,40,&H00FFFFFF,&H00FFFFFF,&H003F34D8,&H003F34D8,1,0,0,0,100,100,2,0,3,10,0,4,40,40,0,1
Style: HudIcono,Arial,10,&H003FD2FF,&H003FD2FF,&H001E1A1A,&H90000000,0,0,0,0,100,100,0,0,1,7,4,5,0,0,0,1
"""
ROJO = "&H003F34D8"
FLECHA_ABAJO = "m -17 -46 l 17 -46 l 17 4 l 40 4 l 0 48 l -40 4 l -17 4"

def _valor_hud(alturas, u):
    """Valor de la altura en la fracción u (0-1) del conteo, por tramos lineales entre los valores dados."""
    if len(alturas) == 1: return alturas[0]
    x = min(max(u, 0.0), 1.0) * (len(alturas) - 1); k = min(int(x), len(alturas) - 2)
    return alturas[k] + (alturas[k + 1] - alturas[k]) * (x - k)

def eventos_hud(info, hay_linea):
    """HUD de caída por toma (escena["hud"]): contador de altura con flecha, velocidad y cinta roja de estado.
    Arriba a la izquierda, sin tapar la cara; entra con "pop" y el número parpadea al llegar a 0."""
    ev = []; prev_fin = None
    for k, t in enumerate(info):
        h = t.get("hud")
        if not h: prev_fin = None; continue
        a, b = (t["ini"] - 1) / FPS, t["fin"] / FPS
        pop = prev_fin is None or a - prev_fin > .2; prev_fin = b
        dy = 170 if hay_linea and t.get("año") is not None else 0   # la línea de tiempo ocupa esa franja
        y_num, y_sub, y_cinta = 268 + dy, 356 + dy, 424 + dy
        alt = h.get("altura", [0]); alt = [float(v) for v in (alt if isinstance(alt, list) else [alt])] or [0.0]
        unidad = h.get("unidad", "m")
        llega = h.get("llega", .85 if alt[-1] == 0 and alt[0] != 0 else 1.0)
        t_llega = a + (b - a) * llega if alt[0] != alt[-1] else a
        entra = "\\fscx30\\fscy30\\t(0,140,\\fscx112\\fscy112)\\t(140,230,\\fscx100\\fscy100)"
        paso = 2 / FPS; tc = a; primero = True
        while tc < b - 1e-6:
            te = min(b, tc + (.25 if primero and pop else paso))
            u = 1.0 if t_llega <= a else (tc - a) / (t_llega - a)
            v = _valor_hud(alt, u); quieto = tc >= t_llega
            color = ""
            if quieto and alt[-1] == 0 and int((tc - t_llega) / .2) % 2 == 0: color = f"\\c{ROJO}&"   # parpadeo en 0
            efecto = entra if primero and pop else ""
            num = f"{int(round(v)):,}"
            ev.append(f"Dialogue: 6,{ts(tc)},{ts(te)},HudNum,,0,0,0,,{{\\pos(150,{y_num}){efecto}{color}}}{esc(num)}{{\\fs62}} {esc(unidad)}")
            yb = 0 if quieto else 7 * math.sin(2 * math.pi * (tc - a) / .5)   # la flecha rebota mientras cuenta
            ev.append(f"Dialogue: 6,{ts(tc)},{ts(te)},HudIcono,,0,0,0,,{{\\pos(88,{y_num + yb:.0f}){efecto}\\p1}}{FLECHA_ABAJO}{{\\p0}}")
            tc = te; primero = False
        if h.get("velocidad"):
            ev.append(f"Dialogue: 6,{ts(a)},{ts(b)},HudSub,,0,0,0,,{{\\pos(150,{y_sub}){entra if pop else ''}}}{esc(str(h['velocidad']))}")
        if h.get("estado"):
            ev.append(f"Dialogue: 6,{ts(a + (.08 if pop else 0))},{ts(b)},HudCinta,,0,0,0,,{{\\pos(62,{y_cinta}){entra if pop else ''}}}{esc(str(h['estado']))}")
    return ev

def capa_textos(g, tm, info, path):
    ev = []
    dur = tm["duracion"]
    if g.get("titulo_pantalla"):
        ev.append(f"Dialogue: 2,{ts(0)},{ts(dur + .5)},Titulo,,0,0,0,,{{\\pos(540,90)}}{esc(g['titulo_pantalla'].upper())}")
    claves = set()
    for t in info:
        for campo in ("texto", "etiqueta"):
            if t.get(campo): claves |= {norm(w) for w in re.split(r"\s+", t[campo]) if len(norm(w)) > 3}
    for t in info:   # textos grandes y etiquetas por toma, con "pop"
        a, b = (t["ini"] - 1) / FPS, (t["fin"]) / FPS
        if t.get("texto"):
            ev.append(f"Dialogue: 3,{ts(a + .05)},{ts(b)},Texto,,0,0,0,,{{\\pos(540,640)\\fscx30\\fscy30\\t(0,140,\\fscx112\\fscy112)\\t(140,230,\\fscx100\\fscy100)}}{esc(t['texto'].upper())}")
        if t.get("icono") in ICONOS:   # ✗ roja / ✓ verde que aparecen con golpe y un leve giro
            color, dibujo = ICONOS[t["icono"]]
            ev.append(f"Dialogue: 4,{ts(a + .25)},{ts(b)},Icono,,0,0,0,,{{\\pos(540,900)\\c{color}&\\fscx20\\fscy20\\frz-25"
                      f"\\t(0,150,\\fscx115\\fscy115\\frz6)\\t(150,260,\\fscx100\\fscy100\\frz0)\\p1}}{dibujo}{{\\p0}}")
        if t.get("etiqueta"):
            ev.append(f"Dialogue: 3,{ts(a + .05)},{ts(b)},Etiqueta,,0,0,0,,{{\\pos(540,1500)\\fad(80,0)}}{esc(t['etiqueta'].upper())}")
    for l in tm["lineas"]:   # subtítulo de una palabra
        pal = l["palabras"]
        for k, w in enumerate(pal):
            fin = pal[k + 1]["t0"] if k + 1 < len(pal) else w["t1"]
            p = w["p"].strip(",.;:¿?¡!\"'()").upper()
            if not p: continue
            clave = norm(p) in claves or any(ch.isdigit() for ch in p)
            color = f"{{\\c{AMARILLO}&}}" if clave else ""
            ev.append(f"Dialogue: 1,{ts(w['t0'])},{ts(fin)},Palabra,,0,0,0,,{{\\pos(540,1320)\\fscx92\\fscy92\\t(0,70,\\fscx100\\fscy100)}}{color}{esc(p)}")
    cabeza = HEAD
    if any(t.get("hud") for t in info):   # solo si el guion lo usa: los demás guiones dan el mismo archivo de siempre
        hay_linea = len({t["año"] for t in info if t.get("año") is not None}) >= 2
        ev += eventos_hud(info, hay_linea); cabeza = HEAD.replace("\n\n[Events]", "\n" + HUD_ESTILOS + "\n[Events]")
    open(path, "w", encoding="utf-8").write(cabeza + "\n".join(ev) + "\n")

def linea_de_tiempo(info, carpeta):
    """Un PNG por año: barra con todos los años del video y el actual marcado. Devuelve [(png, [(a, b), ...])]."""
    from PIL import Image, ImageDraw, ImageFont
    años = sorted({t["año"] for t in info if t.get("año") is not None})
    if len(años) < 2: return []
    f = ImageFont.truetype(r"C:\Windows\Fonts\ariblk.ttf", 34); fp = ImageFont.truetype(r"C:\Windows\Fonts\ariblk.ttf", 54)
    x0, x1, W, H = 80, 1000, 1080, 170
    pos = {a: x0 + (x1 - x0) * k / (len(años) - 1) for k, a in enumerate(años)}
    salida = []
    for actual in años:
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle([x0 - 8, 92, x1 + 8, 108], 8, fill=(26, 26, 30, 220))
        d.rounded_rectangle([x0 - 8, 92, pos[actual], 108], 8, fill=(216, 52, 63, 255))
        for a, x in pos.items():
            r = 17 if a == actual else 10
            d.ellipse([x - r, 100 - r, x + r, 100 + r], fill=(255, 210, 63, 255) if a == actual else (244, 241, 234, 255), outline=(26, 26, 30, 255), width=4)
            etiqueta = str(a); fnt = fp if a == actual else f
            w = d.textlength(etiqueta, font=fnt)
            if a == actual:
                d.text((min(max(x - w / 2, 8), W - w - 8), 18), etiqueta, font=fnt, fill=(255, 210, 63, 255), stroke_width=6, stroke_fill=(26, 26, 30, 255))
            else:
                d.text((min(max(x - w / 2, 4), W - w - 4), 120), etiqueta, font=f, fill=(244, 241, 234, 255), stroke_width=4, stroke_fill=(26, 26, 30, 255))
        p = os.path.join(carpeta, f"linea_{actual}.png"); im.save(p)
        ventanas = []
        for t in info:
            if t.get("año") == actual:
                a_, b_ = (t["ini"] - 1) / FPS, t["fin"] / FPS
                if ventanas and abs(ventanas[-1][1] - a_) < .1: ventanas[-1] = (ventanas[-1][0], b_)
                else: ventanas.append((a_, b_))
        salida.append((p, ventanas))
    return salida

def ventanas_expr(v): return "+".join(f"between(t,{a:.3f},{b:.3f})" for a, b in v) or "0"

def main(vid, modo="normal"):
    borrador = modo == "borrador"
    sal = os.path.join(HERE, "salida", vid); frames = os.path.join(sal, "frames")
    tm = json.load(open(os.path.join(HERE, "voz", vid, "tiempos.json"), encoding="utf-8"))
    g = json.load(open(os.path.join(HERE, "guiones", vid + ".json"), encoding="utf-8"))
    sfx = os.path.join(sal, "sfx.json")
    info = json.load(open(sfx)).get("info_tomas", []) if os.path.exists(sfx) else []
    final = os.path.join(sal, f"{vid}_borrador.mp4" if borrador else f"{vid}.mp4")
    audio = os.path.join(sal, "mezcla.wav") if os.path.exists(os.path.join(sal, "mezcla.wav")) else os.path.join(HERE, "voz", vid, "voz.wav")
    capa_textos(g, tm, info, os.path.join(sal, "subs.ass"))
    entradas = ["-framerate", str(FPS), "-i", os.path.join(frames, "f_%04d.png"), "-i", audio]
    sepia = ventanas_expr([((t["ini"] - 1) / FPS, t["fin"] / FPS) for t in info if t.get("grado") == "sepia"])
    color = "eq=saturation=1.25:contrast=1.06:brightness=.012"   # colores vivos: referencia RicksClips (nunca lavados)
    if sepia != "0":
        fc = [f"[0:v]scale=1080:1920:flags=lanczos,colorchannelmixer=.393:.769:.189:0:.349:.686:.168:0:.272:.534:.131:enable='{sepia}',vignette=PI/5:enable='{sepia}',{color}[v0]"]
    else:
        fc = [f"[0:v]scale=1080:1920:flags=lanczos,{color}[v0]"]
    ult = "v0"
    for k, (png, ventanas) in enumerate(linea_de_tiempo(info, sal)):
        entradas += ["-loop", "1", "-i", png]
        fc.append(f"[{ult}][{k + 2}:v]overlay=0:160:shortest=1:enable='{ventanas_expr(ventanas)}'[t{k}]"); ult = f"t{k}"
    fc.append(f"[{ult}]subtitles=subs.ass[v]")
    cmd = [FF, "-y", "-loglevel", "error", *entradas, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "1:a",
           "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000",
           "-c:v", "libx264", "-preset", "veryfast" if borrador else "slow", "-crf", "24" if borrador else "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
           "-shortest", "-movflags", "+faststart", final]
    subprocess.run(cmd, check=True, cwd=sal)
    # control de calidad
    r = subprocess.run([FF, "-hide_banner", "-i", final, "-vf", "blackdetect=d=0.3:pix_th=0.05,freezedetect=n=0.002:d=1.5",
                        "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True, errors="ignore").stderr
    negros = re.findall(r"black_start:([\d.]+)", r); congelados = re.findall(r"freeze_start: ([\d.]+)", r)
    lufs = re.findall(r"I:\s+(-?[\d.]+) LUFS", r)
    dur = re.search(r"Duration: (\d+):(\d+):([\d.]+)", r)
    d = int(dur.group(2)) * 60 + float(dur.group(3)) if dur else 0
    qa = {"archivo": final, "duracion_s": round(d, 1), "lufs": float(lufs[-1]) if lufs else None,
          "negros_en": negros, "congelados_en": congelados, "ok": 15 <= d <= 180 and not negros}
    json.dump(qa, open(os.path.join(sal, "qa_borrador.json" if borrador else "qa.json"), "w"), indent=1)
    print("MONTAJE_OK" if qa["ok"] else "MONTAJE_CON_AVISOS", json.dumps(qa, ensure_ascii=False))

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "normal")
