"""Descarga en paralelo y reanudable de los pesos de VoxCPM2 desde Hugging Face (16 peticiones por rangos),
con comprobación SHA-256 contra los hashes que publica Hugging Face. Imprime 'NN%' para la ventanita de progreso.

Por qué existe (2026-11-28, PC del colaborador): huggingface_hub (snapshot_download / hf_hub_download, con y
sin Xet) se quedaba en 0 bytes, y el CDN de Hugging Face daba ~0,5 MB/s por conexión. Con 16 conexiones,
~5 GB en 8 minutos. Los archivos pequeños del modelo (config, tokenizer) se bajan antes con snapshot_download.
Uso: herramientas\\voxcpm\\venv\\Scripts\\python.exe -I descarga_voxcpm2.py"""
import hashlib
import json
import os
import sys
import threading
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

REPO = "openbmb/VoxCPM2"
DEST = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..",
                                    "herramientas", "voxcpm", "modelos", "VoxCPM2"))
ARCHIVOS = ["audiovae.pth", "model.safetensors"]
TROZO = 16 * 1024 * 1024
HILOS = 16
UA = {"User-Agent": "python-download-script"}


def info():
    with urllib.request.urlopen(urllib.request.Request(f"https://huggingface.co/api/models/{REPO}?blobs=true", headers=UA)) as r:
        d = json.load(r)
    return {s["rfilename"]: (s["size"], (s.get("lfs") or {}).get("sha256")) for s in d["siblings"]}


def baja_trozo(url, ruta, ini, fin, hecho, lock, total_ref):
    for intento in range(8):
        try:
            req = urllib.request.Request(url, headers={**UA, "Range": f"bytes={ini}-{fin}"})
            with urllib.request.urlopen(req, timeout=60) as r, open(ruta, "r+b") as f:
                f.seek(ini)
                pos = ini
                while True:
                    b = r.read(1 << 20)
                    if not b:
                        break
                    f.write(b)
                    pos += len(b)
                    with lock:
                        total_ref[0] += len(b)
            if pos == fin + 1:
                hecho.add(ini)
                return
            with lock:
                total_ref[0] -= pos - ini
        except Exception as e:  # reintenta
            print(f"  retry chunk {ini}: {e}", flush=True)
            time.sleep(2 + intento * 2)
    raise RuntimeError(f"chunk {ini}-{fin} failed")


def main():
    meta = info()
    total = sum(meta[a][0] for a in ARCHIVOS)
    total_ref = [0]
    lock = threading.Lock()
    os.makedirs(DEST, exist_ok=True)
    t0 = time.time()
    parar = [False]

    def informa():
        ult = -1
        while not parar[0]:
            p = int(100 * total_ref[0] / total)
            if p != ult:
                v = total_ref[0] / 1e6 / max(1e-3, time.time() - t0)
                print(f"{p}%  {total_ref[0] / 1e9:.2f} of {total / 1e9:.2f} GB  ({v:.1f} MB/s)", flush=True)
                ult = p
            time.sleep(2)
    threading.Thread(target=informa, daemon=True).start()
    for nombre in ARCHIVOS:
        tam, sha = meta[nombre]
        ruta = os.path.join(DEST, nombre)
        parcial = ruta + ".part"
        estado = parcial + ".json"
        hecho = set(json.load(open(estado))) if os.path.exists(estado) and os.path.exists(parcial) else set()
        if os.path.exists(ruta) and os.path.getsize(ruta) == tam:
            total_ref[0] += tam
            continue
        if not os.path.exists(parcial):
            with open(parcial, "wb") as f:
                f.truncate(tam)
        trozos = [(i, min(tam, i + TROZO) - 1) for i in range(0, tam, TROZO)]
        total_ref[0] += sum(min(tam, i + TROZO) - i for i in hecho)
        url = f"https://huggingface.co/{REPO}/resolve/main/{nombre}"
        with ThreadPoolExecutor(HILOS) as ex:
            futs = [ex.submit(baja_trozo, url, parcial, a, b, hecho, lock, total_ref) for a, b in trozos if a not in hecho]
            for k, fu in enumerate(futs):
                fu.result()
                if k % 8 == 0:
                    json.dump(sorted(hecho), open(estado, "w"))
        h = hashlib.sha256()
        with open(parcial, "rb") as f:
            for b in iter(lambda: f.read(8 << 20), b""):
                h.update(b)
        if sha and h.hexdigest() != sha:
            raise SystemExit(f"{nombre}: SHA-256 does not match ({h.hexdigest()} != {sha})")
        os.replace(parcial, ruta)
        if os.path.exists(estado):
            os.remove(estado)
        print(f"OK {nombre} ({tam / 1e6:.0f} MB, SHA-256 verified)", flush=True)
    parar[0] = True
    print(f"100%  done in {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
