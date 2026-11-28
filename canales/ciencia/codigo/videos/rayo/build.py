"""build.py del vídeo 'rayo' (¿Cómo se forma un rayo?). Lo renderiza todo desde cero.

Uso (desde cualquier carpeta):
  python -I build.py              # todo: fotogramas de estilo, vídeo, 3 audios, 3 MP4, hoja final, controles
  python -I build.py estilo       # solo la hoja de fotogramas de estilo (rápido)
  python -I build.py audio        # solo los 3 WAV
  python -I build.py video        # vídeo mudo + mezclas + hoja final + controles
  python -I build.py bloques [estilo|video]   # PRUEBA de estilo de bloques (escena_bloques.py),
                                              # solo con el perfil B (sintetizador); archivos *_bloques*

Salida: canales/ciencia/salida/rayo/ (fuera de git).
Los hechos están en hechos.md; el guion de compases en beat_sheet.md.
"""
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ_COD = os.path.abspath(os.path.join(AQUI, "..", ".."))
sys.path.insert(0, AQUI)
sys.path.insert(0, RAIZ_COD)

import numpy as np  # noqa: E402

import linea_tiempo as L  # noqa: E402
from biblioteca import video as V  # noqa: E402
from biblioteca.audio import motor as M  # noqa: E402
from biblioteca.audio.perfiles import PERFILES as TODOS_PERFILES, componer  # noqa: E402

BLOQUES = "bloques" in sys.argv[1:]
if BLOQUES:
    import escena_bloques as escena  # noqa: E402  (activa la variante de bloques)
    SUF = "_bloques"
    PERFILES = {"B": TODOS_PERFILES["B"]}   # el perfil elegido por ahora (2026-11-28)
else:
    import escena  # noqa: E402
    SUF = ""
    PERFILES = TODOS_PERFILES

SALIDA = os.path.abspath(os.path.join(RAIZ_COD, "..", "salida", "rayo"))
R = L.R

ESTILO = [(0.1, "b0 strike + hook"), (5.6, "b5 ~5x surface"), (11.0, "b11 title + zoom"),
          (22.8, "b22 ice + graupel"), (25.1, "b25 collide"), (30.2, "b30 swap charge"),
          (34.8, "b34 separate"), (45.5, "b45 volts"), (50.6, "b50 stepped leader"),
          (52.2, "b52 return stroke"), (55.5, "b55 50,000F"), (65.8, "b65 air heats"),
          (69.5, "b69 explodes"), (75.0, "b75 THUNDER"), (86.3, "b86 count 3"),
          (89.6, "b89 rule"), (95.0, "b95 recharge+hook")]


def progreso(titulo):
    def f(i, n, seg):
        print(f"  {titulo}: {i}/{n} frames ({seg:.0f} s)", flush=True)
    return f


def paso_estilo():
    os.makedirs(SALIDA, exist_ok=True)
    imgs, etis = [], []
    for b, eti in ESTILO:
        imgs.append(V.a_imagen(escena.frame_beat(b)))
        etis.append(eti)
    ruta = os.path.join(SALIDA, f"estilo_fotogramas{SUF}.jpg")
    V.hoja_contacto(imgs, etis, ruta, columnas=6, ancho_mini=240)
    print("Fotogramas de estilo:", ruta)
    return ruta


def paso_audio():
    os.makedirs(SALIDA, exist_ok=True)
    informe = {}
    for clave, perfil in PERFILES.items():
        print(f"Audio {clave} ({perfil.nombre})...", flush=True)
        x = componer(R, perfil, L.INTENSIDAD, L.MELODIA_PICO)
        y, lufs, pico = M.master(x, lufs_obj=-14.0, pico_db=-1.0)
        ruta = os.path.join(SALIDA, f"rayo_{clave}_{perfil.nombre}.wav")
        M.escribe_wav(ruta, y)
        costura = float(np.abs(y[:, 0] - y[:, -1]).max())
        informe[clave] = {"perfil": perfil.nombre, "wav": ruta, "lufs": round(lufs, 2),
                          "pico_dbfs": round(pico, 2), "salto_costura": round(costura, 4),
                          "duracion_s": y.shape[1] / M.SR}
        print("  ", informe[clave], flush=True)
    return informe


def paso_video():
    os.makedirs(SALIDA, exist_ok=True)
    mudo = os.path.join(SALIDA, f"rayo{SUF}_mudo.mp4")
    V.render_mp4(escena.frame_bytes, R.frames, mudo, fps=R.fps, progreso=progreso("vídeo"))
    return mudo


def paso_mezclas(mudo):
    rutas = []
    for clave, perfil in PERFILES.items():
        wav = os.path.join(SALIDA, f"rayo_{clave}_{perfil.nombre}.wav")
        mp4 = os.path.join(SALIDA, f"rayo{SUF}_{clave}_{perfil.nombre}.mp4")
        if not os.path.exists(wav):
            paso_audio()
        V.mezclar(mudo, wav, mp4)
        rutas.append(mp4)
    return rutas


def paso_hoja_final():
    imgs, etis = [], []
    for c in range(R.compases):
        b = c * 4 + 1.6
        imgs.append(V.a_imagen(escena.frame_bytes(int(R.seg(b) * R.fps))))
        etis.append(f"bar {c + 1} ({R.seg(b):.1f}s)")
    ruta = os.path.join(SALIDA, f"rayo{SUF}_hoja_final.jpg")
    V.hoja_contacto(imgs, etis, ruta, columnas=6, ancho_mini=220)
    return ruta


def controles(mp4s, informe_audio):
    res = {"duracion_objetivo_s": R.duracion, "frames": R.frames, "fps": R.fps, "bpm": R.bpm}
    malos = R.comprobar_rejilla()
    res["eventos"] = len(R.eventos)
    res["eventos_fuera_de_rejilla"] = [(e.beat, e.tipo) for e in malos]
    # costura de imagen: diferencia entre el último frame y el primero vs. dos frames seguidos
    a = np.frombuffer(escena.frame_bytes(R.frames - 1), np.uint8).astype(np.int16)
    b = np.frombuffer(escena.frame_bytes(0), np.uint8).astype(np.int16)
    c = np.frombuffer(escena.frame_bytes(R.frames - 2), np.uint8).astype(np.int16)
    res["costura_imagen_diff_media"] = round(float(np.abs(a - b).mean()), 2)
    res["frames_seguidos_diff_media_ref"] = round(float(np.abs(c - a).mean()), 2)
    res["nota_costura"] = ("El frame 0 es el golpe del rayo (corte duro en el downbeat, permitido por la "
                           "biblia §6); el resto de la imagen (nube, colina, gancho) es la misma.")
    res["mp4"] = {os.path.basename(m): round(V.duracion(m), 3) for m in mp4s}
    res["audio"] = informe_audio
    ruta = os.path.join(SALIDA, f"controles{SUF}.json")
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(res, f, indent=2, ensure_ascii=False)
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return res


def main():
    pasos = [p for p in sys.argv[1:] if p != "bloques"] or ["todo"]
    if "estilo" in pasos or "todo" in pasos:
        paso_estilo()
    inf = None
    if "audio" in pasos or "todo" in pasos:
        inf = paso_audio()
    if "video" in pasos or "todo" in pasos:
        mudo = paso_video()
        mp4s = paso_mezclas(mudo)
        print("Hoja final:", paso_hoja_final())
        if inf is None:
            p = os.path.join(SALIDA, f"controles{SUF}.json")
            if not os.path.exists(p):
                p = os.path.join(SALIDA, "controles.json")
            inf = json.load(open(p, encoding="utf-8")).get("audio") if os.path.exists(p) else {}
        controles(mp4s, inf)


if __name__ == "__main__":
    main()
