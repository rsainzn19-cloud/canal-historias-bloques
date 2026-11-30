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
# Idioma de las frases: VOX_IDIOMA=es usa lineas_narracion_es.py (versión en español, 2026-11-29)
IDIOMA = os.environ.get("VOX_IDIOMA", "en")
if IDIOMA == "es":
    from lineas_narracion_es import LINEAS  # noqa: E402
else:
    from lineas_narracion import LINEAS  # noqa: E402

MODELO = os.path.join(REPO, "herramientas", "voxcpm", "modelos", "VoxCPM2")
# Quitarruido de VoxCPM (ZipEnhancer, 16 kHz, ~19 MB de ModelScope): limpia SOLO el audio de referencia antes de clonar.
DENOISER = os.path.join(REPO, "herramientas", "voxcpm", "modelos", "zipenhancer")
# Variantes de dirección (colaborador, 2026-11-28), cada una en su carpeta salida/voz_voxcpm/<ref>_<variante>/:
#   v1     la primera, muy marcada ("energetic, playful...")
#   suave  "un pelín menos excéntrica" + denoise
#   info   "demasiado agresiva": narrador informativo, tranquilo y claro (diseño de voz propio: info_1..3)
#   info2  la voz info_2 (elegida) con un poco más de energía
# Se elige con la variable VOX_VARIANTE (por defecto info).
VARIANTE = os.environ.get("VOX_VARIANTE", "info")
# Guía: 2.0 desde 2026-11-28 (con 1.8 salían más tomas con eco/sala); VOX_CFG la cambia.
CFG = float(os.environ.get("VOX_CFG", 2.0))
NIVEL_DBFS = -28.0       # cada frase se iguala a este nivel (partes con voz) antes del filtro final
# Modo continuación (colaborador, 2026-11-28, contra el eco): VOX_CONTINUAR=1. VOX_CONTINUAR_ESTILO=0 quita la dirección.
CONTINUAR = os.environ.get("VOX_CONTINUAR", "0") == "1"
# "Frase semilla" (idea del colaborador, 2026-11-28): una frase grabada en el tono buscado, verificada seca,
# de la que CONTINÚA cada frase. Así tono y sala salen iguales en todas. Se crea con `voz_voxcpm.py semilla <ref>`.
FRASE_SEMILLA = os.environ.get("VOX_SEMILLA_TXT", "Here's a story you've probably never heard, and it starts in a coat pocket.")
CONTINUAR_ESTILO = os.environ.get("VOX_CONTINUAR_ESTILO", "1") == "1"
COLA_MAX_MS = 220        # cola de reverberación tras la última palabra; por encima, la toma suena con eco/sala
TEMPO_MAX = 1.2          # aceleración máxima (atempo, sin cambiar el tono) si una frase no cabe (antes 1.15)
# Quitarruido: VOX_DENOISE=0 lo apaga (referencia original a 48 kHz y sin afftdn). El colaborador oyó la voz
# "áspera" con el quitarruido (2026-11-28): la referencia limpia queda a 16 kHz y afftdn deja grano.
# Por defecto APAGADO desde 2026-11-28 (el colaborador eligió la versión sin quitarruido); VOX_DENOISE=1 lo enciende.
DENOISE = os.environ.get("VOX_DENOISE", "0") == "1"
FILTRO_SALIDA = ("highpass=f=70,afftdn=nr=6:nf=-45,acompressor=threshold=-20dB:ratio=2.5" if DENOISE
                 else "highpass=f=70,acompressor=threshold=-20dB:ratio=2.5")
SUF_DENOISE = "" if DENOISE else "_sin_denoise"
SALIDA = os.path.join(AQUI, "salida", "voz_voxcpm")
SEMILLA_WAV = os.path.join(SALIDA, os.environ.get("VOX_SEMILLA_NOMBRE", "frase_semilla") + ".wav")
SEG_BEAT = 0.5
SR_FINAL = 48000
FFMPEG = os.environ.get("FFMPEG_EXE", "ffmpeg")

DISENOS = {
    "ref": ("An adult American man in his thirties, a warm, energetic and expressive documentary storyteller, "
            "clear voice, playful and curious, like a popular science YouTube narrator"),
    "info": ("A calm, clear adult American man in his forties, a friendly but measured documentary narrator, "
             "informative and neutral tone, steady medium pace, relaxed and natural"),
}
DISENOS["es"] = ("A warm, clear adult Latin American man in his forties, a friendly and engaged documentary "
                 "narrator speaking neutral Latin American Spanish, steady medium pace, natural and expressive")
DESCRIPCION = DISENOS["ref"]
FRASE_REF_ES = "Todo gran invento empieza con un pequeño accidente, y este empezó en el bolsillo de una bata."
FRASE_REF = "Every great invention starts with a small accident, and this one started in a coat pocket."

# Dirección de cada frase (mismo orden que LINEAS).
# Primera versión (2026-11-28), más marcada:
ESTILO_V1 = [
    "energetic and intrigued, hooking the listener", "warm storyteller, brisk", "proud and upbeat",
    "confident, a little dramatic", "slower, quieter, building suspense", "surprised, then a playful aside",
    "curious and playful", "mischievous, slightly faster", "hushed, suspenseful", "laughing, comic timing",
    "curious teacher explaining", "simple and clear", "tense, rising pressure", "impressed", "amazed",
    "amused, stressing the number", "admiring", "teasing question, rising at the end", "deadpan punchline, slow",
    "wry and ironic", "playful question to the viewer",
]
# Versión "suave": la misma intención, un pelín menos excéntrica.
ESTILO_SUAVE = [
    "upbeat and intrigued",
    "warm storyteller, brisk",
    "warm and upbeat",
    "confident",
    "a little slower, building suspense",
    "surprised, then a light aside",
    "curious",
    "lightly playful",
    "a little quieter, suspenseful",
    "amused, comic timing",
    "clear, explaining",
    "simple and clear",
    "a little tense",
    "impressed",
    "impressed",
    "stressing the number",
    "admiring",
    "light teasing question",
    "deadpan, slow",
    "dry and wry",
    "playful question to the viewer",
]
# Versión "info": informativa y tranquila; solo toques pequeños en la pregunta y el remate.
ESTILO_INFO = [
    "calm and clear, a hint of intrigue",
    "calm, informative",
    "calm, informative",
    "calm, informative",
    "calm, slightly lower",
    "calm, a light smile at the end",
    "calm, informative",
    "calm, informative",
    "calm, slightly lower",
    "calm, lightly amused",
    "calm, explaining clearly",
    "calm, explaining clearly",
    "calm, explaining clearly",
    "calm, informative",
    "calm, informative",
    "calm, stressing the number",
    "calm, informative",
    "calm, a simple question",
    "calm and slow",
    "calm, matter-of-fact",
    "calm, a friendly question to the viewer",
]
# Versión "info2": la voz tranquila (info_2, la elegida) con un poco más de energía (colaborador, 2026-11-28).
ESTILO_INFO2 = [
    "clear and engaging, a hint of intrigue",
    "warm and engaged",
    "warm, a little upbeat",
    "clear and engaged",
    "engaged, slightly lower, a touch of suspense",
    "lightly surprised, then a small smile",
    "engaged, a little curious",
    "engaged, lightly playful",
    "slightly lower, a touch of suspense",
    "lightly amused",
    "engaged, explaining clearly",
    "engaged, explaining clearly",
    "engaged, a touch of tension",
    "engaged, a little impressed",
    "a little impressed",
    "stressing the number, lightly amused",
    "warm, a little admiring",
    "engaged, a light teasing question",
    "calm and slow, a small smile",
    "matter-of-fact, lightly wry",
    "warm, relaxed, friendly question",
]
ESTILO_INFO2[0] = "excited, with emphasis, very joyful and delighted"   # gancho elegido (colaborador, 2026-11-28)
ESTILOS = {"v1": ESTILO_V1, "suave": ESTILO_SUAVE, "info": ESTILO_INFO, "info2": ESTILO_INFO2}
# Tomas FIJAS elegidas de oído: no se regeneran (VoxCPM2 cambia entre tomas), se copian tal cual.
# (variante, frase) -> archivo dentro de salida/voz_voxcpm/
# El guion v2 cambió el texto del gancho: la toma fija se elige de nuevo con gancho_voxcpm.py (modo "elegido").
FIJAS = {("info2", 0): os.path.join("gancho_info_2_elegido", "gancho.wav"),
         ("info2_sin_denoise", 0): os.path.join("gancho_info_2_elegido_sin_denoise", "gancho.wav")}
ESTILO = ESTILOS[VARIANTE]
assert all(len(e) == len(LINEAS) for e in ESTILOS.values())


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
        m = VoxCPM.from_pretrained(MODELO, load_denoiser=False, optimize=False)
    finally:
        torch.set_default_dtype(previo)
    return m


def referencia_limpia(ref_wav):
    """El 'denoise' de VoxCPM limpia la referencia con ZipEnhancer en CADA frase, y en este PC falla
    (torchaudio.load necesita las DLL de FFmpeg que torchcodec no encuentra). Se hace UNA vez aquí con
    la misma red (pipeline de ModelScope) y se clona desde la referencia limpia: mismo resultado.
    Ojo: ZipEnhancer trabaja a 16 kHz, así que la referencia limpia pierde agudos."""
    limpia = ref_wav[:-4] + "_limpia.wav"
    if not os.path.exists(limpia):
        from modelscope.pipelines import pipeline
        from modelscope.utils.constant import Tasks
        pipeline(Tasks.acoustic_noise_suppression, model=DENOISER)(ref_wav, output_path=limpia)
        a, sr = sf.read(limpia, dtype="float32")
        rms = float(np.sqrt(np.mean(a ** 2))) or 1.0
        sf.write(limpia, a * (10 ** (-20 / 20) / rms), sr)     # nivel parecido a la normalización de VoxCPM
    return limpia


def recorta(a, sr, umbral=0.01):
    idx = np.where(np.abs(a) > umbral)[0]
    if len(idx) == 0:
        return a
    return a[max(0, idx[0] - int(sr * .01)):idx[-1] + int(sr * .08)]   # 80 ms al final: no comerse la caída natural


def semilla(n):
    import torch
    torch.manual_seed(n)
    np.random.seed(n)


def disenar(m, nombre="ref"):
    os.makedirs(SALIDA, exist_ok=True)
    sr = m.tts_model.sample_rate
    for k in (1, 2, 3):
        semilla(100 + k)
        frase = FRASE_REF_ES if nombre.startswith("es") else FRASE_REF
        wav = m.generate(text=f"({DISENOS[nombre]}){frase}", cfg_value=2.0, inference_timesteps=10)
        a = recorta(np.asarray(wav, dtype=np.float32), sr)
        sf.write(os.path.join(SALIDA, f"{nombre}_{k}.wav"), a, sr)
        print(f"{nombre}_{k}.wav: {len(a) / sr:.2f} s", flush=True)
    with open(os.path.join(SALIDA, f"{nombre}.json"), "w", encoding="utf-8") as f:
        json.dump(dict(descripcion=DISENOS[nombre], frase=FRASE_REF_ES if nombre.startswith("es") else FRASE_REF,
                       sample_rate=sr), f, ensure_ascii=False, indent=1)


def _a48(a, sr, ruta, tempo=1.0):
    tmp = ruta[:-4] + "_tmp.wav"
    sf.write(tmp, a, sr)
    filtro = FILTRO_SALIDA
    if abs(tempo - 1.0) > 1e-3:
        filtro = f"atempo={tempo:.4f}," + filtro
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", tmp, "-af", filtro, "-ar", str(SR_FINAL), "-ac", "1", ruta],
                   check=True)
    os.remove(tmp)


def medida_toma(a, sr):
    """(nivel en dBFS de las partes con voz, profundidad de las pausas entre sílabas en dB).
    La profundidad baja cuando la toma trae eco/sala: la reverberación rellena los huecos (2026-11-28)."""
    n = int(sr * .02)
    fr = a[:len(a) // n * n].reshape(-1, n)
    e = 10 * np.log10((fr ** 2).mean(1) + 1e-10)
    voz = e > e.max() - 35
    return float(10 * np.log10((fr[voz] ** 2).mean() + 1e-10)), float(np.percentile(e, 95) - np.percentile(e, 10))


def cola_ms(a, sr):
    """Eco/sala: cuánto tarda el sonido en caer de -15 dB a -45 dB (respecto al pico) tras la última palabra,
    medido en el audio SIN recortar. Seco: ~50-150 ms; con sala: 300 ms o más. Sirve igual en frases cortas."""
    n = int(sr * .01)
    fr = a[:len(a) // n * n].reshape(-1, n)
    e = 10 * np.log10((fr ** 2).mean(1) + 1e-12)
    pico = e.max()
    fuertes = np.where(e > pico - 15)[0]
    if len(fuertes) == 0:
        return 0.0
    k = fuertes[-1]
    resto = np.where(e[k:] < pico - 45)[0]
    return float((resto[0] if len(resto) else len(e) - k) * 10)


def iguala(a, sr, objetivo=NIVEL_DBFS):
    nivel, _ = medida_toma(a, sr)
    return (a * 10 ** ((objetivo - nivel) / 20)).astype(np.float32)


def narrar(m, ref="ref_1", frases=None):
    ref_wav = os.path.join(SALIDA, f"{ref}.wav")
    if not os.path.exists(ref_wav):
        raise SystemExit(f"Falta {ref_wav}: corre antes 'disenar'.")
    if DENOISE:
        ref_wav = referencia_limpia(ref_wav)
    dest = os.path.join(SALIDA, (ref if (not VARIANTE or ref.startswith(VARIANTE)) else f"{ref}_{VARIANTE}") + SUF_DENOISE
                        + os.environ.get("VOX_SUFIJO", ""))
    os.makedirs(dest, exist_ok=True)
    sr = m.tts_model.sample_rate
    filas = []
    for i, (b, texto, lim) in enumerate(LINEAS):
        if frases is not None and i not in frases:
            continue
        fija = FIJAS.get((VARIANTE + SUF_DENOISE, i)) if SUF_DENOISE else FIJAS.get((VARIANTE, i))
        if os.environ.get("VOX_SIN_FIJAS") == "1":     # p. ej. con frase semilla: el gancho también sale de la semilla
            fija = None
        if fija and os.path.exists(os.path.join(SALIDA, fija)):
            import shutil
            a_f, sr_f = sf.read(os.path.join(SALIDA, fija), dtype="float32")
            sf.write(os.path.join(dest, f"{i:02d}.wav"), iguala(a_f, sr_f), sr_f)     # nivel igualado
            fila = dict(i=i, texto=texto, estilo=ESTILO[i], fija=fija, dura=round(len(a_f) / sr_f, 2), tempo=1.0,
                        hueco_final=round((lim - b) * SEG_BEAT - len(a_f) / sr_f, 2))
            filas.append(fila)
            print(fila, flush=True)
            continue
        hueco = (lim - b) * SEG_BEAT - .08
        if os.environ.get("VOX_POPUP"):          # ventanita de progreso: una actualización por frase
            import subprocess as _sp
            hechas = sum(1 for k in range(len(LINEAS)) if (frases is None or k in frases) and k < i)
            total = len(LINEAS) if frases is None else len(frases)
            _sp.run(["python", "C:/Users/Owner/.claude/tools/progress/progress.py", "show", os.environ["VOX_POPUP"],
                     "--percent", str(int(5 + 80 * hechas / max(1, total))), "--step", f"Voicing line {i + 1}: {texto[:40]}",
                     "--of", f"{hechas + 1}/{total}"], capture_output=True)
        # Varias tomas; se queda la más SECA (sin eco/sala) entre las que caben; si ninguna cabe, la más
        # seca de todas (se acelera). Antes se elegía la más corta, sin mirar el eco (2026-11-28).
        tomas = []
        for intento in range(int(os.environ.get("VOX_INTENTOS", 4))):
            semilla(1000 + 17 * i + intento)
            if CONTINUAR:
                # Continuación: cada frase "sigue" al clip de referencia seco (misma sala y nivel que él).
                # prompt = el propio clip + su transcripción (FRASE_REF), y la misma referencia de timbre.
                txt = f"({ESTILO[i]}){texto}" if CONTINUAR_ESTILO else texto
                usa_semilla = os.path.exists(SEMILLA_WAV)
                wav = m.generate(text=txt, prompt_wav_path=SEMILLA_WAV if usa_semilla else ref_wav,
                                 prompt_text=FRASE_SEMILLA if usa_semilla else FRASE_REF,
                                 reference_wav_path=SEMILLA_WAV if usa_semilla else ref_wav,
                                 cfg_value=CFG, inference_timesteps=10, max_len=1200)
            else:
                wav = m.generate(text=f"({ESTILO[i]}){texto}", reference_wav_path=ref_wav,
                                 cfg_value=CFG, inference_timesteps=10, max_len=1200)
            crudo = np.asarray(wav, dtype=np.float32)
            a = recorta(crudo, sr)
            tomas.append(dict(a=a, dura=len(a) / sr, cola=cola_ms(crudo, sr), cabe=len(a) / sr <= hueco))
        # Fuera las tomas CORTADAS: el modelo a veces para antes de que acabe el último sonido; no tienen cola
        # y parecían "las más secas" ("Two dollars." y la pregunta final salían cortadas, 2026-11-29).
        med = float(np.median([t["dura"] for t in tomas]))
        completas = [t for t in tomas if t["cola"] >= 40 and t["dura"] >= .85 * med]
        if completas:
            tomas_ok = completas
        else:
            tomas_ok = sorted(tomas, key=lambda t: -t["cola"])[:1]      # la de cola más larga: la menos cortada
        # la más seca (cola más corta) entre las completas que caben; si ninguna cabe, la más corta entre las secas
        caben = [t for t in tomas_ok if t["cabe"]]
        if caben:
            mejor_t = min(caben, key=lambda t: t["cola"])
        else:
            secas = [t for t in tomas_ok if t["cola"] <= COLA_MAX_MS] or tomas_ok
            mejor_t = min(secas, key=lambda t: t["dura"])
        mejor = iguala(mejor_t["a"], sr)
        dura = len(mejor) / sr
        tempo = 1.0 if dura <= hueco else min(TEMPO_MAX, dura / hueco)
        _a48(mejor, sr, os.path.join(dest, f"{i:02d}.wav"), tempo)
        fila = dict(i=i, texto=texto, estilo=ESTILO[i], tomas=len(tomas), dura=round(dura, 2),
                    cola_ms=round(mejor_t["cola"]), colas=[round(t["cola"]) for t in tomas],
                    eco=mejor_t["cola"] > COLA_MAX_MS, tempo=round(tempo, 3),
                    hueco_final=round(hueco + .08 - dura / tempo, 2))
        filas.append(fila)
        print(fila, flush=True)
    previo = os.path.join(dest, "tomas.json")
    if frases is not None and os.path.exists(previo):      # rehacer solo algunas: se mezclan con las anteriores
        por_i = {f["i"]: f for f in json.load(open(previo, encoding="utf-8"))["filas"]}
        por_i.update({f["i"]: f for f in filas})
        filas = [por_i[k] for k in sorted(por_i)]
    with open(previo, "w", encoding="utf-8") as f:
        json.dump(dict(ref=ref, variante=VARIANTE, cfg=CFG, denoise=DENOISE, filtro=FILTRO_SALIDA, filas=filas), f,
                  ensure_ascii=False, indent=1)
    malas = [f["i"] for f in filas if f["hueco_final"] < 0]
    print("NO CABEN:" if malas else "Todas caben.", malas or "")


def semilla_frase(m, ref, n=int(os.environ.get("VOX_SEMILLA_TOMAS", 8))):
    """Graba FRASE_SEMILLA n veces con la voz `ref` y la dirección de tono base (ESTILO[1]) y guarda la más seca
    (cola más corta) en frase_semilla.wav. Todas las tomas quedan en semillas/ para oírlas."""
    ref_wav = os.path.join(SALIDA, f"{ref}.wav")
    sr = m.tts_model.sample_rate
    d = os.path.join(SALIDA, "semillas", os.path.splitext(os.path.basename(SEMILLA_WAV))[0])   # una carpeta por semilla
    os.makedirs(d, exist_ok=True)
    tomas = []
    for k in range(n):
        semilla(500 + k)
        estilo_semilla = os.environ.get("VOX_SEMILLA_ESTILO", ESTILO[1])
        wav = m.generate(text=f"({estilo_semilla}){FRASE_SEMILLA}", reference_wav_path=ref_wav, cfg_value=CFG,
                         inference_timesteps=10, max_len=1200)
        crudo = np.asarray(wav, dtype=np.float32)
        a = iguala(recorta(crudo, sr), sr)
        ruta = os.path.join(d, f"semilla_{k}.wav")
        sf.write(ruta, a, sr)
        tomas.append(dict(k=k, cola_ms=cola_ms(crudo, sr), dura=round(len(a) / sr, 2), wav=ruta))
        print(f"seed {k}: tail {tomas[-1]['cola_ms']:.0f} ms, {tomas[-1]['dura']} s", flush=True)
    ref_cola = cola_ms(sf.read(ref_wav, dtype="float32")[0], sr)
    # Solo tomas COMPLETAS: duración >= 85 % de la mediana y cola >= 40 ms. Una toma cortada a media palabra no
    # tiene cola y parecía "la más seca"; la voz continuaba terminando esa palabra ("…credible") en cada frase
    # (colaborador, 2026-11-29).
    med = float(np.median([t["dura"] for t in tomas]))
    completas = [t for t in tomas if t["dura"] >= .85 * med and t["cola_ms"] >= 40] or tomas
    mejor = min(completas, key=lambda t: t["cola_ms"])
    import shutil
    shutil.copy(mejor["wav"], SEMILLA_WAV)
    with open(SEMILLA_WAV[:-4] + ".json", "w", encoding="utf-8") as f:
        json.dump(dict(ref=ref, frase=FRASE_SEMILLA, estilo=os.environ.get("VOX_SEMILLA_ESTILO", ESTILO[1]), elegida=mejor["k"], tomas=tomas,
                       cola_ref_ms=ref_cola), f, ensure_ascii=False, indent=1)
    print(f"reference clip tail: {ref_cola:.0f} ms. Chosen seed: {mejor['k']} ({mejor['cola_ms']:.0f} ms)", flush=True)


def main():
    paso = sys.argv[1] if len(sys.argv) > 1 else "narrar"
    m = modelo()
    if paso == "semilla":
        return semilla_frase(m, sys.argv[2] if len(sys.argv) > 2 else "info_2")
    if paso == "disenar":
        disenar(m, sys.argv[2] if len(sys.argv) > 2 else "ref")
    else:
        ref = sys.argv[2] if len(sys.argv) > 2 else "ref_1"
        frases = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else None
        narrar(m, ref, frases)


if __name__ == "__main__":
    main()
