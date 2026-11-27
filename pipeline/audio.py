"""Música y efectos generados por código (sin derechos de autor) + mezcla con la voz.
Uso: python -I audio.py <id>
Lee voz/<id>/voz.wav, voz/<id>/tiempos.json, guiones/<id>.json y salida/<id>/sfx.json.
Escribe salida/<id>/musica.wav, sfx.wav y mezcla.wav (48 kHz, mono).
Música: swing ligero de los años 40 (piano stride, contrabajo, escobillas), suave en la explicación.
"""
import json, os, sys, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000
rng = np.random.default_rng(7)

# ---------------------------------------------------------------- utilidades
def leer_wav(p):
    with wave.open(p) as w:
        sr = w.getframerate(); a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    if sr != SR: a = np.interp(np.arange(int(len(a) * SR / sr)) * sr / SR, np.arange(len(a)), a)
    return a

def escribir_wav(p, a):
    with wave.open(p, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())

def filtro(x, lo=0, hi=None):
    """Paso banda por FFT con bordes suaves."""
    n = len(x); X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR)
    g = np.ones_like(f)
    if lo: g *= 1 / (1 + (lo / np.maximum(f, 1)) ** 4)
    if hi: g *= 1 / (1 + (f / hi) ** 4)
    return np.fft.irfft(X * g, n)

def env(n, a=.005, d=.2):
    t = np.arange(n) / SR
    return np.minimum(t / a, 1) * np.exp(-t / d)

def nota(freq, dur, armonicos=(1, .5, .25, .12), d=.4, a=.004):
    n = int(dur * SR); t = np.arange(n) / SR
    s = sum(amp * np.sin(2 * np.pi * freq * (k + 1) * t * (1 + .0007 * k)) for k, amp in enumerate(armonicos))
    return s * env(n, a, d)

def mf(m): return 440 * 2 ** ((m - 69) / 12)

def poner(buf, x, t, g=1.0):
    i = int(t * SR)
    if i >= len(buf) or i + len(x) <= 0: return
    if i < 0: x = x[-i:]; i = 0
    x = x[:len(buf) - i]; buf[i:i + len(x)] += x * g

# ---------------------------------------------------------------- música
def musica(dur, suave):
    """suave: lista de (t0, t1) donde la música baja a modo 'misterio'."""
    bpm = 132; beat = 60 / bpm; buf = np.zeros(int((dur + 2) * SR))
    prog = [(60, [64, 67, 71]), (57, [60, 64, 67]), (62, [65, 69, 72]), (55, [59, 62, 65])]   # C - Am - Dm - G7
    melodia = [76, 79, 81, 79, 76, 74, 72, 74, 76, 72, 69, 72, 74, 71, 67, 71]
    es_suave = lambda t: any(a <= t < b for a, b in suave)
    t, compas = 0.0, 0
    while t < dur + 1:
        raiz, acorde = prog[compas % 4]
        for b in range(4):
            tb = t + b * beat; sw = .07 * beat if b % 2 else 0
            sv = es_suave(tb)
            # contrabajo caminante
            bajo = [raiz, raiz + 4, raiz + 7, raiz + 9][b] - 24
            poner(buf, nota(mf(bajo), beat * .95, (1, .6, .2), d=.35), tb, .55 if not sv else .3)
            if not sv:
                # piano stride: bajo en 1 y 3, acorde en 2 y 4
                if b % 2 == 0: poner(buf, nota(mf(raiz - 12), beat, (1, .4, .2, .1), d=.25), tb, .22)
                else:
                    for m in acorde: poner(buf, nota(mf(m), beat * .8, (1, .45, .2, .1), d=.18), tb + sw, .1)
                # escobillas en 2 y 4, platillo suave en todos
                if b % 2: poner(buf, filtro(rng.normal(0, 1, int(.12 * SR)), 2000, 9000) * env(int(.12 * SR), .003, .05), tb, .05)
                poner(buf, filtro(rng.normal(0, 1, int(.08 * SR)), 6000) * env(int(.08 * SR), .002, .03), tb + sw, .02)
            else:   # colchón misterioso: acorde sostenido y una celesta
                if b == 0:
                    for m in acorde: poner(buf, nota(mf(m), beat * 4, (1, .2), d=2.5, a=.4), tb, .06)
                if b == 2: poner(buf, nota(mf(acorde[-1] + 12), beat * 2, (1, .3), d=.8), tb, .05)
        # melodía (solo fuera de la explicación), cada dos compases
        if compas % 2 == 0 and not es_suave(t):
            for k in range(8):
                m = melodia[(compas // 2 * 4 + k) % len(melodia)]
                if k in (3, 7): continue
                poner(buf, nota(mf(m), beat * .5, (1, .3, .1), d=.22), t + k * beat * .5 + (.05 * beat if k % 2 else 0), .07)
        t += 4 * beat; compas += 1
    # final: golpe de acorde
    for m in (48, 60, 64, 67, 72): poner(buf, nota(mf(m), 2.0, (1, .4, .2), d=1.2), dur - .3, .12)
    return buf[:int(dur * SR)]

# ---------------------------------------------------------------- efectos
def ruido(d): return rng.normal(0, 1, int(d * SR))

def sfx_pop(_):
    n = int(.05 * SR); t = np.arange(n) / SR
    f = 1400 * np.exp(-t * 45) + 300; s = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .001, .015)
    return s + filtro(ruido(.05), 1500) * env(n, .0005, .006) * .5

def sfx_explosion(_):
    n = int(.7 * SR); t = np.arange(n) / SR
    golpe = np.sin(2 * np.pi * (70 * np.exp(-t * 6) + 40) * t) * env(n, .002, .18)
    return golpe * 1.2 + filtro(ruido(.7), 80, 2500) * env(n, .002, .12) * 1.4

def sfx_zumbido(d):
    n = int(d * SR); t = np.arange(n) / SR
    s = .6 * np.sin(2 * np.pi * 120 * t) + .3 * np.sin(2 * np.pi * 240 * t) + .15 * np.sin(2 * np.pi * 360 * t)
    s *= 1 + .15 * np.sin(2 * np.pi * 3 * t)
    return s * np.minimum(1, np.minimum(t / .3, (d - t) / .3 + 1e-9).clip(0, 1))

def sfx_enciende(_):
    n = int(.6 * SR); t = np.arange(n) / SR
    f = 60 + 500 * (t / .6) ** 2; s = np.sin(2 * np.pi * np.cumsum(f) / SR) * (t / .6)
    return s * .6 + filtro(ruido(.6), 3000) * .05

def sfx_chisporroteo(d):
    n = int(d * SR); s = filtro(ruido(d), 3000, 9000) * .12
    clics = np.zeros(n); idx = rng.integers(0, n, int(d * 60)); clics[idx] = rng.uniform(-1, 1, len(idx))
    return s + filtro(clics, 1000) * 2.5

def sfx_paso(_):
    n = int(.09 * SR); return filtro(ruido(.09), 80, 900) * env(n, .002, .025) * 1.2

def sfx_aterriza(_):
    n = int(.2 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * 90 * t) * env(n, .001, .06) + filtro(ruido(.2), 100, 1500) * env(n, .001, .03)

def sfx_caja(_):
    n = int(1.0 * SR); s = np.zeros(n)
    s[:int(.15 * SR)] += filtro(ruido(.15), 1500, 6000) * env(int(.15 * SR), .001, .03) * .8   # cajón
    for fq, t0 in ((2093, .12), (2637, .12), (3136, .14)):
        poner(s, nota(fq, .8, (1, .2), d=.4), t0, .5)
    return s

def sfx_aparece(_):
    n = int(.18 * SR); t = np.arange(n) / SR
    f = 400 + 1600 * (t / .18); return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .002, .08) * .7

def sfx_tada(_):
    s = np.zeros(int(1.3 * SR))
    for m, t0 in ((72, 0), (76, .1), (79, .2), (84, .3)): poner(s, nota(mf(m), 1.0, (1, .5, .3, .2), d=.5), t0, .35)
    return s

def sfx_sello(_):
    n = int(.25 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * 110 * t) * env(n, .001, .05) * 1.2 + filtro(ruido(.25), 200, 3000) * env(n, .0005, .02)

def sfx_ondas(d):
    n = int(d * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * (520 + 40 * np.sin(2 * np.pi * 7 * t)) * t) * .25 + np.sin(2 * np.pi * 780 * t) * .08
    return s * np.minimum(1, np.minimum(t / .4, (d - t) / .4 + 1e-9).clip(0, 1))

def sfx_burbujas(d):
    s = np.zeros(int(d * SR))
    for k in range(int(d * 14)):
        poner(s, nota(rng.uniform(600, 1400), .06, (1,), d=.02), rng.uniform(0, d - .06), rng.uniform(.15, .35))
    return s

def sfx_transicion(_):
    n = int(.5 * SR); t = np.arange(n) / SR
    w = filtro(ruido(.5), 300, 5000) * np.sin(np.pi * t / .5) ** 2
    return w * .35

def sfx_giro(_):
    n = int(.2 * SR); t = np.arange(n) / SR
    return filtro(ruido(.2), 800, 4000) * np.sin(np.pi * t / .2) ** 2 * .25

def sfx_disparo(_):
    n = int(.18 * SR); t = np.arange(n) / SR
    return filtro(ruido(.18), 300, 7000) * env(n, .0005, .03) * 1.3 + np.sin(2 * np.pi * 70 * t) * env(n, .001, .05)

def sfx_atasco(_):
    s = np.zeros(int(.5 * SR))
    poner(s, nota(180, .2, (1, .7, .5, .3), d=.05), 0, .8); poner(s, nota(140, .3, (1, .6, .4), d=.08), .12, .7)
    return s + filtro(ruido(.5), 2000, 8000) * env(len(s), .01, .15) * .15

def sfx_emus(d):
    """El 'tamborileo' grave de los emús, en pulsos."""
    s = np.zeros(int(d * SR)); t0 = 0
    while t0 < d - .3:
        poner(s, nota(rng.uniform(55, 80), .25, (1, .5, .2), d=.09, a=.01), t0, rng.uniform(.4, .8)); t0 += rng.uniform(.18, .45)
    return s

def sfx_motor(d):
    n = int(d * SR); t = np.arange(n) / SR
    f = 38 + 6 * np.sin(2 * np.pi * .7 * t)
    s = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * .3 + filtro(ruido(d), 60, 400) * .4
    return filtro(s, 40, 900) * np.minimum(1, np.minimum(t / .4, (d - t) / .4 + 1e-9).clip(0, 1))

def sfx_polvo(d):
    n = int(d * SR); t = np.arange(n) / SR
    return filtro(ruido(d), 150, 2500) * np.sin(np.pi * t / max(d, .01)) ** 2 * .4

def sfx_tic(_):
    n = int(.04 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * 1800 * t) * env(n, .0005, .008)

def sfx_brillo(_):
    s = np.zeros(int(.6 * SR))
    for k, m in enumerate((84, 88, 91, 96)): poner(s, nota(mf(m), .4, (1, .2), d=.15), k * .05, .25)
    return s

SFX = {"tic": (sfx_tic, .25), "brillo": (sfx_brillo, .35), "disparo": (sfx_disparo, .35), "atasco": (sfx_atasco, .6), "emus": (sfx_emus, .35), "motor": (sfx_motor, .3), "polvo": (sfx_polvo, .3),
       "pop": (sfx_pop, .25), "explosion": (sfx_explosion, .7), "zumbido": (sfx_zumbido, .05), "enciende": (sfx_enciende, .25),
       "chisporroteo": (sfx_chisporroteo, .35), "paso": (sfx_paso, .3), "aterriza": (sfx_aterriza, .4),
       "caja_registradora": (sfx_caja, .45), "aparece": (sfx_aparece, .25), "tada": (sfx_tada, .3), "sello": (sfx_sello, .7),
       "ondas": (sfx_ondas, .2), "burbujas": (sfx_burbujas, .3), "transicion": (sfx_transicion, .5), "giro": (sfx_giro, .5)}

# ---------------------------------------------------------------- mezcla
def main(vid):
    sal = os.path.join(HERE, "salida", vid)
    voz = leer_wav(os.path.join(HERE, "voz", vid, "voz.wav"))
    tm = json.load(open(os.path.join(HERE, "voz", vid, "tiempos.json"), encoding="utf-8"))
    g = json.load(open(os.path.join(HERE, "guiones", vid + ".json"), encoding="utf-8"))
    ev = json.load(open(os.path.join(sal, "sfx.json")))
    dur = len(voz) / SR + .6
    suave = [(t["t0"] - .2, t["t1"] + .1) for l, t in zip(g["lineas"], tm["lineas"]) if l["tramo"] == "explicacion"]
    mus = musica(dur, suave)
    efx = np.zeros(len(mus))
    for f, tipo, d in ev["eventos"]:
        if tipo not in SFX: continue
        fn, gan = SFX[tipo]; x = fn(max(d, 1) / ev["fps"])
        poner(efx, x, (f - 1) / ev["fps"], gan)
    v = np.zeros(len(mus)); v[:len(voz)] = voz
    # ducking: la música baja cuando hay voz (envolvente suavizada)
    win = int(.25 * SR); n_ = len(v); suma = np.concatenate(([0.0], np.cumsum(np.abs(v))))   # media móvil por suma acumulada: segundos en vez de ~12 min
    ej = np.arange(n_); act = (suma[np.minimum(ej + win - win // 2, n_)] - suma[np.maximum(ej - win // 2, 0)]) / win
    act = np.clip(act / (np.percentile(act[act > 0], 80) + 1e-6), 0, 1)
    duck = 1 - .6 * act
    mezcla = v * 1.0 + mus * .55 * duck + efx * .55
    mezcla /= max(1.0, np.abs(mezcla).max() / .95)
    for nombre, a in (("musica", mus), ("sfx", efx), ("mezcla", mezcla)): escribir_wav(os.path.join(sal, nombre + ".wav"), a)
    print(f"AUDIO_OK {dur:.1f}s · {len(ev['eventos'])} efectos")

if __name__ == "__main__":
    main(sys.argv[1])
