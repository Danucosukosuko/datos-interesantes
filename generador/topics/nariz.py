"""Tema: ¿Por qué se pone roja la nariz con el frío? (cuerpo humano; serie navideña; formato de 30 s)

Datos verificados (28-dic-2026):
- Primero, vasoconstricción: con el frío se cierran los vasos sanguíneos de la piel para no perder calor; llega
  menos sangre y la piel se pone pálida (La Gaceta, 31-may-2024: «constricción de los vasos sanguíneos de la
  piel [...] evitando así la pérdida de calor corporal»; Wikipedia, «Hunting reaction»: «Vasoconstriction
  occurs first to reduce heat loss»).
- Después, vasodilatación inducida por el frío («reacción de caza» o reacción de Lewis, descrita por Thomas
  Lewis en 1930): «Approximately five to ten minutes after the start of cold exposure, the blood vessels in
  the extremities will suddenly vasodilate», y luego se vuelven a cerrar: «the process repeats itself»
  (Wikipedia). Se cree que protege del daño por frío («was thought» → el vídeo no da cifras de temperatura).
- La nariz es una zona expuesta donde los capilares se dilatan (El Independiente, 27-dic-2025).
- Al pasar del frío al calor de casa, «con el calor los capilares vuelven a dilatarse» y aparece el
  enrojecimiento (La Gaceta).
Sin voz (no hay clave de ElevenLabs en esta ejecución): SUBS a mano. Personaje original (sin renos famosos).
"""
import math
import numpy as np
from PIL import Image, ImageDraw
from engine import gfx, audio
from engine.gfx import (W, H, CREAM, YELLOW, PINK, NIGHT, NAVY, PURPLE, LILAC, BLUE, TEAL, GREEN, DGREEN,
                        SKY2, WOOD, DWOOD, mix, clamp01, ease_in_out, ease_out_back, ease_out_cubic, lerp, vgrad)
from engine.outro import s_outro, outro_sfx

TITLE = "¿Por qué se pone roja la nariz con el frío?"
BEATS = 64
XMAS = True
MUSIC_SEED = 20261228
MUSIC_KEY = 52
BOARD_SEED = 1228

SCALE = [0, 2, 3, 5, 7, 8, 10, 12, 14, 15, 17, 19, 20, 22, 24]


def nt(k):
    return MUSIC_KEY + 12 + SCALE[max(0, min(k, len(SCALE) - 1))]


SKIN = (246, 196, 164)
SKIN_D = (214, 150, 124)
PALE = (238, 228, 226)
ICE = (196, 214, 246)
RED = (232, 62, 74)
DEEP = (196, 24, 52)
BLOOD = (200, 30, 50)
HAT = (52, 120, 196)
HAT2 = (240, 236, 226)
SCARF = (214, 50, 72)
SCARF2 = (60, 150, 100)
LED = (90, 255, 120)


# ---------- sonidos propios ----------
def puff():
    """Vaho: soplido suave."""
    n = int(.45 * audio.SR); t = np.arange(n) / audio.SR
    x = audio.noise(n, 3000, rate_end=1500)
    return (x * np.sin(np.pi * t / t[-1]) ** 2 * .5).astype(np.float32)


def heart():
    """Latido «pum-pum» grave."""
    n = int(.42 * audio.SR); t = np.arange(n) / audio.SR

    def thump(t0, f):
        tt = np.clip(t - t0, 0, None)
        return np.sin(2 * np.pi * f * tt) * np.exp(-tt * 22) * (t >= t0)
    return ((thump(0, 58) + thump(.16, 50) * .7) * .9).astype(np.float32)


def rush():
    """La sangre caliente entra de golpe: «fuuuush» que sube."""
    n = int(.9 * audio.SR); t = np.arange(n) / audio.SR
    x = audio.noise(n, 1500, rate_end=9000)
    return (x * np.sin(np.pi * t / t[-1]) * .7).astype(np.float32)


def door():
    """Puerta de casa: picaporte + golpe suave."""
    n = int(.4 * audio.SR); t = np.arange(n) / audio.SR
    click = np.random.default_rng(5).normal(0, 1, n) * np.exp(-t * 250)
    body = np.sin(2 * np.pi * np.cumsum((110 * np.exp(-t * 10) + 60) / audio.SR)) * np.exp(-(t - .12).clip(0) * 14) * (t > .12)
    return ((click * .8 + body * .8) * .8).astype(np.float32)


audio.CUSTOM["puff"] = (puff, .35)
audio.CUSTOM["heart"] = (heart, .9)
audio.CUSTOM["rush"] = (rush, .55)
audio.CUSTOM["door"] = (door, .8)

# música más baja mientras pasan los minutos (se oye el latido) y en la espera final
MUSIC_DUCK = [(23.8, 32.0, .25)]


# ---------- utilidades ----------
def ell(c, cx, cy, rx, ry, col, a=1.0):
    if rx <= 0 or ry <= 0:
        return
    x0, y0, x1, y1 = c._clip(cx - rx - 1, cy - ry - 1, 2 * rx + 3, 2 * ry + 3)
    if x1 <= x0 or y1 <= y0:
        return
    ys, xs = np.mgrid[y0:y1, x0:x1]
    m = ((xs - cx - c.ox) / rx) ** 2 + ((ys - cy - c.oy) / ry) ** 2 <= 1
    reg = c.img[y0:y1, x0:x1]
    reg[m] = reg[m] * (1 - a) + np.array(col, np.float32) * a


def poly(c, pts, col, a=1.0):
    im = Image.new("L", (W, H), 0)
    ImageDraw.Draw(im).polygon([(x + c.ox, y + c.oy) for x, y in pts], fill=255)
    m = np.asarray(im) > 0
    c.img[m] = c.img[m] * (1 - a) + np.array(col, np.float32) * a


def zoom(c, z, cx, cy, dx=0, dy=0):
    xs = np.clip(np.round((np.arange(W) - dx - cx) / z + cx), 0, W - 1).astype(int)
    ys = np.clip(np.round((np.arange(H) - dy - cy) / z + cy), 0, H - 1).astype(int)
    c.img[:] = c.img[ys][:, xs]


def label(c, txt, y, col=YELLOW, sc=2, t=1.0):
    p = ease_out_back(t * 3, 2.0)
    w = gfx.font.text_width(txt, sc)
    c.rect(90 - w / 2 - 7, y - 4, w + 14, 10 * sc + 8, NIGHT, a=.8 * clamp01(t * 3))
    c.text(txt, 90, y + (1 - p) * 6, col, sc, "center")


def seg(b, t0, t1, v0, v1):
    return lerp(v0, v1, ease_in_out(clamp01((b - t0) / (t1 - t0))))


# ---------- el «estado» de los vasos de la nariz ----------
CLOSE0, PALE_AT = 6.0, 9.8
ZAS = 32.0
VAI = [(37.0, .55), (39.0, 1.6), (41.0, .55), (42.6, 1.6)]   # vaivén: cierra / abre / cierra / abre
DOOR = 44.4
HOME0, HOME1 = 44.6, 45.8


def openness(b):
    """1 = normal, <1 vasos cerrados (pálida), >1 vasos abiertos (roja)."""
    if b < CLOSE0:
        return 1.0
    if b < ZAS:
        return seg(b, CLOSE0, 11.5, 1.0, .3)
    o = lerp(.3, 1.6, ease_out_cubic(clamp01((b - ZAS) / .6)))
    for t, v in VAI:
        if b >= t:
            o = lerp(o, v, ease_in_out(clamp01((b - t) / .8)))
    if b >= 46.0:
        o = lerp(o, 2.15, ease_in_out(clamp01((b - 46.0) / 3.0)))
    return o


def coldness(b):
    if b >= ZAS:
        return max(0.0, .6 * (1 - (b - ZAS) / .5))
    return .6 * clamp01((b - 22) / 9.5)


def nose_col(b, k=1.0):
    o = openness(b)
    if o <= 1:
        col = mix(SKIN, PALE, (1 - o) / .7 * k)
        return mix(col, ICE, coldness(b) * k)
    f = (o - 1) / 1.15
    col = mix(SKIN, RED, min(1, f / .5) * k)
    if f > .5:
        col = mix(col, DEEP, (f - .5) / .5 * k)
    return col


# ---------- fondos ----------
_STREET = None
_HOME = None


def street():
    """Calle de noche nevando: edificios, farola, luces de Navidad y la farmacia (sin el cartel encendido)."""
    global _STREET
    if _STREET is not None:
        return _STREET
    img = np.zeros((H, W, 3), np.float32); c = gfx.Canvas(img)
    vgrad(c, 0, 250, (14, 14, 52), (86, 52, 132))
    for k in range(30):
        c.rect((k * 53) % 178 + 1, (k * 37) % 120 + 4, 1, 1, CREAM, .3 + .4 * (k % 2))
    c.disc(30, 40, 9, (255, 244, 214)); c.disc(27, 37, 3, (226, 210, 186), .7)       # luna
    # edificios del fondo
    for x0, w, top, col in ((0, 46, 96, (40, 32, 86)), (44, 40, 70, (52, 38, 100)), (82, 50, 84, (36, 30, 80)),
                            (130, 50, 60, (56, 40, 104))):
        c.rect(x0, top, w, 250 - top, col)
        c.rect(x0, top, w, 2, (200, 204, 246), .8)                                     # nieve en el tejado
        for yy in range(top + 8, 240, 14):
            for xx in range(x0 + 5, x0 + w - 6, 10):
                lit = ((xx * 7 + yy * 3) % 5) < 2
                c.rect(xx, yy, 5, 7, (255, 206, 120) if lit else (26, 22, 60))
                if lit:
                    c.rect(xx, yy + 5, 5, 2, (255, 150, 90), .6)
    # luces de Navidad cruzando la calle
    for row, (yy, amp) in enumerate(((112, 10), (150, 8))):
        for x in range(W):
            y = yy + amp * math.sin(math.pi * x / W)
            c.rect(x, y, 1, 1, (20, 30, 40))
            if x % 9 == 4:
                col = gfx.XMAS_COLS[(x // 9 + row) % 5]
                c.disc(x, y + 3, 4, col, .3); c.rect(x - 1, y + 1, 2, 3, col)
    # farola
    c.rect(14, 128, 3, 122, (30, 26, 50)); c.rect(10, 124, 11, 5, (30, 26, 50))
    c.disc(15, 132, 22, (255, 210, 120), .12); c.rect(11, 129, 9, 4, (255, 226, 150))
    # suelo nevado
    vgrad(c, 244, H, (196, 204, 240), (150, 156, 214))
    for k in range(20):
        c.rect((k * 41) % 178, 250 + (k * 23) % 60, 3, 1, CREAM, .6)
    _STREET = img
    return img


def home():
    """Salón cálido de casa: pared, ventana con la nieve de fuera, lámpara y árbol."""
    global _HOME
    if _HOME is not None:
        return _HOME
    img = np.zeros((H, W, 3), np.float32); c = gfx.Canvas(img)
    vgrad(c, 0, 244, (150, 70, 70), (226, 132, 92))
    for j in range(13):
        for i in range(8):
            c.sprite([".#.", "###", ".#."], i * 24 + (12 if j % 2 else 0), 6 + j * 18, {"#": (255, 200, 150)}, 1, .18)
    # ventana con la noche nevada
    c.rect(128, 40, 46, 70, DWOOD); c.rect(131, 43, 40, 64, (24, 24, 76))
    vgrad(c, 43, 107, (20, 20, 70), (70, 52, 130), 131, 171)
    for k in range(12):
        c.rect(132 + (k * 17) % 38, 46 + (k * 29) % 58, 1, 1, CREAM, .8)
    c.rect(150, 43, 2, 64, DWOOD); c.rect(131, 74, 40, 2, DWOOD)
    # lámpara
    c.disc(22, 70, 40, (255, 220, 150), .16)
    poly(c, [(10, 60), (34, 60), (40, 78), (4, 78)], (255, 214, 140)); c.rect(21, 78, 2, 40, DWOOD)
    # árbol de Navidad en la esquina
    for y in range(120, 236):
        hw = (y - 120) * .28 + 2
        c.rect(166 - hw, y, 2 * hw, 1, mix((24, 96, 74), (58, 154, 96), .5 + .5 * math.sin(y * .5)))
    for k in range(9):
        c.disc(166 + ((k * 13) % 20 - 10) * (.4 + k * .07), 140 + k * 11, 2, gfx.XMAS_COLS[k % 5])
    # suelo de madera
    vgrad(c, 236, H, (130, 78, 48), (80, 46, 34))
    for y in range(242, H, 12):
        c.rect(0, y, W, 1, (60, 34, 28), .6)
    _HOME = img
    return img


def pharmacy(c, b, a=1.0):
    """Cruz verde de farmacia con la temperatura (el termómetro de la calle)."""
    if a <= 0:
        return
    cx, cy = 160, 126
    glow = .35 + .15 * math.sin(b * 6)
    c.disc(cx, cy, 24, GREEN, .12 * a)
    for (x, y, w, h) in ((cx - 5, cy - 15, 10, 30), (cx - 15, cy - 5, 30, 10)):
        c.rect(x - 1, y - 1, w + 2, h + 2, (20, 60, 30), a)
        c.rect(x, y, w, h, mix(GREEN, LED, glow), a)
    c.rect(141, 146, 38, 20, (10, 16, 14), a); c.frame(141, 146, 38, 20, (60, 80, 70), 1, a)
    T = temp(b)
    flash = 1.0 if any(0 <= b - t < .25 for t, _ in TEMPS[1:]) else 0.0
    txt = f"{T}°"
    c.text(txt, 160, 149, mix(LED, CREAM, flash), 2, "center", a, shadow=False)


TEMPS = [(0.0, 8), (1.0, 6), (2.2, 4), (3.4, 2), (4.6, 0), (5.8, -1), (7.0, -2), (8.2, -3)]


def temp(b):
    T = TEMPS[0][1]
    for t, v in TEMPS:
        if b >= t:
            T = v
    return T


# ---------- la cara ----------
NX, NY = 90, 186          # nariz


def face(c, b, shake=0.0):
    ox = c.ox; c.ox = ox + shake
    nc = nose_col(b)
    ec = nose_col(b, .6)                   # orejas y mejillas, algo menos
    # cuello y abrigo
    ell(c, 90, 290, 78, 60, (70, 60, 120)); ell(c, 90, 292, 70, 52, (88, 76, 148))
    # orejas
    for s_ in (-1, 1):
        ell(c, 90 + s_ * 50, 182, 9, 13, SKIN_D); ell(c, 90 + s_ * 50, 182, 7, 11, ec)
    # cabeza
    ell(c, 90, 178, 52, 58, SKIN_D)
    ell(c, 89, 177, 50, 56, SKIN)
    ell(c, 104, 190, 30, 36, SKIN_D, .18)
    # mejillas
    o = openness(b)
    blush = .25 + .5 * clamp01((o - 1) / 1.1)
    if o < 1:
        blush = .25 * o
    for s_ in (-1, 1):
        ell(c, 90 + s_ * 28, 198, 11, 7, mix(ec, RED, .3), blush)
    # ojos (miran hacia el termómetro al principio, parpadean)
    look = 3 if b < 9 else (0 if b < 44 else -1)
    blink = any(0 <= b - t < .25 for t in (5.0, 13.0, 21.5, 35.0, 46.5, 53.0))
    for s_ in (-1, 1):
        ex, ey = 90 + s_ * 18, 166
        if blink:
            c.rect(ex - 7, ey, 14, 2, (60, 40, 50))
        else:
            ell(c, ex, ey, 8, 7, CREAM)
            c.disc(ex + look, ey + 1, 4, (50, 36, 60)); c.rect(ex + look - 2, ey - 2, 2, 2, CREAM)
        c.rect(ex - 7, ey - 13 - (2 if PALE_AT <= b < 13 or ZAS <= b < 34 else 0), 14, 3, (110, 66, 46))   # cejas
    # boca: «o» cuando echa vaho, sonrisa al final
    if b >= 52:
        c.ring(90, 204, 8, 2, (150, 60, 70), 1, 20, 160)
    elif any(0 <= b - t < .7 for t in PUFFS):
        ell(c, 90, 210, 5, 5, (120, 50, 64)); ell(c, 90, 211, 3, 3, (70, 30, 44))
    else:
        c.rect(84, 209, 12, 2, (150, 60, 70))
    # nariz
    ell(c, NX + 1, NY + 2, 12, 10, SKIN_D)
    ell(c, NX, NY, 12, 10, nc)
    if o > 1.3:
        c.disc(NX, NY, 16, RED, .12 * min(1, o - 1.3) * (.8 + .2 * math.sin(b * 6)))
    ell(c, NX - 4, NY - 4, 3, 2, CREAM, .55)
    c.rect(NX - 6, NY + 6, 3, 2, mix(nc, (60, 30, 40), .5)); c.rect(NX + 4, NY + 6, 3, 2, mix(nc, (60, 30, 40), .5))
    # escarcha en la punta cuando más frío
    for k, t in enumerate(FROST):
        if t <= b < ZAS:
            an = k * 2.1
            fx, fy = NX + 9 * math.cos(an), NY + 7 * math.sin(an)
            tw = .6 + .4 * math.sin(b * 8 + k)
            c.rect(fx - 1, fy, 3, 1, CREAM, tw); c.rect(fx, fy - 1, 1, 3, CREAM, tw)
    # gorro de lana con pompón
    poly(c, [(36, 150), (144, 150), (140, 118), (118, 98), (62, 98), (40, 118)], HAT)
    for k in range(5):
        c.rect(48 + k * 20, 104, 4, 44, mix(HAT, NAVY, .35), .6)
    c.rect(34, 140, 112, 16, HAT2)
    for x in range(34, 146, 6):
        c.rect(x, 140, 3, 16, (214, 206, 196), .6)
    c.disc(90, 92, 13, HAT2); c.disc(86, 88, 4, CREAM)
    # bufanda a rayas
    poly(c, [(40, 222), (140, 222), (146, 246), (34, 246)], SCARF)
    for x in range(36, 146, 12):
        c.rect(x, 223, 6, 23, SCARF2, .9)
    c.rect(112, 236, 16, 30, SCARF); c.rect(112, 248, 16, 5, SCARF2)
    c.ox = ox


PUFFS = [0.5, 2.5, 4.5, 6.5, 8.5, 10.5, 12.5, 15.0, 18.0, 21.0, 24.0, 27.0, 30.0, 34.0, 38.0, 42.0]
FROST = [26.0, 28.0, 30.0]


def breath(c, b):
    for t in PUFFS:
        u = b - t
        if 0 <= u < 2.4:
            a = .55 * (1 - u / 2.4)
            x = 96 + 26 * u; y = 214 - 12 * u
            for k in range(3):
                c.disc(x + k * 6 * u, y - k * 3, 4 + 5 * u + k * 2, CREAM, a * (.7 - k * .18))


# ---------- la lupa: vasos de sangre por dentro ----------
LX, LY, LR = 40, 92, 32


def _vessels():
    rng = np.random.default_rng(28)
    segs = []

    def grow(x, y, ang, ln, w, depth):
        if depth > 3:
            return
        x1, y1 = x + math.cos(ang) * ln, y + math.sin(ang) * ln
        segs.append((x, y, x1, y1, w))
        for s_ in (-1, 1):
            grow(x1, y1, ang + s_ * (.5 + .3 * rng.random()), ln * .7, w * .62, depth + 1)
    grow(-34, 22, -.55, 26, 4.0, 0)
    grow(34, 24, -2.5, 22, 3.4, 1)
    grow(-10, -36, 1.3, 20, 3.0, 1)
    return segs


VESSELS = _vessels()


def lens(c, b, a):
    if a <= 0:
        return
    o = openness(b)
    p = ease_out_back(a, 1.6) if a < 1 else 1.0
    r = LR * p
    # mango apuntando a la nariz
    c.line(LX + r * .72, LY + r * .72, LX + r * .72 + 12 * p, LY + r * .72 + 12 * p, gfx.SHADOW, .6, 6)
    c.line(LX + r * .7, LY + r * .7, LX + r * .7 + 12 * p, LY + r * .7 + 12 * p, PINK, 1, 5)
    c.disc(LX, LY, r + 4, gfx.SHADOW, .6)
    c.disc(LX, LY, r + 3, CREAM)
    ys, xs = np.mgrid[0:H, 0:W]
    inside = (xs - LX) ** 2 + (ys - LY) ** 2 <= r * r
    tissue = mix((250, 214, 196), (236, 226, 230), clamp01(1 - o)) if o < 1 else mix((250, 214, 196), (255, 170, 160), clamp01((o - 1) / 1.1))
    layer = np.zeros((H, W, 3), np.float32); layer[:] = tissue
    lc = gfx.Canvas(layer)
    # latido: los vasos brillan un poco con cada «pum»
    beat = max([math.exp(-(b - t) * 6) for t in HEARTS if b >= t] or [0])
    thick = max(.7, o)
    vcol = mix(BLOOD, (255, 90, 90), .3 * beat)
    for (x0, y0, x1, y1, w) in VESSELS:
        lc.line(LX + x0 * p, LY + y0 * p, LX + x1 * p, LY + y1 * p, vcol, 1, max(1, round(w * thick * p)))
    # glóbulos que corren: más y más rápido con los vasos abiertos
    n = int(3 + 6 * o)
    for k, (x0, y0, x1, y1, w) in enumerate(VESSELS):
        for j in range(max(1, n // 3)):
            f = (b * .5 * o + j / max(1, n // 3) + k * .13) % 1
            lc.disc(LX + lerp(x0, x1, f) * p, LY + lerp(y0, y1, f) * p, max(1, w * thick * .45), (255, 120, 120), .9)
    # escarcha azul en los bordes cuando hace más frío
    cold = coldness(b)
    if cold > 0:
        lc.ring(LX, LY, r - 6, 6, ICE, cold * .7, -180, 180)
    c.img[inside] = layer[inside]
    c.ring(LX, LY, r, 2, gfx.SHADOW, .5, -180, 180)
    c.rect(LX - r * .5, LY - r * .6, 3, 3, CREAM, .6)


HEARTS = [12.0 + 2 * k for k in range(10)] + [32.0, 33.0, 34.0, 35.5, 37.0, 38.5, 40.0, 41.5, 43.0]


# ---------- gancho ----------
def hook(c, b):
    c.rect(0, 14, W, 92, NIGHT, a=.8); c.rect(0, 106, W, 2, PINK, .9)
    c.text("¿SE", 90, 18, CREAM, 3, "center")
    c.text("PONDRÁ", 90, 46, CREAM, 3, "center")
    c.text("ROJA?", 90, 76, mix(RED, PINK, .4 + .3 * math.sin(b * 6)), 3, "center")


MINS = [(24.4, "2 MIN"), (26.2, "4 MIN"), (28.0, "6 MIN"), (29.8, "8 MIN")]


# ---------- composición ----------
def s_main(c, l, d, b, h_):
    oy = c.oy; c.oy = 0
    # fondo: calle → casa
    hm = clamp01((b - HOME0) / (HOME1 - HOME0))
    st = street()
    c.img[:] = st if hm <= 0 else (st * (1 - hm) + home() * hm)
    if hm < 1:
        pharmacy(c, b, 1 - hm)
        gfx.xmas_snow(c, b, 34, .8 * (1 - hm))
    if hm > 0 and b < HOME1 + .4:                                  # la puerta se abre: luz cálida
        c.rect(0, 0, W, H, (255, 210, 150), .5 * math.sin(math.pi * clamp01((b - DOOR) / 1.6)))
    shake = 0.0
    if ZAS <= b < ZAS + .6:
        shake = 3 * math.sin((b - ZAS) * 60) * (1 - (b - ZAS) / .6)
    face(c, b, shake)
    if hm < 1:
        breath(c, b)
    z = 1.0 + .05 * ease_in_out(clamp01(b / 12))
    if ZAS <= b < ZAS + 1.0:
        z += .06 * math.sin(math.pi * (b - ZAS))
    zoom(c, z, NX, NY, 0, 0)
    # lupa (en coordenadas de pantalla)
    la = clamp01((b - 13.4) / .6) * (1 - clamp01((b - 43.8) / .5))
    lens(c, b, la)
    if ZAS <= b < ZAS + .3:
        c.rect(0, 0, W, H, (255, 170, 160), .5 * (1 - (b - ZAS) / .3))
    gfx.xmas_garland(c, b)
    # una sola etiqueta a la vez
    if b < 4:
        hook(c, b)
    elif PALE_AT <= b < 13.2:
        label(c, "¡PÁLIDA!", 22, SKY2, 3, b - PALE_AT)
    elif 14.0 <= b < 23.6:
        label(c, "VASOS CERRADOS", 22, SKY2, 2, b - 14.0)
    elif 24.4 <= b < ZAS:
        cur = [m for m in MINS if b >= m[0]][-1]
        label(c, cur[1], 22, CREAM, 3, b - cur[0])
    elif ZAS <= b < 36.6:
        label(c, "¡SE ABREN!", 22, PINK, 3, b - ZAS)
    elif 37.0 <= b < 43.8:
        label(c, "ABRE Y CIERRA", 22, CREAM, 2, b - 37.0)
    elif 47.0 <= b < 51.8:
        label(c, "¡AÚN MÁS ROJA!", 26, PINK, 2, b - 47.0)
    elif b >= 52:
        t = b - 52
        a = clamp01(t * 4)
        c.rect(0, 14, W, 96, NIGHT, .85 * a); c.rect(0, 110, W, 2, PINK, a)
        p = (1 - ease_out_back(t * 3, 2)) * 6
        c.text("¡ES TU", 90, 18 + p, CREAM, 3, "center", a)
        c.text("SANGRE", 90, 46 + p, mix(RED, PINK, .3), 3, "center", a)
        c.text("AL RESCATE!", 90, 80 + p, YELLOW, 2, "center", a)
    c.oy = oy


# ---------- portada ----------
COVER_LINES = ["¿POR QUÉ", "SE PONE", "ROJA?"]
COVER_ACCENT = 2


def cover_art(c):
    c.img[:] = street()
    pharmacy(c, 8.5)
    gfx.xmas_snow(c, 3.0, 34, .8)
    face(c, 36.0)
    breath(c, 34.6)
    zoom(c, 1.3, NX, NY, 0, 52)


SCENES = [
    (0, 58, None, s_main, False),
    (58, 64, None, s_outro, False),
]

SUBS = [
    (0.3, "BAJA LA TEMPERATURA...", .5), (2.4, "¿Y TU NARIZ?", .5),
    (4.4, "¿ROJA? AÚN NO...", .5), (6.8, "PRIMERO SE PONE...", .5), (PALE_AT, "¡PÁLIDA!", .4),
    (12.4, "EL FRÍO CIERRA", .5), (14.0, "SUS VASOS DE SANGRE", .5), (16.6, "PARA NO PERDER CALOR", .5),
    (19.4, "LLEGA MENOS SANGRE", .5), (21.8, "Y SE ENFRÍA MÁS...", .5),
    (24.4, "PASAN LOS MINUTOS...", .5), (27.0, "¿SE CONGELARÁ?", .5), (29.8, "ESPERA...", .5),
    (ZAS, "¡ZAS! SE ABREN", .4), (33.8, "LLEGA SANGRE CALIENTE", .5), (36.0, "PARA PROTEGERLA", .5),
    (38.6, "SE CIERRAN Y SE ABREN", .5), (41.4, "UNA Y OTRA VEZ", .5),
    (DOOR, "Y AL ENTRAR EN CASA...", .5), (47.0, "CON EL CALOR", .5), (48.8, "SE ABREN DEL TODO", .5),
    (52.2, "LO ROJO NO ES EL FRÍO", .5), (54.8, "¡ES TU SANGRE AL RESCATE!", .4),
]

SFX = (
    [(0, "whoosh")]
    # el termómetro de la farmacia baja: cada grado, un pitido más grave
    + [(t, f"note:{nt(10 - k)}") for k, (t, _) in enumerate(TEMPS[1:])]
    + [(t, "blip") for t, _ in TEMPS[1:]]
    + [(t, "puff") for t in PUFFS]
    + [(CLOSE0, "power_down"), (PALE_AT, "ding"), (PALE_AT + .05, f"pluck:{nt(9)}")]
    # latidos lentos con los vasos cerrados
    + [(t, "heart") for t in HEARTS]
    + [(13.4, "whoosh"), (13.9, "sweep_fast")]
    # pasan los minutos: tic y una nota más aguda cada vez (tensión)
    + [(t, "tick") for t, _ in MINS] + [(t, f"pluck:{nt(2 + 2 * k)}") for k, (t, _) in enumerate(MINS)]
    + [(t, "ping") for t in FROST]
    # ¡zas! se abren los vasos
    + [(ZAS, "rush"), (ZAS, "sweep_up"), (ZAS + .1, "power_up"), (ZAS + .2, f"note:{nt(7)}"),
       (ZAS + .45, f"note:{nt(9)}"), (ZAS + .7, f"note:{nt(11)}")]
    # vaivén: al cerrarse suena grave, al abrirse agudo
    + [(t, f"note:{nt(2 if v < 1 else 9)}") for t, v in VAI] + [(t, "slide") for t, _ in VAI]
    + [(43.8, "whoosh"), (DOOR, "door"), (HOME0 + .2, f"note:{nt(4)}"), (HOME0 + .5, f"note:{nt(7)}")]
    + [(46.0, "sweep_up"), (47.0, "ding")]
    + [(52.0, "whoosh"), (52.2, f"note:{nt(7)}"), (52.6, f"note:{nt(9)}"), (53.0, f"note:{nt(11)}"),
       (53.4, f"note:{nt(14)}"), (53.4, "ding")]
    + outro_sfx(58)
)
