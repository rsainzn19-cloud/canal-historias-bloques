"""PRUEBA CON NARRADOR del experimento 'microondas al estilo Fun Fact'.

Pregunta del colaborador (2026-11-28): ¿cómo funcionaría una voz de narrador con un vídeo así, que va
todo en el beat? Propuesta: la voz manda y lo demás se ajusta a la rejilla.
- Cada frase empieza en el beat de su tarjeta (o en la corchea siguiente). La voz no va "en el beat",
  pero cada frase arranca en uno.
- Las tarjetas pasan a ser palabras clave (textos_narrado.py): el texto no repite la frase entera.
- La música baja ~10 dB mientras habla (ducking) y los golpes grandes (BOOM, $2) caen en los huecos.
- No hace falta volver a renderizar en Blender: usa los frames ya hechos por build.py video.

Voz: Piper local, en_US-ryan-high, con el mismo filtro que pipeline/voz.py para el narrador inglés.

Uso:  python -I narrado.py            # voz + mezcla + vídeo + hoja  (necesita salida/3d<suf>/frames)
      python -I narrado.py voz        # solo genera y mide las frases (rápido)
"""
import json
import os
import subprocess
import sys
import tempfile
import wave

AQUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(AQUI, "..", "..", "..", ".."))
sys.path.insert(0, AQUI)
sys.path.insert(1, os.path.join(REPO, "canales", "ciencia", "codigo"))

import numpy as np  # noqa: E402

import build  # noqa: E402
import linea_tiempo as L  # noqa: E402
# Idioma: "idioma:es" en la línea de comandos usa las frases y las tarjetas en español
IDIOMA = next((a.split(":", 1)[1] for a in sys.argv[1:] if a.startswith("idioma:")), "en")
if IDIOMA == "es":
    import textos_narrado_es as textos_narrado  # noqa: E402
else:
    import textos_narrado  # noqa: E402
from biblioteca import formas as F  # noqa: E402
from biblioteca import video as V  # noqa: E402
from biblioteca.audio import motor as MOT  # noqa: E402
from biblioteca.audio.perfiles import PERFILES, componer  # noqa: E402

MODELO = os.path.join(REPO, "pipeline", "voz", "modelos", "en_US-ryan-high.onnx")
VELOCIDAD = .85
FILTRO = "highpass=f=70,acompressor=threshold=-20dB:ratio=2.5,volume=1.3"
SEG_BEAT = L.R.seg_beat
DUCK_DB = -10.0
VOZ_LUFS = -15.0           # nivel de la voz sola (partes habladas) antes del máster
DIR_VOZ = os.path.join(build.SALIDA, "voz_en")

if IDIOMA == "es":
    from lineas_narracion_es import LINEAS  # noqa: E402
else:
    from lineas_narracion import LINEAS  # noqa: E402  (beat, frase, beat límite)


def _ffmpeg():
    return os.environ.get("FFMPEG_EXE", "ffmpeg")


def _lee_wav(ruta):
    with wave.open(ruta) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        return a, w.getframerate()


# Voz ya hecha por otro script: "kokoro:<voz>" (salida/voz_kokoro/<voz>) o "voxcpm:<ref>" (salida/voz_voxcpm/<ref>)
_ARG = next((a for a in sys.argv[1:] if a.startswith(("kokoro:", "voxcpm:"))), None)
MOTOR, VOZ = (_ARG.split(":", 1) if _ARG else (None, None))
SUF_VOZ = (f"_{MOTOR}_{VOZ}" if VOZ else "") + ("_es" if IDIOMA == "es" else "")
SUF_MUDO = "_es" if IDIOMA == "es" else ""


def genera_voz():
    """Devuelve [(beat, texto, límite, audio mono 48 kHz)]. Con 'kokoro:<voz>' lee las tomas de
    voz_kokoro.py (salida/voz_kokoro/<voz>/); si no, sintetiza con Piper (con caché por texto)."""
    if VOZ:
        out = []
        for k, (b, txt, lim) in enumerate(LINEAS):
            a, sr = _lee_wav(os.path.join(build.SALIDA, f"voz_{MOTOR}", VOZ, f"{k:02d}.wav"))
            assert sr == MOT.SR
            out.append((b, txt, lim, a))
        return out
    from piper import PiperVoice, SynthesisConfig
    os.makedirs(DIR_VOZ, exist_ok=True)
    voz = None
    out = []
    for k, (b, txt, lim) in enumerate(LINEAS):
        fin = os.path.join(DIR_VOZ, f"{k:02d}.wav")
        marca = fin + ".txt"
        if not (os.path.exists(fin) and os.path.exists(marca) and open(marca, encoding="utf-8").read() == f"{VELOCIDAD}|{txt}"):
            if voz is None:
                voz = PiperVoice.load(MODELO)
            crudo = os.path.join(DIR_VOZ, f"{k:02d}_crudo.wav")
            with wave.open(crudo, "wb") as wf:
                voz.synthesize_wav(txt, wf, syn_config=SynthesisConfig(length_scale=VELOCIDAD))
            recorte = ("silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                       "silenceremove=start_periods=1:start_threshold=-45dB,areverse")
            subprocess.run([_ffmpeg(), "-y", "-loglevel", "error", "-i", crudo, "-af", FILTRO + "," + recorte,
                            "-ar", str(MOT.SR), "-ac", "1", fin], check=True)
            os.remove(crudo)
            with open(marca, "w", encoding="utf-8") as f:
                f.write(f"{VELOCIDAD}|{txt}")
        a, sr = _lee_wav(fin)
        assert sr == MOT.SR
        out.append((b, txt, lim, a))
    return out


def informe(lineas):
    """Comprueba que cada frase termina antes de su límite. Devuelve la lista de las que no caben."""
    malas = []
    print(f"{'beat':>6} {'s':>6} {'dura':>5} {'hueco':>6}  frase")
    for b, txt, lim, a in lineas:
        dura = len(a) / MOT.SR
        hueco = (lim - b) * SEG_BEAT - dura
        print(f"{b:6.2f} {b * SEG_BEAT:6.2f} {dura:5.2f} {hueco:6.2f}  {txt}")
        if hueco < 0:
            malas.append((b, txt, round(-hueco, 2)))
    if malas:
        print("NO CABEN:", malas)
    return malas


def pista_voz(lineas, n):
    v = np.zeros(n, dtype=np.float32)
    tramos = []
    for b, _, _, a in lineas:
        i = int(round(b * SEG_BEAT * MOT.SR))
        j = min(n, i + len(a))
        v[i:j] += a[:j - i]
        tramos.append((i, j))
    return v, tramos


def envolvente_ducking(n, tramos, previo=.08, cola=.30, suave=.06):
    m = np.zeros(n, dtype=np.float32)
    for i, j in tramos:
        m[max(0, i - int(previo * MOT.SR)):min(n, j + int(cola * MOT.SR))] = 1.0
    k = max(1, int(suave * MOT.SR))
    m = np.convolve(m, np.ones(k, dtype=np.float32) / k, mode="same")
    g = 10 ** (DUCK_DB / 20)
    return 1.0 - (1.0 - g) * m


def mezcla(lineas):
    musica = componer(L.R, PERFILES["B"], L.INTENSIDAD, L.MELODIA_PICO)
    musica, lufs_m, _ = MOT.master(musica, lufs_obj=-14.0, pico_db=-1.0)
    n = musica.shape[1]
    v, tramos = pista_voz(lineas, n)
    # nivel de la voz: medida solo en las partes habladas
    hablado = np.concatenate([v[i:j] for i, j in tramos])
    l_voz = MOT._lufs_ffmpeg(np.stack([hablado, hablado]))
    v *= 10 ** ((VOZ_LUFS - l_voz) / 20)
    duck = envolvente_ducking(n, tramos)
    mix = musica * duck[None, :] + np.stack([v, v]) * 0.92
    y, lufs, pico = MOT.master(mix, lufs_obj=-14.0, pico_db=-1.0)
    ruta = os.path.join(build.SALIDA, f"microondas_narrado{SUF_VOZ}_B_sintetizador.wav")
    MOT.escribe_wav(ruta, y)
    print(f"Mezcla: {ruta} (música sola {lufs_m:.1f} LUFS; voz hablada {l_voz:.1f} -> {VOZ_LUFS} LUFS; "
          f"ducking {DUCK_DB} dB; final {lufs:.1f} LUFS, pico {pico:.1f} dBFS)", flush=True)
    return ruta, tramos


def componer_frame(i):
    png = os.path.join(build.FRAMES, f"{i + 1:04d}.png")
    import cairo
    sup, ctx = F.lienzo(1080, 1920)
    img = cairo.ImageSurface.create_from_png(png)
    ctx.set_source_surface(img, 0, 0)
    ctx.paint()
    textos_narrado.textos(ctx, L.R.beat_de_frame(i) % L.NB)
    sup.flush()
    return bytes(sup.get_data())


def video(wav):
    n = L.R.frames
    faltan = [f for f in range(1, n + 1) if not os.path.exists(os.path.join(build.FRAMES, f"{f:04d}.png"))]
    if faltan:
        raise SystemExit(f"Faltan {len(faltan)} frames de Blender: corre antes 'build.py video'.")
    mudo = os.path.join(build.SALIDA, f"microondas{build.SUF}_narrado{SUF_MUDO}_mudo.mp4")
    # La imagen no cambia al cambiar de voz: el vídeo mudo con las tarjetas se reutiliza si es más nuevo que
    # los frames y que textos_narrado.py (solo se vuelve a mezclar el audio y a juntarlo, en segundos).
    fuentes = [os.path.join(AQUI, "textos_narrado_es.py" if IDIOMA == "es" else "textos_narrado.py"),
               os.path.join(AQUI, "textos.py"),
               os.path.join(build.FRAMES, f"{n:04d}.png")]
    reusar = os.path.exists(mudo) and all(os.path.getmtime(mudo) > os.path.getmtime(f) for f in fuentes)
    if reusar:
        print("Vídeo mudo reutilizado (la imagen no cambió):", mudo, flush=True)
    else:
        V.render_mp4(componer_frame, n, mudo, fps=L.R.fps,
                     progreso=lambda i, m, s: print(f"  texto + vídeo: {i}/{m} frames, {100 * i / m:.0f}% ({s:.0f} s)",
                                                    flush=True))
    mp4 = os.path.join(build.SALIDA, f"microondas{build.SUF}_narrado{SUF_VOZ}.mp4")
    V.mezclar(mudo, wav, mp4)
    movil = os.path.join(build.SALIDA, f"microondas{build.SUF}_narrado{SUF_VOZ}_movil.mp4")
    subprocess.run([_ffmpeg(), "-y", "-loglevel", "error", "-i", mp4, "-vf", "scale=720:1280", "-c:v", "libx264",
                    "-crf", "26", "-preset", "medium", "-c:a", "aac", "-b:a", "160k", movil], check=True)
    if reusar:
        print("Vídeo:", mp4, f"({V.duracion(mp4):.2f} s)", "| Móvil:", movil, flush=True)
        return mp4
    imgs, etis = [], []
    for c in range(L.R.compases):
        b = c * 4 + 1.6
        i = int(L.R.seg(b) * L.R.fps)
        imgs.append(V.a_imagen(componer_frame(i)))
        etis.append(f"bar {c + 1} ({L.R.seg(b):.1f}s)")
    hoja = os.path.join(build.SALIDA, f"microondas{build.SUF}_narrado{SUF_VOZ}_hoja.jpg")
    V.hoja_contacto(imgs, etis, hoja, columnas=7, ancho_mini=200)
    print("Vídeo:", mp4, f"({V.duracion(mp4):.2f} s)\nMóvil:", movil, "\nHoja:", hoja, flush=True)
    return mp4


def main():
    pasos = [a for a in sys.argv[1:] if not a.startswith(("kokoro:", "voxcpm:", "idioma:"))] or ["voz", "mezcla", "video"]
    lineas = genera_voz()
    malas = informe(lineas)
    os.makedirs(DIR_VOZ, exist_ok=True)
    with open(os.path.join(DIR_VOZ, f"tiempos{SUF_VOZ}.json"), "w", encoding="utf-8") as f:
        json.dump([{"beat": b, "s": round(b * SEG_BEAT, 3), "dura_s": round(len(a) / MOT.SR, 3), "limite_beat": lim,
                    "texto": t} for b, t, lim, a in lineas], f, ensure_ascii=False, indent=1)
    if malas and "forzar" not in pasos:
        raise SystemExit("Hay frases que no caben en su hueco: acórtalas (o 'forzar').")
    if "mezcla" in pasos or "video" in pasos:
        wav, _ = mezcla(lineas)
        if "video" in pasos:
            video(wav)


if __name__ == "__main__":
    main()
