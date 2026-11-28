"""'Director de voz': edita la ENTONACIÓN de frases de Kokoro con Praat (Parselmouth), gratis y local.

Problema (colaborador, 2026-11-28): las palabras suenan bien, pero se dicen planas; la melodía no
sigue el sentido de la frase. Las voces ligeras (Piper, Kokoro) leen cada frase con la misma
melodía neutra. Este script la cambia a mano, palabra por palabra:
  - Whisper da el tiempo exacto de cada palabra;
  - acentos: la palabra clave sube N semitonos (pico al principio de la palabra) y se alarga;
  - rango: toda la frase sube y baja más (factor sobre la distancia a su tono medio);
  - pausas: silencio después de una palabra (suspense);
  - final: 'pregunta' (sube al final), 'caida' / 'caida_fuerte' (baja al final, remate).
Se resintetiza con PSOLA (Praat 'overlap-add'). Si se exagera mucho, suena metálico.

Corre con el Python de herramientas/voz_ligera:
  ..\\..\\..\\..\\herramientas\\voz_ligera\\venv\\Scripts\\python.exe -I entonacion.py [voz]   (por defecto am_fenrir)
  (por defecto: am_fenrir y solo la frase 0, el gancho; para varias: entonacion.py am_fenrir 0,17,18)
Deja: salida/voz_kokoro/<voz>_dirigida/NN.wav (solo las frases dirigidas)
      salida/voz_kokoro/ab_entonacion_<voz>.mp3 (cada frase dirigida: antes y después)
      y la medición (tono, duración, encaje) en dirigida.json.
Después: ..\\..\\..\\..\\.venv\\Scripts\\python.exe -I narrado.py kokoro:<voz>_dirigida
"""
import json
import os
import re
import subprocess
import sys

import numpy as np
import soundfile as sf

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import voz_kokoro as VK  # noqa: E402
from lineas_narracion import LINEAS  # noqa: E402

# Dirección de cada frase. acentos: (palabra, semitonos, alargar). pausas: (después de la palabra, segundos).
DIRECCION = {
    0: dict(rango=1.35, acentos=[("melted", 4.0, 1.22), ("microwave", 4.5, 1.15)], pausas=[("bar", .2)],
            final="caida"),
    17: dict(rango=1.3, acentos=[("bonus", 3.5, 1.25)], pausas=[], final="pregunta"),
    18: dict(rango=1.2, acentos=[("two", 4.5, 1.35)], pausas=[("two", .12)], final="caida_fuerte"),
}
FINALES = {"pregunta": 6.0, "caida": -2.5, "caida_fuerte": -5.0}


def _norm(p):
    p = p.lower().replace("$2", "two")        # Whisper escribe "Two dollars" como "$2"
    return re.sub(r"[^a-z']", "", p)


def palabras_con_tiempo(a, sr):
    from faster_whisper import WhisperModel
    if VK._whisper is None:
        VK._whisper = WhisperModel("base.en", device="cpu", compute_type="int8",
                                   download_root=os.path.join(VK.MOD, "whisper"))
    a16 = np.interp(np.arange(0, len(a), sr / 16000), np.arange(len(a)), a).astype(np.float32)
    segs, _ = VK._whisper.transcribe(a16, language="en", beam_size=1, word_timestamps=True)
    return [(_norm(w.word), w.start, w.end) for s in segs for w in s.words]


def busca(palabras, objetivo):
    for p, t0, t1 in palabras:
        if p == objetivo or p.startswith(objetivo):
            return t0, t1
    raise ValueError(f"no encuentro '{objetivo}' en {[p for p, _, _ in palabras]}")


def dirige(a, sr, d):
    import parselmouth
    from parselmouth.praat import call
    pal = palabras_con_tiempo(a, sr)
    # 1) pausas (se insertan en el audio y se corren los tiempos de las palabras siguientes)
    for objetivo, seg in sorted(d.get("pausas", []), key=lambda x: -busca(pal, x[0])[1]):
        _, t1 = busca(pal, objetivo)
        i = int(t1 * sr)
        a = np.concatenate([a[:i], np.zeros(int(seg * sr), np.float32), a[i:]])
        pal = [(p, w0 + seg if w0 >= t1 else w0, w1 + seg if w1 > t1 else w1) for p, w0, w1 in pal]
    snd = parselmouth.Sound(a.astype(np.float64), sampling_frequency=sr)
    dur = snd.get_total_duration()
    manip = call(snd, "To Manipulation", 0.01, 60, 400)
    pitch = snd.to_pitch(time_step=0.01, pitch_floor=60, pitch_ceiling=400)
    f0 = pitch.selected_array["frequency"]
    ts = pitch.xs()
    sonoras = f0 > 0
    med = float(np.median(f0[sonoras]))
    st = np.zeros_like(f0)
    st[sonoras] = 12 * np.log2(f0[sonoras] / med)
    # 2) melodía nueva = rango ampliado + acentos + final
    nuevo = st * d.get("rango", 1.0)
    for objetivo, semitonos, _ in d.get("acentos", []):
        w0, w1 = busca(pal, objetivo)
        s = np.clip((ts - w0) / max(.05, w1 - w0), 0, 1)
        dentro = (ts >= w0) & (ts <= w1)
        nuevo[dentro] += semitonos * np.sin(np.pi * s[dentro] ** 0.6)
    if d.get("final"):
        w0, w1 = pal[-1][1], pal[-1][2]
        s = np.clip((ts - w0) / max(.05, w1 - w0), 0, 1)
        nuevo += FINALES[d["final"]] * np.where(ts >= w0, s, 0)
    pt = call("Create PitchTier", "dirigida", 0, dur)
    for t, v, son in zip(ts, nuevo, sonoras):
        if son:
            call(pt, "Add point", float(t), float(med * 2 ** (v / 12)))
    call([pt, manip], "Replace pitch tier")
    # 3) alargar las palabras clave
    dt = call("Create DurationTier", "dirigida", 0, dur)
    call(dt, "Add point", 0.0, 1.0)
    for objetivo, _, alarga in d.get("acentos", []):
        w0, w1 = busca(pal, objetivo)
        for t, v in ((w0 - .012, 1.0), (w0, alarga), (w1, alarga), (w1 + .012, 1.0)):
            if 0 < t < dur:
                call(dt, "Add point", float(t), float(v))
    call([dt, manip], "Replace duration tier")
    out = call(manip, "Get resynthesis (overlap-add)")
    return np.asarray(out.values[0], dtype=np.float32), pal


def main():
    voz = sys.argv[1] if len(sys.argv) > 1 else "am_fenrir"
    frases = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else [0]
    orig_dir = os.path.join(VK.SALIDA, voz)
    elegida = json.load(open(os.path.join(orig_dir, "elegida.json"), encoding="utf-8"))
    vel = {f["i"]: f["velocidad"] for f in elegida["filas"]}
    dest = os.path.join(VK.SALIDA, f"{voz}_dirigida")
    os.makedirs(dest, exist_ok=True)
    k = VK.kokoro()
    ab, informe = [], []
    for i, (b, texto, lim) in enumerate(LINEAS):
        if i not in frases or i not in DIRECCION:
            continue
        a, sr = k.create(texto, voice=voz, speed=vel.get(i, 1.0), lang="en-us")
        a = VK.recorta(np.asarray(a, dtype=np.float32))
        e, pal = dirige(a, sr, DIRECCION[i])
        e = VK.recorta(e)
        hueco = (lim - b) * VK.SEG_BEAT
        antes, despues = VK.tono(a, sr), VK.tono(e, sr)
        fila = dict(i=i, texto=texto, direccion=DIRECCION[i], palabras=[p for p, _, _ in pal],
                    dura_antes=round(len(a) / sr, 2), dura_despues=round(len(e) / sr, 2),
                    hueco_despues=round(hueco - len(e) / sr, 2),
                    tono_sd_antes=round(antes[0], 2), tono_sd_despues=round(despues[0], 2),
                    rango_antes=round(antes[1], 2), rango_despues=round(despues[1], 2),
                    oido_despues=VK.oye(e, sr))
        informe.append(fila)
        print(fila, flush=True)
        tmp = os.path.join(dest, f"{i:02d}_24k.wav")
        sf.write(tmp, e, sr)
        subprocess.run([os.environ.get("FFMPEG_EXE", "ffmpeg"), "-y", "-loglevel", "error", "-i", tmp, "-af",
                        "highpass=f=70,acompressor=threshold=-20dB:ratio=2.5", "-ar", str(VK.SR_FINAL), "-ac", "1",
                        os.path.join(dest, f"{i:02d}.wav")], check=True)
        os.remove(tmp)
        ab += [a, np.zeros(int(sr * .5), np.float32), e, np.zeros(int(sr * 1.0), np.float32)]
    wav = os.path.join(VK.SALIDA, f"ab_entonacion_{voz}.wav")
    sf.write(wav, np.concatenate(ab), sr)
    subprocess.run([os.environ.get("FFMPEG_EXE", "ffmpeg"), "-y", "-loglevel", "error", "-i", wav, "-c:a",
                    "libmp3lame", "-b:a", "160k", wav[:-4] + ".mp3"], check=True)
    with open(os.path.join(dest, "dirigida.json"), "w", encoding="utf-8") as f:
        json.dump(dict(voz=voz, filas=informe), f, ensure_ascii=False, indent=1)
    malas = [f["i"] for f in informe if f["hueco_despues"] < 0]
    print("NO CABEN:" if malas else "Todas caben.", malas or "", "\nA/B:", wav[:-4] + ".mp3")


if __name__ == "__main__":
    main()
