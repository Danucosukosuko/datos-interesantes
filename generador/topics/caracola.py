"""Tema: ¿Por qué suena el mar dentro de una caracola? (sonido; formato de 30 s)

Datos verificados (11-dic-2026):
- No es el mar: la caracola amplifica el ruido de alrededor (y algo del propio cuerpo); su cavidad
  resuena y refuerza unas frecuencias, y ese «shhh» se parece al de las olas (Wikipedia «Seashell
  resonance»: «created from ambient noise in the surrounding environment by the processes of
  reverberation»; Mental Floss «Why do shells sound like the ocean?»).
- Un vaso vacío o la mano ahuecada sobre la oreja dan casi el mismo sonido (Wikipedia: «any resonant
  cavity, such as an empty cup or a hand clasped to the ear»; Mental Floss: «Put an empty glass over
  your ear [...] the sound you hear will be just about the same»).
- Cada cavidad amplifica frecuencias distintas según su tamaño y forma (Mental Floss); cuanto más
  grande es el hueco, más grave resuena (física básica de resonadores).
Sin voz (no hay clave de ElevenLabs en esta ejecución): SUBS a mano.
"""
import math
from engine import gfx
from engine.gfx import (W, H, CREAM, YELLOW, PINK, NIGHT, NAVY, PURPLE, LILAC, BLUE, TEAL, GREEN, DGREEN,
                        SKY1, SKY2, SKY3, WOOD, DWOOD, SHADOW, mix, clamp01, ease_in_out, ease_out_back,
                        ease_out_cubic)
from engine.outro import s_outro, outro_sfx

TITLE = "¿Por qué suena el mar dentro de una caracola?"
BEATS = 64
MUSIC_SEED = 20261211
MUSIC_KEY = 52
BOARD_SEED = 1211

SCALE = [0, 2, 3, 5, 7, 8, 10, 12, 14, 15, 17, 19]


def nt(k):
    return MUSIC_KEY + 12 + SCALE[k % len(SCALE)] + 12 * (k // len(SCALE))


SHELL = (246, 160, 176)
SHELL_D = (206, 104, 140)
SHELL_L = (255, 226, 212)
SKIN = (246, 198, 164)
SKIN_D = (214, 150, 120)
WALL_T = (62, 52, 120)
WALL_B = (104, 78, 158)
SEA = (40, 120, 210)
SEA_L = (110, 190, 240)
FOAM = (236, 248, 255)
DESK = 200


# ---------- piezas ----------
def shell(c, x, y, s=1.0, a=1.0, glow=0.0):
    """Caracola vista de lado, con la boca hacia la izquierda. (x, y) = centro del cuerpo."""
    if glow > 0:
        c.disc(x, y, 26 * s, YELLOW, a=0.18 * glow)
        c.disc(x, y, 20 * s, YELLOW, a=0.18 * glow)
    # aguja (espiral exterior) hacia la derecha y arriba
    for dx, dy, r in ((24, -11, 3.0), (20, -9, 4.5), (15, -6, 6.5)):
        c.disc(x + dx * s, y + dy * s, r * s, SHELL, a)
        c.disc(x + dx * s + r * 0.3 * s, y + dy * s - r * 0.3 * s, r * 0.45 * s, SHELL_L, a * 0.5)
    c.disc(x, y, 14 * s, SHELL, a)
    c.disc(x + 3 * s, y - 4 * s, 7 * s, (255, 196, 204), a * 0.6)
    # vueltas de la espiral
    for r in (11, 8, 5):
        c.ring(x + 4 * s, y - 1 * s, r * s, max(1, s), SHELL_D, a * 0.8, -170, 60)
    # pinchitos
    for k in range(5):
        c.disc(x - 6 * s + k * 6 * s, y - 13 * s + abs(k - 2) * 1.2 * s, 1.6 * s, SHELL_L, a)
    # boca nacarada
    for k in range(8):
        yy = y - 8 * s + k * 2.4 * s
        c.disc(x - 10 * s - math.sin(k / 7 * math.pi) * 2 * s, yy, 4.2 * s, SHELL_L, a)
    for k in range(6):
        yy = y - 5 * s + k * 2.2 * s
        c.disc(x - 9 * s - math.sin(k / 5 * math.pi) * 2 * s, yy, 2.0 * s, (226, 112, 150), a)


def glass(c, x, y, s=1.0, a=1.0):
    """Vaso de lado, con la boca hacia la izquierda."""
    w, h = 34 * s, 26 * s
    c.rect(x - w / 2, y - h / 2, w, h, LILAC, a=0.45 * a)
    c.rect(x - w / 2, y - h / 2, w, 2 * s, CREAM, a=0.8 * a)
    c.rect(x - w / 2, y + h / 2 - 2 * s, w, 2 * s, CREAM, a=0.8 * a)
    c.rect(x + w / 2 - 3 * s, y - h / 2, 3 * s, h, CREAM, a=0.9 * a)
    c.rect(x - w / 2, y - h / 2 + 2 * s, 2 * s, h - 4 * s, CREAM, a=0.6 * a)
    c.rect(x - w / 2 + 6 * s, y - h / 2 + 4 * s, 12 * s, 2 * s, CREAM, a=0.5 * a)   # brillo


def snow(c, b, y1=None, x0=0, x1=W, y0=0, n=26, a=0.8):
    y1 = H if y1 is None else y1
    for k in range(n):
        sp = 3 + (k * 7) % 5
        x = x0 + ((k * 37) % 97) / 97 * (x1 - x0) + math.sin(b * 0.8 + k) * 3
        y = y0 + ((k * 53 + b * sp * 2) % (y1 - y0))
        c.rect(x, y, 2 if k % 3 else 1, 2 if k % 3 else 1, CREAM, a=a)


def window(c, b, x0=106, y0=30, w=62, h=92, car=None):
    c.rect(x0 - 4, y0 - 4, w + 8, h + 8, DWOOD)
    gfx.vgrad(c, y0, y0 + h, NIGHT, PURPLE, x0, x0 + w)
    c.disc(x0 + 46, y0 + 18, 7, CREAM)
    c.disc(x0 + 49, y0 + 16, 6, PURPLE, a=0.9)               # luna creciente
    for k, (dx, hh) in enumerate([(0, 26), (13, 38), (28, 20), (42, 32)]):
        c.rect(x0 + dx, y0 + h - hh, 15, hh, NAVY if k % 2 else (52, 44, 100))
        c.rect(x0 + dx, y0 + h - hh, 15, 2, CREAM, a=0.7)    # nieve en los tejados
        for j in range(2):
            c.rect(x0 + dx + 3 + j * 6, y0 + h - hh + 7, 3, 3, YELLOW, a=0.85 if (k + j) % 3 else 0.3)
    if car is not None:                                     # coche que pasa
        cx = x0 - 30 + car * (w + 60)
        c.rect(cx, y0 + h - 9, 22, 6, PINK)
        c.rect(cx + 5, y0 + h - 13, 12, 4, PINK)
        c.rect(cx + 20, y0 + h - 8, 3, 2, YELLOW)
        c.disc(cx + 5, y0 + h - 3, 2, NIGHT); c.disc(cx + 17, y0 + h - 3, 2, NIGHT)
    snow(c, b, y0 + h, x0, x0 + w, y0, n=14)
    c.rect(x0 + w / 2 - 1, y0, 3, h, DWOOD)
    c.rect(x0, y0 + h / 2 - 1, w, 3, DWOOD)


def poster(c, b, x0=12, y0=52, w=62, h=50):
    """Foto del verano: la playa donde se cogió la caracola."""
    c.rect(x0 - 3, y0 - 3, w + 6, h + 6, CREAM)
    gfx.vgrad(c, y0, y0 + 24, SKY1, SKY2, x0, x0 + w)
    c.disc(x0 + 46, y0 + 11, 6, YELLOW)
    for k in range(4):
        yy = y0 + 24 + k * 4
        c.rect(x0, yy, w, 4, mix(SEA_L, SEA, k / 3))
        off = (b * 6 + k * 9) % 14
        for j in range(5):
            c.rect(x0 + off + j * 14 - 7, yy, 5, 1, FOAM, a=0.8)
    c.rect(x0, y0 + 40, w, 10, (246, 214, 150))
    c.rect(x0 + 8, y0 + 31, 2, 11, DWOOD); c.rect(x0 + 2, y0 + 30, 14, 3, PINK)   # sombrilla
    c.rect(x0 + 2, y0 + 30, 4, 3, CREAM)


def lamp(c, b):
    c.disc(30, 160, 46, YELLOW, a=0.07)
    c.disc(30, 160, 30, YELLOW, a=0.08)
    c.rect(26, 150, 3, 50, NAVY)
    c.rect(18, 196, 20, 4, NAVY)
    c.rect(14, 136, 28, 14, TEAL)
    c.rect(14, 148, 28, 2, (30, 120, 120))
    c.rect(20, 150, 16, 4, YELLOW, a=0.8)


def room(c, b, car=None):
    gfx.vgrad(c, 0, DESK, WALL_T, WALL_B)
    for k in range(0, W, 12):                               # rayas del papel pintado
        c.rect(k, 0, 1, DESK, LILAC, a=0.12)
    poster(c, b)
    window(c, b, car=car)
    lamp(c, b)
    # escritorio
    c.rect(0, DESK, W, 8, WOOD)
    c.rect(0, DESK + 6, W, 2, DWOOD)
    gfx.vgrad(c, DESK + 8, H, (70, 44, 30), (36, 22, 20))
    c.rect(130, DESK - 22, 8, 22, GREEN); c.rect(128, DESK - 24, 12, 3, DGREEN)   # libros
    c.rect(139, DESK - 18, 8, 18, BLUE); c.rect(148, DESK - 20, 7, 20, PINK)
    c.rect(0, DESK + 8, W, 3, SHADOW, a=0.4)


def head(c, b, bob=0.0):
    """Cabeza de perfil (mirando a la izquierda) con gorro de lana; la oreja en (62, 150)."""
    hx, hy = -6, 150 + bob
    c.disc(hx, hy, 74, SKIN)
    c.disc(hx + 10, hy + 20, 60, SKIN_D, a=0.18)
    # pelo
    c.disc(hx + 6, hy - 40, 60, (92, 54, 40))
    c.disc(hx - 4, hy + 4, 64, SKIN)
    # gorro de lana a rayas
    for k in range(6):
        col = PINK if k % 2 == 0 else CREAM
        c.ring(hx, hy - 6, 62 + k * 4, 4, col, 1.0, -100, -10)
    # oreja
    ex, ey = 62, 150 + bob
    c.disc(ex, ey - 8, 12, SKIN)
    c.disc(ex - 1, ey + 8, 11, SKIN)
    c.ring(ex, ey - 6, 8, 2, SKIN_D, 1.0, -200, 70)
    c.disc(ex - 1, ey + 2, 3.5, (150, 90, 80))
    c.disc(ex + 2, ey + 13, 4, SKIN_D, a=0.4)


def bubble(c, b, cx, cy, r, content, a=1.0):
    """Bocadillo de pensamiento con dibujo dentro (content(c, x0, y0, x1, y1, inside))."""
    if a <= 0:
        return
    for k, (dx, dy, rr) in enumerate(((-r * 0.9, r * 1.35, 3), (-r * 0.6, r * 1.05, 5))):
        c.disc(cx + dx, cy + dy, rr, CREAM, a)
    c.disc(cx, cy, r + 2, CREAM, a)
    c.disc(cx, cy, r - 1, NIGHT, a)
    content(c, cx, cy, r - 2, a)


def sea_in(c, cx, cy, r, a, b=0.0):
    """Mar dentro de un círculo."""
    for y in range(int(cy - r), int(cy + r) + 1, 2):
        dy = y - cy
        if abs(dy) >= r:
            continue
        half = math.sqrt(r * r - dy * dy)
        f = (y - (cy - r)) / (2 * r)
        if f < 0.45:
            col = mix(SKY3, SKY2, f / 0.45)
        else:
            col = mix(SEA_L, SEA, (f - 0.45) / 0.55)
        c.rect(cx - half, y, 2 * half, 2, col, a)
    if True:
        c.disc(cx + r * 0.35, cy - r * 0.2, r * 0.18, YELLOW, a)
    for k in range(4):                                       # olas que rompen
        yy = cy + r * 0.05 + k * r * 0.2
        dy = yy - cy
        if abs(dy) >= r:
            continue
        half = math.sqrt(r * r - dy * dy)
        off = (b * (8 + k * 3) + k * 13) % 18
        x = cx - half + off - 18
        while x < cx + half - 4:
            if x > cx - half:
                c.rect(x, yy, 7, 2, FOAM, a * 0.9)
            x += 18


def house_in(c, cx, cy, r, a, b=0.0):
    """Ruidos de casa dentro de un círculo (para el desenlace)."""
    c.disc(cx, cy, r, (52, 44, 100), a)
    fridge(c, cx - r * 0.55, cy - 6, 0.6, a)
    clock_icon(c, cx + 2, cy - r * 0.45, 0.55, b, a)
    tv(c, cx + r * 0.45, cy + 4, 0.6, b, a)
    car_icon(c, cx - 4, cy + r * 0.55, 0.55, a)


def fridge(c, x, y, s=1.0, a=1.0):
    c.rect(x - 9 * s, y - 16 * s, 18 * s, 32 * s, (200, 226, 236), a)
    c.rect(x - 9 * s, y - 4 * s, 18 * s, 1.5 * s, (120, 150, 180), a)
    c.rect(x + 5 * s, y - 13 * s, 1.5 * s, 6 * s, (120, 150, 180), a)
    c.rect(x + 5 * s, y, 1.5 * s, 8 * s, (120, 150, 180), a)
    c.rect(x - 5 * s, y - 12 * s, 4 * s, 4 * s, PINK, a)      # imán


def clock_icon(c, x, y, s=1.0, b=0.0, a=1.0):
    c.disc(x, y, 10 * s, CREAM, a)
    c.disc(x, y, 8 * s, (250, 236, 210), a)
    ang = b * 1.6
    c.line(x, y, x + math.cos(ang) * 6 * s, y + math.sin(ang) * 6 * s, NAVY, a)
    c.line(x, y, x, y - 5 * s, NAVY, a)


def tv(c, x, y, s=1.0, b=0.0, a=1.0):
    c.rect(x - 13 * s, y - 9 * s, 26 * s, 18 * s, NAVY, a)
    gfx_col = mix(TEAL, PINK, 0.5 + 0.5 * math.sin(b * 3))
    c.rect(x - 11 * s, y - 7 * s, 22 * s, 14 * s, gfx_col, a)
    c.rect(x - 6 * s, y - 3 * s, 4 * s, 4 * s, YELLOW, a)
    c.rect(x - 3 * s, y + 9 * s, 6 * s, 3 * s, NAVY, a)


def car_icon(c, x, y, s=1.0, a=1.0):
    c.rect(x - 12 * s, y - 3 * s, 24 * s, 7 * s, PINK, a)
    c.rect(x - 6 * s, y - 8 * s, 12 * s, 5 * s, PINK, a)
    c.rect(x - 4 * s, y - 7 * s, 8 * s, 3 * s, SKY2, a)
    c.disc(x - 7 * s, y + 4 * s, 2.5 * s, NIGHT, a)
    c.disc(x + 7 * s, y + 4 * s, 2.5 * s, NIGHT, a)


def heart(c, x, y, s=1.0, a=1.0):
    c.disc(x - 3 * s, y - 2 * s, 3.4 * s, PINK, a)
    c.disc(x + 3 * s, y - 2 * s, 3.4 * s, PINK, a)
    for k in range(6):
        w = (12 - k * 2) * s
        c.rect(x - w / 2, y - 1 * s + k * s, w, s + 0.5, PINK, a)


def waves_to(c, x0, y0, x1, y1, t, col, a=1.0):
    """Ondas (arcos) que viajan de (x0, y0) a (x1, y1); t = tiempo local en beats."""
    ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
    for k in range(3):
        f = ((t * 0.9 + k / 3) % 1.0)
        x = x0 + (x1 - x0) * f
        y = y0 + (y1 - y0) * f
        c.ring(x, y, 4 + f * 3, 2, col, a * (1 - f * 0.5), ang - 50, ang + 50)


def label(c, txt, y, col=YELLOW, sc=2, t=1.0):
    p = ease_out_back(t * 3, 2.0)
    w = gfx.font.text_width(txt, sc)
    c.rect(90 - w / 2 - 6, y - 4, w + 12, 7 * sc + 8 + 3 * sc, NIGHT, a=0.78 * clamp01(t * 3))
    c.text(txt, 90, y + (1 - p) * 6, col, sc, "center")


def hook(c, b):
    """Fotograma 0: la pregunta, grande y legible desde el primer instante."""
    c.rect(0, 10, W, 72, NIGHT, a=0.78)
    c.rect(0, 82, W, 2, PINK, a=0.9)
    pulse = math.exp(-(b % 1) * 5)
    c.text("¿SE OYE", 90, 18, CREAM, 3, "center")
    c.ox = round(math.sin(b * 40) * 1.2 * pulse)
    c.text("EL MAR?", 90, 48, mix(YELLOW, CREAM, pulse * 0.3), 3, "center")
    c.ox = 0


# ---------- escenas ----------
EAR = (64, 152)      # boca de la oreja (plano cercano)
MOUTH = (84, 152)    # boca de la caracola pegada a la oreja
SOURCES = [          # (beat, posición, dibujo)
    (18.3, (148, 196), "fridge"),
    (20.3, (150, 66), "car"),
    (22.3, (104, 34), "clock"),
    (23.6, (150, 128), "tv"),
    (25.0, (34, 196), "heart"),
]


def draw_source(c, kind, x, y, s, b, a):
    if kind == "fridge":
        fridge(c, x, y, s, a)
    elif kind == "car":
        car_icon(c, x, y, s, a)
    elif kind == "clock":
        clock_icon(c, x, y, s, b, a)
    elif kind == "tv":
        tv(c, x, y, s, b, a)
    else:
        heart(c, x, y, s * (1 + 0.15 * math.exp(-(b % 1) * 6)), a)


def closeup_bg(c, b, z=1.0):
    gfx.vgrad(c, 0, H, (48, 40, 102), (96, 70, 150))
    for k in range(0, W, 12):
        c.rect(k, 0, 1, H, LILAC, a=0.1)
    window(c, b, 112, 10, 56, 70, car=((b - 20.0) / 3.0) if 20 <= b < 23 else None)
    snow(c, b, n=10, a=0.25)


def s_main(c, l, d, b, h):
    # ----- plano 1: la habitación (0-8) -----
    if b < 8:
        room(c, b)
        lift = ease_in_out((b - 5) / 3)
        sx = 92 - 30 * lift * 0
        sy = DESK - 14 - 60 * lift
        shell(c, sx, sy, 1.6 + 0.4 * lift, glow=0.6 if b < 4 else 0.3)
        # «shhh»: ondas suaves que salen de la boca
        for k in range(3):
            f = (b * 0.7 + k / 3) % 1
            c.ring(sx - 18, sy, 6 + f * 26, 2, SEA_L, 0.6 * (1 - f), 120, 240)
        if b < 4:
            hook(c, b)
        return
    # ----- plano 2: la caracola en la oreja (8-28) -----
    if b < 28:
        closeup_bg(c, b)
        head(c, b, bob=math.sin(b * 0.6) * 1.0)
        slide = ease_out_cubic((b - 8) / 1.2)
        glow = 0.0
        if b >= 18:
            glow = 0.4 + 0.4 * math.exp(-((b - 18) % 1) * 3)
        shell(c, MOUTH[0] + 10 + (1 - slide) * 70, MOUTH[1], 1.4, glow=glow)
        # bocadillo con el mar (10-14.5), pinchado a las 14.5
        if 10 <= b < 15.5:
            a = clamp01((b - 10) * 2) if b < 14.5 else clamp01(1 - (b - 14.5) * 2)
            r = 30 * (1 + (b - 14.5) * 0.6 if b >= 14.5 else 1)
            bubble(c, b, 118, 94, r, lambda cc, x, y, rr, aa: sea_in(cc, x, y, rr, aa, b), a)
        if 14.5 <= b < 17.8:
            label(c, "¡NO ES EL MAR!", 34, PINK, 2, b - 14.5)
        # los ruidos de alrededor entran en la caracola
        for t0, (x, y), kind in SOURCES:
            if b >= t0:
                p = ease_out_back((b - t0) * 3, 2.0)
                draw_source(c, kind, x, y, 1.0 * max(0.2, p), b, clamp01((b - t0) * 4))
                waves_to(c, x, y, MOUTH[0] + 4, MOUTH[1] - 2, b - t0, YELLOW if kind != "heart" else PINK, 0.85)
        return
    # ----- plano 3: dentro de la caracola, el ruido resuena (28-40) -----
    if b < 40:
        spiral_scene(c, b)
        return
    # ----- plano 4: la prueba del vaso y el tamaño (40-52) -----
    if b < 46.3:
        closeup_bg(c, b)
        head(c, b, bob=math.sin(b * 0.6) * 1.0)
        out = ease_in_out((b - 40) / 1.2)
        inn = ease_out_cubic((b - 41.6) / 1.0)
        if b < 41.6:
            shell(c, MOUTH[0] + 10 + out * 90, MOUTH[1], 1.4)
        else:
            glass(c, MOUTH[0] + 8 + (1 - inn) * 80, MOUTH[1], 1.3)
        if b >= 43.6:
            a = clamp01((b - 43.6) * 2)
            bubble(c, b, 118, 94, 30, lambda cc, x, y, rr, aa: sea_in(cc, x, y, rr, aa, b), a)
        if 42.0 <= b < 46.3:
            label(c, "¡Y UN VASO!", 34, YELLOW, 2, b - 42.0)
        return
    if b < 52:
        size_scene(c, b)
        return
    # ----- desenlace (52-58) -----
    room(c, b)
    shell(c, 92, DESK - 14, 1.6, glow=0.5)
    t = b - 52
    morph = clamp01((t - 1.2) / 1.0)
    a_sea = 1 - morph
    if a_sea > 0:
        bubble(c, b, 96, 118, 36, lambda cc, x, y, rr, aa: sea_in(cc, x, y, rr, aa, b), a_sea)
    if morph > 0:
        bubble(c, b, 96, 118, 36, lambda cc, x, y, rr, aa: house_in(cc, x, y, rr, aa, b), morph)
    if b >= 54.5:
        tt = b - 54.5
        p = ease_out_back(tt * 3, 2.0)
        c.rect(0, 12, W, 62, NIGHT, a=0.8 * clamp01(tt * 3))
        c.rect(0, 74, W, 2, PINK, a=0.9 * clamp01(tt * 3))
        c.text("¡EL MAR ERA", 90, 18 + (1 - p) * 6, CREAM, 2, "center")
        c.text("TU CASA!", 90, 42 + (1 - p) * 6, YELLOW, 3, "center")


def spiral_pt(th, cx=92, cy=140, k=0.16, r0=5.0):
    r = r0 * math.exp(k * th)
    return cx + r * math.cos(th), cy + r * math.sin(th), r


TH_MAX = 4 * math.pi + 0.6
BOUNCES = [28.8 + k * 1.05 for k in range(9)]


def spiral_scene(c, b):
    gfx.vgrad(c, 0, H, NIGHT, (70, 40, 110))
    snow(c, b, n=16, a=0.18)
    t = b - 28
    zoom = 0.75 + 0.25 * ease_out_cubic(t / 1.5)
    # concha cortada: relleno nacarado
    cx, cy = 92, 140
    c.disc(cx, cy, 66 * zoom, (252, 206, 206))
    c.disc(cx - 10 * zoom, cy - 14 * zoom, 40 * zoom, (255, 226, 220), a=0.6)
    # pared en espiral
    n = 260
    for i in range(n):
        th = TH_MAX * i / (n - 1)
        x, y, r = spiral_pt(th)
        x = cx + (x - cx) * zoom; y = cy + (y - cy) * zoom
        c.disc(x, y, max(1.2, 1.6 + r * 0.05) * zoom, SHELL_D)
    # borde exterior
    c.ring(cx, cy, 66 * zoom, 3, SHELL_D, 1.0, -180, 180)
    # boca abierta a la izquierda
    xo, yo, _ = spiral_pt(TH_MAX)
    # ruido que entra y rebota hacia dentro
    if b >= 28.6:
        p = clamp01((b - 28.6) / 9.5)
        th = TH_MAX * (1 - p)
        for k in range(6):
            thk = th + k * 0.18
            if thk > TH_MAX:
                continue
            x, y, r = spiral_pt(thk, k=0.16, r0=5.0)
            # entre dos paredes: un poco hacia dentro
            x2, y2, _ = spiral_pt(thk - 2 * math.pi) if thk > 2 * math.pi else (cx, cy, 0)
            mx = x * 0.5 + x2 * 0.5; my = y * 0.5 + y2 * 0.5
            mx = cx + (mx - cx) * zoom; my = cy + (my - cy) * zoom
            c.disc(mx, my, (3.2 - k * 0.4) * (1 + p), YELLOW, a=0.9 - k * 0.13)
        # cada rebote: destello que crece (la resonancia refuerza)
        for k, bb in enumerate(BOUNCES):
            if bb <= b < bb + 1.0:
                f = b - bb
                thk = TH_MAX * (1 - clamp01((bb - 28.6) / 9.5))
                x, y, _ = spiral_pt(thk)
                x = cx + (x - cx) * zoom; y = cy + (y - cy) * zoom
                c.ring(x, y, 3 + f * (8 + k * 2), 2, YELLOW, (1 - f) * 0.9, -180, 180)
    # medidor de volumen que sube con cada rebote
    lvl = sum(1 for bb in BOUNCES if b >= bb)
    for k in range(9):
        on = k < lvl
        col = mix(GREEN, PINK, k / 8)
        c.rect(150 + 0, 216 - k * 9, 18, 7, col if on else NAVY, a=1.0 if on else 0.5)
    c.rect(146, 222, 26, 2, CREAM, a=0.6)
    if b >= 36.5:
        label(c, "¡RESUENA!", 30, YELLOW, 3, b - 36.5)


def size_scene(c, b):
    room(c, b)
    c.rect(0, 0, W, DESK, NIGHT, a=0.35)
    t = b - 46.3
    big_a = clamp01(t * 3)
    small_a = clamp01((b - 49.3) * 3)
    # caracola grande (izquierda) y pequeña (derecha)
    gb = math.exp(-((b - 46.5) % 1.5) * 2) if b < 49.5 else 0.2
    gs = math.exp(-((b - 49.5) % 0.75) * 3) if b >= 49.5 else 0.0
    shell(c, 58, DESK - 22, 2.0, a=big_a, glow=gb * big_a)
    shell(c, 134, DESK - 10, 0.9, a=small_a if small_a > 0 else 0.35, glow=gs)
    # ondas: grave (larga y lenta) y aguda (corta y rápida)
    if b >= 46.5:
        a = 0.9 if b < 49.5 else 0.35
        for x in range(10, 108, 2):
            y = 96 + math.sin((x + b * 10) / 13) * 12
            c.rect(x, y, 2, 2, SEA_L, a)
    if b >= 49.5:
        for x in range(100, 172, 2):
            y = 126 + math.sin((x + b * 22) / 3.2) * 6
            c.rect(x, y, 2, 2, YELLOW, 0.95)
    if 46.6 <= b < 49.5:
        label(c, "GRAVE", 30, SEA_L, 3, b - 46.6)
    elif b >= 49.6:
        label(c, "AGUDO", 30, YELLOW, 3, b - 49.6)


# ---------- portada ----------
COVER_LINES = ["¿SE OYE", "EL MAR?"]
COVER_ACCENT = 1


def cover_art(c):
    room(c, 6.0)
    c.rect(0, 0, W, H, NIGHT, a=0.15)
    shell(c, 108, DESK + 22, 2.4, glow=0.8)
    bubble(c, 6.0, 64, 172, 30, lambda cc, x, y, rr, aa: sea_in(cc, x, y, rr, aa, 6.0), 1.0)


SCENES = [
    (0, 58, None, s_main, False),
    (58, 64, None, s_outro, False),
]

SUBS = [
    (0.0, "¿DE VERDAD SE OYE", 0.6), (2.0, "EL MAR AQUÍ DENTRO?", 0.6),
    (4.0, "LA CARACOLA DE", 0.6), (5.2, "AQUEL VERANO...", 0.6),
    (6.6, "TE LA ACERCAS", 0.6), (8.4, "A LA OREJA...", 0.6),
    (10.0, "Y SUENA:", 0.6), (11.2, "SHHHHH...", 0.8),
    (12.8, "¿SON LAS OLAS?", 0.6),
    (14.6, "¡PUES NO!", 0.6),
    (16.0, "ES EL RUIDO", 0.5), (17.0, "DE ALREDEDOR:", 0.5),
    (18.3, "LA NEVERA...", 0.6), (20.3, "LOS COCHES...", 0.6),
    (22.3, "EL RELOJ,", 0.6), (23.6, "LA TELE...", 0.6), (25.0, "¡Y HASTA TU CUERPO!", 0.5),
    (28.2, "DENTRO DE LA", 0.5), (29.3, "CONCHA REBOTA", 0.5),
    (31.0, "Y UNOS TONOS", 0.5), (32.4, "SE HACEN", 0.5), (33.4, "MÁS FUERTES", 0.5),
    (35.0, "SE LLAMA", 0.5), (36.0, "RESONANCIA", 0.5),
    (38.2, "Y SUENA", 0.5), (39.0, "A OLAS", 0.5),
    (40.2, "¿LA PRUEBA?", 0.6),
    (41.8, "PON UN VASO", 0.5), (42.9, "EN LA OREJA", 0.5),
    (44.2, "¡TAMBIÉN", 0.5), (45.0, "SUENA A MAR!", 0.5),
    (46.6, "CARACOLA GRANDE:", 0.5), (48.0, "SONIDO GRAVE", 0.5),
    (49.6, "PEQUEÑA:", 0.5), (50.4, "MÁS AGUDO", 0.5),
    (52.2, "EL MAR DE", 0.5), (53.2, "LA CARACOLA...", 0.5),
    (54.6, "¡ERA EL RUIDO", 0.5), (55.8, "DE TU CASA!", 0.5),
]

SFX = (
    [(0, "sea"), (0.05, f"note:{nt(4)}"), (0.5, f"note:{nt(7)}"), (2, "tick"), (3, "tick")]
    + [(4 + k * 0.5, f"pluck:{nt(k)}") for k in range(4)]                 # «la de aquel verano»
    + [(5.0, "whoosh"), (6.6, "sweep_up")]
    + [(8.0, "whoosh"), (9.2, "thud")]                                   # se la acerca a la oreja
    + [(10.0, "sea"), (10.2, f"note:{nt(2)}"), (11.6, "sea"), (12.8, f"note:{nt(4)}")]
    + [(14.5, "error"), (14.55, "power_down")]                           # ¡no es el mar!
    + [(16.0, "whoosh")]
    + [(18.3, "hum"), (20.3, "whoosh"), (22.3, "tick"), (22.8, "tick"), (23.3, "tick"),
       (23.6, "bits"), (25.0, "thud"), (25.45, "thud"), (26.0, "thud"), (26.45, "thud")]
    + [(t0 + 0.9, f"note:{nt(k)}") for k, (t0, _, _) in enumerate(SOURCES)]   # cada ruido que entra: una nota
    + [(28.0, "sweep_fast"), (28.6, "slide")]
    + [(bb, f"note:{nt(k)}") for k, bb in enumerate(BOUNCES)]           # cada rebote: una nota más aguda
    + [(36.5, "power_up"), (37.6, "sea"), (39.2, "ding")]
    + [(40.2, "blip"), (40.4, "whoosh"), (41.6, "slide"), (42.6, "tick"), (42.7, "ding")]
    + [(43.6, "sea"), (44.2, f"note:{nt(7)}"), (45.0, f"note:{nt(9)}")]
    + [(46.5, f"note:{nt(0) - 12}"), (48.0, f"note:{nt(0) - 12}")]       # grande: grave
    + [(49.5 + k * 0.75, f"note:{nt(11)}") for k in range(4)]           # pequeña: aguda
    + [(52.0, "whoosh"), (52.2, "sea"), (53.2, "sweep_up"), (54.5, "ding"), (54.6, f"note:{nt(7)}"),
       (55.8, f"note:{nt(11)}")]
    + outro_sfx(58)
)
