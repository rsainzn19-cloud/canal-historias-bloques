"""Prueba a ciegas de voces: genera frases del guion con un motor de VoiceStudio y corta las mismas de Piper.
    python -I probar_voces.py guiones/historia-microondas.json 0,12,25 [voxcpm2]
Deja los WAV en voz/comparacion/<id>/ y anota cuánto tardó cada frase. VoiceStudio debe estar abierto (localhost:3900)."""
import json, os, subprocess, sys, time, urllib.request, glob, shutil

AQUI = os.path.dirname(os.path.abspath(__file__))
FFMPEG = os.environ.get("FFMPEG_EXE") or next(iter(glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg*\*\bin\ffmpeg.exe"))), None) or shutil.which("ffmpeg")
API = "http://127.0.0.1:3900/v1/audio/speech"
NARRADOR = "adult male narrator, warm and energetic voice, Latin American Spanish accent, storytelling documentary tone"

guion = json.load(open(sys.argv[1], encoding="utf-8"))
indices = [int(x) for x in sys.argv[2].split(",")]
motor = sys.argv[3] if len(sys.argv) > 3 else "voxcpm2"
sal = os.path.join(AQUI, "voz", "comparacion", guion["id"]); os.makedirs(sal, exist_ok=True)
tm = json.load(open(os.path.join(AQUI, "voz", guion["id"], "tiempos.json"), encoding="utf-8"))
reporte = []
for n, i in enumerate(indices):
    texto = guion["lineas"][i]["texto"]; t = tm["lineas"][i]
    piper = os.path.join(sal, f"frase{n + 1}_piper.wav")
    subprocess.run([FFMPEG, "-y", "-v", "error", "-ss", str(t["t0"]), "-to", str(t["t1"]),
                    "-i", os.path.join(AQUI, "voz", guion["id"], "voz.wav"), piper], check=True)
    cuerpo = dict(model=motor, input=texto, voice="default", language="es", response_format="wav", seed=7)
    if motor == "voxcpm2": cuerpo["description"] = NARRADOR
    pet = urllib.request.Request(API, data=json.dumps(cuerpo).encode("utf-8"), headers={"Content-Type": "application/json"})
    ini = time.time()
    try:
        with urllib.request.urlopen(pet, timeout=1800) as r: audio = r.read()
    except urllib.error.HTTPError as e:
        print("ERROR", e.code, e.read()[:600].decode("utf-8", "replace"), flush=True); sys.exit(1)
    seg = time.time() - ini
    destino = os.path.join(sal, f"frase{n + 1}_{motor}.wav"); open(destino, "wb").write(audio)
    reporte.append(dict(frase=n + 1, texto=texto, motor=motor, tardo_s=round(seg, 1), bytes=len(audio)))
    print("OK", reporte[-1], flush=True)
json.dump(reporte, open(os.path.join(sal, f"reporte_{motor}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("LISTO", sal, flush=True)
