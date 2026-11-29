"""Tomas del GANCHO con distintas direcciones y medición de cuánto sube y baja el tono (anti-monótono).

Por qué (colaborador, 2026-11-28): con la voz info_2 "con más energía", la primera frase salía
completamente monótona. VoxCPM2 varía entre tomas y no puedo oírlas, así que se hacen varias y se
mide la melodía con librosa.pyin: desviación y rango (5-95 %) del tono en semitonos. Las más
movidas se guardan para que el colaborador elija de oído.

Uso (con el Python de herramientas/voxcpm):
  ..\\..\\..\\..\\herramientas\\voxcpm\\venv\\Scripts\\python.exe -I gancho_voxcpm.py [ref] [n_mejores]
  (por defecto info_2 y las 3 mejores) -> salida/voz_voxcpm/gancho_<ref>/ y gancho_<ref>_mejores.mp3
  ... gancho_voxcpm.py info_2 felicidad   -> 3 niveles de alegría de la toma elegida (gancho_<ref>_felicidad.mp3)
"""
import json
import os
import subprocess
import sys

import numpy as np
import soundfile as sf

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import voz_voxcpm as VV  # noqa: E402

DIRECCIONES = [
    "engaging storyteller, rising excitement",
    "enthusiastic and intrigued",
    "warm and lively, like sharing a surprising fact",
    "excited, with emphasis",
]
SEMILLAS = [11, 23]
# Elegida por el colaborador: la toma A = "excited, with emphasis" (semilla 23).
# Modo "felicidad": la misma dirección con 3 niveles de alegría, en orden (de menos a más).
FELICIDAD = [
    "excited, with emphasis, slightly cheerful",
    "excited, with emphasis, happy and cheerful",
    "excited, with emphasis, very joyful and delighted",
]


def melodia(a, sr):
    import librosa
    a16 = librosa.resample(a, orig_sr=sr, target_sr=16000)
    f0, voz, _ = librosa.pyin(a16, fmin=60, fmax=320, sr=16000)
    f = f0[voz & ~np.isnan(f0)]
    if len(f) < 5:
        return 0.0, 0.0
    st = 12 * np.log2(f / np.median(f))
    return float(np.std(st)), float(np.percentile(st, 95) - np.percentile(st, 5))


def felicidad(ref):
    """3 niveles de alegría sobre la dirección elegida; de cada nivel, la toma más movida que cabe (2 semillas)."""
    b, texto, lim = VV.LINEAS[0]
    hueco = (lim - b) * VV.SEG_BEAT - .08
    dest = os.path.join(VV.SALIDA, f"gancho_{ref}_felicidad")
    os.makedirs(dest, exist_ok=True)
    m = VV.modelo()
    sr = m.tts_model.sample_rate
    ref_wav = os.path.join(VV.SALIDA, f"{ref}.wav")
    if VV.DENOISE:
        ref_wav = VV.referencia_limpia(ref_wav)
    elegidas = []
    for nivel, d in enumerate(FELICIDAD, 1):
        candidatas = []
        for semilla in (23, 11):
            VV.semilla(semilla)
            wav = m.generate(text=f"({d}){texto}", reference_wav_path=ref_wav, cfg_value=VV.CFG,
                             inference_timesteps=10, max_len=1200)
            a = VV.recorta(np.asarray(wav, dtype=np.float32), sr)
            sd, rango = melodia(a, sr)
            candidatas.append(dict(nivel=nivel, direccion=d, semilla=semilla, dura=round(len(a) / sr, 2),
                                   cabe=len(a) / sr <= hueco, tono_sd=round(sd, 2), tono_rango=round(rango, 2), a=a))
        buenas = [c for c in candidatas if c["cabe"]] or candidatas
        mejor = max(buenas, key=lambda c: c["tono_sd"])
        ruta = os.path.join(dest, f"nivel_{nivel}.wav")
        VV._a48(mejor.pop("a"), sr, ruta)
        for c in candidatas:
            c.pop("a", None)
        mejor["wav"] = ruta
        elegidas.append(mejor)
        print({k: v for k, v in mejor.items() if k != "wav"}, flush=True)
    with open(os.path.join(dest, "niveles.json"), "w", encoding="utf-8") as f:
        json.dump(dict(ref=ref, texto=texto, niveles=elegidas), f, ensure_ascii=False, indent=1)
    entradas, filtro = [], ""
    for i, t in enumerate(elegidas):
        entradas += ["-i", t["wav"]]
        filtro += f"[{i}:a]apad=pad_dur=1.0[a{i}];"
    filtro += "".join(f"[a{i}]" for i in range(len(elegidas))) + f"concat=n={len(elegidas)}:v=0:a=1[o]"
    mp3 = os.path.join(VV.SALIDA, f"gancho_{ref}_felicidad.mp3")
    subprocess.run([VV.FFMPEG, "-y", "-loglevel", "error"] + entradas +
                   ["-filter_complex", filtro, "-map", "[o]", "-c:a", "libmp3lame", "-b:a", "160k", mp3], check=True)
    print("MP3:", mp3, flush=True)


def elegido(ref, semillas=(23, 11, 37, 5)):
    """Toma fija del gancho con la dirección elegida (ESTILO[0] de la variante): 4 tomas, se queda
    con la más movida que cabe -> salida/voz_voxcpm/gancho_<ref>_elegido/gancho.wav (FIJAS)."""
    b, texto, lim = VV.LINEAS[0]
    hueco = (lim - b) * VV.SEG_BEAT - .08
    dest = os.path.join(VV.SALIDA, f"gancho_{ref}_elegido{VV.SUF_DENOISE}")
    os.makedirs(dest, exist_ok=True)
    m = VV.modelo()
    sr = m.tts_model.sample_rate
    ref_wav = os.path.join(VV.SALIDA, f"{ref}.wav")
    if VV.DENOISE:
        ref_wav = VV.referencia_limpia(ref_wav)
    tomas = []
    for semilla in semillas:
        VV.semilla(semilla)
        wav = m.generate(text=f"({VV.ESTILO[0]}){texto}", reference_wav_path=ref_wav, cfg_value=VV.CFG,
                         inference_timesteps=10, max_len=1200)
        a = VV.recorta(np.asarray(wav, dtype=np.float32), sr)
        sd, rango = melodia(a, sr)
        tomas.append(dict(semilla=semilla, dura=round(len(a) / sr, 2), cabe=len(a) / sr <= hueco,
                          tono_sd=round(sd, 2), tono_rango=round(rango, 2), a=a))
        print({k: v for k, v in tomas[-1].items() if k != "a"}, flush=True)
    mejor = max([t for t in tomas if t["cabe"]] or tomas, key=lambda t: t["tono_sd"])
    VV._a48(mejor["a"], sr, os.path.join(dest, "gancho.wav"))
    with open(os.path.join(dest, "gancho.json"), "w", encoding="utf-8") as f:
        json.dump(dict(texto=texto, direccion=VV.ESTILO[0], tomas=[{k: v for k, v in t.items() if k != "a"}
                                                                    for t in tomas]), f, ensure_ascii=False, indent=1)
    print("HOOK:", {k: v for k, v in mejor.items() if k != "a"}, flush=True)


def main():
    ref = sys.argv[1] if len(sys.argv) > 1 else "info_2"
    if len(sys.argv) > 2 and sys.argv[2] == "felicidad":
        return felicidad(ref)
    if len(sys.argv) > 2 and sys.argv[2] == "elegido":
        return elegido(ref)
    n_mejores = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    b, texto, lim = VV.LINEAS[0]
    hueco = (lim - b) * VV.SEG_BEAT - .08
    dest = os.path.join(VV.SALIDA, f"gancho_{ref}")
    os.makedirs(dest, exist_ok=True)
    m = VV.modelo()
    sr = m.tts_model.sample_rate
    ref_wav = os.path.join(VV.SALIDA, f"{ref}.wav")
    if VV.DENOISE:
        ref_wav = VV.referencia_limpia(ref_wav)
    tomas = []
    # referencia: la toma "monótona" que el colaborador ya oyó (si existe)
    previa = os.path.join(VV.SALIDA, f"{ref}_info2", "00.wav")
    if os.path.exists(previa):
        a, sra = sf.read(previa, dtype="float32")
        sd, rango = melodia(a, sra)
        print(f"previous take (monotone): sd {sd:.2f} st, range {rango:.2f} st", flush=True)
    for d in DIRECCIONES:
        for semilla in SEMILLAS:
            VV.semilla(semilla)
            wav = m.generate(text=f"({d}){texto}", reference_wav_path=ref_wav, cfg_value=VV.CFG,
                             inference_timesteps=10, max_len=1200)
            a = VV.recorta(np.asarray(wav, dtype=np.float32), sr)
            sd, rango = melodia(a, sr)
            dura = len(a) / sr
            k = len(tomas)
            ruta = os.path.join(dest, f"toma_{k:02d}.wav")
            VV._a48(a, sr, ruta)
            tomas.append(dict(k=k, direccion=d, semilla=semilla, dura=round(dura, 2), cabe=dura <= hueco,
                              tono_sd=round(sd, 2), tono_rango=round(rango, 2), wav=ruta))
            print(tomas[-1], flush=True)
    buenas = sorted([t for t in tomas if t["cabe"]], key=lambda t: (t["tono_sd"], t["tono_rango"]), reverse=True)
    mejores = buenas[:n_mejores]
    with open(os.path.join(dest, "tomas.json"), "w", encoding="utf-8") as f:
        json.dump(dict(ref=ref, texto=texto, tomas=tomas, mejores=[t["k"] for t in mejores]), f, ensure_ascii=False,
                  indent=1)
    entradas, filtro = [], ""
    for i, t in enumerate(mejores):
        entradas += ["-i", t["wav"]]
        filtro += f"[{i}:a]apad=pad_dur=1.0[a{i}];"
    filtro += "".join(f"[a{i}]" for i in range(len(mejores))) + f"concat=n={len(mejores)}:v=0:a=1[o]"
    mp3 = os.path.join(VV.SALIDA, f"gancho_{ref}_mejores.mp3")
    subprocess.run([VV.FFMPEG, "-y", "-loglevel", "error"] + entradas +
                   ["-filter_complex", filtro, "-map", "[o]", "-c:a", "libmp3lame", "-b:a", "160k", mp3], check=True)
    print("BEST (in order):", [(t["k"], t["direccion"], t["tono_sd"]) for t in mejores], "\nMP3:", mp3, flush=True)


if __name__ == "__main__":
    main()
