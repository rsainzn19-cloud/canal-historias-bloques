"""Recorta el resto de la frase semilla que la voz repite al principio de cada frase (modo continuación).

Problema (colaborador, 2026-11-29): la toma de la semilla "...That's incredible!" quedó cortada a media palabra
("That's in-"), y la voz, al continuar, empezaba cada frase terminando esa palabra: "…credible". El trozo no es
una copia de la semilla (la semilla no lo contiene): la voz lo inventa, pero sale casi igual en todas las frases.
Así que:
  1. plantilla = el trozo en la frase donde una pausa clara lo separa (primer tramo con voz de 0,25-0,6 s
     seguido de un silencio de >= 80 ms);
  2. en cada frase, DTW por subsecuencia (MFCC) de la plantilla contra el primer segundo y medio -> dónde acaba;
  3. el corte se ajusta al valle de energía más cercano (+-80 ms) y se pone un fundido de entrada de 10 ms;
  4. si la frase no se parece a la plantilla (coste alto) o el trozo mide raro, NO se recorta y se avisa.

Uso (Python de herramientas/voxcpm, por librosa):
  ..\\..\\..\\..\\herramientas\\voxcpm\\venv\\Scripts\\python.exe -I recorte_semilla.py info_2_info2_sin_denoise_incredible
  -> salida/voz_voxcpm/<carpeta>_recortado/NN.wav y recorte.json
"""
import json
import os
import sys

import numpy as np
import soundfile as sf

AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(AQUI, "salida", "voz_voxcpm")
HOP = 0.01


def energia(a, sr):
    n = int(sr * HOP)
    fr = a[:len(a) // n * n].reshape(-1, n)
    return 10 * np.log10((fr ** 2).mean(1) + 1e-12)


def primer_tramo(a, sr):
    """(fin del primer tramo con voz, duración del silencio que sigue) en segundos."""
    e = energia(a, sr)
    on = e > e.max() - 35
    i = int(np.argmax(on))
    j = i
    while j < len(on) and on[j]:
        j += 1
    k = j
    while k < len(on) and not on[k]:
        k += 1
    return j * HOP, (k - j) * HOP


def mfcc(a, sr):
    import librosa
    a16 = librosa.resample(a, orig_sr=sr, target_sr=16000)
    a16 = a16 + 1e-5 * np.random.default_rng(0).standard_normal(len(a16)).astype(np.float32)   # sin ceros: el coseno no da NaN
    m = librosa.feature.mfcc(y=a16, sr=16000, n_mfcc=20, hop_length=160, n_fft=400)[1:]   # sin el nivel (c0)
    return m + 1e-4 * np.random.default_rng(1).standard_normal(m.shape)   # tramos de silencio puro: sin columnas nulas


def main():
    import librosa
    carpeta = sys.argv[1] if len(sys.argv) > 1 else "info_2_info2_sin_denoise_incredible"
    # cortes forzados a mano, p. ej. "08.wav=0.40" (comprobados mirando la energía)
    forzados = {k: float(v) for k, v in (x.split("=") for x in sys.argv[2:])}
    orig = os.path.join(SALIDA, carpeta)
    dest = orig + "_recortado"
    os.makedirs(dest, exist_ok=True)
    lineas = sorted(f for f in os.listdir(orig) if f.endswith(".wav") and f[:2].isdigit())
    audios = {f: sf.read(os.path.join(orig, f), dtype="float32") for f in lineas}
    # 1) plantilla: el trozo separado por una pausa clara
    candidatas = []
    for f, (a, sr) in audios.items():
        fin, pausa = primer_tramo(a, sr)
        if .25 <= fin <= .6 and pausa >= .08:
            candidatas.append((f, fin))
    if not candidatas:
        raise SystemExit("No hay ninguna frase con el trozo separado por una pausa: no se puede hacer la plantilla.")
    med = np.median([c[1] for c in candidatas])
    f_plant, fin_plant = min(candidatas, key=lambda c: abs(c[1] - med))
    a_p, sr_p = audios[f_plant]
    plantilla = mfcc(a_p[:int(fin_plant * sr_p)], sr_p)
    print(f"template: {f_plant}, fragment {fin_plant:.2f} s ({len(candidatas)} lines have a clear pause after it)")
    # 2) buscar el final del trozo en cada frase
    filas = []
    for f, (a, sr) in audios.items():
        X = mfcc(a[:int(1.5 * sr)], sr)
        D, wp = librosa.sequence.dtw(X=plantilla, Y=X, subseq=True, metric="cosine")
        fin_idx = int(wp[0][1])
        coste = float(D[-1, fin_idx] / plantilla.shape[1])
        corte = (fin_idx + 1) * HOP
        e = energia(a, sr)
        lo, hi = max(0, int((corte - .08) / HOP)), min(len(e) - 1, int((corte + .08) / HOP))
        corte = (lo + int(np.argmin(e[lo:hi + 1]))) * HOP
        filas.append(dict(linea=f, corte_s=round(corte, 2), coste=round(coste, 3)))
    costes = np.array([r["coste"] for r in filas])
    limite = float(np.median(costes) * 1.6)
    for r in filas:
        a, sr = audios[r["linea"]]
        ok = r["coste"] <= limite and .2 <= r["corte_s"] <= .75
        if r["linea"] in forzados:
            r["corte_s"], ok, r["nota"] = forzados[r["linea"]], True, "corte forzado a mano"
        r["recortado"] = bool(ok)
        if ok:
            i = int(r["corte_s"] * sr)
            b = a[i:].copy()
            n = int(.01 * sr)
            b[:n] *= np.linspace(0, 1, n, dtype=np.float32)
        else:
            b = a
        sf.write(os.path.join(dest, r["linea"]), b, sr)
        print(f"{r['linea']}: cut {r['corte_s']:.2f} s  cost {r['coste']:.3f}  {'CROPPED' if ok else 'LEFT AS IS (check)'}",
              flush=True)
    with open(os.path.join(dest, "recorte.json"), "w", encoding="utf-8") as fjs:
        json.dump(dict(origen=carpeta, plantilla=f_plant, fin_plantilla_s=fin_plant, limite_coste=limite, filas=filas),
                  fjs, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
