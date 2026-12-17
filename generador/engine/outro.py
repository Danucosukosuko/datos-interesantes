"""Cierre común a TODOS los vídeos: "¡SÍGUEME PARA MÁS DATOS CURIOSOS!".
Úsalo tal cual como última escena y añade outro_sfx() a SFX:
- formato de 60 s: escena (116, 128, ..., s_outro) y outro_sfx(116)
- formato de 30 s: escena (58, 64, ..., s_outro) y outro_sfx(58): la misma animación, más rápida (6 beats)."""
import math
from . import gfx, audio
from .gfx import AMBER, ORANGE, RED

LINES = [("¡SÍGUEME", AMBER), ("PARA MÁS", ORANGE), ("DATOS", AMBER), ("CURIOSOS!", ORANGE)]
HEART = [".##.##.", "#######", "#######", ".#####.", "..###..", "...#..."]


def s_outro(c, l, d, b, h):
    fast = d <= 8                       # cierre de 6 beats del formato de 30 s
    st0, step, spd = (0.15, 0.5, 4.0) if fast else (1, 1, 2.5)
    if fast:
        gfx.vgrad(c, 0, 320, gfx.NIGHT, gfx.NAVY)   # fondo propio del formato nuevo (sin placa base)
        for k in range(24):                          # estrellitas
            x = (k * 53) % 176 + 2; y = (k * 97) % 300 + 6
            c.rect(x, y, 1, 1, gfx.LILAC, a=0.4 + 0.4 * ((k + int(b * 2)) % 2))
        if gfx.XMAS_ON:
            gfx.xmas_snow(c, b)
            gfx.xmas_garland(c, b)
    for k, (txt, col) in enumerate(LINES):
        st = st0 + k * step
        if l >= st:
            p = gfx.ease_out_back((l - st) * spd, 2.4)
            c.text(txt, 90, gfx.lerp(-40, 50 + k * 38, p), col, 3, "center")
    if l >= (2.2 if fast else 5):
        pulse = math.exp(-(b % 1) * 4)
        s = 4 + (1 if pulse > 0.6 else 0)
        w = 7 * s
        c.sprite(HEART, 90 - w / 2, 214 - (s - 4) * 3, {"#": RED}, s)


def outro_sfx(start=116):
    if start + 12 > audio.BEATS or start < 100:     # formato de 30 s (cierre de 6 beats)
        return [(start, "whoosh"), (start + 0.15, "blip_up"), (start + 0.65, "blip_up"),
                (start + 1.15, "blip_up"), (start + 1.65, "blip_up"), (start + 2.2, "power_up"),
                (start + 3, "ding"), (start + 4.5, "end")]
    return [(start, "whoosh"), (start + 1, "blip_up"), (start + 2, "blip_up"),
            (start + 3, "blip_up"), (start + 4, "power_up"), (start + 5, "ding"),
            (start + 8, "ding"), (start + 10, "end")]
