"""Narrador con VoxCPM2 (local, Apache-2.0): una voz diseñada una vez y DIRIGIDA frase a frase.

Por qué: Piper y Kokoro dicen las palabras bien pero con una melodía plana (colaborador, 2026-11-28).
VoxCPM2 entiende la frase y acepta dirección en lenguaje natural entre paréntesis al principio
del texto, p. ej. "(teasing, rising question)His bonus for the microwave?".

Pasos (con el Python de herramientas/voxcpm):
  ..\\..\\..\\..\\herramientas\\voxcpm\\venv\\Scripts\\python.exe -I voz_voxcpm.py disenar
      -> salida/voz_voxcpm/ref_1..3.wav: 3 tomas de la voz del narrador diseñada con DESCRIPCION
  ..\\..\\..\\..\\herramientas\\voxcpm\\venv\\Scripts\\python.exe -I voz_voxcpm.py narrar [ref] [frases]
      -> salida/voz_voxcpm/<ref>/NN.wav (48 kHz): cada frase con la voz de la referencia
         (clonada, así el timbre no cambia) + su dirección de ESTILO. Por defecto ref_1 y las 20.
  ..\\..\\..\\..\\.venv\\Scripts\\python.exe -I narrado.py voxcpm:<ref>
      -> el vídeo narrado (la música baja bajo la voz)

Encaje: si una frase no cabe en su hueco de la línea de tiempo se vuelve a generar (hasta 3 veces);
si aún no cabe, se acelera con atempo (como mucho 1,15x, sin cambiar el tono).
Modelo: herramientas/voxcpm/modelos/VoxCPM2 (openbmb/VoxCPM2, ~5 GB). Uso responsable: el modelo
prohíbe suplantar personas; el contenido generado por IA se etiqueta como tal al publicar.
"""
import json
import os
import subprocess
import sys

import numpy as np
import soundfile as sf

AQUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(AQUI, "..", "..", "..", ".."))
sys.path.insert(0, AQUI)
from lineas_narracion import LINEAS  # noqa: E402

MODELO = os.path.join(REPO, "herramientas", "voxcpm", "modelos", "VoxCPM2")
SALIDA = os.path.join(AQUI, "salida", "voz_voxcpm")
SEG_BEAT = 0.5
SR_FINAL = 48000
FFMPEG = os.environ.get("FFMPEG_EXE", "ffmpeg")

DESCRIPCION = ("An adult American man in his thirties, a warm, energetic and expressive documentary storyteller, "
               "clear voice, playful and curious, like a popular science YouTube narrator")
FRASE_REF = "Every great invention starts with a small accident, and this one started in a coat pocket."

# Dirección de cada frase (mismo orden que LINEAS).
ESTILO = [
    "energetic and intrigued, hooking the listener",
    "warm storyteller, brisk",
    "proud and upbeat",
    "confident, a little dramatic",
    "slower, quieter, building suspense",
    "surprised, then a playful aside",
    "curious and playful",
    "mischievous, slightly faster",
    "hushed, suspenseful",
    "laughing, comic timing",
    "curious teacher explaining",
    "simple and clear",
    "tense, rising pressure",
    "impressed",
    "amazed",
    "amused, stressing the number",
    "admiring",
    "teasing question, rising at the end",
    "deadpan punchline, slow",
    "wry and ironic",
]
assert len(ESTILO) == len(LINEAS)


def modelo():
    import torch
    from voxcpm import VoxCPM
    # El paquete arma el modelo vacío en float32 (~9 GB) antes de cargar los pesos bf16 (4,6 GB):
    # en Windows eso pasaba del límite de memoria ("The paging file is too small", 2026-11-28).
    # Armarlo directamente en bfloat16 deja el pico en ~10 GB. El VAE de audio se pasa a float32
    # dentro del paquete igualmente.
    previo = torch.get_default_dtype()
    torch.set_default_dtype(torch.bfloat16)
    try:
        # optimize=False: torch.compile necesita Triton, que en Windows no suele estar
        return VoxCPM.from_pretrained(MODELO, load_denoiser=False, optimize=False)
    finally:
        torch.set_default_dtype(previo)


def recorta(a, sr, umbral=0.01):
    idx = np.where(np.abs(a) > umbral)[0]
    if len(idx) == 0:
        return a
    return a[max(0, idx[0] - int(sr * .01)):idx[-1] + int(sr * .02)]


def semilla(n):
    import torch
    torch.manual_seed(n)
    np.random.seed(n)


def disenar(m):
    os.makedirs(SALIDA, exist_ok=True)
    sr = m.tts_model.sample_rate
    for k in (1, 2, 3):
        semilla(100 + k)
        wav = m.generate(text=f"({DESCRIPCION}){FRASE_REF}", cfg_value=2.0, inference_timesteps=10)
        a = recorta(np.asarray(wav, dtype=np.float32), sr)
        sf.write(os.path.join(SALIDA, f"ref_{k}.wav"), a, sr)
        print(f"ref_{k}.wav: {len(a) / sr:.2f} s", flush=True)
    with open(os.path.join(SALIDA, "ref.json"), "w", encoding="utf-8") as f:
        json.dump(dict(descripcion=DESCRIPCION, frase=FRASE_REF, sample_rate=sr), f, ensure_ascii=False, indent=1)


def _a48(a, sr, ruta, tempo=1.0):
    tmp = ruta[:-4] + "_tmp.wav"
    sf.write(tmp, a, sr)
    filtro = "highpass=f=70,acompressor=threshold=-20dB:ratio=2.5"
    if abs(tempo - 1.0) > 1e-3:
        filtro = f"atempo={tempo:.4f}," + filtro
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", tmp, "-af", filtro, "-ar", str(SR_FINAL), "-ac", "1", ruta],
                   check=True)
    os.remove(tmp)


def narrar(m, ref="ref_1", frases=None):
    ref_wav = os.path.join(SALIDA, f"{ref}.wav")
    if not os.path.exists(ref_wav):
        raise SystemExit(f"Falta {ref_wav}: corre antes 'disenar'.")
    dest = os.path.join(SALIDA, ref)
    os.makedirs(dest, exist_ok=True)
    sr = m.tts_model.sample_rate
    filas = []
    for i, (b, texto, lim) in enumerate(LINEAS):
        if frases is not None and i not in frases:
            continue
        hueco = (lim - b) * SEG_BEAT - .08
        mejor = None
        for intento in range(3):
            semilla(1000 + 17 * i + intento)
            wav = m.generate(text=f"({ESTILO[i]}){texto}", reference_wav_path=ref_wav,
                             cfg_value=2.0, inference_timesteps=10)
            a = recorta(np.asarray(wav, dtype=np.float32), sr)
            if mejor is None or len(a) < len(mejor):
                mejor = a
            if len(a) / sr <= hueco:
                break
        dura = len(mejor) / sr
        tempo = 1.0 if dura <= hueco else min(1.15, dura / hueco)
        _a48(mejor, sr, os.path.join(dest, f"{i:02d}.wav"), tempo)
        fila = dict(i=i, texto=texto, estilo=ESTILO[i], intentos=intento + 1, dura=round(dura, 2),
                    tempo=round(tempo, 3), hueco_final=round(hueco + .08 - dura / tempo, 2))
        filas.append(fila)
        print(fila, flush=True)
    with open(os.path.join(dest, "tomas.json"), "w", encoding="utf-8") as f:
        json.dump(dict(ref=ref, filas=filas), f, ensure_ascii=False, indent=1)
    malas = [f["i"] for f in filas if f["hueco_final"] < 0]
    print("NO CABEN:" if malas else "Todas caben.", malas or "")


def main():
    paso = sys.argv[1] if len(sys.argv) > 1 else "narrar"
    m = modelo()
    if paso == "disenar":
        disenar(m)
    else:
        ref = sys.argv[2] if len(sys.argv) > 2 else "ref_1"
        frases = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else None
        narrar(m, ref, frases)


if __name__ == "__main__":
    main()
