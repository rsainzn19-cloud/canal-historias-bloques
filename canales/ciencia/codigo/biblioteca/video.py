"""Render de frames (en paralelo) directo a ffmpeg, mezcla con audio y hojas de contacto."""
import os
import shutil
import subprocess
import sys
import tempfile
import time
from multiprocessing import Pool

import numpy as np
from PIL import Image


def _ffmpeg():
    return os.environ.get("FFMPEG_EXE", "ffmpeg")


def _frame_a_archivo(args):
    """En el proceso hijo: dibuja el frame y lo deja en un archivo temporal.
    Solo vuelve la ruta: mandar 8 MB por frame por la tubería de multiprocessing
    a veces rompe Python en Windows (AssertionError en _get_more_data) y el
    render se queda colgado para siempre (pasó el 2026-11-28)."""
    fn_frame, i, carpeta = args
    ruta = os.path.join(carpeta, f"{i:06d}.raw")
    with open(ruta, "wb") as f:
        f.write(fn_frame(i))
    return ruta


def render_mp4(fn_frame, n_frames, salida, fps=30, ancho=1080, alto=1920,
               procesos=None, progreso=None, crf=17, lote=None, espera_max=600):
    """fn_frame(i) -> bytes BGRA (ancho*alto*4). Se codifica en H.264 sin audio.
    Renderiza por lotes (memoria y disco acotados) y mientras ffmpeg recibe un
    lote los procesos ya dibujan el siguiente. Si un lote tarda más de
    `espera_max` segundos, falla en vez de quedarse colgado."""
    procesos = procesos or max(1, (os.cpu_count() or 4) - 2)
    lote = lote or procesos * 2
    cmd = [_ffmpeg(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra",
           "-s", f"{ancho}x{alto}", "-r", str(fps), "-i", "-",
           "-c:v", "libx264", "-preset", "medium", "-crf", str(crf),
           "-pix_fmt", "yuv420p", "-movflags", "+faststart", salida]
    carpeta = tempfile.mkdtemp(prefix="frames_", dir=os.path.dirname(os.path.abspath(salida)))
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t0 = time.time()
    hechos = 0

    def tareas(ini):
        return [(fn_frame, i, carpeta) for i in range(ini, min(n_frames, ini + lote))]

    try:
        with Pool(procesos) as pool:
            pendiente = pool.map_async(_frame_a_archivo, tareas(0), chunksize=1)
            for ini in range(0, n_frames, lote):
                rutas = pendiente.get(timeout=espera_max)
                if ini + lote < n_frames:
                    pendiente = pool.map_async(_frame_a_archivo, tareas(ini + lote), chunksize=1)
                for ruta in rutas:
                    with open(ruta, "rb") as f:
                        p.stdin.write(f.read())
                    os.remove(ruta)
                hechos += len(rutas)
                if progreso:
                    progreso(hechos, n_frames, time.time() - t0)
        p.stdin.close()
        if p.wait() != 0:
            raise RuntimeError("ffmpeg falló al codificar " + salida)
    except BaseException:
        p.kill()
        raise
    finally:
        shutil.rmtree(carpeta, ignore_errors=True)


def mezclar(video, wav, salida):
    cmd = [_ffmpeg(), "-y", "-loglevel", "error", "-i", video, "-i", wav,
           "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
           "-shortest", "-movflags", "+faststart", salida]
    subprocess.run(cmd, check=True)


def a_imagen(datos, ancho=1080, alto=1920):
    a = np.frombuffer(datos, np.uint8).reshape(alto, ancho, 4)
    return Image.fromarray(a[..., [2, 1, 0]].copy())


def hoja_contacto(imagenes, etiquetas, salida, columnas=4, ancho_mini=270):
    from PIL import ImageDraw
    alto_mini = int(ancho_mini * 1920 / 1080)
    filas = (len(imagenes) + columnas - 1) // columnas
    margen, alto_eti = 10, 34
    W = columnas * (ancho_mini + margen) + margen
    H = filas * (alto_mini + alto_eti + margen) + margen
    hoja = Image.new("RGB", (W, H), (40, 40, 40))
    d = ImageDraw.Draw(hoja)
    for k, (img, eti) in enumerate(zip(imagenes, etiquetas)):
        c, f = k % columnas, k // columnas
        x = margen + c * (ancho_mini + margen)
        y = margen + f * (alto_mini + alto_eti + margen)
        hoja.paste(img.resize((ancho_mini, alto_mini), Image.LANCZOS), (x, y + alto_eti))
        d.text((x + 4, y + 8), eti, fill=(235, 235, 235))
    hoja.save(salida, quality=90)


def duracion(ruta):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "default=nw=1:nk=1", ruta], capture_output=True, text=True)
    return float(r.stdout.strip())


def lufs(ruta):
    r = subprocess.run([_ffmpeg(), "-hide_banner", "-nostats", "-i", ruta, "-af",
                        "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True)
    txt = r.stderr
    i = txt.rfind("Integrated loudness:")
    val = None
    if i >= 0:
        seg = txt[i:].split("I:")[1].split("LUFS")[0]
        val = float(seg.strip())
    return val
