"""Motor de audio del canal Fun Fact: todo sintetizado en numpy (biblia §10-11).
Sin muestras de audio de terceros: cada sonido sale de estas funciones.

Piezas:
- primitivas de síntesis (Karplus-Strong, sierra filtrada aditiva, FM, ruido filtrado);
- Pista: buffer estéreo con buses (música, percusión, efectos) y envío a reverb;
- bucle sin costura: lo que suena después del final se suma al principio;
- master: igualar sonoridad (LUFS medidos con ffmpeg) y limitar picos a -1 dBFS.
"""
import math
import os
import subprocess
import tempfile
import wave

import numpy as np

SR = 48000


def midi_hz(m):
    return 440.0 * 2 ** ((m - 69) / 12.0)


def tt(dur):
    return np.arange(int(dur * SR)) / SR


# ---------------- envolventes ----------------
def env_ad(n, ataque, caida):
    """Ataque lineal corto + caída exponencial (caida = segundos a -60 dB)."""
    t = np.arange(n) / SR
    a = np.clip(t / max(ataque, 1e-4), 0, 1)
    d = np.exp(-6.9 * np.maximum(t - ataque, 0) / max(caida, 1e-4))
    return a * d


def env_adsr(n, a, d, s, r, nota_dur):
    t = np.arange(n) / SR
    e = np.where(t < a, t / max(a, 1e-4),
                 np.where(t < a + d, 1 - (1 - s) * (t - a) / max(d, 1e-4), s))
    rel = np.clip(1 - (t - nota_dur) / max(r, 1e-4), 0, 1)
    return e * np.where(t > nota_dur, rel, 1.0)


# ---------------- filtros (FFT, estáticos) ----------------
def filtro_fft(x, lo=None, hi=None, pendiente=1.5):
    """Paso banda suave en el dominio de la frecuencia (lo/hi en Hz)."""
    n = len(x)
    if n == 0:
        return x
    N = 1 << (n - 1).bit_length()
    X = np.fft.rfft(x, N)
    f = np.fft.rfftfreq(N, 1 / SR)
    g = np.ones_like(f)
    if lo:
        g *= 1 / np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** (2 * pendiente))
    if hi:
        g *= 1 / np.sqrt(1 + (f / hi) ** (2 * pendiente))
    return np.fft.irfft(X * g, N)[:n]


def ruido(dur, semilla=None):
    rng = np.random.default_rng(semilla)
    return rng.standard_normal(int(dur * SR))


# ---------------- osciladores ----------------
def karplus(freq, dur, brillo=0.6, sustain=0.996, semilla=0, ataque_ruido=None):
    """Cuerda pulsada Karplus-Strong vectorizada por periodos, afinación exacta
    (se calcula con retardo entero y se re-muestrea a la frecuencia real)."""
    n_total = int(dur * SR)
    Nf = SR / freq
    N = max(2, int(Nf))
    rng = np.random.default_rng(semilla)
    exc = rng.uniform(-1, 1, N)
    # brillo: excitación más o menos filtrada (cuerda de nylon vs metal)
    for _ in range(int((1 - brillo) * 6)):
        exc = 0.5 * (exc + np.roll(exc, 1))
    exc -= exc.mean()
    n_int = int(n_total * N / Nf) + N + 2
    y = np.zeros(n_int)
    y[:N] = exc
    y[N] = sustain * 0.5 * (y[0] + y[N - 1])
    s = N + 1
    while s < n_int:
        e = min(s + N, n_int)
        L = e - s
        y[s:e] = sustain * 0.5 * (y[s - N:s - N + L] + y[s - N - 1:s - N - 1 + L])
        s = e
    # re-muestreo a la afinación exacta
    pos = np.arange(n_total) * (N / Nf)
    out = np.interp(pos, np.arange(n_int), y)
    return out


def sierra_filtrada(f0, dur, corte, reso=1.2, voces=(0.0,), forma="sierra",
                    max_arm=48):
    """Sierra/cuadrada analógica por síntesis aditiva con un paso-bajo resonante
    de 2 polos aplicado armónico a armónico. `corte` = array (Hz) por muestra o
    número. `voces` = desafinaciones en cents (detune)."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    corte = np.broadcast_to(np.asarray(corte, dtype=float), (n,)) if np.ndim(corte) else np.full(n, float(corte))
    out = np.zeros(n)
    for c in voces:
        f = f0 * 2 ** (c / 1200.0)
        fase0 = (hash((round(f0, 2), c)) % 1000) / 1000 * 2 * math.pi
        k_max = int(min(max_arm, 17000 / f))
        cmax = corte.max()
        for k in range(1, k_max + 1):
            if forma == "cuadrada" and k % 2 == 0:
                continue
            fk = k * f
            if fk > cmax * 6:
                break
            r = fk / corte
            H = 1.0 / np.sqrt((1 - r * r) ** 2 + (r / reso) ** 2)
            out += (H / k) * np.sin(2 * math.pi * fk * t + fase0 * k)
    return out / max(1, len(voces))


def fm(fc, ratio, indice, dur, caida_indice, caida, ataque=0.002):
    """FM de 2 operadores: el índice cae con el tiempo (mazo, campana)."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    I = indice * np.exp(-t / max(caida_indice, 1e-4))
    y = np.sin(2 * math.pi * fc * t + I * np.sin(2 * math.pi * fc * ratio * t))
    return y * env_ad(n, ataque, caida)


def seno_barrido(f_ini, f_fin, dur, caida_tono, caida):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = f_fin + (f_ini - f_fin) * np.exp(-t / caida_tono)
    fase = 2 * math.pi * np.cumsum(f) / SR
    return np.sin(fase) * env_ad(n, 0.001, caida)


# ---------------- pista con buses ----------------
class Pista:
    def __init__(self, duracion, cola=5.0):
        self.dur = duracion
        self.n = int(round(duracion * SR))
        self.cola = int(cola * SR)
        self.buses = {}
        self.reverb_envio = {}

    def bus(self, nombre, envio_reverb=0.0):
        if nombre not in self.buses:
            self.buses[nombre] = np.zeros((2, self.n + self.cola))
            self.reverb_envio[nombre] = envio_reverb
        return self.buses[nombre]

    def suma(self, nombre, señal, t, ganancia=1.0, pan=0.0):
        """Suma una señal mono en el segundo t (pan -1..1, ley de potencia)."""
        b = self.buses[nombre]
        i = int(round(t * SR))
        if i < 0:            # lo que empieza antes de 0 viene del final (bucle)
            i += self.n
        s = señal * ganancia
        L = min(len(s), b.shape[1] - i)
        if L <= 0:
            return
        a = (pan + 1) * math.pi / 4
        b[0, i:i + L] += s[:L] * math.cos(a)
        b[1, i:i + L] += s[:L] * math.sin(a)

    def mezcla(self, reverb_seg=1.8, mojado=1.0):
        seco = sum(self.buses.values())
        envio = sum(self.buses[k] * self.reverb_envio[k] for k in self.buses)
        hum = _reverb(envio, reverb_seg) * mojado
        total = seco + hum
        # bucle sin costura: la cola (después del final) se suma al principio
        out = total[:, :self.n].copy()
        cola = total[:, self.n:]
        k = min(cola.shape[1], self.n)
        out[:, :k] += cola[:, :k]
        return out


def _reverb(x, seg):
    """Reverb por convolución con ruido de caída exponencial (sala pequeña de
    madera). Distinto ruido en L y R para dar anchura."""
    n_ir = int(seg * SR)
    t = np.arange(n_ir) / SR
    out = np.zeros_like(x)
    for canal in range(2):
        rng = np.random.default_rng(11 + canal)
        ir = rng.standard_normal(n_ir) * np.exp(-6.9 * t / seg)
        ir = filtro_fft(ir, lo=180, hi=6500)
        ir[: int(0.012 * SR)] *= np.linspace(0, 1, int(0.012 * SR))
        ir /= np.sqrt(np.sum(ir ** 2))
        n = x.shape[1] + n_ir
        N = 1 << (n - 1).bit_length()
        y = np.fft.irfft(np.fft.rfft(x[canal], N) * np.fft.rfft(ir, N), N)[: x.shape[1]]
        out[canal] = y * 0.35
    return out


# ---------------- master ----------------
def escribe_wav(ruta, x):
    x = np.clip(x, -1, 1)
    d = (x.T * 32767).astype("<i2")
    with wave.open(ruta, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(d.tobytes())


def _lufs_ffmpeg(x):
    fd, ruta = tempfile.mkstemp(suffix=".wav")
    os.close(fd)
    try:
        escribe_wav(ruta, x)
        r = subprocess.run([os.environ.get("FFMPEG_EXE", "ffmpeg"), "-hide_banner", "-nostats",
                            "-i", ruta, "-af", "ebur128", "-f", "null", "-"],
                           capture_output=True, text=True)
        txt = r.stderr
        i = txt.rfind("Integrated loudness:")
        return float(txt[i:].split("I:")[1].split("LUFS")[0])
    finally:
        os.remove(ruta)


def _limita(x, techo):
    """Limitador suave muestra a muestra (rodilla tanh) con techo en `techo`."""
    rod = techo * 0.7
    a = np.abs(x)
    sobre = a > rod
    y = x.copy()
    y[sobre] = np.sign(x[sobre]) * (rod + (techo - rod) * np.tanh((a[sobre] - rod) / (techo - rod)))
    return y


def master(x, lufs_obj=-14.0, pico_db=-1.0):
    """Lleva la mezcla a `lufs_obj` LUFS integrados y pico <= pico_db dBFS.
    Devuelve (señal, lufs_medido, pico_db_medido)."""
    techo = 10 ** (pico_db / 20)
    x = x - x.mean(axis=1, keepdims=True)
    x = x / (np.abs(x).max() + 1e-9) * 0.5
    for _ in range(4):
        l = _lufs_ffmpeg(_limita(x, techo))
        g = 10 ** ((lufs_obj - l) / 20)
        x = x * g
        if abs(lufs_obj - l) < 0.15:
            break
    y = _limita(x, techo)
    y = y / max(1.0, np.abs(y).max() / techo)
    return y, _lufs_ffmpeg(y), 20 * math.log10(np.abs(y).max() + 1e-12)
