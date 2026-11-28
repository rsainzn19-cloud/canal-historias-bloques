"""build3d.py: el vídeo 'rayo' en 3D de bloques (Blender + Eevee en la GPU).

Misma línea de tiempo, mismos textos Anton (escena.textos) y la música del perfil B
que la versión vector; solo cambia la imagen. Escena: rayo3d_blender.py.

Uso:
  python -I build3d.py construir         # arma la escena en Blender -> salida/rayo/3d/rayo3d.blend
  python -I build3d.py estilo [rapido]   # fotogramas de estilo con texto -> estilo_fotogramas_3d.jpg
  python -I build3d.py video             # todos los frames (Blender en paralelo) + texto + música
  python -I build3d.py                   # construir + estilo + video

Salida (fuera de git): canales/ciencia/salida/rayo/3d/ y rayo_3d_B_sintetizador.mp4.
Blender: variable BLENDER_EXE (Eevee siempre usa la GPU).
"""
import os
import subprocess
import sys
import time

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ_COD = os.path.abspath(os.path.join(AQUI, "..", ".."))
sys.path.insert(0, AQUI)
sys.path.insert(0, RAIZ_COD)

import cairo  # noqa: E402

import linea_tiempo as L  # noqa: E402
import escena  # noqa: E402  (solo para los textos: misma tipografía y tiempos)
from biblioteca import formas as F  # noqa: E402
from biblioteca import video as V  # noqa: E402

SALIDA = os.path.abspath(os.path.join(RAIZ_COD, "..", "salida", "rayo"))
# Prueba local con texturas externas (RAYO_TEXTURAS): archivos aparte, nada de eso va a git.
SUF = "_tex" if os.environ.get("RAYO_TEXTURAS") else ""
DIR3D = os.path.join(SALIDA, "3d" + SUF)
BLEND = os.path.join(DIR3D, "rayo3d.blend")
FRAMES = os.path.join(DIR3D, "frames")
ESTILO_DIR = os.path.join(DIR3D, "estilo")
# Partes del vídeo: cada proceso de Blender carga solo el set que se ve (las otras colecciones
# quedan excluidas y no se evalúan). Frames 1-based, beats x 15.
SETS = ("Exterior", "Interior", "Aire")
PARTES = [(1, 240, "Exterior"), (241, 570, "Interior"), (571, 960, "Exterior"), (961, 1200, "Aire"),
          (1201, 1440, "Exterior")]
WAV = os.path.join(SALIDA, "rayo_B_sintetizador.wav")
ESCENA3D = os.path.join(AQUI, "rayo3d_blender.py")
BLENDER = os.environ.get("BLENDER_EXE") or r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
R = L.R

ESTILO = [(0.1, "b0 strike + hook"), (5.6, "b5 ~5x surface"), (11.0, "b11 zoom to cloud"),
          (17.0, "b17 inside cloud"), (22.8, "b22 ice + graupel"), (25.1, "b25 collide"),
          (30.2, "b30 swap charge"), (34.8, "b34 separate"), (40.5, "b40 pull out"),
          (45.5, "b45 volts"), (50.6, "b50 stepped leader"), (52.2, "b52 return stroke"),
          (55.5, "b55 50,000F"), (63.0, "b63 into the bolt"), (65.8, "b65 air heats"),
          (69.5, "b69 explodes"), (75.0, "b75 THUNDER"), (83.5, "b83 count"),
          (86.3, "b86 count 3"), (89.6, "b89 rule"), (95.0, "b95 recharge+hook")]


def frame_de_beat(b):
    return 1 + int(round(b * 15))


def _blender(args, registro):
    with open(registro, "w", encoding="utf-8", errors="replace") as f:
        p = subprocess.run([BLENDER, "-b"] + args, stdout=f, stderr=subprocess.STDOUT)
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
    escena.textos(ctx, B % 96)
    sup.flush()
    return bytes(sup.get_data())


def componer(i):
    """Frame i (desde 0): la imagen de Blender + los textos del vídeo vector."""
    return componer_archivo(os.path.join(FRAMES, f"{i + 1:04d}.png"), R.beat_de_frame(i))


def estilo():
    os.makedirs(ESTILO_DIR, exist_ok=True)
    frames = [frame_de_beat(b) for b, _ in ESTILO]
    t = time.time()
    _blender([BLEND, "-o", os.path.join(ESTILO_DIR, "####"), "-F", "PNG", "-f", ",".join(map(str, frames))],
             os.path.join(DIR3D, "estilo.log"))
    print(f"{len(frames)} fotogramas en {time.time() - t:.0f} s ({(time.time() - t) / len(frames):.1f} s/frame)",
          flush=True)
    imgs, etis = [], []
    for (b, eti), f in zip(ESTILO, frames):
        imgs.append(V.a_imagen(componer_archivo(os.path.join(ESTILO_DIR, f"{f:04d}.png"), (f - 1) / 15)))
        etis.append(eti)
    ruta = os.path.join(SALIDA, f"estilo_fotogramas_3d{SUF}.jpg")
    V.hoja_contacto(imgs, etis, ruta, columnas=7, ancho_mini=220)
    print("Fotogramas de estilo 3D:", ruta, flush=True)
    return ruta


def _trozos(tam=120):
    """Trozos de frames que faltan, cada uno dentro de una sola parte (un solo set)."""
    out = []
    for a, b, visible in PARTES:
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
                fuera = [c for c in SETS if c != visible]
                expr = ("import bpy; lc = bpy.context.view_layer.layer_collection.children; "
                        f"[setattr(lc[c], 'exclude', True) for c in {fuera!r}]")
                log = open(os.path.join(DIR3D, f"render_{k}.log"), "w", encoding="utf-8", errors="replace")
                k += 1
                activos.append((subprocess.Popen([BLENDER, "-b", BLEND, "--python-expr", expr,
                                                  "-o", os.path.join(FRAMES, "####"), "-F", "PNG",
                                                  "-s", str(s), "-e", str(e), "-a"],
                                                 stdout=log, stderr=subprocess.STDOUT), log))
            time.sleep(5)
            for p, log in [x for x in activos if x[0].poll() is not None]:
                log.close()
                activos.remove((p, log))
                if p.returncode != 0:
                    raise RuntimeError(f"Un render de Blender falló (código {p.returncode}); mira {DIR3D}\\render_*.log")
            hechos = sum(1 for f in range(1, n + 1) if os.path.exists(os.path.join(FRAMES, f"{f:04d}.png")))
            print(f"Blender: {hechos}/{n} frames, {100 * hechos / n:.0f}% ({time.time() - t:.0f} s)", flush=True)
        print(f"Blender terminó en {time.time() - t:.0f} s", flush=True)
    mudo = os.path.join(SALIDA, f"rayo_3d{SUF}_mudo.mp4")
    V.render_mp4(componer, n, mudo, fps=R.fps,
                 progreso=lambda i, m, s: print(f"  texto + vídeo: {i}/{m} frames ({s:.0f} s)", flush=True))
    mp4 = os.path.join(SALIDA, f"rayo_3d{SUF}_B_sintetizador.mp4")
    V.mezclar(mudo, WAV, mp4)
    ruta_hoja = hoja_final()
    print("Vídeo 3D:", mp4, f"({V.duracion(mp4):.2f} s)", "\nHoja final:", ruta_hoja, flush=True)
    return mp4


def hoja_final():
    imgs, etis = [], []
    for c in range(R.compases):
        b = c * 4 + 1.6
        i = int(R.seg(b) * R.fps)
        imgs.append(V.a_imagen(componer(i)))
        etis.append(f"bar {c + 1} ({R.seg(b):.1f}s)")
    ruta = os.path.join(SALIDA, f"rayo_3d{SUF}_hoja_final.jpg")
    V.hoja_contacto(imgs, etis, ruta, columnas=6, ancho_mini=220)
    return ruta


def main():
    pasos = sys.argv[1:] or ["construir", "estilo", "video"]
    rapido = "rapido" in pasos
    if "construir" in pasos:
        construir(rapido)
    if "estilo" in pasos:
        estilo()
    if "video" in pasos:
        video()


if __name__ == "__main__":
    main()
