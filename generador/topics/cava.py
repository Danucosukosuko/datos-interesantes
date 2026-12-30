"""Tema: ¿Por qué las burbujas del cava suben en fila? (cocina; serie navideña, Nochevieja; formato de 30 s)

Datos verificados (30-dic-2026):
- Las burbujas nacen en fibras de celulosa (pelusas del trapo de secar o que caen del aire) pegadas a la pared
  de la copa; cada fibra (~100 micrómetros, una décima de milímetro) atrapa una bolsa de gas al servir
  (Liger-Belair et al., American Scientist, 2009: «deposited from the air or left over after wiping the glass
  with a towel»; Scientific American: «hollow cellulose fibers»). Las irregularidades normales del cristal no
  sirven de semilla salvo microrrayas hechas a propósito (American Scientist).
- La burbuja crece dentro de la fibra con el CO2 disuelto, se suelta y deja una bolsa más pequeña que repite el
  ciclo: de ahí el tren de burbujas (Physics Today, 2018: «leaving behind a smaller cavity to repeat the cycle»).
- Una fibra suelta de media unas 30 burbujas por segundo (American Scientist: «an average of 30 bubbles per
  second»; Scientific American: «up to about 30»). → el vídeo dice «hasta 30 por segundo».
- Las burbujas crecen al subir (de unas decenas de micrómetros a menos de 1 mm) porque siguen absorbiendo gas
  (American Scientist; Scientific American).
- Algunos fabricantes graban con láser puntos en el fondo de la copa para que salgan burbujas («Glassmakers use a
  laser to engrave artificial nucleation sites at the bottom of the glass», American Scientist).
Sin voz (no hay clave de ElevenLabs en esta ejecución): SUBS a mano.
"""
import math
import numpy as np
from PIL import Image, ImageDraw
from engine import gfx, audio
from engine.gfx import (W, H, CREAM, YELLOW, PINK, NIGHT, NAVY, PURPLE, LILAC, BLUE, TEAL, GREEN, DGREEN,
                        SKY2, WOOD, DWOOD, mix, clamp01, ease_in_out, ease_out_back, ease_out_cubic, lerp, vgrad)
from engine.outro import s_outro, outro_sfx

TITLE = "¿Por qué las burbujas del cava suben en fila?"
BEATS = 64
XMAS = True
MUSIC_SEED = 20261230
MUSIC_KEY = 55
BOARD_SEED = 1230

SCALE = [0, 2, 3, 5, 7, 8, 10, 12, 14, 15, 17, 19, 20, 22, 24]


def nt(k):
    return MUSIC_KEY + 12 + SCALE[max(0, min(k, len(SCALE) - 1))]


GOLD = (250, 214, 110)
GOLD_D = (214, 160, 56)
GLASS = (206, 226, 246)
FIBRE = (236, 214, 176)
FIBRE_D = (170, 140, 104)
GAS = (236, 246, 255)
GRAPE = (150, 206, 92)
GRAPE_D = (90, 150, 60)
BOTTLE = (24, 76, 52)


# ---------- sonidos propios ----------
def plop():
    """La burbuja se suelta de la pelusa: «plop» que sube."""
    n = int(.18 * audio.SR); t = np.arange(n) / audio.SR
    f = 380 + 1500 * (t / t[-1]) ** .7
    x = np.sin(2 * np.pi * np.cumsum(f / audio.SR)) * np.exp(-t * 24)
    return (x * .9).astype(np.float32)


def fizz():
    """Chisporroteo suave del cava (2 s)."""
    n = int(2.0 * audio.SR); rng = np.random.default_rng(30)
    x = np.zeros(n, np.float32)
    for _ in range(140):
        p = int(rng.integers(0, n - 300))
        k = np.arange(300)
        x[p:p + 300] += (rng.normal(0, 1, 300) * np.exp(-k / 40)).astype(np.float32) * rng.uniform(.2, 1)
    t = np.arange(n) / audio.SR
    return (x * .35 * np.sin(np.pi * t / t[-1]) ** .3).astype(np.float32)


def _bell(f0, dur, dec):
    n = int(dur * audio.SR); t = np.arange(n) / audio.SR
    parts = [(1, 1), (2.0, .5), (2.4, .35), (3.0, .25), (4.2, .15), (.5, .4)]
    x = sum(a * np.sin(2 * np.pi * f0 * r * t) * np.exp(-t * dec * (1 + r * .4)) for r, a in parts)
    return x * np.minimum(1, t / .004)


def cuarto():
    """Cuarto del reloj de la Puerta del Sol: «din-don»."""
    a = _bell(audio.mtof(MUSIC_KEY + 19), .9, 3.0)
    b = _bell(audio.mtof(MUSIC_KEY + 12), .9, 3.0)
    n = int(1.2 * audio.SR); out = np.zeros(n)
    out[:len(a)] += a; s = int(.28 * audio.SR); out[s:s + len(b)] += b
    return (out * .35).astype(np.float32)


def campanada():
    """Campanada grave y larga."""
    return (_bell(audio.mtof(MUSIC_KEY - 5), 1.6, 1.4) * .45).astype(np.float32)


def laser():
    """Láser que graba el fondo de la copa: «tsiu» agudo."""
    n = int(.3 * audio.SR); t = np.arange(n) / audio.SR
    f = 3200 * np.exp(-t * 6) + 900
    x = np.sign(np.sin(2 * np.pi * np.cumsum(f / audio.SR))) * np.exp(-t * 9)
    return (x * .25).astype(np.float32)


def cork():
    """Descorche: «pop» seco."""
    n = int(.25 * audio.SR); t = np.arange(n) / audio.SR
    x = np.sin(2 * np.pi * np.cumsum((600 * np.exp(-t * 40) + 180) / audio.SR)) * np.exp(-t * 30)
    x += np.random.default_rng(2).normal(0, 1, n) * np.exp(-t * 120) * .6
    return (x * .8).astype(np.float32)


audio.CUSTOM["plop"] = (plop, .55)
audio.CUSTOM["fizz"] = (fizz, .3)
audio.CUSTOM["cuarto"] = (cuarto, .8)
audio.CUSTOM["campanada"] = (campanada, .95)
audio.CUSTOM["laser"] = (laser, .3)
audio.CUSTOM["cork"] = (cork, .7)

# la música baja en el mundo microscópico (se oyen los «plop») y con los cuartos y campanadas
MUSIC_DUCK = [(17.0, 33.0, .4), (44.0, 58.0, .45)]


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


# ---------- la copa ----------
GT, GB, LS = 74, 206, 92          # borde, fondo del cáliz y superficie del cava
CX = 90


def hw(y):
    """Media anchura interior de la copa a la altura y."""
    f = clamp01((GB - y) / (GB - GT))
    return 8 + 19 * f ** .75


SITES = [  # (x, y, periodo en beats, deriva) — cada pelusa, un tren de burbujas
    (CX - hw(176) + 2, 176, .22, .6),
    (CX + hw(146) - 2, 146, .30, -.5),
    (CX + 2, GB - 4, .26, 0),
]
LASER_T = 54.0      # en el desenlace aparece el anillo grabado con láser en el fondo
LASER = [(CX + 5 * math.cos(k * 2 * math.pi / 8), GB - 6 + 1.5 * math.sin(k * 2 * math.pi / 8), .18, 0)
         for k in range(8)]


_ROOM = None


def room():
    """Salón en Nochevieja: pared morada, ventana con la ciudad, reloj, mesa con mantel, uvas y botella."""
    global _ROOM
    if _ROOM is not None:
        return _ROOM
    img = np.zeros((H, W, 3), np.float32); c = gfx.Canvas(img)
    vgrad(c, 0, 240, (40, 24, 80), (120, 60, 120))
    for j in range(14):                           # papel pintado con estrellitas
        for i in range(8):
            c.sprite([".#.", "#.#", ".#."], i * 24 + (12 if j % 2 else 0), 20 + j * 16, {"#": (200, 150, 230)}, 1, .14)
    # ventana con la ciudad de noche
    c.rect(118, 28, 56, 84, DWOOD); c.rect(121, 31, 50, 78, (18, 18, 60))
    vgrad(c, 31, 109, (14, 14, 54), (80, 50, 130), 121, 171)
    for k in range(14):
        c.rect(122 + (k * 17) % 48, 33 + (k * 23) % 40, 1, 1, CREAM, .5 + .4 * (k % 2))
    c.disc(160, 44, 5, (255, 244, 214))
    for x0, w_, top in ((121, 12, 84), (133, 10, 74), (143, 14, 88), (157, 14, 78)):
        c.rect(x0, top, w_, 109 - top, (30, 26, 70))
        for yy in range(top + 4, 106, 6):
            for xx in range(x0 + 2, x0 + w_ - 2, 4):
                if (xx * 3 + yy * 5) % 7 < 3:
                    c.rect(xx, yy, 2, 2, (255, 206, 120))
    c.rect(145, 31, 2, 78, DWOOD); c.rect(121, 68, 50, 2, DWOOD)
    # lámpara cálida
    c.disc(36, 150, 60, (255, 200, 140), .08)
    # mesa con mantel
    vgrad(c, 236, H, (236, 226, 236), (186, 170, 210))
    c.rect(0, 236, W, 2, (255, 244, 236))
    for x in range(0, W, 16):
        c.rect(x, 246, 8, 1, (210, 196, 226), .6)
    # botella de cava a la derecha
    poly(c, [(144, 236), (170, 236), (170, 168), (163, 150), (161, 124), (153, 124), (151, 150), (144, 168)], BOTTLE)
    c.rect(150, 116, 14, 14, (226, 184, 70)); c.rect(150, 116, 14, 2, (255, 226, 130))       # cápsula dorada
    c.rect(146, 186, 22, 26, CREAM); c.rect(146, 186, 22, 2, (226, 184, 70)); c.rect(146, 210, 22, 2, (226, 184, 70))
    c.text("CAVA", 157, 194, (150, 40, 60), 1, "center", shadow=False)
    c.rect(147, 170, 2, 60, (120, 200, 160), .35)
    # plato con las doce uvas a la izquierda
    ell(c, 30, 238, 26, 6, (250, 246, 240)); ell(c, 30, 238, 20, 4, (226, 220, 232))
    for k in range(12):
        gx = 14 + (k % 6) * 6.4 + (3 if k >= 6 else 0); gy = 233 - (k // 6) * 5
        c.disc(gx, gy, 3, GRAPE_D); c.disc(gx - .5, gy - .5, 2.4, GRAPE); c.rect(gx - 1, gy - 2, 1, 1, CREAM, .8)
    _ROOM = img
    return img


def clock(c, b):
    """Reloj de pared: las agujas se acercan a las doce; destella con cada cuarto y campanada."""
    x, y, r = 32, 70, 19
    flash = max([math.exp(-(b - t) * 4) for t in BELLS if b >= t] or [0])
    c.disc(x, y, r + 6, YELLOW, .15 * flash)
    c.disc(x, y, r + 2, DWOOD); c.disc(x, y, r, mix(CREAM, YELLOW, .4 * flash))
    for k in range(12):
        a = k * math.pi / 6
        c.rect(x + (r - 3) * math.sin(a), y - (r - 3) * math.cos(a), 1, 1, NIGHT)
    m = -6 + 6 * clamp01((b - 4) / 48)                         # grados: a las 12 en el beat 52
    am = math.radians(m)
    c.line(x, y, x + (r - 4) * math.sin(am), y - (r - 4) * math.cos(am), NIGHT, 1, 1)
    ah = math.radians(m / 12)
    c.line(x, y, x + (r - 9) * math.sin(ah), y - (r - 9) * math.cos(ah), NIGHT, 1, 2)
    c.disc(x, y, 1.5, PINK)


def glass(c, b, sites):
    """Copa de cava con su líquido dorado y los trenes de burbujas."""
    ys = range(GT, GB + 1)
    # líquido
    for y in range(LS, GB + 1):
        w_ = hw(y)
        c.rect(CX - w_, y, 2 * w_, 1, mix(GOLD, GOLD_D, (y - LS) / (GB - LS)), .85)
    # aire en la parte de arriba (cristal casi transparente)
    for y in range(GT, LS):
        w_ = hw(y)
        c.rect(CX - w_, y, 2 * w_, 1, GLASS, .1)
    # espuma fina en la superficie
    w_ = hw(LS)
    c.rect(CX - w_, LS - 1, 2 * w_, 2, CREAM, .8)
    for k in range(9):
        c.disc(CX - w_ + 3 + k * (2 * w_ - 6) / 8, LS - 1, 1.6, CREAM, .7)
    # burbujas
    for (sx, sy, per, drift) in sites:
        bubbles(c, b, sx, sy, per, drift)
    # fondo redondeado del cáliz
    ell(c, CX, GB, 8, 4, GOLD_D, .85)
    # paredes del cristal
    for y in ys:
        w_ = hw(y)
        c.rect(CX - w_ - 2, y, 2, 1, GLASS, .75); c.rect(CX + w_, y, 2, 1, GLASS, .75)
    c.rect(CX - hw(GT) - 2, GT - 1, 2 * hw(GT) + 4, 1, (255, 255, 255), .7)
    for y in range(GT + 6, GB - 20):                                 # brillo vertical
        c.rect(CX - hw(y) + 3, y, 1, 1, CREAM, .45)
    # tallo y pie
    ell(c, CX, GB + 4, 9, 5, GLASS, .7)
    c.rect(CX - 1.5, GB + 6, 3, 26, GLASS, .8); c.rect(CX - .5, GB + 6, 1, 26, CREAM, .6)
    ell(c, CX, 236, 20, 4, GLASS, .75); ell(c, CX, 235, 16, 2, CREAM, .5)


def bubbles(c, b, sx, sy, per, drift, bright=1.0, t0=-99.0):
    n0 = math.floor((b - 3.2) / per); n1 = math.floor(b / per)
    for n in range(n0, n1 + 1):
        te = n * per
        if te < t0:
            continue
        u = b - te
        if u < 0:
            continue
        y = sy - (16 * u + 7 * u * u)
        if y <= LS + 1:
            continue
        r = min(3.2, .9 + .7 * u)
        x = sx + drift * u * 2.5 + .6 * math.sin(u * 5 + n)
        if r < 1.5:
            c.rect(x - .5, y - .5, 2, 2, CREAM, .9 * bright)
        else:
            c.disc(x, y, r + .8, GOLD_D, .5 * bright)
            c.disc(x, y, r, (255, 250, 230), .75 * bright)
            c.rect(x - r * .4, y - r * .5, 1, 1, (255, 255, 255), bright)


# ---------- el mundo microscópico: la pelusa ----------
LX, LY, LR = 90, 140, 66
F0 = (-54, 44)        # base de la fibra (pegada al cristal), relativa al centro de la lupa
FM = (14, -6)         # boca de la fibra
DET = [20.5, 24.5, 28.5, 31.6, 33.6, 35.2, 36.4, 37.3, 38.0, 38.6, 39.1, 39.5, 39.9, 40.3]


def cycle(b):
    """Fase (0..1) del ciclo de la burbuja que se forma en la fibra."""
    prev = 17.0
    for t in DET:
        if b < t:
            return clamp01((b - prev) / (t - prev)), prev, t
        prev = t
    return clamp01((b - prev) / .4), prev, prev + .4


def micro(lc, b, p):
    """Dibuja dentro de la lupa: pared de cristal, la pelusa hueca y el gas que se infla y se suelta."""
    lc.img[:] = GOLD
    vgrad(lc, int(LY - LR), int(LY + LR), (252, 222, 128), (226, 176, 70))
    # puntitos de CO2 disuelto que se mueven hacia la fibra
    for k in range(40):
        a = k * 2.4 + b * .3
        rr = 20 + (k * 13) % 46
        x = LX + FM[0] * .5 + rr * math.cos(a); y = LY + rr * math.sin(a) * .9
        lc.rect(x, y, 1, 1, (255, 244, 200), .5)
    # pared de la copa (izquierda)
    lc.rect(LX - LR, LY - LR, 22, 2 * LR, GLASS, .85)
    lc.rect(LX - LR + 21, LY - LR, 2, 2 * LR, (255, 255, 255), .7)
    # la fibra: tubo hueco pegado al cristal
    bx, by = LX + F0[0] * p, LY + F0[1] * p
    mx, my = LX + FM[0] * p, LY + FM[1] * p
    lc.line(bx, by, mx, my, FIBRE_D, 1, max(1, round(15 * p)))
    lc.line(bx, by, mx, my, FIBRE, 1, max(1, round(13 * p)))
    lc.line(bx, by, mx, my, mix(GOLD, FIBRE_D, .35), 1, max(1, round(6 * p)))     # hueco interior
    for k in range(6):                                                           # fibrillas
        f = (k + .5) / 6
        x, y = lerp(bx, mx, f), lerp(by, my, f)
        lc.line(x, y - 7 * p, x + 4 * p, y - 10 * p, FIBRE_D, .7, 1)
    if p < .9:
        return
    ph, prev, nxt = cycle(b)
    fast = (nxt - prev) < 1.2
    # bolsa de gas dentro del tubo: crece hacia la boca
    L = lerp(.2, 1.0, clamp01(ph / .45))
    gx0 = lerp(bx, mx, 1 - L * .6); gy0 = lerp(by, my, 1 - L * .6)
    lc.line(gx0, gy0, mx, my, (150, 180, 220), 1, 9)
    lc.line(gx0, gy0, mx, my, GAS, 1, 7)
    lc.disc(gx0, gy0, 3.5, GAS)
    # la burbuja asoma por la boca
    if ph > .45:
        r = 15 * ease_out_cubic((ph - .45) / .55) ** .8
        dx, dy = mx - bx, my - by; dl = math.hypot(dx, dy)
        cx, cy = mx + dx / dl * r * .8, my + dy / dl * r * .8 - r * .3
        lc.disc(cx, cy, r, GAS, .9); lc.ring(cx, cy, r, 1, (180, 200, 230), .8, -180, 180)
        lc.rect(cx - r * .4, cy - r * .5, 2, 2, (255, 255, 255))
    # burbujas ya sueltas que suben y crecen
    for t in DET:
        u = b - t
        if 0 <= u < 4:
            r = 15 + 2.5 * u
            x = mx + 12 + 3 * math.sin(u * 3) + u * 2
            y = my - 14 - (16 if fast else 9) * u - 5 * u * u
            lc.disc(x, y, r, GAS, .85); lc.ring(x, y, r, 1, (180, 200, 230), .8, -180, 180)
            lc.rect(x - r * .4, y - r * .5, 2, 2, (255, 255, 255))
            if u < .25:
                lc.ring(mx, my, 6 + 30 * u, 1, CREAM, 1 - u * 4, -180, 180)


def lens(c, b, a):
    if a <= 0:
        return
    p = ease_out_back(a, 1.4) if a < 1 else 1.0
    r = LR * p
    # línea a la pelusa A de la copa
    sx, sy = SITES[0][0], SITES[0][1]
    c.disc(LX, LY, r + 4, gfx.SHADOW, .6)
    c.disc(LX, LY, r + 3, CREAM)
    layer = np.zeros((H, W, 3), np.float32)
    micro(gfx.Canvas(layer), b, p)
    ys, xs = np.mgrid[0:H, 0:W]
    inside = (xs - LX) ** 2 + (ys - LY) ** 2 <= r * r
    c.img[inside] = layer[inside]
    c.ring(LX, LY, r, 2, gfx.SHADOW, .5, -180, 180)
    c.line(LX + r * .72, LY + r * .72, LX + r * .72 + 16 * p, LY + r * .72 + 16 * p, PINK, 1, 6)
    c.rect(LX - r * .55, LY - r * .6, 3, 3, CREAM, .6)


# ---------- gancho ----------
def hook(c, b):
    c.rect(0, 14, W, 92, NIGHT, a=.8); c.rect(0, 106, W, 2, PINK, .9)
    c.text("¿DE", 90, 18, CREAM, 3, "center")
    c.text("DÓNDE", 90, 46, CREAM, 3, "center")
    c.text("SALEN?", 90, 76, mix(YELLOW, GOLD, .4 + .3 * math.sin(b * 6)), 3, "center")


HL = [4.5 + .5 * k for k in range(15)]          # destellos en las pelusas (cada uno, una nota)
BELLS = [44.0, 46.0, 48.0, 50.0, 52.0, 54.5, 57.0]


# ---------- composición ----------
def s_main(c, l, d, b, h_):
    oy = c.oy; c.oy = 0
    c.img[:] = room()
    clock(c, b)
    gfx.xmas_snow(c, b, 10, .25)
    sites = list(SITES)
    if b >= LASER_T:
        sites += LASER
    glass(c, b, sites)
    # destellos en el punto de nacimiento de cada fila
    for k, t in enumerate(HL):
        u = b - t
        if 0 <= u < .6:
            sx, sy = SITES[k % 3][0], SITES[k % 3][1]
            c.ring(sx, sy, 2 + 8 * u, 1, YELLOW, 1 - u / .6, -180, 180)
    if 12.0 <= b < 16.0:                                          # ¿qué hay ahí? anillo en la pelusa A
        sx, sy = SITES[0][0], SITES[0][1]
        c.ring(sx, sy, 5 + math.sin(b * 8), 1, PINK, 1, -180, 180)
    if b >= LASER_T:                                             # anillo de láser en el fondo
        u = b - LASER_T
        for (x, y, _, _) in LASER:
            c.rect(x, y, 1, 1, (255, 120, 160), clamp01(u * 3))
        if u < 1.0:
            c.line(CX + 30, GB - 60, CX + 5 * math.cos(u * 12), GB - 6, (255, 80, 140), 1 - u, 1)
    if b >= 52.0:                                                # las tres filas, señaladas
        for (sx, sy, _, _) in SITES:
            c.ring(sx, sy, 3.5, 1, PINK, .6 + .4 * math.sin(b * 6), -180, 180)
    # cámara: se acerca a la copa, vuelve al plano general al final
    if b < 14:
        z = 1.0 + .3 * ease_in_out(clamp01((b - 4) / 10))
    elif b < 41:
        z = 1.3
    else:
        z = lerp(1.3, 1.08, ease_in_out(clamp01((b - 41) / 3)))
    zoom(c, z, CX, 160, 0, 0)
    # lupa sobre la pelusa
    la = clamp01((b - 15.0) / .8) * (1 - clamp01((b - 40.6) / .6))
    lens(c, b, la)
    gfx.xmas_garland(c, b)
    # una sola etiqueta a la vez
    if b < 4:
        hook(c, b)
    elif 5.0 <= b < 11.6:
        label(c, "SIEMPRE EN FILA", 22, YELLOW, 2, b - 5.0)
    elif 12.0 <= b < 15.0:
        label(c, "¿QUÉ HAY AHÍ?", 22, PINK, 2, b - 12.0)
    elif 16.4 <= b < 22.6:
        label(c, "¡UNA PELUSA!", 20, YELLOW, 2, b - 16.4)
    elif 23.0 <= b < 28.0:
        label(c, "0,1 MM", 20, CREAM, 3, b - 23.0)
    elif 28.4 <= b < 33.4:
        label(c, "GAS ATRAPADO", 20, SKY2, 2, b - 28.4)
    elif 35.6 <= b < 40.6:
        label(c, "¡30 POR SEGUNDO!", 20, PINK, 2, b - 35.6)
    elif 41.4 <= b < 43.8:
        label(c, "CRECEN AL SUBIR", 22, YELLOW, 2, b - 41.4)
    elif 44.0 <= b < 51.8:
        label(c, "23:59", 22, CREAM, 3, b - 44.0)
    elif b >= 52:
        t = b - 52
        a = clamp01(t * 4)
        c.rect(0, 14, W, 96, NIGHT, .85 * a); c.rect(0, 110, W, 2, PINK, a)
        p = (1 - ease_out_back(t * 3, 2)) * 6
        c.text("¡CADA", 90, 18 + p, CREAM, 3, "center", a)
        c.text("FILA ES", 90, 46 + p, CREAM, 3, "center", a)
        c.text("UNA PELUSA!", 90, 80 + p, YELLOW, 2, "center", a)
    c.oy = oy


# ---------- portada ----------
COVER_LINES = ["¿POR QUÉ", "SUBEN EN", "FILA?"]
COVER_ACCENT = 2


def cover_art(c):
    c.img[:] = room()
    clock(c, 40)
    glass(c, 9.0, SITES)
    for (sx, sy, _, _) in SITES:
        c.ring(sx, sy, 3.5, 1, YELLOW, .9, -180, 180)
    zoom(c, 1.14, CX, 150, -4, 30)


SCENES = [
    (0, 58, None, s_main, False),
    (58, 64, None, s_outro, False),
]

SUBS = [
    (0.3, "¿DE DÓNDE SALEN", .5), (2.2, "LAS BURBUJAS DEL CAVA?", .5),
    (4.4, "SIEMPRE SUBEN EN FILA", .5), (7.0, "DESDE EL MISMO PUNTO", .5),
    (9.6, "¿POR QUÉ AHÍ", .5), (11.4, "Y NO EN OTRO SITIO?", .5),
    (13.6, "VAMOS A ACERCARNOS...", .5),
    (16.4, "¡ES UNA PELUSA!", .4), (18.6, "DEL TRAPO O DEL AIRE", .5),
    (21.2, "PEGADA AL CRISTAL", .5), (23.6, "Y HUECA POR DENTRO", .5),
    (26.0, "EL GAS DEL CAVA ENTRA", .5), (28.4, "LA BURBUJA CRECE...", .5),
    (31.2, "¡PLOP! SE SUELTA", .4), (33.4, "Y VUELVE A EMPEZAR", .5),
    (35.6, "¡HASTA 30 POR SEGUNDO!", .4), (38.4, "POR ESO VAN EN FILA", .5),
    (41.2, "Y CRECEN AL SUBIR", .5),
    (44.0, "CADA FILA DE BURBUJAS", .5), (46.4, "SALE DE UNA PELUSA", .5),
    (49.0, "MÍRALO EN NOCHEVIEJA", .5),
    (52.2, "ALGUNAS COPAS LLEVAN", .5), (54.4, "MARCAS HECHAS CON LÁSER", .5),
    (56.2, "¡PARA QUE BURBUJEEN!", .4),
]

SFX = (
    [(0, "whoosh"), (0, "cork")]
    + [(t, "fizz") for t in range(0, 17, 4)] + [(t, "fizz") for t in (41, 45, 49, 53)]
    # cada destello en una pelusa, una nota (subiendo y bajando por la escala)
    + [(t, f"pluck:{nt([0, 2, 4, 7, 4, 2][k % 6] + (k // 6) * 2)}") for k, t in enumerate(HL)]
    + [(12.0, "tick"), (13.0, "tick"), (14.0, "tick"), (12.0, f"note:{nt(4)}"), (13.0, f"note:{nt(5)}"),
       (14.0, f"note:{nt(6)}")]
    + [(15.0, "whoosh"), (15.2, "sweep_up"), (16.4, "ding"), (16.45, f"note:{nt(7)}")]
    # cada burbuja que se suelta de la pelusa: «plop» + una nota más aguda
    + [(t, "plop") for t in DET]
    + [(t, f"note:{nt(min(14, 2 + k))}") for k, t in enumerate(DET[:5])]
    + [(t, f"pluck:{nt(min(14, 2 + k))}") for k, t in enumerate(DET[5:], start=5)]
    + [(23.0, "blip"), (28.4, "slide"), (35.6, "ding")]
    + [(40.6, "whoosh"), (41.4, "sweep_up")]
    # Nochevieja: cuartos y campanadas
    + [(t, "cuarto") for t in BELLS[:4]] + [(t, "campanada") for t in BELLS[4:]]
    + [(52.0, "ding"), (52.1, f"note:{nt(7)}"), (52.5, f"note:{nt(9)}"), (52.9, f"note:{nt(11)}"),
       (53.3, f"note:{nt(14)}")]
    + [(LASER_T, "laser"), (LASER_T + .3, "laser")]
    + outro_sfx(58)
)
