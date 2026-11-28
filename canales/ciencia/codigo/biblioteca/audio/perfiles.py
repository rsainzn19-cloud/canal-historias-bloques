"""Los perfiles musicales del canal: presets de UN motor (motor.py).

Los tres comparten tempo, tonalidad, acordes y la línea de eventos del vídeo:
solo cambia el sonido, para que la comparación sea justa.

A "guitarra"     : guitarra pulsada Karplus-Strong (rasgueos y arpegios), bajo
                   pulsado, percusión de mano (shaker, cajón, aro).
B "sintetizador" : sintetizador sustractivo analógico (sierras desafinadas con un
                   filtro que barre), sub-bajo, pluck/arpegio, bombo, palmas, charles.
C "cristal"      : mazos y cristal: marimba FM, kalimba, campanas, armónica de
                   cristal; percusión de bloques de madera y un timbal grave.

Nunca chiptune / 8 bits (biblia §11).

La función `componer(ritmo, perfil)` convierte la partitura (acordes por compás,
intensidad por compás) y los eventos de la línea de tiempo en una mezcla.
"""
import math
import numpy as np

from . import motor as M
from .motor import SR, midi_hz, env_ad, filtro_fft, karplus, sierra_filtrada, fm, seno_barrido

PENTA = [0, 3, 5, 7, 10]  # La menor pentatónica (desde La)


def penta(grado, base=57):
    """Grado de la pentatónica de La menor (0 = La3) -> midi."""
    o, g = divmod(grado, 5)
    return base + 12 * o + PENTA[g]


# ---------------- sonidos compartidos ----------------
def retumbo(dur, semilla=3, grave=1.0):
    """Trueno: grieta inicial + retumbo grave que rueda (ruido filtrado con
    amplitud irregular). Es la sonificación del aire que se expande."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    rng = np.random.default_rng(semilla)
    base = filtro_fft(rng.standard_normal(n), lo=25, hi=150 * grave, pendiente=2)
    medio = filtro_fft(rng.standard_normal(n), lo=150, hi=700, pendiente=2)
    # modulación lenta irregular (el retumbo 'rueda')
    k = max(4, int(dur * 7))
    mod = np.interp(t, np.linspace(0, dur, k), rng.uniform(0.35, 1.0, k))
    env = np.minimum(1, t / 0.06) * np.exp(-2.2 * t / dur)
    grieta = medio * np.exp(-t / 0.35)
    y = base / (np.abs(base).max() + 1e-9) * env * mod + 0.45 * grieta / (np.abs(grieta).max() + 1e-9)
    return y


def chasquido(dur=0.25, semilla=5):
    """Chasquido del rayo (ruido brillante muy corto)."""
    x = filtro_fft(M.ruido(dur, semilla), lo=1800, hi=12000)
    return x / (np.abs(x).max() + 1e-9) * env_ad(len(x), 0.0005, dur * 0.5)


def glide(f_ini, f_fin, dur, armonicos=8, brillo=0.6):
    """Oscilador con barrido de tono (para subidas): suma de armónicos."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = t / dur
    f = f_ini * (f_fin / f_ini) ** (s * s)
    fase = 2 * math.pi * np.cumsum(f) / SR
    y = np.zeros(n)
    for k in range(1, armonicos + 1):
        y += (brillo ** (k - 1)) / k * np.sin(k * fase)
    return y


def _norm(x):
    return x / (np.abs(x).max() + 1e-9)


def _mas(a, b):
    """Suma dos señales de distinta longitud (rellena con ceros)."""
    n = max(len(a), len(b))
    out = np.zeros(n)
    out[: len(a)] += a
    out[: len(b)] += b
    return out


# ======================================================================
class Perfil:
    clave = "?"
    nombre = "?"
    descripcion = ""
    sonificacion = ""

    def preparar(self, pista):
        pista.bus("musica", 0.25)
        pista.bus("bajo", 0.05)
        pista.bus("perc", 0.12)
        pista.bus("fx", 0.3)


# ---------------------------------------------------------------- A
class Guitarra(Perfil):
    clave = "A"
    nombre = "guitarra"
    descripcion = ("Acoustic, warm and bouncy: a plucked guitar (Karplus-Strong) strums the chords and "
                   "fingerpicks in the quiet parts; a plucked low bass; hand percussion (shaker, "
                   "cajón-style kick and slap, rim clicks).")
    sonificacion = ("Charge building = tremolo-picked guitar notes climbing in pitch. Each collision = a "
                    "bright harmonic pluck (+ high, − low). The stepped leader = notes stepping down. The "
                    "strike = a full down-strum slammed with a cajón hit and a crack. Thunder = a low rumble "
                    "with a muted low-string drone.")
    VOZ = {"Am": [45, 52, 57, 60, 64], "F": [41, 48, 53, 57, 60, 65],
           "C": [48, 52, 55, 60, 64], "G": [43, 47, 50, 55, 59, 67]}

    def cuerda(self, m, dur=1.6, vel=0.5, brillo=0.55, semilla=0, sustain=0.997):
        y = karplus(midi_hz(m), dur, brillo=brillo, sustain=sustain, semilla=semilla)
        y = filtro_fft(y, lo=70, hi=6500)
        return _norm(y) * vel * env_ad(len(y), 0.001, dur * 1.4)

    def rasgueo(self, p, t, acorde, vel, abajo=True, dur=1.2, semilla=0):
        notas = self.VOZ[acorde] if abajo else self.VOZ[acorde][::-1]
        for i, m in enumerate(notas):
            p.suma("musica", self.cuerda(m, dur, vel * (0.85 + 0.15 * (i % 2)), semilla=semilla + i),
                   t + i * 0.011, pan=-0.25 + 0.1 * i)

    def acomp(self, p, t0, sb, acorde, I, compas):
        if I < 0.3:
            # solo una nota larga suave por compás (casi silencio)
            p.suma("musica", self.cuerda(self.VOZ[acorde][2] + 12, 3.0, 0.18, brillo=0.4), t0, pan=0.2)
            return
        if I < 0.58:
            # arpegio de dedos en corcheas
            v = self.VOZ[acorde]
            orden = [0, 2, 3, 4, 2, 3, 4, 3]
            for k, j in enumerate(orden):
                m = v[j % len(v)] + (12 if j >= 3 else 0)
                p.suma("musica", self.cuerda(m, 1.4, 0.30, brillo=0.5, semilla=compas * 8 + k),
                       t0 + k * sb / 2, pan=0.3 * math.sin(k))
            return
        patron = [(0, True, 1.0), (1, True, 0.7), (1.5, False, 0.55), (2.5, False, 0.6),
                  (3, True, 0.8), (3.5, False, 0.55)]
        for b, abajo, v in patron:
            self.rasgueo(p, t0 + b * sb, acorde, 0.33 * v * (0.8 + 0.4 * I), abajo,
                         semilla=compas * 31 + int(b * 2))
        if I > 0.88:
            # punteo agudo extra en semicorcheas en los picos
            v = self.VOZ[acorde]
            for k in range(8):
                m = v[[2, 3, 4, 3][k % 4]] + 12
                p.suma("musica", self.cuerda(m, 0.6, 0.16, brillo=0.8, semilla=k), t0 + (k * 2 + 1) * sb / 4, pan=0.5)

    def bajo(self, p, t0, sb, raiz, I):
        if I < 0.3:
            p.suma("bajo", self.cuerda(raiz - 12, 2.5, 0.5, brillo=0.25, sustain=0.995), t0)
            return
        golpes = [(0, 0), (2, 7)] if I < 0.7 else [(0, 0), (1.5, 0), (2, 7), (3.5, 12)]
        for b, iv in golpes:
            p.suma("bajo", self.cuerda(raiz - 12 + iv, 1.0, 0.75, brillo=0.3, sustain=0.994), t0 + b * sb)

    # percusión de mano
    def cajon_bajo(self, vel=1.0):
        y = seno_barrido(140, 62, 0.35, 0.03, 0.28)
        g = filtro_fft(M.ruido(0.05, 2), lo=100, hi=900) * env_ad(int(0.05 * SR), 0.0005, 0.03)
        y[: len(g)] += 0.4 * _norm(g)
        return _norm(y) * vel

    def cajon_golpe(self, vel=1.0):
        n = filtro_fft(M.ruido(0.25, 4), lo=600, hi=5000) * env_ad(int(0.25 * SR), 0.0005, 0.16)
        cuerpo = seno_barrido(260, 190, 0.2, 0.02, 0.12)
        return _norm(_mas(_norm(n), 0.6 * cuerpo)) * vel

    def shaker(self, vel=1.0, semilla=0):
        n = int(0.09 * SR)
        x = filtro_fft(M.ruido(0.09, semilla), lo=5000, hi=13000)
        t = np.arange(n) / SR
        e = np.minimum(1, t / 0.012) * np.exp(-t / 0.025)
        return _norm(x * e) * vel

    def aro(self, vel=1.0):
        x = filtro_fft(M.ruido(0.05, 9), lo=1500, hi=5000) * env_ad(int(0.05 * SR), 0.0002, 0.025)
        s = np.sin(2 * math.pi * 1750 * M.tt(0.05)) * env_ad(int(0.05 * SR), 0.0002, 0.03)
        return _norm(_mas(_norm(x), 0.7 * s)) * vel

    def bateria(self, p, t0, sb, I, compas):
        if I < 0.3:
            return
        if I < 0.58:
            for k in range(8):
                p.suma("perc", self.shaker(0.18 if k % 2 else 0.1, k), t0 + k * sb / 2, pan=0.35)
            p.suma("perc", self.cajon_bajo(0.55), t0)
            p.suma("perc", self.aro(0.25), t0 + 1.5 * sb, pan=-0.2)
            p.suma("perc", self.aro(0.25), t0 + 3 * sb, pan=-0.2)
            return
        for b in ([0, 2] if I < 0.8 else [0, 1.75, 2, 2.5]):
            p.suma("perc", self.cajon_bajo(0.95), t0 + b * sb)
        for b in (1, 3):
            p.suma("perc", self.cajon_golpe(0.7), t0 + b * sb, pan=0.05)
        paso = 4 if I > 0.88 else 2
        for k in range(4 * paso):
            v = 0.25 if k % 2 else 0.14
            p.suma("perc", self.shaker(v, k + compas), t0 + k * sb / paso, pan=0.35)

    def nota(self, p, t, m, vel=0.5, tipo="part"):
        bri = 0.85 if tipo == "part" else 0.7
        y = self.cuerda(m + 12, 1.2, vel, brillo=bri, semilla=int(m))
        # armónico natural: un seno a la octava le da el brillo de 'armónico'
        s = np.sin(2 * math.pi * midi_hz(m + 24) * M.tt(1.2)) * env_ad(int(1.2 * SR), 0.002, 0.9)
        p.suma("fx", y + 0.25 * vel * s, t, pan=0.2 if m % 2 else -0.2)

    def golpe(self, p, t, fuerza=1.0, acorde="Am"):
        self.rasgueo(p, t, acorde, 0.6 * fuerza, True, dur=2.4, semilla=77)
        p.suma("perc", self.cajon_bajo(1.2 * fuerza), t)
        p.suma("perc", self.cajon_golpe(1.0 * fuerza), t)
        p.suma("fx", chasquido(0.3) * 0.7 * fuerza, t)
        p.suma("bajo", self.cuerda(33, 2.5, 0.9 * fuerza, brillo=0.3), t)

    def subida(self, p, t0, t1, m0, m1, sb):
        n = int(round((t1 - t0) / (sb / 4)))
        for k in range(n):
            s = k / max(1, n - 1)
            m = int(round(m0 + (m1 - m0) * s))
            m = min(range(m - 2, m + 3), key=lambda q: (0 if (q - 57) % 12 in PENTA else 1, abs(q - m)))
            p.suma("fx", self.cuerda(m, 0.35, 0.10 + 0.16 * s, brillo=0.75, semilla=k), t0 + k * sb / 4,
                   pan=0.3 * math.sin(k))

    def trueno(self, p, t, dur=3.5, fuerza=1.0):
        p.suma("fx", retumbo(dur, 3) * 0.9 * fuerza, t)
        p.suma("bajo", self.cuerda(28, dur, 0.45 * fuerza, brillo=0.2, sustain=0.998), t)

    def tic(self, p, t, vel=0.6):
        p.suma("perc", self.aro(vel), t)

    def pico(self, p, t, m, dur, vel=0.45):
        p.suma("fx", self.cuerda(m, dur + 0.6, vel, brillo=0.75, semilla=int(m * 3)), t, pan=-0.1)
        p.suma("fx", self.cuerda(m - 12, dur + 0.6, vel * 0.5, brillo=0.6, semilla=int(m)), t + 0.01, pan=0.1)


# ---------------------------------------------------------------- B
class Sintetizador(Perfil):
    clave = "B"
    nombre = "sintetizador"
    descripcion = ("Analog-style synth: detuned saw-wave pads through a low-pass filter that sweeps open "
                   "across each bar, a round sub bass, a plucky synth arpeggio, and an electronic kit "
                   "(synth kick, clap, closed and open hi-hats).")
    sonificacion = ("Charge building = a saw-wave riser gliding up while the filter opens. Each collision = "
                    "a short filtered pluck (+ high, − low). The stepped leader = plucks stepping down. The "
                    "strike = kick + clap + noise crash + a sub drop. Heat = the pad filter opening wide. "
                    "Thunder = a low rumble plus a sub-bass sweep falling.")
    VOZ = {"Am": [57, 60, 64], "F": [53, 57, 60], "C": [55, 60, 64], "G": [55, 59, 62]}

    def preparar(self, pista):
        pista.bus("musica", 0.3)
        pista.bus("bajo", 0.0)
        pista.bus("perc", 0.08)
        pista.bus("fx", 0.3)

    def acomp(self, p, t0, sb, acorde, I, compas):
        dur = 4 * sb + 0.25
        n = int(dur * SR)
        s = np.arange(n) / n
        c0, c1 = 350 + 900 * I, 900 + 3200 * I
        corte = c0 + (c1 - c0) * (0.5 - 0.5 * np.cos(math.pi * np.minimum(s * 1.2, 1)))
        env = np.minimum(1, np.arange(n) / (0.12 * SR)) * np.minimum(1, (n - np.arange(n)) / (0.25 * SR))
        for i, m in enumerate(self.VOZ[acorde]):
            y = sierra_filtrada(midi_hz(m), dur, corte, reso=1.6, voces=(-11, 0, 11), max_arm=40)
            p.suma("musica", y * env * (0.04 + 0.08 * I), t0, pan=(-0.5, 0.0, 0.5)[i])
        if I >= 0.58:
            # arpegio pluck en semicorcheas, discreto
            v = self.VOZ[acorde]
            orden = [0, 1, 2, 1, 2, 0, 1, 2] * 2
            for k, j in enumerate(orden):
                m = v[j] + 12
                p.suma("musica", self.pluck(m, 0.25, 0.10 + 0.05 * I), t0 + k * sb / 4,
                       pan=0.45 if k % 2 else -0.45)

    def pluck(self, m, dur=0.4, vel=0.5, brillo=1.0):
        n = int(dur * SR)
        t = np.arange(n) / SR
        corte = 280 + 4200 * brillo * np.exp(-t / 0.07)
        y = sierra_filtrada(midi_hz(m), dur, corte, reso=2.2, voces=(-7, 7), max_arm=30)
        return _norm(y) * env_ad(n, 0.002, dur * 0.9) * vel

    def sub(self, m, dur, vel):
        t = M.tt(dur)
        f = midi_hz(m)
        y = np.sin(2 * math.pi * f * t) + 0.18 * np.sin(4 * math.pi * f * t)
        e = np.minimum(1, t / 0.006) * np.minimum(1, np.maximum(dur - t, 0) / 0.04)
        return np.tanh(1.6 * y) * e * vel

    def bajo(self, p, t0, sb, raiz, I):
        if I < 0.3:
            p.suma("bajo", self.sub(raiz - 12, 4 * sb, 0.3), t0)
            return
        if I < 0.7:
            for b in (0, 2.5):
                p.suma("bajo", self.sub(raiz - 12, 1.4 * sb, 0.8), t0 + b * sb)
            return
        for k in range(8):
            if k % 2 == 1 or k == 0:
                p.suma("bajo", self.sub(raiz - 12 + (12 if k == 7 else 0), 0.45 * sb, 0.85), t0 + k * sb / 2)

    def bombo(self, vel=1.0):
        y = seno_barrido(170, 47, 0.5, 0.045, 0.42)
        c = filtro_fft(M.ruido(0.01, 1), lo=2000) * np.linspace(1, 0, int(0.01 * SR))
        y[: len(c)] += 0.3 * _norm(c)
        return _norm(y) * vel

    def palmas(self, vel=1.0):
        n = int(0.3 * SR)
        x = filtro_fft(M.ruido(0.3, 6), lo=900, hi=3500)
        t = np.arange(n) / SR
        e = np.zeros(n)
        for d in (0, 0.011, 0.022):
            e += (t >= d) * np.exp(-np.maximum(t - d, 0) / 0.008)
        e += (t >= 0.03) * np.exp(-np.maximum(t - 0.03, 0) / 0.09) * 0.6
        return _norm(x * e) * vel

    def charles(self, vel=1.0, abierto=False):
        d = 0.35 if abierto else 0.06
        x = filtro_fft(M.ruido(d, 8), lo=7500, hi=15000)
        return _norm(x * env_ad(len(x), 0.0005, d * 0.8)) * vel

    def bateria(self, p, t0, sb, I, compas):
        if I < 0.3:
            return
        if I < 0.58:
            p.suma("perc", self.bombo(0.6), t0)
            for k in range(4):
                p.suma("perc", self.charles(0.18), t0 + (k + 0.5) * sb, pan=0.3)
            return
        for b in range(4):
            p.suma("perc", self.bombo(0.95), t0 + b * sb)
        for b in (1, 3):
            p.suma("perc", self.palmas(0.6), t0 + b * sb, pan=-0.05)
        for k in range(4):
            p.suma("perc", self.charles(0.3, abierto=I > 0.88), t0 + (k + 0.5) * sb, pan=0.3)
        if I > 0.8:
            for k in range(8):
                p.suma("perc", self.charles(0.12), t0 + k * sb / 2 + sb / 4, pan=-0.3)

    def nota(self, p, t, m, vel=0.5, tipo="part"):
        p.suma("fx", self.pluck(m + 12, 0.6 if tipo == "part" else 0.9, vel), t,
               pan=0.2 if m % 2 else -0.2)

    def golpe(self, p, t, fuerza=1.0, acorde="Am"):
        p.suma("perc", self.bombo(1.2 * fuerza), t)
        p.suma("perc", self.palmas(0.9 * fuerza), t)
        crash = filtro_fft(M.ruido(1.6, 21), lo=3000, hi=14000)
        p.suma("fx", _norm(crash) * env_ad(len(crash), 0.001, 1.3) * 0.35 * fuerza, t)
        p.suma("fx", chasquido(0.3) * 0.6 * fuerza, t)
        y = glide(90, 30, 1.2, armonicos=2, brillo=0.3) * env_ad(int(1.2 * SR), 0.003, 1.1)
        p.suma("bajo", y * 0.8 * fuerza, t)

    def subida(self, p, t0, t1, m0, m1, sb):
        d = t1 - t0
        y = glide(midi_hz(m0), midi_hz(m1), d, armonicos=10, brillo=0.75)
        n = len(y)
        e = np.linspace(0.15, 1.0, n) ** 1.5
        rui = filtro_fft(M.ruido(d, 13), lo=2000, hi=9000) * np.linspace(0, 1, n) ** 2
        p.suma("fx", _norm(y) * e * 0.22, t0, pan=-0.2)
        p.suma("fx", _norm(rui) * 0.08, t0, pan=0.2)

    def trueno(self, p, t, dur=3.5, fuerza=1.0):
        p.suma("fx", retumbo(dur, 3) * 0.9 * fuerza, t)
        y = glide(60, 28, dur, armonicos=1) * np.exp(-2 * M.tt(dur) / dur)
        p.suma("bajo", y[: int(dur * SR)] * 0.5 * fuerza, t)

    def tic(self, p, t, vel=0.6):
        s = np.sin(2 * math.pi * 1320 * M.tt(0.08)) * env_ad(int(0.08 * SR), 0.0005, 0.05)
        p.suma("perc", _mas(s * vel, self.charles(vel * 0.5)), t)

    def pico(self, p, t, m, dur, vel=0.45):
        n = int((dur + 0.4) * SR)
        tt = np.arange(n) / SR
        corte = 900 + 2600 * np.exp(-tt / 0.4)
        y = sierra_filtrada(midi_hz(m), dur + 0.4, corte, reso=1.8, voces=(-9, 9), max_arm=36)
        e = np.minimum(1, tt / 0.01) * np.minimum(1, np.maximum(dur + 0.4 - tt, 0) / 0.3)
        p.suma("fx", _norm(y) * e * vel * 0.8, t)


# ---------------------------------------------------------------- C
class Cristal(Perfil):
    clave = "C"
    nombre = "cristal"
    descripcion = ("Mallets and glass: an FM marimba plays the chords as rolling arpeggios, a kalimba "
                   "plays the science events, bells ring the text pops, a soft glass-harmonica pad hums "
                   "underneath; percussion is wood blocks, a low tom and a timpani boom.")
    sonificacion = ("Charge building = kalimba notes climbing and speeding up over a glass tone sliding up. "
                    "Each collision = a kalimba tink (+ high, − low). The stepped leader = marimba notes "
                    "stepping down. The strike = a timpani boom with a shower of glass chimes. Thunder = a "
                    "low rumble with a timpani roll.")
    VOZ = {"Am": [57, 60, 64], "F": [53, 57, 60], "C": [55, 60, 64], "G": [55, 59, 62]}

    def preparar(self, pista):
        pista.bus("musica", 0.3)
        pista.bus("bajo", 0.1)
        pista.bus("perc", 0.15)
        pista.bus("fx", 0.35)

    def marimba(self, m, vel=0.5, dur=0.9):
        y = fm(midi_hz(m), 4.0, 2.2, dur, 0.035, dur * 0.8)
        y += 0.3 * fm(midi_hz(m), 10.0, 0.6, dur, 0.01, 0.1)
        return _norm(y) * vel

    def kalimba(self, m, vel=0.5, dur=1.0):
        f = midi_hz(m)
        t = M.tt(dur)
        y = np.sin(2 * math.pi * f * t) * np.exp(-t / 0.45)
        y += 0.35 * np.sin(2 * math.pi * f * 5.95 * t) * np.exp(-t / 0.05)
        y += 0.15 * np.sin(2 * math.pi * f * 3.02 * t) * np.exp(-t / 0.12)
        y *= np.minimum(1, t / 0.001)
        return _norm(y) * vel

    def campana(self, m, vel=0.5, dur=2.0):
        y = fm(midi_hz(m), 3.5, 3.0, dur, 0.4, dur * 0.85)
        y += 0.4 * fm(midi_hz(m) * 2, 1.41, 1.0, dur, 0.2, dur * 0.5)
        return _norm(y) * vel

    def cristal_pad(self, m, dur, vel):
        t = M.tt(dur)
        f = midi_hz(m)
        y = np.sin(2 * math.pi * f * t) + 0.9 * np.sin(2 * math.pi * (f + 1.3) * t)
        y += 0.25 * np.sin(2 * math.pi * 2 * f * t) + 0.08 * np.sin(2 * math.pi * 3 * f * t)
        e = np.minimum(1, t / 0.5) * np.minimum(1, np.maximum(dur - t, 0) / 0.4)
        return y / 2.2 * e * vel

    def acomp(self, p, t0, sb, acorde, I, compas):
        v = self.VOZ[acorde]
        for i, m in enumerate(v):
            p.suma("musica", self.cristal_pad(m + 12, 4 * sb + 0.4, 0.07 + 0.03 * I), t0,
                   pan=(-0.6, 0, 0.6)[i])
        if I < 0.3:
            return
        paso = 4 if I > 0.8 else 2
        orden = [0, 1, 2, 1] if paso == 2 else [0, 1, 2, 3, 2, 1, 2, 3]
        for k in range(4 * paso):
            j = orden[k % len(orden)]
            m = (v + [v[0] + 12])[j] - (12 if I < 0.58 else 0)
            p.suma("musica", self.marimba(m, (0.32 if k % paso == 0 else 0.22) * (0.75 + 0.3 * I), 0.8),
                   t0 + k * sb / paso, pan=0.4 * math.sin(k * 1.3))

    def bajo(self, p, t0, sb, raiz, I):
        if I < 0.3:
            p.suma("bajo", self.marimba(raiz - 12, 0.6, 2.0), t0)
            return
        golpes = [(0, 0), (2, 0)] if I < 0.7 else [(0, 0), (1.5, 7), (2, 0), (3.5, 12)]
        for b, iv in golpes:
            y = fm(midi_hz(raiz - 12 + iv), 1.0, 1.4, 1.2, 0.06, 0.9)
            p.suma("bajo", _norm(y) * 0.8, t0 + b * sb)

    def bloque(self, f, vel=1.0):
        t = M.tt(0.12)
        y = np.sin(2 * math.pi * f * t) + 0.5 * np.sin(2 * math.pi * f * 2.76 * t)
        y *= np.exp(-t / 0.025)
        return _norm(y) * vel

    def tom(self, vel=1.0):
        return _norm(seno_barrido(120, 78, 0.45, 0.06, 0.35)) * vel

    def timbal(self, vel=1.0, dur=2.5):
        t = M.tt(dur)
        f = 55 * (1 + 0.08 * np.exp(-t / 0.08))
        fase = 2 * math.pi * np.cumsum(f) / SR
        y = np.sin(fase) * np.exp(-t / 0.9) + 0.4 * np.sin(1.5 * fase) * np.exp(-t / 0.5) \
            + 0.25 * np.sin(1.99 * fase) * np.exp(-t / 0.35)
        golpe = filtro_fft(M.ruido(0.06, 17), lo=60, hi=900) * env_ad(int(0.06 * SR), 0.0005, 0.04)
        y[: len(golpe)] += 0.5 * _norm(golpe)
        return _norm(y) * vel

    def lluvia_cristal(self, n=14, semilla=4):
        rng = np.random.default_rng(semilla)
        dur = 1.6
        out = np.zeros(int(dur * SR))
        for k in range(n):
            f = rng.uniform(2200, 6000)
            d0 = rng.uniform(0, 0.5)
            t = M.tt(dur - d0)
            s = np.sin(2 * math.pi * f * t) * np.exp(-t / rng.uniform(0.08, 0.3)) * rng.uniform(0.3, 1)
            i = int(d0 * SR)
            out[i:i + len(s)] += s
        return _norm(out)

    def bateria(self, p, t0, sb, I, compas):
        if I < 0.3:
            return
        if I < 0.58:
            p.suma("perc", self.tom(0.6), t0)
            for b in (1.5, 3):
                p.suma("perc", self.bloque(820, 0.35), t0 + b * sb, pan=0.3)
            return
        for b in ([0, 2] if I < 0.8 else [0, 1.75, 2, 2.5]):
            p.suma("perc", self.tom(0.9), t0 + b * sb)
        for b in (1, 3):
            p.suma("perc", self.bloque(520, 0.7), t0 + b * sb, pan=-0.15)
            p.suma("perc", filtro_fft(M.ruido(0.08, 3), lo=1200, hi=6000) *
                   env_ad(int(0.08 * SR), 0.0005, 0.04) * 0.25, t0 + b * sb)
        paso = 4 if I > 0.88 else 2
        for k in range(4 * paso):
            if k % paso:
                p.suma("perc", self.bloque(1250, 0.22), t0 + k * sb / paso, pan=0.4)

    def nota(self, p, t, m, vel=0.5, tipo="part"):
        if tipo == "pop":
            p.suma("fx", self.campana(m + 12, vel * 0.8, 1.8), t, pan=0.15)
        else:
            p.suma("fx", self.kalimba(m + 12, vel, 1.0), t, pan=0.2 if m % 2 else -0.2)

    def golpe(self, p, t, fuerza=1.0, acorde="Am"):
        p.suma("perc", self.timbal(1.3 * fuerza), t)
        p.suma("fx", self.lluvia_cristal() * 0.35 * fuerza, t, pan=0.1)
        p.suma("fx", chasquido(0.25) * 0.5 * fuerza, t)
        for i, m in enumerate(self.VOZ[acorde]):
            p.suma("musica", self.campana(m + 12, 0.25 * fuerza, 2.5), t + 0.005 * i, pan=(-0.4, 0, 0.4)[i])

    def subida(self, p, t0, t1, m0, m1, sb):
        d = t1 - t0
        # notas que suben y se aceleran (de corcheas a fusas)
        x = 0.0
        k = 0
        while x < d:
            s = x / d
            m = int(round(m0 + (m1 - m0) * s))
            m = min(range(m - 2, m + 3), key=lambda q: (0 if (q - 57) % 12 in PENTA else 1, abs(q - m)))
            p.suma("fx", self.kalimba(m, 0.12 + 0.2 * s, 0.5), t0 + x, pan=0.35 * math.sin(k))
            x += sb / 2 if s < 0.4 else (sb / 4 if s < 0.8 else sb / 8)
            k += 1
        y = glide(midi_hz(m0 + 12), midi_hz(m1 + 12), d, armonicos=3, brillo=0.3)
        p.suma("fx", _norm(y) * np.linspace(0, 1, len(y)) ** 2 * 0.08, t0)

    def trueno(self, p, t, dur=3.5, fuerza=1.0):
        p.suma("fx", retumbo(dur, 3) * 0.85 * fuerza, t)
        x = 0.0
        k = 0
        while x < dur * 0.7:
            v = 0.5 * fuerza * math.exp(-x / (dur * 0.35))
            p.suma("perc", self.timbal(v, 1.2), t + x)
            x += 0.07 + 0.02 * (k % 3)
            k += 1

    def tic(self, p, t, vel=0.6):
        p.suma("perc", self.bloque(1250, vel), t)

    def pico(self, p, t, m, dur, vel=0.45):
        p.suma("fx", self.campana(m, vel * 0.7, dur + 1.4), t, pan=-0.1)
        p.suma("fx", self.marimba(m + 12, vel * 0.4, 0.8), t, pan=0.2)


PERFILES = {"A": Guitarra(), "B": Sintetizador(), "C": Cristal()}


# ======================================================================
def componer(ritmo, perfil, intensidad, melodia_pico=(), compas_pico=None):
    """Arregla la partitura y los eventos de `ritmo` con un perfil.
    intensidad: lista (0..1) por compás. melodia_pico: [(beat, midi, dur_beats)].
    Devuelve el audio estéreo (2, n) ya en bucle (sin máster)."""
    sb = ritmo.seg_beat
    p = M.Pista(ritmo.duracion, cola=5.0)
    perfil.preparar(p)
    raices = {"Am": 45, "F": 41, "C": 48, "G": 43}
    for c in range(ritmo.compases):
        t0 = ritmo.seg(ritmo.b(c))
        ac = ritmo.acorde(c)
        I = intensidad[c]
        perfil.acomp(p, t0, sb, ac, I, c)
        perfil.bajo(p, t0, sb, raices[ac], I)
        perfil.bateria(p, t0, sb, I, c)
    for b, m, d in melodia_pico:
        perfil.pico(p, ritmo.seg(b), m, d * sb)
    for e in ritmo.eventos:
        t = ritmo.seg(e.beat)
        d = e.datos
        c = int(e.beat // ritmo.tpc)
        if e.tipo == "golpe":
            perfil.golpe(p, t, d.get("fuerza", 1.0), ritmo.acorde(c))
        elif e.tipo in ("nota", "pop"):
            perfil.nota(p, t, d["midi"], d.get("vel", 0.5), "pop" if e.tipo == "pop" else "part")
        elif e.tipo == "subida":
            perfil.subida(p, t, ritmo.seg(e.beat + d["beats"]), d["desde"], d["hasta"], sb)
        elif e.tipo == "trueno":
            perfil.trueno(p, t, d.get("dur", 3.5), d.get("fuerza", 1.0))
        elif e.tipo == "tic":
            perfil.tic(p, t, d.get("vel", 0.6))
    return p.mezcla()
