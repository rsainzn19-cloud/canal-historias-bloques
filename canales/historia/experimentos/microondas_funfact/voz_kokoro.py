"""Voz del narrador con Kokoro-82M (ligera, local) y medición de cada toma.

Corre con el Python de herramientas/voz_ligera (no con el .venv del proyecto):
  ..\\..\\..\\..\\herramientas\\voz_ligera\\venv\\Scripts\\python.exe -I voz_kokoro.py probar   # compara voces
  ..\\..\\..\\..\\herramientas\\voz_ligera\\venv\\Scripts\\python.exe -I voz_kokoro.py <voz>    # deja la elegida

Qué mide de cada voz (no puedo oír, así que mido):
- expresividad: cuánto sube y baja el tono (desviación en semitonos y rango 5-95 %, con Parselmouth);
- claridad: Whisper (base.en) vuelve a escribir cada frase y se compara con el texto;
- encaje: si cada frase termina antes de su límite en la línea de tiempo.
La toma elegida se guarda en salida/voz_kokoro/NN.wav (48 kHz, mono) para narrado.py --voz kokoro.

Kokoro-82M: Apache-2.0 (hexgrad/Kokoro-82M). kokoro-onnx: MIT. Modelos en herramientas/voz_ligera/modelos.
"""
import difflib
import json
import os
import re
import subprocess
import sys

import numpy as np
import soundfile as sf

AQUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(AQUI, "..", "..", "..", ".."))
sys.path.insert(0, AQUI)
from lineas_narracion import LINEAS  # noqa: E402

MOD = os.path.join(REPO, "herramientas", "voz_ligera", "modelos")
SALIDA = os.path.join(AQUI, "salida", "voz_kokoro")
SEG_BEAT = 0.5          # 120 BPM
SR_FINAL = 48000
CANDIDATAS = ["am_michael", "am_fenrir", "am_puck", "am_onyx", "bm_george", "bm_fable", "af_heart", "af_bella"]
# velocidad por frase: lo normal 1.0; el gancho un poco más rápido y el remate más lento
VEL = {0: 1.05, 18: 0.9, 17: 0.95}


def kokoro():
    from kokoro_onnx import Kokoro
    return Kokoro(os.path.join(MOD, "kokoro-v1.0.onnx"), os.path.join(MOD, "voices-v1.0.bin"))


def recorta(a, umbral=0.01):
    idx = np.where(np.abs(a) > umbral)[0]
    if len(idx) == 0:
        return a
    return a[max(0, idx[0] - 240):idx[-1] + 480]


def tono(a, sr):
    """(desviación en semitonos, rango 5-95 % en semitonos) del tono de la voz."""
    import parselmouth
    p = parselmouth.Sound(a.astype(np.float64), sampling_frequency=sr).to_pitch(time_step=0.01, pitch_floor=60,
                                                                                 pitch_ceiling=400)
    f = p.selected_array["frequency"]
    f = f[f > 0]
    if len(f) < 5:
        return 0.0, 0.0
    st = 12 * np.log2(f / np.median(f))
    return float(np.std(st)), float(np.percentile(st, 95) - np.percentile(st, 5))


_whisper = None


def oye(a, sr):
    """Lo que entiende Whisper (base.en)."""
    global _whisper
    from faster_whisper import WhisperModel
    if _whisper is None:
        _whisper = WhisperModel("base.en", device="cpu", compute_type="int8",
                                download_root=os.path.join(MOD, "whisper"))
    a16 = np.interp(np.arange(0, len(a), sr / 16000), np.arange(len(a)), a).astype(np.float32)
    segs, _ = _whisper.transcribe(a16, language="en", beam_size=1)
    return " ".join(s.text for s in segs).strip()


NUM = {"1947": "nineteen forty seven", "12": "twelve", "750": "seven hundred fifty", "100": "a hundred",
       "2": "two", "6": "six", "$2": "two dollars"}


def palabras(t):
    t = t.lower().replace("-", " ")
    for k, v in NUM.items():
        t = re.sub(rf"(?<![\w$]){re.escape(k)}(?!\w)", v, t)
    return re.findall(r"[a-z']+", t)


def claridad(texto, oido):
    return difflib.SequenceMatcher(None, palabras(texto), palabras(oido)).ratio()


def sintetiza(k, voz, i, texto):
    a, sr = k.create(texto, voice=voz, speed=VEL.get(i, 1.0), lang="en-us")
    return recorta(np.asarray(a, dtype=np.float32)), sr


def mide_voz(k, voz, con_whisper=True):
    filas = []
    for i, (b, texto, lim) in enumerate(LINEAS):
        a, sr = sintetiza(k, voz, i, texto)
        dura = len(a) / sr
        sd, rango = tono(a, sr)
        fila = dict(i=i, beat=b, texto=texto, dura=round(dura, 2), hueco=round((lim - b) * SEG_BEAT - dura, 2),
                    tono_sd=round(sd, 2), tono_rango=round(rango, 2))
        if con_whisper:
            o = oye(a, sr)
            fila.update(oido=o, claridad=round(claridad(texto, o), 2))
        filas.append(fila)
    return filas


def resumen(nombre, filas):
    sd = np.mean([f["tono_sd"] for f in filas])
    rg = np.mean([f["tono_rango"] for f in filas])
    cl = np.mean([f.get("claridad", 1) for f in filas])
    no_caben = [f["i"] for f in filas if f["hueco"] < 0]
    return dict(voz=nombre, tono_sd=round(float(sd), 2), tono_rango=round(float(rg), 2), claridad=round(float(cl), 2),
                no_caben=no_caben, duracion_total=round(sum(f["dura"] for f in filas), 1))


def mide_piper():
    """Las mismas medidas para las tomas de Piper ya hechas por narrado.py (salida/voz_en)."""
    filas = []
    for i, (b, texto, lim) in enumerate(LINEAS):
        ruta = os.path.join(AQUI, "salida", "voz_en", f"{i:02d}.wav")
        if not os.path.exists(ruta):
            return None
        a, sr = sf.read(ruta, dtype="float32")
        sd, rango = tono(a, sr)
        o = oye(a, sr)
        filas.append(dict(i=i, beat=b, texto=texto, dura=round(len(a) / sr, 2),
                          hueco=round((lim - b) * SEG_BEAT - len(a) / sr, 2), tono_sd=round(sd, 2),
                          tono_rango=round(rango, 2), oido=o, claridad=round(claridad(texto, o), 2)))
    return filas


def probar():
    os.makedirs(SALIDA, exist_ok=True)
    k = kokoro()
    tabla = []
    pf = mide_piper()
    if pf:
        tabla.append(resumen("piper en_US-ryan-high (actual)", pf))
    detalle = {}
    for voz in CANDIDATAS:
        filas = mide_voz(k, voz)
        detalle[voz] = filas
        tabla.append(resumen(voz, filas))
        print(tabla[-1], flush=True)
    # muestra para escuchar: el gancho y el remate con cada voz, seguidos
    trozos = []
    for voz in CANDIDATAS:
        for i in (0, 17, 18):
            a, sr = sintetiza(k, voz, i, LINEAS[i][1])
            trozos += [a, np.zeros(int(sr * .35), np.float32)]
        trozos.append(np.zeros(int(sr * .8), np.float32))
    sf.write(os.path.join(SALIDA, "muestra_voces.wav"), np.concatenate(trozos), sr)
    with open(os.path.join(SALIDA, "comparacion.json"), "w", encoding="utf-8") as f:
        json.dump(dict(tabla=tabla, detalle=detalle, piper=pf, orden_muestra=CANDIDATAS), f, ensure_ascii=False, indent=1)
    print("\nvoz                             sd_st  rango  claridad  total_s  no caben")
    for t in tabla:
        print(f"{t['voz']:<32}{t['tono_sd']:>5}  {t['tono_rango']:>5}  {t['claridad']:>8}  {t['duracion_total']:>7}  {t['no_caben']}")


def guardar(voz):
    """Deja la voz elegida en salida/voz_kokoro/<voz>/NN.wav. Si una frase no cabe en su hueco, se
    vuelve a decir un poco más rápido (como mucho 1,3x) hasta que cabe con 0,08 s de margen."""
    dest = os.path.join(SALIDA, voz)
    os.makedirs(dest, exist_ok=True)
    k = kokoro()
    filas = []
    for i, (b, texto, lim) in enumerate(LINEAS):
        hueco = (lim - b) * SEG_BEAT
        vel = VEL.get(i, 1.0)
        a, sr = k.create(texto, voice=voz, speed=vel, lang="en-us")
        a = recorta(np.asarray(a, dtype=np.float32))
        for _ in range(4):
            if len(a) / sr <= hueco - .08 or vel >= 1.3:
                break
            vel = min(1.3, vel * (len(a) / sr) / (hueco - .08) * 1.02)
            a, sr = k.create(texto, voice=voz, speed=vel, lang="en-us")
            a = recorta(np.asarray(a, dtype=np.float32))
        sd, rango = tono(a, sr)
        o = oye(a, sr)
        filas.append(dict(i=i, beat=b, texto=texto, velocidad=round(vel, 3), dura=round(len(a) / sr, 2),
                          hueco=round(hueco - len(a) / sr, 2), tono_sd=round(sd, 2), tono_rango=round(rango, 2),
                          oido=o, claridad=round(claridad(texto, o), 2)))
        tmp = os.path.join(dest, f"{i:02d}_24k.wav")
        sf.write(tmp, a, sr)
        subprocess.run([os.environ.get("FFMPEG_EXE", "ffmpeg"), "-y", "-loglevel", "error", "-i", tmp, "-af",
                        "highpass=f=70,acompressor=threshold=-20dB:ratio=2.5", "-ar", str(SR_FINAL), "-ac", "1",
                        os.path.join(dest, f"{i:02d}.wav")], check=True)
        os.remove(tmp)
    r = resumen(voz, filas)
    with open(os.path.join(dest, "elegida.json"), "w", encoding="utf-8") as f:
        json.dump(dict(voz=voz, filas=filas, resumen=r), f, ensure_ascii=False, indent=1)
    print(r)
    for f_ in filas:
        if f_["hueco"] < 0 or f_["claridad"] < .8 or f_["velocidad"] != VEL.get(f_["i"], 1.0):
            print("  ", f_["i"], f_["velocidad"], f_["hueco"], f_["claridad"], "|", f_["texto"], "->", f_["oido"])


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else "probar"
    if arg == "probar":
        probar()
    else:
        for v in sys.argv[1:]:
            guardar(v)
