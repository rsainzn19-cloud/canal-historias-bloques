"""build.py del EXPERIMENTO 'microondas al estilo Fun Fact' (Percy Spencer en 3D de bloques con texturas).

Uso (desde cualquier carpeta, con el python del .venv):
  python -I build.py construir         # arma la escena en Blender -> salida/3d<suf>/microondas3d.blend
  python -I build.py estilo [rapido]   # fotogramas de estilo con texto -> salida/estilo_fotogramas<suf>.jpg
  python -I build.py audio             # música del perfil B (sintetizador) en la misma línea de tiempo
  python -I build.py video             # todos los frames (Blender en paralelo) + texto + música + hoja final
  python -I build.py                   # todo

Salida (fuera de git): canales/historia/experimentos/microondas_funfact/salida/.
Texturas: variable MW_TEXTURAS, o canales/ciencia/Textures/block si existe (sufijo "_tex").
Con MW_SIN_TEXTURAS=1 usa los materiales del look A (sin texturas de terceros).
Blender: variable BLENDER_EXE (Eevee usa la GPU).
"""
import os
import subprocess
import sys
import time

AQUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(AQUI, "..", "..", "..", ".."))
sys.path.insert(0, AQUI)
sys.path.insert(1, os.path.join(REPO, "canales", "ciencia", "codigo"))

import cairo  # noqa: E402
import numpy as np  # noqa: E402

import linea_tiempo as L  # noqa: E402
import textos  # noqa: E402
from biblioteca import formas as F  # noqa: E402
from biblioteca import video as V  # noqa: E402
from biblioteca.audio import motor as MOT  # noqa: E402
from biblioteca.audio.perfiles import PERFILES, componer  # noqa: E402


def _dir_texturas():
    d = os.environ.get("MW_TEXTURAS")
    if d and os.path.isdir(d):
        return d
    d = os.path.join(REPO, "canales", "ciencia", "Textures", "block")
    if os.environ.get("MW_SIN_TEXTURAS") != "1" and os.path.isdir(d):
        return d
    return None


TEXTURAS = _dir_texturas()
SUF = "_tex" if TEXTURAS else ""
SALIDA = os.path.join(AQUI, "salida")
DIR3D = os.path.join(SALIDA, "3d" + SUF)
BLEND = os.path.join(DIR3D, "microondas3d.blend")
FRAMES = os.path.join(DIR3D, "frames")
ESTILO_DIR = os.path.join(DIR3D, "estilo")
WAV = os.path.join(SALIDA, "microondas_B_sintetizador.wav")
ESCENA3D = os.path.join(AQUI, "escena3d_blender.py")
BLENDER = os.environ.get("BLENDER_EXE") or r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
R = L.R
FPB = 15
SETS = ("Laboratorio", "Pueblo", "Ciencia")

ESTILO = [(1.0, "b1 hook"), (5.0, "b5 microwave"), (10.5, "b10 left school"), (17.5, "b17 electricity"),
          (23.5, "b23 magnetrons"), (30.5, "b30 running"), (36.5, "b36 melted"), (41.5, "b41 popcorn"),
          (45.5, "b45 pop"), (50.0, "b50 kettle"), (54.8, "b54 leans in"), (56.6, "b56 BOOM"),
          (61.0, "b61 egg face"), (63.5, "b63 zoom"), (66.5, "b66 shake"), (72.0, "b72 heat"),
          (76.5, "b76 steam"), (78.6, "b78 burst"), (82.0, "b82 1947 oven"), (89.5, "b89 750 lb"),
          (94.5, "b94 patents"), (98.0, "b98 bonus?"), (101.5, "b101 $2"), (109.0, "b109 loop")]


def frame_de_beat(b):
    return 1 + int(round(b * FPB))


def partes():
    """Tramos de frames (1-based) con el set que se ve en cada uno."""
    out = []
    for b0, b1, st, _ in L.PLANOS:
        a, b = frame_de_beat(b0), frame_de_beat(b1) - 1
        if out and out[-1][2] == st and out[-1][1] == a - 1:
            out[-1] = (out[-1][0], b, st)
        else:
            out.append((a, b, st))
    return out


def _entorno():
    env = dict(os.environ)
    if TEXTURAS:
        env["MW_TEXTURAS"] = TEXTURAS
    else:
        env["MW_SIN_TEXTURAS"] = "1"
    return env


def _blender(args, registro):
    with open(registro, "w", encoding="utf-8", errors="replace") as f:
        p = subprocess.run([BLENDER, "-b"] + args, stdout=f, stderr=subprocess.STDOUT, env=_entorno())
    if p.returncode != 0:
        raise RuntimeError(f"Blender falló (código {p.returncode}); mira {registro}")


def construir(rapido=False):
    os.makedirs(DIR3D, exist_ok=True)
    t = time.time()
    _blender(["--factory-startup", "--python", ESCENA3D, "--", "construir", BLEND] + (["rapido"] if rapido else []),
             os.path.join(DIR3D, "construir.log"))
    print(f"Escena 3D construida en {time.time() - t:.0f} s: {BLEND}", flush=True)


def componer_archivo(png, B):
    sup, ctx = F.lienzo(1080, 1920)
    img = cairo.ImageSurface.create_from_png(png)
    ctx.set_source_surface(img, 0, 0)
    ctx.paint()
    textos.textos(ctx, B % L.NB)
    sup.flush()
    return bytes(sup.get_data())


def componer_frame(i):
    """Frame i (desde 0): la imagen de Blender + los textos."""
    return componer_archivo(os.path.join(FRAMES, f"{i + 1:04d}.png"), R.beat_de_frame(i))


def _expr_excluir(visible):
    fuera = [c for c in SETS if c != visible]
    return ("import bpy; lc = bpy.context.view_layer.layer_collection.children; "
            f"[setattr(lc[c], 'exclude', True) for c in {fuera!r}]")


def estilo():
    os.makedirs(ESTILO_DIR, exist_ok=True)
    t = time.time()
    por_set = {}
    for b, _ in ESTILO:
        f = frame_de_beat(b)
        st = next(s for a, e, s in partes() if a <= f <= e)
        por_set.setdefault(st, []).append(f)
    for st, frames in por_set.items():
        _blender([BLEND, "--python-expr", _expr_excluir(st), "-o", os.path.join(ESTILO_DIR, "####"), "-F", "PNG",
                  "-f", ",".join(map(str, frames))], os.path.join(DIR3D, f"estilo_{st}.log"))
    n = len(ESTILO)
    print(f"{n} fotogramas en {time.time() - t:.0f} s ({(time.time() - t) / n:.1f} s/frame)", flush=True)
    imgs, etis = [], []
    for b, eti in ESTILO:
        f = frame_de_beat(b)
        imgs.append(V.a_imagen(componer_archivo(os.path.join(ESTILO_DIR, f"{f:04d}.png"), (f - 1) / FPB)))
        etis.append(eti)
    ruta = os.path.join(SALIDA, f"estilo_fotogramas{SUF}.jpg")
    V.hoja_contacto(imgs, etis, ruta, columnas=8, ancho_mini=200)
    print("Fotogramas de estilo:", ruta, flush=True)
    return ruta


def audio():
    os.makedirs(SALIDA, exist_ok=True)
    x = componer(R, PERFILES["B"], L.INTENSIDAD, L.MELODIA_PICO)
    y, lufs, pico = MOT.master(x, lufs_obj=-14.0, pico_db=-1.0)
    MOT.escribe_wav(WAV, y)
    costura = float(np.abs(y[:, 0] - y[:, -1]).max())
    malos = R.comprobar_rejilla()
    print(f"Audio: {WAV} ({y.shape[1] / MOT.SR:.2f} s, {lufs:.1f} LUFS, pico {pico:.1f} dBFS, "
          f"salto en la costura {costura:.4f}, eventos fuera de la rejilla: {len(malos)})", flush=True)
    return WAV


def _trozos(tam=120):
    """Trozos de frames que faltan, cada uno dentro de una sola parte (un solo set)."""
    out = []
    for a, b, visible in partes():
        faltan = [f for f in range(a, b + 1) if not os.path.exists(os.path.join(FRAMES, f"{f:04d}.png"))]
        while faltan:
            s = faltan[0]
            e = min(faltan[-1], s + tam - 1)
            out.append((s, e, visible))
            faltan = [f for f in faltan if f > e]
    return out


def video(procesos=3):
    os.makedirs(FRAMES, exist_ok=True)
    n = R.frames
    cola = _trozos()
    if cola:
        t = time.time()
        activos = []
        k = 0
        while cola or activos:
            while cola and len(activos) < procesos:
                s, e, visible = cola.pop(0)
                log = open(os.path.join(DIR3D, f"render_{k}.log"), "w", encoding="utf-8", errors="replace")
                k += 1
                activos.append((subprocess.Popen([BLENDER, "-b", BLEND, "--python-expr", _expr_excluir(visible),
                                                  "-o", os.path.join(FRAMES, "####"), "-F", "PNG",
                                                  "-s", str(s), "-e", str(e), "-a"],
                                                 stdout=log, stderr=subprocess.STDOUT, env=_entorno()), log))
            time.sleep(5)
            for p, log in [x for x in activos if x[0].poll() is not None]:
                log.close()
                activos.remove((p, log))
                if p.returncode != 0:
                    raise RuntimeError(f"Un render de Blender falló (código {p.returncode}); mira {DIR3D}\\render_*.log")
            hechos = sum(1 for f in range(1, n + 1) if os.path.exists(os.path.join(FRAMES, f"{f:04d}.png")))
            print(f"Blender: {hechos}/{n} frames, {100 * hechos / n:.0f}% ({time.time() - t:.0f} s)", flush=True)
        print(f"Blender terminó en {time.time() - t:.0f} s", flush=True)
    if not os.path.exists(WAV):
        audio()
    mudo = os.path.join(SALIDA, f"microondas{SUF}_mudo.mp4")
    V.render_mp4(componer_frame, n, mudo, fps=R.fps,
                 progreso=lambda i, m, s: print(f"  texto + vídeo: {i}/{m} frames, {100 * i / m:.0f}% ({s:.0f} s)",
                                                flush=True))
    mp4 = os.path.join(SALIDA, f"microondas{SUF}_B_sintetizador.mp4")
    V.mezclar(mudo, WAV, mp4)
    ruta_hoja = hoja_final()
    print("Vídeo:", mp4, f"({V.duracion(mp4):.2f} s)", "\nHoja final:", ruta_hoja, flush=True)
    return mp4


def hoja_final():
    imgs, etis = [], []
    for c in range(R.compases):
        b = c * 4 + 1.6
        i = int(R.seg(b) * R.fps)
        imgs.append(V.a_imagen(componer_frame(i)))
        etis.append(f"bar {c + 1} ({R.seg(b):.1f}s)")
    ruta = os.path.join(SALIDA, f"microondas{SUF}_hoja_final.jpg")
    V.hoja_contacto(imgs, etis, ruta, columnas=7, ancho_mini=200)
    return ruta


def main():
    pasos = sys.argv[1:] or ["construir", "estilo", "audio", "video"]
    rapido = "rapido" in pasos
    print("Texturas:", TEXTURAS or "ninguna (look A)", flush=True)
    if "construir" in pasos:
        construir(rapido)
    if "estilo" in pasos:
        estilo()
    if "audio" in pasos:
        audio()
    if "video" in pasos:
        video()


if __name__ == "__main__":
    main()
