"""Tema: ¿Por qué el agua suena cada vez más aguda al llenar una botella? (sonido; formato de 30 s)

Datos verificados (16-dic-2026):
- El aire que queda dentro resuena como en un tubo cerrado por un lado: f = c / (4·(L + 0,62·R)). Al subir
  el agua, la columna de aire L se acorta y el tono sube (arXiv 2403.14740, sección 2.1).
- «The shorter the air column [...] the higher the frequency»; con media botella de aire, más o menos el
  doble de frecuencia (Scientific American, «Sonorous Science: Making Music with Bottles»).
- Cabe y Pittenger (J. Exp. Psychol. Hum. Percept. Perform., 2000, 26(1):313-324), experimento 3: «blind and
  blindfolded sighted observers filled vessels to the brim using only auditory information».
El sonido del chorro se sintetiza con esa misma fórmula a partir del nivel de agua que se ve en pantalla.
Sin voz (no hay clave de ElevenLabs en esta ejecución): SUBS a mano.
"""
import math
import numpy as np
from engine import gfx, audio
from engine.gfx import (W, H, CREAM, YELLOW, PINK, NIGHT, NAVY, PURPLE, LILAC, BLUE, TEAL, GREEN, DGREEN,
                        SKY1, SKY2, WOOD, DWOOD, SHADOW, mix, clamp01, ease_in_out, ease_out_back, vgrad)
from engine.outro import s_outro, outro_sfx

TITLE = "¿Por qué el agua suena cada vez más aguda al llenar una botella?"
BEATS = 64
MUSIC_SEED = 20261216
MUSIC_KEY = 57
BOARD_SEED = 1216

SCALE = [0, 2, 3, 5, 7, 8, 10, 12, 14, 15, 17, 19, 20, 22, 24]


def nt(k):
    return MUSIC_KEY + 12 + SCALE[min(k, len(SCALE) - 1)]


# ---------- la botella y su llenado ----------
BX, BY, BH = 78, 234, 128        # centro, base y altura (px)
MOUTH = BY - BH


def halfw(k):
    """Medio ancho interior de la botella a k píxeles de la base."""
    if k < 2:
        return 20
    if k < 82:
        return 22
    if k < 104:
        return 22 - 15 * ease_in_out((k - 82) / 22)
    return 7


_VOL = np.concatenate([[0], np.cumsum([halfw(k) ** 2 for k in range(BH)])]).astype(float)
_VOL /= _VOL[-1]


def h_of_v(v):
    """Altura de agua (px) para una fracción de volumen: con chorro constante, en el cuello sube deprisa."""
    return float(np.interp(v, _VOL, np.arange(BH + 1)))


def v_of_h(h):
    return float(np.interp(h, np.arange(BH + 1), _VOL))


F1 = (0.0, 18.0, v_of_h(12), v_of_h(119))       # primer llenado (se pausa justo antes del borde)
F2 = (43.0, 51.5, v_of_h(5), 1.0)               # llenado a oscuras: para justo en el borde


def fill_h(F, b):
    b0, b1, v0, v1 = F
    return h_of_v(v0 + (v1 - v0) * clamp01((b - b0) / (b1 - b0)))


def level(b):
    if b < 21:
        return fill_h(F1, b)
    if b < 40:          # rayos X: tres niveles
        h = 14 + (66 - 14) * ease_in_out((b - 27.5) / 1.5)
        return h + (112 - 66) * ease_in_out((b - 32.5) / 1.5) if b > 21.6 else 119 - 105 * (b - 21) / 0.6
    if b < 43:
        return 112 + (5 - 112) * ease_in_out((b - 40.5) / 1.5)
    return fill_h(F2, b)


def crossing(F, h):
    """Beat en el que el agua llega a la altura h."""
    b0, b1, v0, v1 = F
    return b0 + (b1 - b0) * (v_of_h(h) - v0) / (v1 - v0)


def freq(h):
    L = 0.30 * (1 - h / BH)                       # botella de 30 cm
    return min(2600.0, 343.0 / (4 * (L + 0.62 * 0.03)))


def _pour(F):
    def make():
        n = audio.b2s(F[1] - F[0])
        bs = np.linspace(F[0], F[1], 400)
        f = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, 400), [freq(fill_h(F, b)) for b in bs])
        s = audio.resonant_noise(f)
        # gorgoteo: el volumen tiembla
        t = np.arange(n) / audio.SR
        s = s * (0.8 + 0.2 * np.sin(2 * np.pi * 7 * t + 2 * np.sin(2 * np.pi * 1.7 * t)))
        s[:800] *= np.linspace(0, 1, 800); s[-1500:] *= np.linspace(1, 0, 1500)
        return s.astype(np.float32)
    return make


audio.CUSTOM["pour1"] = (_pour(F1), 0.62)
audio.CUSTOM["pour2"] = (_pour(F2), 0.8)
MUSIC_DUCK = [(0, 18, 0.45), (18, 21, 0.2), (40.5, 43, 0.3), (43, 52, 0.1)]

# ---------- escenario (estático, en caché) ----------
_BG = None
STEEL = (170, 184, 214)
STEEL2 = (104, 116, 160)
STEEL3 = (226, 234, 250)


def background():
    global _BG
    if _BG is not None:
        return _BG
    img = np.zeros((H, W, 3), np.float32)
    c = gfx.Canvas(img)
    vgrad(c, 0, 236, (52, 44, 110), (170, 104, 170))
    # luz cálida de la lámpara
    for r, a in ((120, .06), (92, .07), (66, .08), (42, .09)):
        c.disc(96, 96, r, (255, 190, 120), a)
    # azulejos
    rng = np.random.default_rng(4)
    for j in range(8):
        for i in range(-1, 12):
            x = i * 17 + (8 if j % 2 else 0); y = 118 + j * 15
            col = mix((98, 190, 190), (70, 140, 176), rng.random())
            c.rect(x, y, 16, 14, col, a=0.85)
            c.rect(x, y, 16, 1, CREAM, a=0.35); c.rect(x, y, 1, 14, CREAM, a=0.2)
            if rng.random() < 0.16:
                c.rect(x + 7, y + 4, 2, 6, PINK, a=.8); c.rect(x + 5, y + 6, 6, 2, PINK, a=.8)
                c.rect(x + 7, y + 6, 2, 2, YELLOW)
    c.rect(0, 115, W, 3, CREAM, a=0.8)
    # repisa derecha
    c.rect(126, 138, 54, 4, DWOOD); c.rect(126, 138, 54, 1, WOOD)
    for x, w, h, col in ((130, 10, 18, PINK), (143, 9, 13, YELLOW), (155, 10, 20, (240, 130, 80)), (168, 9, 15, GREEN)):
        c.rect(x, 138 - h, w, h, col); c.rect(x + 1, 138 - h + 1, 2, h - 2, CREAM, a=.45)
        c.rect(x + 1, 138 - h - 3, w - 2, 3, DWOOD); c.rect(x + 2, 138 - h // 2 - 2, w - 4, 4, CREAM, a=.8)
    # ventana: noche
    c.rect(2, 92, 46, 84, CREAM)
    vgrad(c, 96, 172, NIGHT, (86, 70, 150), 6, 44)
    c.disc(34, 110, 6, CREAM); c.disc(31, 108, 5, (34, 28, 66))
    for k, (x, hh) in enumerate([(6, 22), (16, 32), (27, 18), (35, 27)]):
        c.rect(x, 172 - hh, 9, hh, NAVY if k % 2 else (48, 40, 92))
        for yy in range(172 - hh + 4, 170, 6):
            if (yy + k) % 4 < 2:
                c.rect(x + 2, yy, 2, 3, YELLOW, a=.9)
        c.rect(x, 171 - hh, 9, 2, CREAM)
    c.rect(24, 94, 2, 80, CREAM); c.rect(4, 133, 42, 2, CREAM)
    c.rect(0, 174, 51, 5, WOOD); c.rect(0, 178, 51, 1, DWOOD)
    # plantita en el alféizar
    c.rect(8, 164, 11, 10, (214, 106, 70)); c.rect(7, 163, 13, 3, (236, 130, 84))
    for dx, hh in ((0, 9), (3, 15), (6, 12), (9, 8)):
        c.rect(9 + dx, 163 - hh, 2, hh, GREEN if dx % 2 else DGREEN); c.rect(8 + dx, 163 - hh, 4, 3, GREEN)
    # encimera y fregadero
    c.rect(0, 234, W, 8, (214, 160, 104)); c.rect(0, 234, W, 2, (246, 204, 148)); c.rect(0, 241, W, 2, DWOOD)
    c.rect(0, 243, W, 77, (72, 60, 128))
    for x in (2, 140):
        c.frame(x, 250, 38, 66, (104, 88, 168), 2); c.rect(x + (30 if x < 90 else 4), 256, 3, 8, YELLOW)
    c.rect(26, 232, 106, 64, (206, 210, 230)); c.rect(26, 232, 106, 4, CREAM)
    c.rect(28, 290, 102, 6, (150, 154, 190)); c.rect(126, 236, 6, 60, (170, 174, 206))
    for x in range(34, 126, 6):
        c.rect(x, 233, 3, 2, STEEL2)
    # grifo de cuello de cisne
    for dx, col in ((0, STEEL2), (1, STEEL), (3, STEEL3), (4, STEEL), (6, STEEL2)):
        w = 2
        c.rect(112 + dx, 96, w, 138, col)
    cx, cy = 97, 98
    for r, col in ((15, STEEL2), (16, STEEL), (18, STEEL3), (19, STEEL), (21, STEEL2)):
        c.ring(cx, cy, r, 2, col, a0=-180, a1=0)
    c.rect(75, 97, 8, 3, STEEL2); c.rect(76, 97, 5, 3, STEEL)
    c.rect(108, 224, 16, 10, STEEL2); c.rect(109, 225, 14, 3, STEEL3)
    _BG = img
    return img


LIGHTS = (PINK, YELLOW, GREEN, SKY2, (255, 150, 80))


def lights(c, b):
    for x in range(0, W):
        c.rect(x, 4 + 7 * math.sin(math.pi * ((x % 60) / 60)), 1, 1, NIGHT)
    for k in range(13):
        x = 4 + k * 14.4
        y = 5 + 7 * math.sin(math.pi * ((x % 60) / 60))
        on = (k + int(b)) % 2
        col = LIGHTS[k % 5]
        if on:
            c.disc(x, y + 2, 5, col, .25)
        c.rect(x - 1, y, 3, 4, mix(col, NIGHT, 0 if on else .45))


def snow(c, b):
    for k in range(16):
        x = 6 + (k * 17 + math.sin(b * .4 + k) * 2) % 37
        y = 96 + (k * 23 + b * (2.2 + k % 3)) % 74
        c.rect(x, y, 1, 1, CREAM, .9)


def cat(c, b, look, mood="look"):
    """Gato naranja sentado en la encimera; look = y a la que mira."""
    O, O2, LI = (244, 150, 66), (206, 108, 44), (255, 214, 160)
    x, y = 155, 234
    sw = math.sin(b * 1.2) * 3
    for k in range(16):                                 # cola
        c.rect(x + 13 + 5 * math.sin(k / 6), y - 4 - k * 1.6 + 0, 4, 4, O2 if k % 5 == 0 else O)
    c.rect(x + 14 + sw, y - 32, 4, 5, O2)
    for k in range(36):                                 # cuerpo
        w = 9 + 7 * math.sin(math.pi * .5 * k / 36)
        c.rect(x - w, y - 36 + k, 2 * w, 1, O)
    c.rect(x - 5, y - 28, 10, 22, LI)
    for k in range(3):
        c.rect(x - 14, y - 12 - k * 7, 5, 2, O2); c.rect(x + 9, y - 12 - k * 7, 5, 2, O2)
    c.rect(x - 9, y - 5, 8, 5, LI); c.rect(x + 1, y - 5, 8, 5, LI)
    hy = y - 47 + (1 if (b % 2) < 1 else 0)             # cabeza
    tw = 2 if (b % 4) < .25 else 0
    for s in (-1, 1):
        for k in range(9):
            c.rect(x + s * 9 - k / 2, hy - 19 + k + (tw if s < 0 else 0), k + 1, 1, O)
        c.rect(x + s * 9 - 1, hy - 14, 3, 4, PINK)
    c.disc(x, hy, 14, O)
    for dx in (-4, 0, 4):
        c.rect(x + dx - 1, hy - 13, 2, 5, O2)
    c.disc(x, hy + 6, 6, LI)
    for s in (-1, 1):
        ex = x + s * 6
        if mood == "happy" or (b % 7) > 6.8:
            c.rect(ex - 3, hy - 1, 2, 2, NIGHT); c.rect(ex - 1, hy - 2, 2, 1, NIGHT); c.rect(ex + 1, hy - 1, 2, 2, NIGHT)
        else:
            c.disc(ex, hy - 1, 4, CREAM)
            py = max(-2, min(2, (look - hy) / 18))
            c.rect(ex - 3, hy - 3 + py, 3, 4, NIGHT); c.rect(ex - 3, hy - 3 + py, 1, 1, CREAM)
    c.rect(x - 1, hy + 4, 3, 2, PINK); c.rect(x, hy + 6, 1, 2, NIGHT)
    for s in (-1, 1):
        c.rect(x + (8 if s > 0 else -14), hy + 5, 7, 1, CREAM, .7); c.rect(x + (8 if s > 0 else -13), hy + 8, 6, 1, CREAM, .7)
    return x, hy


W1, W2, W3 = (58, 138, 232), (110, 190, 250), (190, 232, 255)
TICKS = [24, 38, 52, 66, 80, 92, 101, 108, 114]


def bottle(c, b, h, pour, F=None, xray=False):
    """Botella de cristal con h píxeles de agua; pour = cae el chorro."""
    surf = BY - 2 - h * (BH - 2) / BH
    # cristal y agua fila a fila
    for k in range(BH):
        w = halfw(k); y = BY - 1 - k
        wob = 0
        if y >= surf:
            c.rect(BX - w, y, 2 * w, 1, mix(W1, W2, k / BH), .88)
        else:
            c.rect(BX - w, y, 2 * w, 1, (214, 240, 255), .16)
        c.rect(BX - w - 2, y, 2, 1, (206, 240, 246), .85)
        c.rect(BX + w, y, 2, 1, (150, 206, 226), .85)
    c.rect(BX - 22, BY - 1, 44, 2, (206, 240, 246))
    ws = halfw(min(BH - 1, h))
    if h > 1:
        for dx in range(int(-ws), int(ws), 2):          # superficie que ondula
            o = math.sin(dx * .5 + b * 6) * (1.2 if pour else .4)
            c.rect(BX + dx, surf + o, 2, 2, W3)
    if pour:
        for k in range(12):                             # burbujas
            ph = (b * .9 + k * .37) % 1
            dep = min(h - 2, 34) * (1 - ph)
            bx = BX + math.sin(k * 5 + b * 2) * min(12, ws - 2)
            if dep > 1:
                c.rect(bx, surf + dep, 2 if k % 2 else 1, 2 if k % 2 else 1, W3, .9)
    # marcas pintadas: se encienden cuando el agua las alcanza
    for k, th in enumerate(TICKS):
        y = BY - 2 - th * (BH - 2) / BH
        on = h >= th
        w = halfw(th)
        c.rect(BX + w - (7 if w > 12 else 4), y, 7 if w > 12 else 4, 2, YELLOW if on else CREAM, 1 if on else .5)
    # reflejo y boca
    c.rect(BX - 18, BY - 78, 3, 62, CREAM, .5); c.rect(BX - 13, BY - 78, 1, 50, CREAM, .35)
    c.rect(BX - 10, MOUTH - 1, 20, 4, (206, 240, 246), .95); c.rect(BX - 7, MOUTH, 14, 2, (120, 170, 200), .7)
    return surf


def stream(c, b, surf, y0=100):
    y = y0
    while y < surf:
        w = 5 + math.sin(y * .25 - b * 14) * .9
        c.rect(BX - w / 2, y, w, 2, W2, .95); c.rect(BX - w / 2 + 1, y, 1, 2, W3)
        y += 2
    for k in range(6):                                   # salpicaduras
        ph = (b * 2.3 + k / 6) % 1
        if surf > MOUTH + 4:
            c.rect(BX + (k - 2.5) * 3 * ph, surf - 9 * math.sin(math.pi * ph), 1, 1, W3)


def zoom(c, z, cx, cy, dx=0, dy=0):
    """Acerca lo ya dibujado alrededor de (cx, cy) y lo desplaza (dx, dy)."""
    xs = np.clip(np.round((np.arange(W) - dx - cx) / z + cx), 0, W - 1).astype(int)
    ys = np.clip(np.round((np.arange(H) - dy - cy) / z + cy), 0, H - 1).astype(int)
    c.img[:] = c.img[ys][:, xs]


def label(c, txt, y, col=YELLOW, sc=2, t=1.0):
    p = ease_out_back(t * 3, 2.0)
    w = gfx.font.text_width(txt, sc)
    c.rect(90 - w / 2 - 7, y - 4, w + 14, 10 * sc + 8, NIGHT, a=.78 * clamp01(t * 3))
    c.text(txt, 90, y + (1 - p) * 6, col, sc, "center")


def hook(c, b):
    """Fotograma 0: la pregunta, grande y legible desde el primer instante."""
    c.rect(0, 16, W, 66, NIGHT, a=.78); c.rect(0, 82, W, 2, PINK, .9)
    pulse = math.exp(-(b % 1) * 5)
    c.text("¿SE VA A", 90, 18, CREAM, 3, "center")
    c.ox = round(math.sin(b * 40) * 1.5 * pulse)
    c.text("DERRAMAR?", 90, 47, mix(YELLOW, CREAM, pulse * .3), 3, "center")
    c.ox = 0


def kitchen(c, b, h, pour, mood="look"):
    c.img[:] = background()
    lights(c, b); snow(c, b)
    surf_est = BY - 2 - h * (BH - 2) / BH
    cat(c, b, surf_est, mood)
    if pour:
        stream(c, b, surf_est)
    surf = bottle(c, b, h, pour)
    return surf


def sound_rings(c, b, h, a=1.0, per=1.0):
    """Ondas que salen de la boca: más juntas cuanto más agudo."""
    gap = 8 + 16 * (1 - h / BH)
    for k in range(9):
        r = (b * 12 * per + k * gap) % (gap * 9)
        c.ring(BX, MOUTH, 8 + r, 2, mix(PINK, YELLOW, h / BH), a * .6 * clamp01(1 - r / 90), -155, -25)


BOUNCE = [(21.8, 27.5, 1.0, 14), (29.0, 32.5, 0.5, 66), (34.0, 40.0, 0.25, 112)]   # rebotes: (inicio, fin, periodo)


def xray(c, b, h):
    """Dentro de la botella: el aire vibra entre el agua y la boca."""
    c.rect(0, 0, W, H, NIGHT, .72 * clamp01((b - 21) * 2))
    surf = bottle(c, b, h, False)
    air = surf - MOUTH
    # columna de aire iluminada
    glow = .28 + .12 * math.sin(b * math.pi * 2)
    for k in range(int(max(2, air))):
        y = MOUTH + k; w = halfw(max(0, min(BH - 1, BY - 1 - y)))
        c.rect(BX - w, y, 2 * w, 1, PINK, glow)
    for t0, t1, per, hh in BOUNCE:
        if t0 <= b < t1:
            q = ((b - t0) / per) % 2
            p = q if q < 1 else 2 - q
            for k in range(5):
                qq = max(0, q - k * .07); pp = qq if qq < 1 else 2 - qq
                y = MOUTH + 2 + (air - 5) * pp; w = halfw(max(0, min(BH - 1, BY - 1 - y)))
                c.rect(BX - w + 1, y, 2 * w - 2, 3 if k == 0 else 1, YELLOW if k == 0 else CREAM, 1 if k == 0 else .5 - k * .08)
    # corchete a la izquierda: cuánto aire queda
    x = BX - 34
    c.rect(x, MOUTH, 3, air, PINK); c.rect(x, MOUTH, 7, 3, PINK); c.rect(x, surf - 3, 7, 3, PINK)
    c.rect(x - 34, MOUTH + air / 2 - 12, 32, 24, NIGHT, .8)
    c.text("AIRE", x - 5, MOUTH + air / 2 - 5, PINK, 1, "right")
    # onda a la derecha: lenta = grave; rápida = aguda
    lam = 8 + air * .42
    for yy in range(104, 236):
        xx = 142 + 15 * math.sin(2 * math.pi * (yy / lam - b * 1.0))
        c.rect(xx, yy, 3, 2, mix(YELLOW, PINK, air / BH))


def s_main(c, l, d, b, h_):
    oy = c.oy; c.oy = 0
    h = level(b)
    if b < 18:
        kitchen(c, b, h, True)
        sound_rings(c, b, h, .8)
        q = ease_in_out((b - 4) / 13)
        zoom(c, 1 + .2 * q, 150, 160, 0, oy)
        if b < 4:
            hook(c, b)
        elif b >= 16:
            label(c, "¡CASI!", 34, PINK, 3, b - 16)
    elif b < 21:
        # pausa: todo congelado
        kitchen(c, 18, fill_h(F1, 18), True)
        zoom(c, 1.2, 150, 160, 0, oy)
        g = c.img.mean(2, keepdims=True)
        c.img[:] = c.img * .35 + g * np.array([.5, .48, .75], np.float32)
        if (b * 2) % 2 < 1.5:
            c.rect(72, 34, 12, 38, CREAM); c.rect(96, 34, 12, 38, CREAM)
    elif b < 40.5:
        kitchen(c, b, h, False)
        xray(c, b, h)
        z = 1.1 + .06 * math.sin(b * .2)
        zoom(c, z, 90, 170, 0, oy)
        if 23.5 <= b < 27.5:
            label(c, "GRAVE", 36, LILAC, 3, b - 23.5)
        elif 29.5 <= b < 32.5:
            label(c, "MÁS AGUDO", 38, PINK, 2, b - 29.5)
        elif b >= 35:
            label(c, "¡AGUDO!", 36, YELLOW, 3, b - 35)
    elif b < 52:
        surf = kitchen(c, b, h, 43 <= b < 51.5)
        dark = ease_in_out((b - 41.5) / 1.3)
        c.rect(0, 0, W, H, (8, 7, 24), .93 * dark)
        if b > 42:
            blink = (b % 3) > 2.8
            for s in (-1, 1):                            # ojos del gato en la oscuridad
                ex, ey = 155 + s * 6, 187
                c.disc(ex, ey, 7, YELLOW, .12 * dark)
                if not blink:
                    c.disc(ex, ey, 4, (216, 240, 90), dark); c.rect(ex - 1, ey - 3, 2, 6, NIGHT, dark)
        if b >= 43:
            sound_rings(c, b, h, 1.0, 1.3)
            # ondas más cortas al subir el tono
            lam = 20 + 60 * (1 - h / BH)
            for xx in range(0, W, 1):
                amp = 13 * math.sin(math.pi * xx / W)
                yy = 190 + amp * math.sin(2 * math.pi * (xx / lam - b * .75))
                y2 = 190 + amp * math.sin(2 * math.pi * ((xx + 1) / lam - b * .75))
                if xx < 140:
                    c.rect(xx, min(yy, y2), 2, 3 + abs(y2 - yy), mix(PINK, YELLOW, h / BH))
        zoom(c, 1, 90, 160, 0, oy)
        if 43.5 <= b < 46:
            label(c, "SOLO OÍDO", 36, CREAM, 2, b - 43.5)
        elif 46.5 <= b < 48.5:
            label(c, "¿YA?", 36, CREAM, 3, b - 46.5)
        elif 48.5 <= b < 50.5:
            label(c, "¿¿YA??", 36, PINK, 3, b - 48.5)
        elif b >= 51.3:
            label(c, "¡YA!", 36, YELLOW, 3, b - 51.3 + .2)
    else:
        kitchen(c, b, BH, False, "happy" if b > 53 else "look")
        t = b - 52
        # menisco que tiembla en la boca
        c.rect(BX - 6, MOUTH - 3 + .6 * math.sin(b * 9), 12, 3, W2); c.rect(BX - 4, MOUTH - 4 + .6 * math.sin(b * 9), 8, 1, W3)
        for k in range(14):
            a = k * 2 * math.pi / 14 + .2
            r = 14 + t * 16
            c.rect(BX + math.cos(a) * r, MOUTH + math.sin(a) * r * .8, 3, 3, LIGHTS[k % 5], clamp01(1.2 - t / 3.5))
        q = ease_in_out(t / 5)
        zoom(c, 1.2 - .14 * q, 150, 160, 0, oy)
        if t < .5:
            c.rect(0, 0, W, H, CREAM, .5 * (1 - t / .5))
        c.rect(0, 22, W, 34 if t < 0 else 38, NIGHT, .78); c.rect(0, 60, W, 2, GREEN)
        c.text("¡CLAVADA!", 90, 27 + (1 - ease_out_back(t * 3 + .2, 2)) * 6, YELLOW, 3, "center")
    c.oy = oy


# ---------- portada ----------
COVER_LINES = ["¿SE VA A", "DERRAMAR?"]
COVER_ACCENT = 1


def cover_art(c):
    kitchen(c, 12.4, 112, True)
    sound_rings(c, 12.4, 112, .8)
    zoom(c, 1, BX, 150, 0, 53)


SCENES = [
    (0, 58, None, s_main, False),
    (58, 64, None, s_outro, False),
]

SUBS = [
    (0.0, "ESCUCHA", .5), (1.5, "CÓMO SUENA...", .6),
    (4.0, "LO HAS HECHO", .5), (5.6, "MIL VECES:", .5), (7.2, "LLENAS LA", .5), (8.4, "BOTELLA...", .5),
    (10.0, "Y EL SONIDO", .5), (11.4, "SUBE...", .5), (13.0, "Y SUBE...", .5), (14.8, "¡Y SUBE!", .5),
    (18.0, "¿CÓMO SABES", .5), (19.5, "QUE YA ESTÁ?", .5),
    (21.2, "EL AIRE DE", .5), (22.4, "DENTRO VIBRA", .5), (24.6, "MUCHO AIRE:", .5), (26.0, "SONIDO GRAVE", .5),
    (28.0, "EL AGUA SUBE", .5), (30.0, "Y QUEDA", .5), (31.0, "MENOS AIRE", .5),
    (33.0, "CUANTO MENOS", .5), (34.4, "AIRE QUEDA...", .5), (36.2, "¡MÁS AGUDO", .5), (37.6, "SUENA!", .5),
    (39.2, "AHORA TÚ:", .5), (41.0, "CIERRA", .5), (42.0, "LOS OJOS", .5),
    (44.0, "ESCUCHA...", .5), (46.5, "¿CIERRO", .5), (47.4, "EL GRIFO?", .5), (49.0, "ESPERA...", .5),
    (52.0, "¡JUSTO AL BORDE!", .4), (54.0, "SE PUEDE LLENAR", .4), (55.8, "¡SOLO DE OÍDO!", .4),
]


def _bounces():
    out = []
    for (t0, t1, per, hh), base in zip(BOUNCE, (0, 5, 10)):
        k = 0
        while t0 + k * per < t1 - .05:
            out.append((t0 + k * per, f"pluck:{nt(base + (k % 2) * 2)}")); k += 1
    return out


SFX = (
    [(0, "pour1")] + [(crossing(F1, th), f"note:{nt(k)}") for k, th in enumerate(TICKS)]
    + [(16, "blip_up"), (18, "power_down"), (19.5, "blip"), (21, "sweep_fast")]
    + _bounces() + [(23.5, "blip"), (27.7, "sweep_up"), (29.5, "blip"), (32.7, "sweep_up"), (35, "ding")]
    + [(39.2, "blip_up"), (40.5, "whoosh"), (41.8, "power_down"), (42.9, "tick")]
    + [(43, "pour2")] + [(crossing(F2, th), f"note:{nt(k)}") for k, th in enumerate(TICKS)]
    + [(46.5, "tick"), (48.5, "tick"), (51.5, "tick"), (51.55, "bit0")]
    + [(52, "power_up"), (52.05, f"note:{nt(14)}"), (53, "ding"), (55.8, "ding")]
    + outro_sfx(58)
)
