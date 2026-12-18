"""Tema: ¿Por qué cruje la nieve al pisarla? (sonido; serie navideña; formato de 30 s)

Datos verificados (18-dic-2026):
- Cerca de 0 ºC los cristales están recubiertos de algo parecido a un líquido, «they slide easily [...] you
  won't hear anything at all» (W. Craig Carter, MIT, en Live Science). NSIDC (vía WTTW): cerca del punto de
  fusión la nieve «produces little to no noise».
- Por debajo de unos -10 ºC la presión de la bota ya no derrite la nieve y los cristales se aplastan con
  ruido (Univ. de Wisconsin, WxWise; Montana State Univ., Acoustic Atlas).
- Con las horas, los granos se sueldan por puntos diminutos (sinterización); al pisar, esas uniones se rompen
  en cadena, de arriba abajo (Carter, Scientific American y Live Science).
- OJO: no está cerrado. Scientific American lo llama «little studied and less understood»; otras fuentes
  (NSIDC) hablan de granos que rozan entre sí. Por eso el vídeo dice «es una teoría».
- «The colder the snow, the louder the crunch» (NSIDC, vía WTTW).
Sin voz (no hay clave de ElevenLabs en esta ejecución): SUBS a mano.
"""
import math
import numpy as np
from PIL import Image, ImageDraw
from engine import gfx, audio
from engine.gfx import (W, H, CREAM, YELLOW, PINK, NIGHT, NAVY, PURPLE, LILAC, BLUE, TEAL, GREEN, DGREEN,
                        SKY2, WOOD, DWOOD, mix, clamp01, ease_in_out, ease_out_back, ease_out_cubic, lerp, vgrad)
from engine.outro import s_outro, outro_sfx

TITLE = "¿Por qué cruje la nieve al pisarla?"
BEATS = 64
XMAS = True
MUSIC_SEED = 20261218
MUSIC_KEY = 60
BOARD_SEED = 1218

SCALE = [0, 2, 3, 5, 7, 8, 10, 12, 14, 15, 17, 19, 20, 22, 24]


def nt(k):
    return MUSIC_KEY + 12 + SCALE[min(k, len(SCALE) - 1)]


SNOW = (226, 230, 250)
SNOW_D = (160, 164, 220)
SNOW_DD = (112, 108, 182)
ICE = (150, 206, 246)
ICE_L = (222, 242, 255)
ICE_D = (72, 116, 200)
BOOT = (206, 112, 52)
BOOT_D = (150, 72, 38)
BOOT_L = (242, 160, 88)
SOLE = (52, 36, 56)
JEANS = (62, 92, 176)
JEANS_D = (42, 62, 134)
COAT = (226, 58, 78)
COAT_D = (168, 34, 64)
SKIN = (248, 200, 166)
SURF = 222          # superficie de la nieve en el primer plano
BXC = 98            # centro de la bota


# ---------- sonidos propios ----------
def crunch(n_grains, dur, bright, body, seed):
    """Crujido: muchos chasquidos cortos de ruido filtrado repartidos en el tiempo (hielo que se parte)."""
    def make():
        rng = np.random.default_rng(seed)
        N = int((dur + .12) * audio.SR)
        out = np.zeros(N)
        for _ in range(n_grains):
            t0 = dur * rng.beta(1.3, 2.2)
            m = int(rng.uniform(.004, .016) * audio.SR)
            f = rng.uniform(.35, 1.0) * bright
            t = np.arange(m) / audio.SR
            g = rng.normal(0, 1, m) * .5 + np.sin(2 * np.pi * f * t + rng.uniform(0, 6))
            g *= np.exp(-t * rng.uniform(220, 520))
            i = int(t0 * audio.SR)
            out[i:i + m] += g[:max(0, N - i)] * rng.uniform(.3, 1.0)
        t = np.arange(N) / audio.SR
        out = out / (np.abs(out).max() + 1e-6)
        out = np.tanh(out * 2.2)
        out += body * np.sin(2 * np.pi * np.cumsum(110 * np.exp(-t * 14) + 48) / audio.SR) * np.exp(-t * 16)
        return (out * .9).astype(np.float32)
    return make


def poff():
    """Pisada casi muda en nieve húmeda: aire y poco más."""
    n = int(.22 * audio.SR); t = np.arange(n) / audio.SR
    x = np.convolve(np.random.default_rng(1).normal(0, 1, n), np.ones(60) / 60, "same")
    return (x * np.sin(np.pi * t / t[-1]) * 2.2).astype(np.float32)


audio.CUSTOM["poff"] = (poff, .3)
audio.CUSTOM["crunch5"] = (crunch(45, .26, 2600, .35, 5), .5)
audio.CUSTOM["crunch15"] = (crunch(190, .75, 4200, .9, 15), 1.15)
for _k in range(4):
    audio.CUSTOM[f"step{_k}"] = (crunch(70, .24, 3600, .4, 30 + _k), .55)
    audio.CUSTOM[f"crack{_k}"] = (crunch(9, .05, 4200, 0, 50 + _k), .5)

MUSIC_DUCK = [(3.2, 6.4, .12), (9.4, 12, .2), (15, 18, .3), (26, 32, .35), (36.4, 40, .35),
              (44.6, 48.6, .08), (48.6, 58, .5)]


# ---------- utilidades ----------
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
    c.rect(90 - w / 2 - 7, y - 4, w + 14, 10 * sc + 8, NIGHT, a=.78 * clamp01(t * 3))
    c.text(txt, 90, y + (1 - p) * 6, col, sc, "center")


# ---------- la plaza ----------
_BG = None
TREE = (142, 206, 118)     # x, base, altura
LAMPS = (34,)


def house(c, x, w, h, col, roof, k):
    y = 206 - h
    c.rect(x, y, w, h, col)
    c.rect(x, y, 2, h, CREAM, .12); c.rect(x + w - 3, y, 3, h, NIGHT, .25)
    for j in range(int(w / 2) + 3):                      # tejado a dos aguas con nieve
        c.rect(x - 3 + j, y - j * .8, w + 6 - 2 * j, 1, roof)
        c.rect(x - 3 + j, y - j * .8 - 3, 3, 3, SNOW); c.rect(x + w + 1 - j, y - j * .8 - 3, 3, 3, SNOW_D)
    c.rect(x - 4, y - 1, w + 8, 3, SNOW)
    for j in range(int((h - 18) // 19)):
        for i in range(2):
            wx = x + 5 + i * (w - 18); wy = y + 9 + j * 19
            lit = (k + i + j * 2) % 4 != 0
            c.rect(wx - 1, wy - 1, 10, 13, mix(col, NIGHT, .5))
            c.rect(wx, wy, 8, 11, (255, 206, 104) if lit else (58, 56, 112))
            c.rect(wx + 3.5, wy, 1, 11, mix(col, NIGHT, .5)); c.rect(wx, wy + 5, 8, 1, mix(col, NIGHT, .5))
            c.rect(wx - 2, wy + 11, 12, 2, SNOW)
    c.rect(x + w / 2 - 5, 190, 10, 16, DWOOD); c.ring(x + w / 2, 196, 2, 1.5, GREEN, 1, -180, 180)


def background():
    global _BG
    if _BG is not None:
        return _BG
    img = np.zeros((H, W, 3), np.float32); c = gfx.Canvas(img)
    vgrad(c, 0, 120, (20, 18, 58), (66, 50, 130)); vgrad(c, 120, 210, (66, 50, 130), (206, 110, 160))
    for k in range(46):
        c.rect((k * 61) % 178 + 1, (k * 37) % 120 + 2, 1, 1, CREAM, .35 + .5 * ((k * 7) % 5) / 5)
    c.disc(40, 102, 15, (255, 240, 200), .12); c.disc(40, 102, 10, (255, 244, 214))
    c.disc(36, 99, 2, (232, 212, 184)); c.disc(43, 105, 3, (232, 212, 184))
    for x in range(W):                                   # montañas nevadas
        hh = 46 + 18 * math.sin(x * .05 + 1) + 8 * math.sin(x * .13)
        c.rect(x, 206 - hh, 1, hh, (84, 74, 150)); c.rect(x, 206 - hh, 1, 7 + (x % 5), SNOW_D, .8)
    for k, (x, w, h, col, roof) in enumerate([(-8, 34, 62, (190, 84, 92), (110, 46, 72)),
                                              (30, 30, 46, (232, 160, 92), (132, 70, 62)),
                                              (64, 34, 68, (96, 150, 176), (52, 72, 118)),
                                              (102, 30, 50, (214, 120, 130), (116, 54, 86)),
                                              (152, 36, 60, (232, 176, 110), (124, 66, 70))]):
        house(c, x, w, h, col, roof, k)
    # suelo nevado, con dunas
    vgrad(c, 204, H, (196, 190, 238), (132, 128, 206))
    for x in range(W):
        c.rect(x, 203 + 2 * math.sin(x * .09), 1, 4, SNOW)
        c.rect(x, 212 + 2.5 * math.sin(x * .05 + 2), 1, 2, SNOW, .5)
    x0, yb, th = TREE                                    # árbol de la plaza
    c.rect(x0 - 5, yb - 8, 10, 14, DWOOD); c.rect(x0 - 4, yb - 8, 3, 14, WOOD)
    for x, w, h, a, b_ in ((-26, 14, 11, PINK, YELLOW), (-10, 11, 8, TEAL, CREAM), (10, 15, 12, (240, 120, 60), CREAM)):
        c.rect(x0 + x, yb + 6 - h, w, h, a); c.rect(x0 + x + w / 2 - 1, yb + 6 - h, 3, h, b_)
        c.rect(x0 + x + w / 2 - 4, yb + 3 - h, 4, 3, b_); c.rect(x0 + x + w / 2 + 1, yb + 3 - h, 4, 3, b_)
    for lay in range(4):
        top = yb - th + 8 + lay * 22; hh = 40
        for k in range(hh):
            hw = 2 + (9 + lay * 7.2) * k / hh + (1.5 if k % 6 > 3 else 0)
            c.rect(x0 - hw, top + k, 2 * hw, 1, mix((30, 104, 78), (64, 160, 100), .5 + .5 * math.sin(k * .5)))
            c.rect(x0 + hw * .35, top + k, hw * .65, 1, (18, 62, 70), .45)
            if k > hh - 5:
                c.rect(x0 - hw, top + k, hw * .5, 1, SNOW, .9); c.rect(x0 + hw * .2, top + k, hw * .4, 1, SNOW_D, .9)
    for x in LAMPS:                                      # farola
        c.rect(x, 138, 3, 70, NAVY); c.rect(x - 4, 204, 11, 4, NAVY)
        c.rect(x - 4, 126, 11, 12, (255, 220, 130)); c.frame(x - 4, 126, 11, 12, NAVY); c.rect(x - 6, 122, 15, 4, SNOW)
    _BG = img
    return img


def tree_lights(c, b, flick=1.0):
    x0, yb, th = TREE
    for lay in range(4):
        top = yb - th + 8 + lay * 22
        for i in range(3 + lay):
            f = i / (2 + lay)
            hw = 8 + lay * 7.2
            x = x0 - hw + 2 * hw * f; y = top + 27 + 8 * math.sin(math.pi * f)
            on = (i + lay + int(b)) % 2
            col = gfx.XMAS_COLS[(i + lay * 2) % 5]
            if on:
                c.disc(x, y, 5, col, .3 * flick)
            c.rect(x - 1, y - 1, 3, 3, mix(mix(col, NIGHT, .45), col, on * flick))
    y = yb - th + 4                                      # estrella
    g = .5 + .5 * math.sin(b * math.pi)
    c.disc(x0, y, 10 + 2 * g, YELLOW, .2)
    c.sprite(["...#...", "...#...", "#######", ".#####.", "..###..", ".##.##.", ".#...#."], x0 - 5, y - 6, {"#": YELLOW}, 1.5)


def plaza(c, b, cold=0.0, flick=1.0):
    c.img[:] = background()
    tree_lights(c, b, flick)
    for x in LAMPS:
        c.disc(x + 1, 132, 26, YELLOW, .09); c.disc(x + 1, 132, 14, YELLOW, .14)
    for k in range(5):                                   # humo de chimenea
        ph = (b * .12 + k / 5) % 1
        c.disc(82 + math.sin(ph * 6) * 4 + ph * 12, 114 - ph * 40, 2 + ph * 5, LILAC, .28 * (1 - ph))
    if cold > 0:
        t = np.array([.62, .84, 1.12], np.float32)
        c.img[:] = c.img * (1 - .55 * cold) + c.img * t * .55 * cold
    gfx.xmas_snow(c, b, 34, .85)


# ---------- la bota (primer plano) ----------
def boot(c, x, y, squash=0.0):
    """Bota de invierno de perfil; (x, y) = centro de la suela."""
    s = squash
    # pernera
    poly(c, [(x - 25, y - 62 + s), (x + 11, y - 62 + s), (x + 17, -60), (x - 33, -60)], JEANS)
    poly(c, [(x - 25, y - 62 + s), (x - 15, y - 62 + s), (x - 20, -60), (x - 33, -60)], JEANS_D)
    c.rect(x + 2, y - 190, 1, 130, (120, 150, 220), .5)
    for k in range(4):                                  # arrugas del vaquero
        yy = y - 74 - k * 17 + s
        c.line(x - 22, yy, x - 8, yy + 4, JEANS_D, .9, 2); c.line(x + 12, yy - 6, x + 2, yy - 1, JEANS_D, .7, 2)
        c.line(x - 8, yy + 5, x + 1, yy + 4, (104, 134, 212), .5)
    # caña, empeine y puntera
    poly(c, [(x - 27, y - 60 + s), (x + 10, y - 60 + s), (x + 12, y - 38 + s), (x + 28, y - 28 + s), (x + 40, y - 20 + s * .6),
             (x + 43, y - 9), (x - 31, y - 9), (x - 29, y - 30)], BOOT)
    poly(c, [(x - 27, y - 60 + s), (x - 16, y - 60 + s), (x - 18, y - 9), (x - 31, y - 9), (x - 29, y - 30)], BOOT_D)
    poly(c, [(x + 24, y - 29 + s), (x + 40, y - 20 + s * .6), (x + 43, y - 9), (x + 20, y - 9), (x + 18, y - 20)], BOOT_D)
    poly(c, [(x + 26, y - 26 + s), (x + 37, y - 20 + s * .6), (x + 30, y - 18 + s * .6)], BOOT_L)
    c.rect(x - 12, y - 50 + s, 3, 34, BOOT_L, .7)
    # borreguillo
    for k in range(9):
        c.disc(x - 28 + k * 5, y - 60 + s + (k % 2), 5, CREAM if k % 2 else (236, 220, 204))
    # cordones
    for k in range(4):
        yy = y - 50 + s + k * 7; xx = x + 5 + (k > 1) * (k - 1) * 4
        c.line(xx - 5, yy, xx + 5, yy + 3, YELLOW, 1, 2); c.rect(xx - 6, yy - 1, 2, 3, NIGHT)
    # suela con tacos
    c.rect(x - 33, y - 10, 78, 6, SOLE); c.rect(x - 33, y - 10, 78, 1, (110, 84, 110))
    for k in range(8):
        c.rect(x - 32 + k * 10, y - 4, 7, 4, SOLE)


LAND = [(4.0, 0), (10.0, 1), (46.0, 2)]       # pisadas del primer plano: (beat, frío)


def height(b):
    """Altura de la suela sobre la nieve (negativa = hundida)."""
    def seg(b0, b1, h0, h1, f=ease_in_out):
        return h0 + (h1 - h0) * f((b - b0) / (b1 - b0))
    if b < 3.2:
        return 60 - 26 * (b / 3.2)
    if b < 4:
        return 34 - 34 * ((b - 3.2) / .8) ** 2
    if b < 6.6:
        return -9 * ease_out_cubic((b - 4) * 2)
    if b < 8.4:
        return seg(6.6, 8.4, -9, 46)
    if b < 9.5:
        return 46 + math.sin(b * 5)
    if b < 10:
        return 46 * (1 - ((b - 9.5) / .5) ** 2)
    if b < 12.2:
        return -8 * ease_out_cubic((b - 10) * 3)
    if b < 14:
        return seg(12.2, 14, -8, 50)
    if b < 18.5:
        return seg(14, 18.2, 50, 10)
    if b < 44.6:
        return seg(40, 44.5, 10, 62)
    if b < 45.6:
        return 62 + 4 * math.sin(b * 30) * .4
    if b < 46:
        return 62 * (1 - ((b - 45.6) / .4) ** 2)
    return -7 * ease_out_cubic((b - 46) * 6)


def temp(b):
    if b < 10.5:
        return -5 * ease_in_out((b - 7) / 1.8)
    return -5 - 10 * ease_in_out((b - 12.6) / 2.6)


def thermo(c, b, T):
    """Termómetro: de 5 a -20 grados."""
    x, y0, y1 = 15, 112, 190
    c.rect(x - 13, y0 - 22, 50, 130, NIGHT, .62)
    c.frame(x - 13, y0 - 22, 50, 130, CREAM, 1, .35)
    c.rect(x - 4, y0 - 12, 10, y1 - y0 + 14, CREAM); c.disc(x + 1, y1 + 8, 10, CREAM)
    c.rect(x - 2, y0 - 10, 6, y1 - y0 + 14, (70, 60, 110))
    col = mix(PINK, SKY2, clamp01(-T / 15))
    yy = y0 + (5 - T) / 25 * (y1 - y0)
    c.rect(x - 2, yy, 6, y1 - yy + 6, col); c.disc(x + 1, y1 + 8, 8, col); c.rect(x - 3, y1 + 4, 2, 3, CREAM, .8)
    for t in (0, -5, -10, -15):
        ty = y0 + (5 - t) / 25 * (y1 - y0)
        c.rect(x + 8, ty, 5, 1, CREAM, .9)
        c.text(str(t), x + 34, ty - 6, YELLOW if abs(T - t) < .6 else CREAM, 1, "right", a=1 if abs(T - t) < .6 else .6)


def front_snow(c, b, h, cold, crack):
    """Nieve del primer plano: se hunde bajo la bota y la tapa un poco por delante."""
    dep = max(0, -h)
    for x in range(W):
        e = clamp01((46 - abs(x - BXC - 6)) / 5)
        y = SURF + 1.5 * math.sin(x * .11) + 1.2 * math.sin(x * .31) + e * (dep - 1) * .55
        rim = 4 * math.exp(-((abs(x - BXC - 6) - 49) / 5) ** 2) * (dep > 0)
        y -= rim
        c.rect(x, y, 1, H - y, mix(SNOW_D, ICE, .3 * cold)); c.rect(x, y, 1, 5, SNOW)
        c.rect(x, y + 5, 1, 3, mix(SNOW, SNOW_D, .5))
    for k in range(60):                                  # destellos y granitos
        x = (k * 47) % 180; y = SURF + 12 + (k * 29) % 84
        tw = (k + int(b * 2)) % 5 == 0
        c.rect(x, y, 2 if tw else 1, 2 if tw else 1, CREAM if tw else SNOW, .95 if tw else .55)
    if crack > 0:                                        # grietas que se abren desde la suela
        rng = np.random.default_rng(3)
        for k in range(11):
            ang = math.pi * (.06 + .88 * k / 10); x = BXC + 6 + 34 * math.cos(ang); y = SURF + 10
            for j in range(int(9 * crack)):
                a2 = ang + rng.uniform(-.6, .6); nx = x + 8 * math.cos(a2); ny = y + 8 * abs(math.sin(a2))
                c.line(x, y, nx, ny, ICE_D, .9, 2); c.line(x + 1, y + 1, nx + 1, ny + 1, ICE_L, .6)
                x, y = nx, ny


def burst(c, t, n, spd, col):
    """Trocitos que saltan al pisar."""
    if not 0 <= t < 3:
        return
    for k in range(n):
        s = -1 if k % 2 else 1
        v = spd * (.5 + ((k * 37) % 50) / 50); a = .25 + ((k * 53) % 100) / 100 * 1.0
        x = BXC + 6 + s * (40 + v * math.cos(a) * t * 13); y = SURF - v * math.sin(a) * t * 34 + 30 * t * t
        if y < SURF + 8:
            q = 1 + k % 3
            c.rect(x, y, q, q, col if k % 3 else ICE_L)


def closeup(c, b):
    T = temp(b); cold = clamp01(-T / 15)
    flick = 1.0
    if 46 <= b < 47:
        flick = .3 + .7 * ((b * 8) % 2 > 1)
    plaza(c, b, cold, flick)
    h = height(b)
    c.rect(BXC - 34 + h * .15, SURF + 4, 80 - h * .3, 4, SNOW_DD, .5)
    last = max([t for t, _ in LAND if t <= b], default=None)
    sq = 5 * math.exp(-(b - last) * 5) if last is not None and h <= 0 else 0
    boot(c, BXC, SURF - h + 2, sq)
    front_snow(c, b, h, cold, clamp01((b - 46) * 5) if b >= 46 else (.35 if 10 <= b < 12.6 else 0))
    if b >= 46:
        burst(c, (b - 46), 70, 1.5, SNOW)
        for k in range(4):
            c.ring(BXC + 6, SURF, (b - 46) * 60 - k * 12, 3, mix(YELLOW, PINK, k / 3), clamp01(1.3 - (b - 46) * .8), -175, -5)
    elif b >= 10:
        burst(c, (b - 10), 22, .9, SNOW)
        if b < 12:
            for k in range(2):
                c.ring(BXC + 6, SURF, 40 + (b - 10) * 26 - k * 9, 2, LILAC, clamp01(1 - (b - 10) * .8), -175, -5)
    elif b >= 4:
        burst(c, (b - 4), 6, .4, SNOW_D)
    if T < -9 and h > 5:                                # escarcha que cuelga en la bota
        for k in range(9):
            c.rect(BXC - 30 + k * 8, SURF - h - 10, 4, 2 + k % 3, ICE_L, clamp01((-T - 9) / 5))


def hook(c, b):
    c.rect(0, 16, W, 66, NIGHT, a=.78); c.rect(0, 82, W, 2, PINK, .9)
    pulse = math.exp(-(b % 1) * 5)
    c.ox = round(math.sin(b * 40) * 1.5 * pulse)
    c.text("¿CRUJIRÁ", 90, 18, mix(YELLOW, CREAM, pulse * .3), 3, "center")
    c.ox = 0
    c.text("LA NIEVE?", 90, 47, CREAM, 3, "center")


# ---------- dentro de la nieve ----------
ROWS, COLS = 6, 6
GR = [[(8 + i * 35 + (17 if j % 2 else 0) + ((i * 7 + j * 5) % 5 - 2), 112 + 32 * j + ((i * 5 + j * 3) % 5 - 2),
        15 + (i * 3 + j) % 3) for i in range(-1, COLS)] for j in range(ROWS)]
P1 = (27.5, 31.4, 46, 140)        # suela que baja en nieve templada
P2 = (35.6, 39.6, 46, 140)        # suela que baja en nieve helada


def sole_y(P, b):
    return P[2] + (P[3] - P[2]) * clamp01((b - P[0]) / (P[1] - P[0]))


def brk(j):
    """Beat en el que se rompe la fila j."""
    s = 94 + 8 * j
    return P2[0] + (P2[1] - P2[0]) * (s - P2[2]) / (P2[3] - P2[2])


JOIN = [22.4 + k * .5 for k in range(7)]      # cada fila que se une: una nota
WELD = [32.4 + k * .4 for k in range(6)]      # cada fila que se suelda: una nota


def micro(c, b):
    warm = 26 <= b < 32
    k_w = clamp01((b - 25.6) * 1.5) * (1 - clamp01((b - 31.8) * 2))
    vgrad(c, 0, H, mix((52, 44, 128), (120, 62, 140), k_w), mix((24, 70, 156), (40, 96, 160), k_w))
    for k in range(14):                                 # luces de la plaza, desenfocadas
        x = (k * 41 + 10) % 180; y = 20 + (k * 67) % 250
        c.disc(x, y, 9 + k % 8, gfx.XMAS_COLS[k % 5], .10 + .05 * math.sin(b * 2 + k))
    sy = sole_y(P1, b) if 25 < b < 32 else (sole_y(P2, b) if b >= 32 else -40)
    if 31.4 <= b < 32.4:
        sy = lerp(140, 46, ease_in_out(b - 31.4))
    elif b <= 27.5:
        sy = lerp(-40, 46, ease_in_out((b - 25.6) / 1.5))
    pos = []
    for j, row in enumerate(GR):
        r_ = []
        for i, (x, y, r) in enumerate(row):
            y2 = max(y, sy + 17 + 24 * j); d = y2 - y
            if warm or 31.4 < b < 32.4:
                x2 = x + (1 if i % 2 else -1) * d * .35 + (math.sin(b * 2 + i + j) * 1.5 if d else 0)
            else:
                x2 = x + (math.sin(i * 9 + j * 4) * min(5, d) if d > 0 else 0)
            r_.append((x2, y2, r, d))
        pos.append(r_)
    weld = [clamp01((b - t) * 3) for t in WELD]
    # uniones entre granos
    for j in range(ROWS):
        if b >= 35 and b > brk(j):
            continue
        join = clamp01((b - JOIN[j]) * 3)
        wet = k_w
        if join <= 0:
            continue
        th = 5 + (5 * weld[j] if b >= 32 else 0)
        col = mix(ICE, ICE_L, .7 * weld[j] if b >= 32 else .2)
        a = 1 - .85 * wet
        for i in range(len(pos[j])):
            x, y, r, d = pos[j][i]
            nb = []
            if i + 1 < len(pos[j]):
                nb.append(pos[j][i + 1])
            if j + 1 < ROWS:
                ii = i + (1 if j % 2 else -1)
                nb.append(pos[j + 1][i])
                if 0 <= ii < len(pos[j + 1]):
                    nb.append(pos[j + 1][ii])
            for (x2, y2, r2, d2) in nb:
                xe, ye = lerp(x, x2, join), lerp(y, y2, join)
                c.line(x - th / 2, y - th / 2, xe - th / 2, ye - th / 2, col, a, th)
                if b >= 32 and weld[j] > 0 and b < WELD[j] + 1:      # chispa de soldadura
                    mx, my = (x + x2) / 2, (y + y2) / 2
                    q = 1 - clamp01(b - WELD[j])
                    c.disc(mx, my, 7 * q, YELLOW, .8 * q)
    # granos de hielo
    for j, row in enumerate(pos):
        for i, (x, y, r, d) in enumerate(row):
            if k_w > 0:                                 # película de agua
                c.disc(x, y, r + 4 * k_w, (70, 150, 250), .75 * k_w)
                c.ring(x, y, r + 3 * k_w, 1.5, ICE_L, .8 * k_w, -150, -60)
            c.disc(x, y, r, ICE_D); c.disc(x - 1, y - 1, r - 2, ICE); c.disc(x - 3, y - 3, r - 6, mix(ICE, ICE_L, .6))
            for q in range(3):                          # estrella de seis puntas grabada
                an = q * math.pi / 3 + i
                c.line(x - 7 * math.cos(an), y - 7 * math.sin(an), x + 7 * math.cos(an), y + 7 * math.sin(an), CREAM, .55)
            c.rect(x - r * .5, y - r * .6, 4, 2, CREAM)
    # roturas: destello, esquirlas
    if b >= 35:
        for j in range(ROWS):
            t = b - brk(j)
            if 0 <= t < 1.6:
                for i in range(5):
                    x = 18 + i * 36 + (17 if j % 2 else 0); y = 130 + 30 * j
                    q = clamp01(1 - t * 2.2)
                    c.rect(x - 9 * q, y - 1, 18 * q, 3, YELLOW, q); c.rect(x - 1, y - 9 * q, 3, 18 * q, YELLOW, q)
                    for m in range(5):
                        an = m * 1.26 + i
                        c.rect(x + math.cos(an) * t * 26, y + math.sin(an) * t * 22 + 12 * t * t, 3, 2, ICE_L, clamp01(1.4 - t))
    if sy > -30:                                        # suela
        c.rect(0, 0, W, sy - 6, SOLE); c.rect(0, sy - 12, W, 2, (110, 84, 110))
        for k in range(7):
            c.rect(-4 + k * 28, sy - 8, 20, 8, (74, 52, 78)); c.rect(-4 + k * 28, sy - 2, 20, 2, (124, 96, 124))


# ---------- plano general ----------
def kid(c, x, y, b, happy=True):
    """Peque con abrigo rojo, de perfil, caminando a la derecha. (x, y) = suelo entre los pies."""
    ph = b % 2
    sw = math.cos(math.pi * ph)
    bob = -2 * abs(math.sin(math.pi * b))
    for s, col, bc in ((-1, JEANS_D, BOOT_D), (1, JEANS, BOOT)):
        fx = x + s * sw * 10; lift = max(0, math.sin(math.pi * (ph if s > 0 else (ph + 1) % 2))) * -5
        lift = lift if (s * math.sin(math.pi * ph)) > 0 else 0
        c.line(x - 3, y - 26 + bob, fx - 3, y - 8 + lift, col, 1, 7)
        c.rect(fx - 4, y - 11 + lift, 9, 9, bc); c.rect(fx - 4, y - 5 + lift, 14, 5, bc)
        c.rect(fx - 5, y - 1 + lift, 15, 2, SOLE); c.rect(fx - 5, y - 13 + lift, 11, 3, CREAM)
    y += bob
    poly(c, [(x - 9, y - 50), (x + 8, y - 50), (x + 13, y - 20), (x - 14, y - 20)], COAT)
    poly(c, [(x - 9, y - 50), (x - 4, y - 50), (x - 7, y - 20), (x - 14, y - 20)], COAT_D)
    c.rect(x - 14, y - 22, 27, 3, CREAM); c.rect(x + 5, y - 42, 2, 2, YELLOW); c.rect(x + 6, y - 34, 2, 2, YELLOW)
    ax = x - sw * 9
    c.line(x - 3, y - 46, ax - 2, y - 30, COAT_D, 1, 6); c.disc(ax + 1, y - 26, 4, GREEN)
    c.disc(x + 1, y - 60, 12, SKIN); c.disc(x - 5, y - 60, 9, DWOOD); c.disc(x + 4, y - 59, 9, SKIN)
    c.rect(x + 7, y - 62, 2, 4, NIGHT); c.rect(x + 12, y - 59, 3, 3, (240, 170, 140)); c.disc(x + 6, y - 55, 2, PINK, .6)
    c.rect(x + 7, y - 53, 4, 1, (150, 60, 70))
    for k in range(11):
        hw = 13 * math.sqrt(1 - (k / 11.5) ** 2)
        c.rect(x + 1 - hw, y - 66 - k, 2 * hw, 1, GREEN)
    c.rect(x - 13, y - 68, 28, 5, CREAM); c.disc(x, y - 79, 4, CREAM)
    c.rect(x - 9, y - 51, 19, 6, YELLOW)                 # bufanda al viento
    for k in range(9):
        c.rect(x - 11 - k * 2, y - 49 + 2 * math.sin(b * 5 - k * .7), 3, 5, YELLOW if k % 3 else (236, 150, 50))


def dog(c, x, y, b):
    """Perrillo marrón que trota detrás."""
    F, D = (196, 128, 76), (140, 84, 54)
    by = y - abs(math.sin(math.pi * b * 2)) * 2
    for k, dx in enumerate((-10, -5, 6, 10)):
        s = math.sin(math.pi * 2 * b + k * 2) * 3
        c.line(x + dx, by - 9, x + dx + s, y - 1, D if k % 2 else F, 1, 3)
    c.disc(x - 8, by - 13, 6, F); c.rect(x - 8, by - 19, 17, 11, F); c.disc(x + 9, by - 14, 6, F)
    c.rect(x - 4, by - 19, 11, 10, PINK); c.rect(x + 1, by - 19, 2, 10, CREAM)
    c.line(x - 14, by - 17, x - 18, by - 24 + 2 * math.sin(b * 12), F, 1, 3)
    c.disc(x + 15, by - 21, 6, F); c.rect(x + 18, by - 21, 7, 5, (226, 170, 120)); c.rect(x + 24, by - 21, 2, 2, NIGHT)
    c.rect(x + 16, by - 23, 2, 2, NIGHT); c.rect(x + 9, by - 24, 4, 9, D)


STEPS = [49 + k for k in range(9)]


def wide(c, b):
    plaza(c, b, .8)
    gy = 236
    c.rect(0, 206, W, 114, ICE_L, .12)
    x = lerp(42, 120, (b - 49) / 9)
    for k, st in enumerate(STEPS):                      # huellas y ondas de cada crujido
        if st > b:
            break
        px = lerp(42, 120, (st - 49) / 9) + 9
        c.rect(px - 5, gy - 1 + (k % 2) * 3, 12, 4, SNOW_DD); c.rect(px - 4, gy + 3 + (k % 2) * 3, 10, 1, SNOW)
        t = b - st
        if t < 1.2:
            col = gfx.XMAS_COLS[k % 5]
            for q in range(2):
                c.ring(px, gy, 6 + t * 30 - q * 7, 2, col, clamp01(1 - t), -170, -10)
            for q in range(8):
                an = -math.pi * (q + .5) / 8
                c.rect(px + math.cos(an) * t * 18, gy + math.sin(an) * t * 16 + 12 * t * t, 2, 2, CREAM, clamp01(1.3 - t))
    dog(c, x - 42, gy + 2, b)
    kid(c, x, gy + 1, b)
    for k in range(3):                                   # vaho
        ph = ((b - 49) / 2 + k * .12) % 1
        c.disc(x + 16 + ph * 14, gy - 56 - ph * 8, 1.5 + ph * 4, CREAM, .5 * (1 - ph))


def s_main(c, l, d, b, h_):
    oy = c.oy; c.oy = 0
    if b < 19:
        closeup(c, b)
        z = 1.0 + .05 * ease_in_out((b - 4) / 10)
        if b > 18:
            z += 3.5 * ((b - 18) ** 2)                   # la cámara se mete en la nieve
        zoom(c, z, BXC, SURF + 6, 0, oy)
        thermo_on = b < 18
        if thermo_on:
            thermo(c, b, temp(b))
        else:
            c.rect(0, 0, W, H, (40, 60, 150), clamp01((b - 18.2) * 1.3))
        if b < 4:
            hook(c, b)
        else:
            gfx.xmas_garland(c, b)
            if 4.3 <= b < 7:
                label(c, "...NADA", 34, LILAC, 3, b - 4.3)
            elif 10 <= b < 12.4:
                label(c, "CRIC", 34, CREAM, 3, b - 9.9)
            elif 15.2 <= b < 18:
                label(c, "¿¿Y AHORA??", 36, YELLOW, 2, b - 15.2)
    elif b < 40:
        micro(c, b)
        zoom(c, 1 + 1.5 * (1 - ease_out_cubic((b - 19) / 1.4)) + .08, 90, 170,
             1.5 * math.sin(b * 50) if any(0 <= b - brk(j) < .15 for j in range(ROWS)) and b > 35 else 0, oy)
        if b < 19.8:
            c.rect(0, 0, W, H, (40, 60, 150), 1 - (b - 19) / .8)
        if 26.4 <= b < 31.6:
            label(c, "CASI 0 GRADOS", 22, (130, 200, 255), 2, b - 26.4)
        elif 32.2 <= b < 37:
            label(c, "MUCHO FRÍO", 22, ICE_L, 2, b - 32.2)
        elif b >= 37.2:
            label(c, "¡CRAC!", 18, YELLOW, 3, b - 37.2)
    elif b < 48.8:
        closeup(c, b)
        sh = 5 * math.exp(-(b - 46) * 3) if b >= 46 else 0
        zoom(c, 1.05 + .1 * ease_in_out((b - 41) / 4) * (b < 46) + (.12 * math.exp(-(b - 46) * 2) if b >= 46 else 0),
             BXC, SURF, sh * math.sin(b * 60), oy + sh * math.cos(b * 47))
        thermo(c, b, -15)
        gfx.xmas_garland(c, b)
        for k, t0 in enumerate((42.6, 43.6, 44.6)):
            if t0 <= b < t0 + 1:
                p = ease_out_back((b - t0) * 3, 2.0)
                c.rect(0, 34, W, 56, NIGHT, .7)
                c.text(str(3 - k), 90, 24 + (1 - p) * 8, (CREAM, PINK, YELLOW)[k], 6, "center")
        if b >= 46:
            t = b - 46
            if t < .3:
                c.rect(0, 0, W, H, CREAM, .75 * (1 - t / .3))
            c.rect(0, 26, W, 44, NIGHT, .8); c.rect(0, 70, W, 2, PINK)
            c.ox = round(2 * math.sin(b * 45) * math.exp(-t * 2))
            c.text("¡CRAAAC!", 90, 32, YELLOW, 3, "center"); c.ox = 0
        if b < 40.6:
            c.rect(0, 0, W, H, CREAM, .7 * (1 - (b - 40) / .6))
    else:
        wide(c, b)
        q = ease_in_out((b - 48.8) / 9)
        zoom(c, 1.22 - .2 * q, 60 + 40 * q, 230, 0, oy)
        gfx.xmas_garland(c, b)
        if b >= 53.2:
            t = b - 53.2
            a = clamp01(t * 4)
            c.rect(0, 22, W, 58, NIGHT, .8 * a); c.rect(0, 80, W, 2, PINK, a)
            p = (1 - ease_out_back(t * 3, 2)) * 6
            c.text("¡PUEDES OÍR", 90, 25 + p, CREAM, 2, "center", a); c.text("EL FRÍO!", 90, 47 + p, YELLOW, 3, "center", a)
    c.oy = oy


# ---------- portada ----------
COVER_LINES = ["¿CRUJIRÁ", "LA NIEVE?"]
COVER_ACCENT = 0


def cover_art(c):
    plaza(c, 4.3, .25)
    boot(c, BXC, SURF - 20, 0)
    front_snow(c, 4, 20, .4, 0)
    zoom(c, 1.05, BXC, SURF, 0, 30)


SCENES = [
    (0, 58, None, s_main, False),
    (58, 64, None, s_outro, False),
]

SUBS = [
    (0.0, "ESCUCHA", .5), (1.5, "ESTA PISADA...", .6),
    (4.7, "A CERO GRADOS,", .4), (6.2, "CASI NI SUENA", .4),
    (8.0, "¿Y CON MÁS FRÍO?", .35), (10.4, "¡YA CRUJE!", .4),
    (12.4, "¿Y A QUINCE", .4), (13.8, "BAJO CERO?", .4), (15.6, "ESPERA...", .4), (17.0, "¿POR QUÉ CRUJE?", .4),
    (19.4, "LA NIEVE SON", .4), (20.9, "GRANOS DE HIELO", .4), (22.7, "PEGADOS UNOS A OTROS", .5),
    (26.0, "CERCA DE CERO", .45), (27.7, "SE MOJAN...", .4), (29.2, "Y RESBALAN", .4), (30.5, "EN SILENCIO", .4),
    (32.0, "CON FRÍO,", .4), (33.3, "SE SUELDAN", .4), (35.0, "Y AL PISAR...", .5), (37.2, "¡SE ROMPEN!", .4),
    (39.0, "ES UNA TEORÍA...", .35), (41.0, "¿LA PROBAMOS?", .4), (45.0, "¡AGUANTA!", .4), (46.3, "¡VAYA CRUJIDO!", .4),
    (49.0, "CUANTO MÁS FRÍO,", .5), (51.0, "MÁS FUERTE CRUJE", .5),
    (53.4, "TUS BOTAS SON", .5), (55.3, "¡UN TERMÓMETRO!", .5),
]


SFX = (
    [(0, "whoosh"), (1, f"pluck:{nt(4)}"), (2, f"pluck:{nt(3)}"), (3, f"pluck:{nt(2)}"), (3.9, "poff")]
    + [(6.6, "slide"), (7.2, f"pluck:{nt(4)}"), (7.7, f"pluck:{nt(2)}"), (8.2, f"pluck:{nt(0)}"), (9.4, "whoosh")]
    + [(10, "crunch5"), (10.05, f"note:{nt(4)}"), (12.2, "slide")]
    + [(12.7 + k * .5, f"pluck:{nt(7 - k)}") for k in range(6)] + [(15.2, "blip_up"), (18, "sweep_fast")]
    + [(t, f"note:{nt(k)}") for k, t in enumerate(JOIN[:6])]
    + [(25.8, "power_down")] + [(27.6 + k * .65, "slide") for k in range(6)]
    + [(t, f"note:{nt(4 + k)}") for k, t in enumerate(WELD)]
    + [(35.6, "slide")] + [(brk(j) + i * .07, f"crack{(i + j) % 4}") for j in range(ROWS) for i in range(5)]
    + [(brk(j), f"note:{nt(11 - 2 * j)}") for j in range(ROWS)]
    + [(40, "whoosh"), (42.6, f"pluck:{nt(0)}"), (43.6, f"pluck:{nt(2)}"), (44.6, f"pluck:{nt(4)}")]
    + [(46, "crunch15"), (46, "thud"), (47.4, f"note:{nt(7)}"), (47.6, f"note:{nt(9)}"), (47.8, f"note:{nt(11)}")]
    + [(st, f"step{k % 4}") for k, st in enumerate(STEPS)]
    + [(st, f"note:{nt(m)}") for st, m in zip(STEPS, (0, 2, 4, 7, 4, 7, 9, 11, 14))]
    + [(53.2, "power_up")]
    + outro_sfx(58)
)
