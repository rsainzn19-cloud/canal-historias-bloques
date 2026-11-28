"""La línea de tiempo única en beats (biblia §7, §10).

Imagen y sonido leen la MISMA lista de eventos, así nunca se desfasan.
Unidades: el beat (negra). Un compás = `tpc` beats. La rejilla fina es la corchea
(medio beat). Toda posición de evento debe caer en la rejilla de corcheas.
"""
from dataclasses import dataclass, field


@dataclass
class Evento:
    beat: float            # posición en beats desde el inicio
    tipo: str              # p. ej. "golpe", "pop", "nota", "trueno"
    datos: dict = field(default_factory=dict)


class Ritmo:
    def __init__(self, bpm, compases, tpc=4, fps=30, tonalidad="A menor",
                 acordes=None):
        self.bpm = bpm
        self.compases = compases
        self.tpc = tpc
        self.fps = fps
        self.tonalidad = tonalidad
        self.acordes = acordes or []     # un acorde por compás (cíclico)
        self.eventos = []

    # --- conversiones ---
    @property
    def seg_beat(self):
        return 60.0 / self.bpm

    @property
    def beats(self):
        return self.compases * self.tpc

    @property
    def duracion(self):
        return self.beats * self.seg_beat

    @property
    def frames(self):
        return int(round(self.duracion * self.fps))

    def b(self, compas, beat=0.0):
        """Beat absoluto del compás (desde 0) y beat dentro del compás."""
        return compas * self.tpc + beat

    def seg(self, beat):
        return beat * self.seg_beat

    def beat_de_frame(self, frame):
        return frame / self.fps / self.seg_beat

    def acorde(self, compas):
        return self.acordes[compas % len(self.acordes)]

    # --- eventos ---
    def evento(self, beat, tipo, **datos):
        self.eventos.append(Evento(beat, tipo, datos))
        return beat

    def de_tipo(self, *tipos):
        return [e for e in self.eventos if e.tipo in tipos]

    def comprobar_rejilla(self):
        """Devuelve los eventos que NO caen en la rejilla de corcheas."""
        malos = []
        for e in self.eventos:
            x = e.beat * 2
            if abs(x - round(x)) > 1e-6:
                malos.append(e)
        return malos
