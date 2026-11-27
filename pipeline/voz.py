"""Paso de voz: guion.json -> voz/<id>/voz.wav + voz/<id>/tiempos.json
- Una síntesis por línea (Piper, local) para tener los tiempos exactos de cada línea.
- Kino: filtro de parlante de tele vieja. NEKO: tono más agudo y metálico.
- tiempos.json: inicio/fin de cada línea, palabras con tiempo aproximado e intensidad de voz por frame (30 fps) para la boca.
Uso: python -I voz.py guiones/<id>.json
"""
import json, os, sys, wave, subprocess, glob, hashlib, shutil
import numpy as np
from piper import PiperVoice, SynthesisConfig

HERE = os.path.dirname(os.path.abspath(__file__))
# ffmpeg: variable FFMPEG_EXE, o el de winget (Gyan.FFmpeg), o el que esté en el PATH (ver SETUP.md)
FF = os.environ.get("FFMPEG_EXE") or next(iter(glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg*\*\bin\ffmpeg.exe"))), None) or shutil.which("ffmpeg")
MOD = os.path.join(HERE, "voz", "modelos")
FPS, SR = 30, 22050
VOCES = {  # personaje -> (modelo, velocidad, filtro ffmpeg)
    "es": {"narrador": ("es_MX-claude-high", .86, "highpass=f=70,acompressor=threshold=-20dB:ratio=2.5,volume=1.3"),
           "kino": ("es_MX-claude-high", .70, "highpass=f=170,lowpass=f=6500,acompressor=threshold=-18dB:ratio=3,volume=1.4"),
           "neko": ("es_MX-ald-medium", .76,"asetrate=22050*1.28,aresample=22050,atempo=0.85,highpass=f=300,aecho=0.6:0.5:12:0.25,volume=1.2")},
    "en": {"narrador": ("en_US-ryan-high", .85, "highpass=f=70,acompressor=threshold=-20dB:ratio=2.5,volume=1.3"),
           "kino": ("en_US-ryan-high", .9,"highpass=f=170,lowpass=f=6500,acompressor=threshold=-18dB:ratio=3,volume=1.4"),
           "neko": ("en_US-ryan-high", .9, "asetrate=22050*1.32,aresample=22050,atempo=0.82,highpass=f=300,aecho=0.6:0.5:12:0.25,volume=1.2")},
}
PAUSA = .10   # la referencia casi no tiene silencios

def leer_wav(p):
    with wave.open(p) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        return a, w.getframerate()

def main(path):
    g = json.load(open(path, encoding="utf-8"))
    out = os.path.join(HERE, "voz", g["id"]); os.makedirs(out, exist_ok=True)
    cfgs = VOCES[g["idioma"]]; cache = {}; voz_cache = os.path.join(out, "cache"); os.makedirs(voz_cache, exist_ok=True)
    partes, lineas, t = [], [], 0.0
    for i, l in enumerate(g["lineas"]):
        modelo, vel, filtro = cfgs[l["personaje"]]; vel = g.get("velocidad_voz", vel)
        crudo = os.path.join(out, f"l{i:02d}_crudo.wav"); fin = os.path.join(out, f"l{i:02d}.wav")
        # caché por línea: Piper varía un poco la duración en cada corrida, y eso movería todas las tomas
        clave = hashlib.sha1(f"{modelo}|{vel}|{filtro}|{l['texto']}".encode("utf-8")).hexdigest()[:20]; guardado = os.path.join(voz_cache, clave + ".wav")
        if os.path.exists(guardado): shutil.copy2(guardado, fin)
        elif os.environ.get("VOZ_ADOPTAR") and os.path.exists(fin): shutil.copy2(fin, guardado)
        else:
            if modelo not in cache: cache[modelo] = PiperVoice.load(os.path.join(MOD, modelo + ".onnx"))
            with wave.open(crudo, "wb") as wf:
                cache[modelo].synthesize_wav(l["texto"], wf, syn_config=SynthesisConfig(length_scale=vel))
            subprocess.run([FF, "-y", "-loglevel", "error", "-i", crudo, "-af", filtro + ",silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse", "-ar", str(SR), "-ac", "1", fin], check=True)
            shutil.copy2(fin, guardado)
        a, sr = leer_wav(fin); dur = len(a) / sr
        # palabras: tiempo repartido según el largo de cada palabra
        pal = l["texto"].split(); pesos = np.array([len(p) + 2 for p in pal], dtype=float); acum = np.cumsum(pesos) / pesos.sum()
        palabras = [{"p": p, "t0": round(t + dur * (acum[k] - pesos[k] / pesos.sum()), 3), "t1": round(t + dur * acum[k], 3)} for k, p in enumerate(pal)]
        lineas.append({"i": i, "personaje": l["personaje"], "t0": round(t, 3), "t1": round(t + dur, 3), "palabras": palabras})
        partes.append(a); partes.append(np.zeros(int(PAUSA * sr), dtype=np.float32))
        t += dur + PAUSA
    voz = np.concatenate(partes)
    # intensidad por frame (0-1), para la boca de la pantalla
    hop = SR // FPS; n = len(voz) // hop
    rms = np.sqrt(np.mean(voz[:n * hop].reshape(n, hop) ** 2, axis=1))
    env = np.clip(rms / (np.percentile(rms[rms > 0], 95) + 1e-6), 0, 1)
    with wave.open(os.path.join(out, "voz.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(voz, -1, 1) * 32767).astype(np.int16).tobytes())
    json.dump({"id": g["id"], "fps": FPS, "duracion": round(len(voz) / SR, 3), "lineas": lineas, "intensidad": [round(float(x), 3) for x in env]},
              open(os.path.join(out, "tiempos.json"), "w", encoding="utf-8"), ensure_ascii=False)
    for f in glob.glob(os.path.join(out, "*_crudo.wav")): os.remove(f)
    print(f"VOZ_OK {g['id']} · {len(lineas)} líneas · {len(voz) / SR:.1f}s")

if __name__ == "__main__":
    main(sys.argv[1])
