"""Tema: ¿Por qué los fuegos artificiales son de colores? (química; serie navideña, Año Nuevo; formato de 30 s)

Datos verificados (1-ene-2027):
- Cada color sale de un metal: estroncio → rojo; cobre → azul; bario → verde; sodio → amarillo
  (The Conversation, Paul E. Smith, Purdue: «Adding the element strontium to a color pyrotechnic mix
  produces a red flame; copper, blue; barium, green; and sodium for yellow»). Calcio → naranja
  (PBS NOVA: «calcium blooms orange; sodium glitters yellow; barium radiates green»).
- Por qué: el calor excita los electrones de los átomos del metal y, al soltar esa energía, emiten luz
  de un color concreto (The Conversation: «the electrons surrounding the copper atoms get excited and
  energized in the flame. When the electrons release this energy, it appears to observers as blue light»;
  PBS: «emits light from a different part of the spectrum when its excited electrons bounce ... back to
  home base»). Cuanta más energía suelta el electrón, más hacia el azul va la luz (física básica del fotón:
  rojo < amarillo < verde < azul) → «salto pequeño: rojo; salto grande: verde».
- El azul es el más difícil: el del cobre se «lava» y se vuelve blanco si se calienta demasiado
  (PBS: «help the color come out without overheating it and causing the color to wash out, turning from blue
  to white»; The Conversation: «Red, white but rarely blue»; la temperatura de la mezcla cambia el color,
  Live Science: «Too much or too little of the chemicals make significant changes in the temperature»).
- El sodio es el de la sal de cocina (cloruro de sodio): por eso el amarillo es «el de la sal».
No se explica cómo se fabrican (decisión del calendario navideño).
Sin voz (no hay clave de ElevenLabs en esta ejecución): SUBS a mano.
"""
import math
import numpy as np
from engine import gfx, audio
from engine.gfx import (W, H, CREAM, YELLOW, PINK, NIGHT, NAVY, PURPLE, LILAC, BLUE, TEAL, GREEN,
                        SKY2, mix, clamp01, ease_in_out, ease_out_back, ease_out_cubic, lerp, vgrad)
from engine.outro import s_outro, outro_sfx

TITLE = "¿Por qué los fuegos artificiales son de colores?"
BEATS = 64
XMAS = True
MUSIC_SEED = 20270101
MUSIC_KEY = 57
BOARD_SEED = 101

SCALE = [0, 2, 3, 5, 7, 8, 10, 12, 14, 15, 17, 19, 20, 22, 24]


def nt(k):
    return MUSIC_KEY + 12 + SCALE[max(0, min(k, len(SCALE) - 1))]


C_RED = (255, 64, 84)
C_GREEN = (96, 240, 120)
C_YEL = (255, 226, 80)
C_ORA = (255, 150, 56)
C_BLUE = (70, 130, 255)
C_PINK = (255, 110, 200)
C_WASH = (236, 240, 255)


# ---------- sonidos propios ----------
def whistle():
    """Cohete que sube: silbido que sube de tono (1,1 s)."""
    n = int(1.1 * audio.SR); t = np.arange(n) / audio.SR
    f = 700 + 1500 * (t / t[-1]) ** 1.3
    x = np.sin(2 * np.pi * np.cumsum(f / audio.SR)) * .35
    x += np.random.default_rng(4).normal(0, 1, n) * .25
    e = np.minimum(1, t / .05) * (1 - (t / t[-1]) ** 6)
    return (x * e * .6).astype(np.float32)


def boom():
    """Estallido: golpe grave + chasquido."""
    n = int(1.2 * audio.SR); t = np.arange(n) / audio.SR
    body = np.sin(2 * np.pi * np.cumsum((110 * np.exp(-t * 7) + 38) / audio.SR)) * np.exp(-t * 4.5)
    nz = np.random.default_rng(7).normal(0, 1, n)
    k = np.ones(18) / 18
    low = np.convolve(nz, k, "same")
    x = body * 1.1 + low * np.exp(-t * 5) * 1.6 + nz * np.exp(-t * 40) * .5
    return (np.tanh(x * 1.2) * .8).astype(np.float32)


def crackle():
    """Chisporroteo de las chispas al caer (1,6 s)."""
    n = int(1.6 * audio.SR); rng = np.random.default_rng(11)
    x = np.zeros(n, np.float32)
    for _ in range(70):
        p = int(rng.integers(int(.15 * audio.SR), n - 400))
        k = np.arange(400)
        x[p:p + 400] += (rng.normal(0, 1, 400) * np.exp(-k / 35)).astype(np.float32) * rng.uniform(.3, 1)
    t = np.arange(n) / audio.SR
    return (x * .45 * np.exp(-t * 1.2)).astype(np.float32)


def fizzle():
    """El azul se «lava» a blanco: siseo que se apaga."""
    n = int(.9 * audio.SR); t = np.arange(n) / audio.SR
    nz = np.random.default_rng(9).normal(0, 1, n)
    f = 900 * np.exp(-t * 2.5) + 200
    tone = np.sin(2 * np.pi * np.cumsum(f / audio.SR)) * .5
    return ((nz * .35 + tone) * np.exp(-t * 3) * .6).astype(np.float32)


def zap():
    """Salto del electrón hacia fuera: «fiu» que sube."""
    n = int(.22 * audio.SR); t = np.arange(n) / audio.SR
    f = 500 + 2200 * (t / t[-1])
    x = np.sign(np.sin(2 * np.pi * np.cumsum(f / audio.SR))) * np.exp(-t * 6)
    return (x * .22).astype(np.float32)


audio.CUSTOM["whistle"] = (whistle, .35)
audio.CUSTOM["boom"] = (boom, .85)
audio.CUSTOM["crackle"] = (crackle, .35)
audio.CUSTOM["fizzle"] = (fizzle, .5)
audio.CUSTOM["zap"] = (zap, .35)
audio.CUSTOM["bigcrash"] = (audio.crash, .45)

# la música baja mientras se ve el átomo (se oyen las notas de la luz) y en el suspense del azul
MUSIC_DUCK = [(20.0, 38.0, .45), (45.0, 52.0, .4)]


# ---------- fondo: noche de Año Nuevo sobre la ciudad ----------
GROUND = 250
_SKY = {}


def city(tower=True):
    if tower in _SKY:
        return _SKY[tower]
    img = np.zeros((H, W, 3), np.float32); c = gfx.Canvas(img)
    vgrad(c, 0, 150, (8, 8, 30), (30, 20, 70))
    vgrad(c, 150, GROUND, (30, 20, 70), (96, 46, 110))
    rng = np.random.default_rng(1)
    for _ in range(70):
        x, y = rng.integers(0, W), rng.integers(0, 190)
        c.rect(x, y, 1, 1, LILAC if rng.random() < .5 else CREAM, float(rng.uniform(.25, .8)))
    c.disc(160, 132, 9, (255, 246, 214), .12); c.disc(160, 132, 6, (255, 246, 220))
    c.disc(162, 130, 5, (210, 200, 230), .5)
    # edificios de fondo (lejanos)
    x = 0
    while x < W:
        w_ = int(rng.integers(10, 20)); top = int(rng.integers(196, 218))
        c.rect(x, top, w_, GROUND - top, (46, 30, 86))
        x += w_
    # edificios cercanos con ventanas encendidas
    x = -4
    k = 0
    while x < W:
        w_ = int(rng.integers(16, 28)); top = int(rng.integers(206, 232))
        c.rect(x, top, w_, GROUND - top, (24, 18, 52))
        c.rect(x, top, w_, 1, (70, 50, 120))
        for yy in range(top + 4, GROUND - 2, 6):
            for xx in range(x + 2, x + w_ - 2, 4):
                if (xx * 7 + yy * 3 + k) % 9 < 4:
                    c.rect(xx, yy, 2, 3, (255, 206, 120) if (xx + yy) % 5 else (255, 150, 200), .9)
        x += w_ + 1; k += 1
    # torre con reloj (plaza)
    if tower:
        c.rect(80, 176, 20, GROUND - 176, (30, 22, 60)); c.rect(84, 166, 12, 12, (30, 22, 60))
        c.rect(89, 158, 2, 8, (30, 22, 60))
        c.disc(90, 190, 6, CREAM); c.disc(90, 190, 5, (255, 236, 190))
        c.line(90, 190, 90, 186, NIGHT, 1, 1)
    # suelo de la plaza y gente (siluetas)
    vgrad(c, GROUND, H, (40, 26, 70), (20, 14, 40))
    for i in range(24):
        px = 4 + i * 7.4 + (i % 3) * 1.5; ph = 12 + (i * 5) % 7
        c.rect(px - 2, GROUND + 18 - ph, 5, ph + 30, (14, 10, 30))
        c.disc(px + .5, GROUND + 14 - ph, 3, (14, 10, 30))
        if i % 4 == 1:
            c.line(px + 2, GROUND + 20 - ph, px + 6, GROUND + 8 - ph, (14, 10, 30), 1, 2)
    _SKY[tower] = img
    return img


# ---------- cohetes y palmeras ----------
# (inicio, duración del vuelo, x de salida, x del estallido, y del estallido, color, radio, nota)
ROCKETS = [
    (-0.8, 5.0, 96, 92, 150, C_RED, 46, 0),      # gancho: ya está subiendo en el fotograma 0
    (6.2, 2.2, 40, 52, 112, C_GREEN, 36, 2),
    (10.2, 2.2, 140, 128, 120, C_YEL, 36, 4),
    (14.2, 2.2, 70, 96, 100, C_ORA, 38, 5),
    (38.6, 2.0, 90, 90, 118, C_WASH, 40, 3),     # el primer azul se «lava» a blanco
    (46.0, 6.0, 90, 90, 166, C_BLUE, 56, 7),     # el azul bueno, subida lenta con suspense
    (53.4, 1.4, 36, 40, 150, C_RED, 30, 9),
    (54.2, 1.4, 146, 140, 140, C_GREEN, 30, 11),
    (55.0, 1.4, 60, 70, 190, C_YEL, 28, 14),
    (55.6, 1.4, 120, 118, 196, C_PINK, 28, 12),
]
WASH = 4          # índice del cohete que se vuelve blanco
BIG = 5           # índice del azul final


def rocket_trail(c, b, t0, dur, x0, x1, y1):
    u = (b - t0) / dur
    if u < 0 or u >= 1:
        return
    f = lambda v: ease_out_cubic(v) if dur < 4 else 1 - (1 - v) ** 1.6
    for k in range(14):
        v = max(0.0, u - k * .012)
        x = lerp(x0, x1, v) + math.sin(v * 20) * .6; y = lerp(GROUND - 6, y1, f(v))
        col = mix(CREAM, C_ORA, k / 14)
        c.rect(x, y, 2 if k < 2 else 1, 2 if k < 2 else 1, col, 1 - k / 14)
    x = lerp(x0, x1, u); y = lerp(GROUND - 6, y1, f(u))
    c.disc(x, y, 6, YELLOW, .25); c.disc(x, y, 2.5, CREAM)


def burst(c, b, t0, x, y, col, R, seed=0, wash=False, life=3.0):
    u = b - t0
    if u < 0 or u > life:
        return
    fade = 1 - u / life
    if wash:                                        # empieza azul y se vuelve blanco enseguida
        col = mix(C_BLUE, C_WASH, clamp01(u * 3))
    flash = math.exp(-u * 5)
    for gr, ga in ((2.0, .05), (1.5, .07), (1.0, .08)):          # el cielo se ilumina (halo suave)
        c.disc(x, y, R * gr, col, (ga * fade + .12 * flash) * (1 if not wash else .8))
    c.disc(x, y, 8 * flash + 1, CREAM, flash)
    for ring, n, rf in ((0, 48, 1.0), (1, 24, .5)):              # corona exterior y corazón interior
        for k in range(n):
            a = k * 2 * math.pi / n + seed * .37 + ring * .13 + .05 * math.sin(k * 3.1 + seed)
            rr = R * rf * (.85 + .15 * math.sin(k * 1.7 + seed))
            ccol = col if ring == 0 else mix(col, CREAM, .5)
            for tr in range(6):                      # estela de cada chispa
                v = max(0.0, u - tr * .07)
                r = rr * (1 - math.exp(-v * 3.2))
                px = x + r * math.cos(a); py = y + r * math.sin(a) * .95 + 6 * v * v
                tw = .55 + .45 * math.sin(b * 30 + k * 2.3) if u > 1.5 else 1
                cc = mix(CREAM, ccol, clamp01(v * 2.5 + .25))
                sz = 2 if tr < 2 else 1
                c.rect(px, py, sz, sz, cc, min(1, fade * 1.3) * tw * (1 - tr * .15))


def sky(c, b):
    c.img[:] = city()
    for k, (t0, dur, x0, x1, y1, col, R, _) in enumerate(ROCKETS):
        rocket_trail(c, b, t0, dur, x0, x1, y1)
        burst(c, b, t0 + dur, x1, y1, col, R, seed=k, wash=(k == WASH), life=4.0 if k == BIG else 3.0)
    if b < 3:                                       # palmeras anteriores (el fotograma 0 ya tiene color)
        burst(c, b + .9, 0, 38, 158, C_PINK, 30, seed=9)
        burst(c, b + .6, 0, 146, 150, (190, 120, 255), 28, seed=4)


# ---------- el átomo (dentro de una lupa) ----------
LX, LY, LR = 90, 132, 70
ORB = [16, 30, 42, 54]
# (beat del salto, anillo de destino, color de la luz, nota)
JUMPS = [(24.4, 1, C_RED, 0), (27.0, 1, C_RED, 0), (29.4, 1, C_RED, 0), (31.2, 3, C_GREEN, 4),
         (33.8, 2, C_YEL, 2), (35.6, 3, C_GREEN, 4)]
UP, STAY = .45, .55


def e_radius(b):
    """Radio del electrón y luz que suelta en ese instante."""
    r = ORB[0]; photon = None
    for (t, ring, col, _) in JUMPS:
        u = b - t
        if 0 <= u < UP:
            r = lerp(ORB[0], ORB[ring], ease_out_back(u / UP, 1.2))
        elif UP <= u < UP + STAY:
            r = ORB[ring] + math.sin(b * 40) * .8
        elif UP + STAY <= u < UP + STAY + .25:
            r = lerp(ORB[ring], ORB[0], (u - UP - STAY) / .25)
        if UP + STAY + .1 <= u < UP + STAY + 2.2:
            photon = (u - UP - STAY - .1, col, ring)
    return r, photon


def atom(lc, b, p):
    vgrad(lc, int(LY - LR), int(LY + LR), (26, 10, 30), (96, 32, 30))
    # llama: lenguas de calor que suben
    for k in range(26):
        x = LX - LR + (k * 37) % (2 * LR); ph = (b * 1.4 + k * .37) % 1
        y = LY + LR - ph * 2 * LR
        lc.disc(x + 3 * math.sin(b * 3 + k), y, 5 * (1 - ph) + 1, (255, 140, 60), .18 * (1 - ph))
    for r in ORB[1:]:
        lc.ring(LX, LY, r * p, 1, LILAC, .35, -180, 180)
    lc.ring(LX, LY, ORB[0] * p, 1, LILAC, .7, -180, 180)
    # núcleo
    for k in range(7):
        a = k * .9
        lc.disc(LX + 4 * math.cos(a) * p, LY + 4 * math.sin(a) * p, 3.2 * p, (255, 96, 110) if k % 2 else (120, 160, 255))
    if p < .95:
        return
    r, photon = e_radius(b)
    a = b * 2.4
    ex, ey = LX + r * math.cos(a), LY + r * math.sin(a)
    lc.disc(ex, ey, 8, (120, 220, 255), .25); lc.disc(ex, ey, 4.5, (120, 220, 255)); lc.rect(ex - 2, ey - 2, 2, 2, CREAM)
    if photon:
        u, col, ring = photon
        # onda de luz que sale disparada hacia fuera (más corta cuanto más grande el salto)
        ang = a + .3
        wl = {1: 9.0, 2: 6.5, 3: 5.0}[ring]
        d0 = ORB[ring] + u * 40
        for s in range(60):
            d = d0 - s * .8
            if d < ORB[0] - 4 or d > LR - 3:
                continue
            off = 6 * math.sin(s * .8 * 2 * math.pi / wl)
            px = LX + d * math.cos(ang) - off * math.sin(ang)
            py = LY + d * math.sin(ang) + off * math.cos(ang)
            lc.disc(px, py, 1.8, col, 1 - s / 70)
        if d0 < LR - 3:
            lc.disc(LX + d0 * math.cos(ang), LY + d0 * math.sin(ang), 7, col, .4)
        lc.disc(LX, LY, LR, col, .12 * max(0, 1 - u / 2))


def lens(c, b, a):
    if a <= 0:
        return
    pp = ease_out_back(a, 1.4) if a < 1 else 1.0
    r = LR * pp
    c.disc(LX, LY, r + 4, gfx.SHADOW, .6)
    c.disc(LX, LY, r + 3, CREAM)
    layer = np.zeros((H, W, 3), np.float32)
    atom(gfx.Canvas(layer), b, pp)
    ys, xs = np.mgrid[0:H, 0:W]
    inside = (xs - LX) ** 2 + (ys - LY) ** 2 <= r * r
    c.img[inside] = layer[inside]
    c.ring(LX, LY, r, 2, gfx.SHADOW, .5, -180, 180)
    c.line(LX + r * .72, LY + r * .72, LX + r * .72 + 16 * pp, LY + r * .72 + 16 * pp, PINK, 1, 6)
    c.rect(LX - r * .55, LY - r * .6, 3, 3, CREAM, .6)


# ---------- textos ----------
def label(c, txt, y, col=YELLOW, sc=2, t=1.0):
    p = ease_out_back(t * 3, 2.0)
    w = gfx.font.text_width(txt, sc)
    c.rect(90 - w / 2 - 7, y - 4, w + 14, 7 * sc + 9, NIGHT, a=.8 * clamp01(t * 3))
    c.text(txt, 90, y + (1 - p) * 6, col, sc, "center")


RAINBOW = [C_RED, C_ORA, C_YEL, C_GREEN, C_BLUE, C_PINK]


def hook(c, b):
    c.rect(0, 14, W, 92, NIGHT, a=.8); c.rect(0, 106, W, 2, PINK, .9)
    c.text("¿DE QUÉ", 90, 18, CREAM, 3, "center")
    x = 90 - gfx.font.text_width("COLOR", 3) / 2
    for i, ch in enumerate("COLOR"):                 # cada letra de un color, que van rotando
        col = RAINBOW[(i + int(b * 3)) % len(RAINBOW)]
        c.text(ch, x, 46, col, 3, "left")
        x += gfx.font.text_width(ch, 3) + 3
    c.text("SERÁ?", 90, 76, CREAM, 3, "center")


def thermo(c, b, a):
    """Termómetro: la temperatura tiene que quedarse en la franja justa."""
    if a <= 0:
        return
    x, y0, y1 = 160, 60, 160
    c.rect(x - 5, y0 - 4, 10, y1 - y0 + 14, NIGHT, .7 * a)
    c.rect(x - 2, y0, 4, y1 - y0, CREAM, .9 * a)
    c.rect(x - 4, y0 + 30, 8, 22, C_BLUE, .8 * a)                 # franja buena
    lvl = .55 + .12 * math.sin(b * 5) * clamp01((52 - b) / 4)
    top = lerp(y1, y0, lvl)
    c.rect(x - 1, top, 2, y1 - top, C_RED, a)
    c.disc(x, y1 + 4, 4, C_RED, a)


# ---------- composición ----------
def s_main(c, l, d, b, h_):
    oy = c.oy; c.oy = 0
    sky(c, b)
    gfx.xmas_snow(c, b, 8, .25)
    # lupa con el átomo
    la = clamp01((b - 19.6) / .8) * (1 - clamp01((b - 37.4) / .6))
    if la > 0:
        c.disc(LX, LY, 200, NIGHT, .35 * la)
        lens(c, b, la)
    thermo(c, b, clamp01((b - 46) * 3) * (1 - clamp01((b - 52.2) * 4)))
    gfx.xmas_garland(c, b)
    if b < 4:
        hook(c, b)
    elif 4.3 <= b < 8.2:
        label(c, "ESTRONCIO", 22, C_RED, 3, b - 4.3)
    elif 8.4 <= b < 12.2:
        label(c, "BARIO", 22, C_GREEN, 3, b - 8.4)
    elif 12.4 <= b < 16.2:
        label(c, "SODIO", 22, C_YEL, 3, b - 12.4)
    elif 16.4 <= b < 19.4:
        label(c, "CALCIO", 22, C_ORA, 3, b - 16.4)
    elif 20.6 <= b < 27.2:
        label(c, "ELECTRÓN", 22, (120, 220, 255), 2, b - 20.6)
    elif 27.6 <= b < 31.4:
        label(c, "¡LUZ ROJA!", 22, C_RED, 2, b - 27.6)
    elif 31.8 <= b < 37.2:
        label(c, "¡MÁS SALTO!", 22, C_GREEN, 2, b - 31.8)
    elif 37.8 <= b < 40.6:
        label(c, "¿Y EL AZUL?", 22, C_BLUE, 2, b - 37.8)
    elif 40.8 <= b < 45.6:
        label(c, "¡MUCHO CALOR!", 22, CREAM, 2, b - 40.8)
    elif 46.2 <= b < 51.8:
        label(c, "¿LO LOGRARÁ?", 22, YELLOW, 2, b - 46.2)
    elif b >= 52:
        t = b - 52
        a = clamp01(t * 4)
        c.rect(0, 14, W, 96, NIGHT, .8 * a); c.rect(0, 110, W, 2, C_BLUE, a)
        p = (1 - ease_out_back(t * 3, 2)) * 6
        c.text("¡AZUL!", 90, 18 + p, C_BLUE, 3, "center", a)
        c.text("EL MÁS", 90, 48 + p, CREAM, 3, "center", a)
        c.text("DIFÍCIL", 90, 78 + p, YELLOW, 3, "center", a)
    c.oy = oy


# ---------- portada ----------
COVER_LINES = ["¿POR QUÉ", "SON DE", "COLORES?"]
COVER_ACCENT = 2


def cover_art(c):
    c.img[:] = city(False)
    burst(c, .75, 0, 38, 222, C_RED, 30, seed=1)
    burst(c, .8, 0, 142, 218, C_GREEN, 30, seed=2)
    burst(c, .7, 0, 90, 238, C_BLUE, 30, seed=5)
    burst(c, .9, 0, 150, 40, C_YEL, 24, seed=3)
    burst(c, .9, 0, 30, 36, C_PINK, 22, seed=4)


SCENES = [
    (0, 58, None, s_main, False),
    (58, 64, None, s_outro, False),
]

SUBS = [
    (0.3, "¿DE QUÉ COLOR SERÁ?", .5), (2.4, "MIRA EL COHETE...", .5),
    (4.4, "¡ROJO! ES ESTRONCIO", .5), (6.6, "UN METAL ESCONDIDO", .5),
    (8.5, "¡VERDE! ES BARIO", .5), (10.6, "OTRO METAL...", .5),
    (12.5, "¡AMARILLO! SODIO", .5), (14.6, "EL DE LA SAL", .5),
    (16.5, "¡NARANJA! CALCIO", .5), (18.6, "PERO... ¿POR QUÉ?", .5),
    (20.6, "EL CALOR EMPUJA", .5), (22.4, "A LOS ELECTRONES", .5),
    (24.4, "SALTAN HACIA FUERA", .5), (26.4, "Y AL VOLVER...", .5),
    (28.2, "¡SUELTAN LUZ!", .4), (30.0, "SALTO PEQUEÑO: ROJO", .5),
    (32.2, "SALTO GRANDE: VERDE", .5), (34.4, "CADA METAL TIENE", .5),
    (36.2, "SUS PROPIOS SALTOS", .5),
    (38.0, "¿Y EL AZUL?", .4), (40.0, "ES DEL COBRE, PERO...", .5),
    (42.2, "¡CON MUCHO CALOR", .5), (44.0, "SE VUELVE BLANCO!", .5),
    (46.2, "NI POCO CALOR...", .5), (48.2, "NI DEMASIADO...", .5),
    (50.2, "¿LO CONSEGUIRÁ?", .5),
    (52.3, "¡AZUL!", .4), (53.8, "EL COLOR MÁS DIFÍCIL", .5),
    (56.0, "¡FELIZ 2027!", .4),
]


def _rocket_sfx():
    out = []
    for k, (t0, dur, x0, x1, y1, col, R, note) in enumerate(ROCKETS):
        tb = t0 + dur
        if t0 >= 0:
            out.append((t0, "whistle"))
            if dur > 3:                              # subida lenta: silbido repetido
                out += [(t0 + s, "whistle") for s in (2.0, 4.0)]
        out += [(tb, "boom"), (tb + .3, "crackle")]
        if k == WASH:
            out += [(tb + .25, "fizzle"), (tb + .05, f"note:{nt(7)}"), (tb + .5, f"note:{nt(3)}"),
                    (tb + .9, f"note:{nt(0)}")]
        elif k == BIG:
            out += [(tb + .05 + .35 * i, f"note:{nt(n)}") for i, n in enumerate((7, 9, 11, 14))]
            out += [(tb, "bigcrash")]
        else:
            out += [(tb + .05, f"note:{nt(note)}"), (tb + .3, f"pluck:{nt(note + 2)}")]
    return out


SFX = (
    [(0, "whoosh"), (0, "whistle"), (1.3, "whistle"), (2.6, "whistle")]
    + _rocket_sfx()
    + [(18.6, "tick"), (19.6, "whoosh"), (19.8, "sweep_up")]
    # cada salto del electrón: «fiu» hacia fuera; cada luz que suelta: una nota (más aguda cuanto más salto)
    + [(t, "zap") for (t, _, _, _) in JUMPS]
    + [(t + UP + STAY + .1, f"note:{nt(n + 2)}") for (t, _, _, n) in JUMPS]
    + [(t + UP + STAY + .35, f"pluck:{nt(n + 4)}") for (t, _, _, n) in JUMPS]
    + [(37.4, "whoosh"), (37.8, "ding")]
    # suspense: redoble que se acelera hasta el azul
    + [(46.0 + 6.0 * (1 - (1 - i / 24) ** .6), "tick") for i in range(24)]
    + [(52.3, "ding"), (56.0, "power_up")]
    + outro_sfx(58)
)
