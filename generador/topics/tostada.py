"""Tema: ¿Por qué la tostada cae siempre del lado de la mantequilla? (física; formato de 30 s)

Datos verificados (4-dic-2026):
- Robert Matthews (Eur. J. Phys., 1995; premio Ig Nobel de Física 1996): al resbalar del borde, el
  peso hace girar la tostada; desde una mesa normal (unos 75 cm) solo le da tiempo a dar más o menos
  media vuelta, así que cae con la mantequilla abajo. No es por el peso de la mantequilla
  (Wikipedia «Buttered toast phenomenon»; BBC Science Focus).
- Con una mesa de unos 3 metros daría una vuelta entera y caería con la mantequilla arriba
  (Wikipedia: «over 10 feet (3.0 m)»).
- Experimento con más de 1.000 escolares y ~21.000 tostadas: cayó del lado de la mantequilla casi
  dos de cada tres veces (BBC Science Focus).
Sin voz (no hay clave de ElevenLabs en esta ejecución): SUBS a mano.
"""
import math
import numpy as np
from engine import gfx
from engine.gfx import (W, H, CREAM, YELLOW, PINK, NIGHT, NAVY, PURPLE, LILAC, BLUE, TEAL, GREEN, DGREEN,
                        SKY1, SKY2, SKY3, WOOD, DWOOD, TILE, SHADOW, mix, clamp01, ease_in_out, ease_out_back)
from engine.outro import s_outro, outro_sfx

TITLE = "¿Por qué la tostada cae siempre del lado de la mantequilla?"
BEATS = 64
MUSIC_SEED = 20261204
MUSIC_KEY = 60
BOARD_SEED = 1204

FLOOR = 232          # línea del suelo en pantalla (fija)
TH0 = 92             # mesa normal (~75 cm) en píxeles a zoom 1
TH_TALL = TH0 * 4    # mesa de 3 m
EDGE = 100           # borde derecho de la mesa (x mundo)
WALL = (214, 190, 232)
WALL2 = (190, 162, 220)
CRUST = (170, 98, 42)
CRUMB = (238, 192, 120)
BUTTER = YELLOW
FLOOR_A = (204, 212, 236)
FLOOR_B = (120, 134, 190)

TS = 1.5            # tamaño de la tostada (exagerado para que se vea bien)
HALF = 3.2 * TS     # medio grosor: distancia del centro a la superficie

# notas de la escala (La menor sobre KEY 60 = Do: Do menor)
SCALE = [0, 2, 3, 5, 7, 8, 10, 12, 14]


def nt(k):
    return MUSIC_KEY + 12 + SCALE[k % len(SCALE)] + 12 * (k // len(SCALE))


# ---------- cámara ----------
class Cam:
    def __init__(self, c, z=1.0):
        self.c, self.z = c, z

    def X(self, x):
        return 90 + (x - 90) * self.z

    def Y(self, y):
        return FLOOR - (FLOOR - y) * self.z

    def rect(self, x, y, w, h, col, a=1.0):
        self.c.rect(self.X(x), self.Y(y), max(1, w * self.z), max(1, h * self.z), col, a)

    def disc(self, x, y, r, col, a=1.0):
        self.c.disc(self.X(x), self.Y(y), max(1, r * self.z), col, a)


# ---------- dibujo de la cocina ----------
def wall(c, b, z=1.0):
    gfx.vgrad(c, 0, FLOOR, WALL2, WALL)
    # papel pintado: florecitas en rombo
    s = max(6, 16 * z)
    j = 0
    y = FLOOR - 60 * z - s
    while y > -s:
        k0 = -int(90 / s) - 2
        for k in range(k0, -k0 + 1):
            x = 90 + k * s + (s / 2 if j % 2 else 0)
            c.rect(x, y, 2, 2, LILAC, a=0.55)
            c.rect(x, y - 2, 1, 1, PINK, a=0.35)
        y -= s; j += 1
    # zócalo de madera pintada
    zt = FLOOR - 60 * z
    c.rect(0, zt, W, FLOOR - zt, (150, 120, 196))
    c.rect(0, zt, W, max(1, 3 * z), (236, 220, 250))
    k = 0
    while k * 12 * z < W + 12:
        c.rect(90 + (k - int(90 / (12 * z)) - 1) * 12 * z, zt + 3 * z, 1, FLOOR - zt, (126, 96, 176))
        k += 1
    # rayos de sol que entran por la ventana
    for k in range(3):
        for y in range(0, FLOOR, 2):
            x = 40 + k * 26 - (FLOOR - y) * 0.45
            c.rect(x, y, 12, 2, YELLOW, a=0.07)


def window(cam, b):
    x0, y0, w, h = 106, 34, 62, 86
    cam.rect(x0 - 4, y0 - 4, w + 8, h + 8, CREAM)
    # cielo de mañana
    n = 22
    for k in range(n):
        cam.rect(x0, y0 + k * h / n, w, h / n + 1, mix(SKY1, SKY3, k / (n - 1)))
    cam.disc(x0 + 44, y0 + 58, 9, YELLOW)
    cam.disc(x0 + 44, y0 + 58, 13, YELLOW, a=0.25)
    # tejados y una antena
    for k, (dx, hh) in enumerate([(0, 18), (14, 26), (30, 14), (44, 22)]):
        cam.rect(x0 + dx, y0 + h - hh, 16, hh, PURPLE if k % 2 else NAVY)
        cam.rect(x0 + dx + 4, y0 + h - hh + 5, 3, 3, YELLOW, a=0.8)
    # nube que se mueve
    cx = x0 + 6 + (b * 1.2) % 50
    cam.rect(cx, y0 + 14, 16, 4, CREAM, a=0.85)
    cam.rect(cx + 4, y0 + 11, 8, 3, CREAM, a=0.85)
    # cruz de la ventana y cortinas
    cam.rect(x0 + w / 2 - 1, y0, 3, h, CREAM)
    cam.rect(x0, y0 + h / 2 - 1, w, 3, CREAM)
    for side in (x0 - 10, x0 + w - 2):
        cam.rect(side, y0 - 8, 12, h + 18, PINK)
        for k in range(4):
            cam.rect(side + 2 + k * 3, y0 - 8, 1, h + 18, (220, 70, 130))
    cam.rect(x0 - 14, y0 - 10, w + 28, 4, DWOOD)


def shelf(cam, b):
    cam.rect(10, 70, 76, 4, DWOOD)
    cam.rect(14, 74, 3, 6, DWOOD); cam.rect(78, 74, 3, 6, DWOOD)
    cam.rect(16, 56, 10, 14, TEAL); cam.rect(26, 59, 3, 7, TEAL)          # taza
    cam.rect(34, 52, 9, 18, PINK); cam.rect(35, 49, 7, 3, CREAM)          # bote
    cam.rect(48, 60, 12, 10, (200, 110, 60))                              # maceta
    for k, (dx, hh) in enumerate([(-2, 14), (3, 18), (8, 12), (12, 15)]):
        cam.rect(48 + dx + 2, 60 - hh, 3, hh, GREEN if k % 2 else DGREEN)
    cam.rect(66, 58, 14, 12, YELLOW); cam.rect(68, 61, 10, 2, CREAM)      # caja de galletas


def clock(cam, b):
    cam.disc(42, 112, 11, CREAM)
    cam.disc(42, 112, 9, (250, 236, 210))
    a = b * 0.25
    cam.c.line(cam.X(42), cam.Y(112), cam.X(42 + math.cos(a) * 7), cam.Y(112 + math.sin(a) * 7), NAVY)
    cam.c.line(cam.X(42), cam.Y(112), cam.X(42), cam.Y(106), NAVY)


def floor(c, z):
    s = max(4.0, 18 * z)          # baldosas que encogen con el zoom (centradas en x=90)
    rh = s * 0.5
    r = 0
    y = FLOOR
    while y < H:
        k0 = -int(90 / s) - 2
        for k in range(k0, -k0 + 1):
            col = FLOOR_A if (k + r) % 2 else FLOOR_B
            c.rect(90 + k * s, y, s + 1, rh + 1, col)
        y += rh; r += 1
    c.rect(0, FLOOR, W, 2, NAVY, a=0.5)
    for k in range(10):
        c.rect(0, H - 40 + k * 4, W, 4, NIGHT, a=0.04 * k)


def table(cam, th, b):
    top = FLOOR - th
    # sombra en el suelo
    cam.rect(-10, FLOOR - 2, 116, 4, SHADOW, a=0.35)
    # patas
    for x in (6, 86):
        cam.rect(x, top + 6, 7, th - 6, DWOOD)
        cam.rect(x + 5, top + 6, 2, th - 6, (70, 40, 22))
    # travesaño
    cam.rect(6, top + 18, 87, 3, DWOOD, a=0.9)
    # tablero + mantel de cuadros
    cam.rect(-10, top, EDGE + 10, 6, WOOD)
    cam.rect(-10, top + 4, EDGE + 10, 2, DWOOD)
    for k in range(0, EDGE + 10, 6):
        cam.rect(-10 + k, top + 6, 6, 10, BLUE if (k // 6) % 2 else CREAM)
    cam.rect(-10, top + 15, EDGE + 10, 1, NAVY, a=0.5)
    # cosas sobre la mesa: plato, taza con vapor, mantequillera
    cam.rect(16, top - 3, 26, 3, CREAM); cam.rect(20, top - 4, 18, 1, CREAM)
    cam.rect(50, top - 13, 11, 13, TEAL); cam.rect(61, top - 10, 3, 6, TEAL)
    cam.rect(51, top - 13, 9, 2, (60, 30, 20))
    for k in range(3):
        yy = top - 18 - ((b * 3 + k * 5) % 14)
        xx = 54 + math.sin(b * 1.5 + k) * 2
        cam.rect(xx, yy, 2, 2, CREAM, a=0.5 * (1 - ((b * 3 + k * 5) % 14) / 14))
    cam.rect(68, top - 6, 16, 6, CREAM); cam.rect(70, top - 9, 9, 3, BUTTER)
    cam.rect(66, top - 2, 3, 2, (180, 190, 210)); cam.rect(69, top - 2, 14, 1, (180, 190, 210))  # cuchillo
    return top


def toast(c, cam, x, y, ang, a=1.0, scale=TS):
    """Tostada vista de canto: (x, y) centro en coords de mundo, ang en grados (horario).
    La cara de arriba a 0 grados lleva la mantequilla."""
    z = cam.z * scale
    cx, cy = cam.X(x), cam.Y(y)
    hw, hh = 13 * z, 3.2 * z
    R = int(hw + 3)
    x0, y0 = int(cx - R + c.ox), int(cy - R + c.oy)
    ys, xs = np.mgrid[y0:y0 + 2 * R + 1, x0:x0 + 2 * R + 1]
    m_in = (xs >= 0) & (xs < W) & (ys >= 0) & (ys < H)
    th = math.radians(ang)
    dx = xs + 0.5 - (cx + c.ox); dy = ys + 0.5 - (cy + c.oy)
    lx = dx * math.cos(th) + dy * math.sin(th)
    ly = -dx * math.sin(th) + dy * math.cos(th)
    inside = (np.abs(lx) <= hw) & (np.abs(ly) <= hh) & m_in
    if not inside.any():
        return
    col = np.empty(lx.shape + (3,), np.float32)
    col[:] = CRUMB
    edge = (np.abs(lx) > hw - 1.6 * z) | (ly > hh - 1.4 * z)
    col[edge] = CRUST
    col[ly < -hh + 1.8 * z] = BUTTER
    ys_i, xs_i = ys[inside], xs[inside]
    c.img[ys_i, xs_i] = c.img[ys_i, xs_i] * (1 - a) + col[inside] * a


def splat(cam, x, y, k=1.0):
    for dx, w in ((-16, 4), (-10, 3), (12, 3), (17, 2)):
        cam.rect(x + dx * k, y - 1, w, 2, BUTTER, a=0.9)


def label(c, txt, y, col=YELLOW, sc=2, t=1.0):
    p = ease_out_back(t * 3, 2.0)
    w = gfx.font.text_width(txt, sc)
    c.rect(90 - w / 2 - 6, y - 4, w + 12, 7 * sc + 8 + 3 * sc, NIGHT, a=0.72 * clamp01(t * 3))
    c.text(txt, 90, y + (1 - p) * 6, col, sc, "center")


def ruler(c, x, y0, y1, txt, t):
    p = clamp01(t * 2)
    yy = y1 - (y1 - y0) * p
    c.rect(x, yy, 2, y1 - yy, CREAM)
    c.rect(x - 4, y1 - 1, 10, 2, CREAM)
    if p >= 1:
        c.rect(x - 4, y0, 10, 2, CREAM)
        k = 0
        while y0 + k * 8 < y1:
            c.rect(x - 2, y0 + k * 8, 3, 1, CREAM); k += 1
        w = gfx.font.text_width(txt, 2)
        ym = (y0 + y1) / 2 - 8
        c.rect(x - 10 - w - 4, ym - 3, w + 8, 20, NIGHT, a=0.75)
        c.text(txt, x - 10, ym, YELLOW, 2, "right")


def kitchen(c, b, z=1.0, th=TH0):
    cam = Cam(c, z)
    wall(c, b, z)
    window(cam, b)
    shelf(cam, b)
    clock(cam, b)
    floor(c, z)
    top = table(cam, th, b)
    return cam, top


XMARK = ["#.....#", ".#...#.", "..#.#..", "...#...", "..#.#..", ".#...#.", "#.....#"]
CHECK = ["......#", ".....#.", "....#..", "#..#...", ".##....", "..#...."]

# ---------- física de las caídas ----------
A0 = 25.0


def fall1(b):
    """Caída desde 75 cm: beats 8..18. Devuelve (x, y, ángulo) en mundo."""
    p = clamp01((b - 8) / 10)
    top = FLOOR - TH0
    return EDGE + 1 + 12 * p, top - HALF + (TH0) * p * p, A0 + (180 - A0) * p


def fall2(b, top, half=HALF):
    p = clamp01((b - 35) / 11)
    return EDGE + 1 + 22 * p, top - half + (FLOOR - top) * p * p, A0 + (360 - A0) * p


def tip_angle(b):
    """Balanceo en el borde antes de caer (beats 0..8)."""
    if b < 4:
        return 4 + math.sin(b * math.pi) * 2
    k = int(b - 4)
    base = [6, 10, 15, 21][min(3, k)]
    return base + math.sin((b % 1) * math.pi) * 3


# ---------- escenas ----------
def s_main(c, l, d, b, h):
    if b < 30:
        cam, top = kitchen(c, b)
        if b < 8:
            ang = tip_angle(b)
            toast(c, cam, EDGE - 8 + 5 * clamp01((b - 4) / 4), top - HALF, ang)
        else:
            x, y, ang = fall1(b)
            if b < 18:
                # estela de movimiento
                for k in (1, 2):
                    xx, yy, aa = fall1(b - k * 0.35)
                    toast(c, cam, xx, yy, aa, a=0.22 / k)
            toast(c, cam, x, min(y, FLOOR - HALF), ang)
            if b >= 18:
                splat(cam, x, FLOOR)
        # etiquetas (una cada vez)
        if b < 4:
            hook(c, b)
        elif 18.5 <= b < 24.5:
            if b < 24:
                for k, q in enumerate((0.3, 0.55, 0.8)):
                    xx, yy, aa = fall1(8 + q * 10)
                    toast(c, cam, xx, yy, aa, a=0.3)
            label(c, "MEDIA VUELTA", 54, YELLOW, 2, b - 18.5)
        elif 24.5 <= b < 30:
            ruler(c, 156, top, FLOOR, "75 CM", b - 24.5)
        return
    if b < 52:
        # plano 2: la cámara se aleja y la mesa crece hasta 3 m
        q = ease_in_out((b - 30.5) / 3.5)
        z = 1 + (0.45 - 1) * q
        th = TH0 + (TH_TALL - TH0) * q
        cam, top = kitchen(c, b, z, th)
        big = TS / max(0.6, z) ** 0.5      # al alejarse, la tostada encoge menos que la cocina
        if b < 31:
            x, y, ang = fall1(18)
            toast(c, cam, x, FLOOR - HALF, ang, a=1 - (b - 30) * 1.0)
        if b < 35:
            if b >= 31:
                toast(c, cam, EDGE - 8, top - HALF * big / TS, 5 + max(0, b - 34) * 18, a=clamp01(b - 31), scale=big)
            if 33 <= b < 35:
                ruler(c, 158, cam.Y(top), FLOOR, "3 M", b - 33)
        else:
            x, y, ang = fall2(b, top, 3.2 * big)
            if b < 46:
                for k in (1, 2):
                    xx, yy, aa = fall2(b - k * 0.35, top, 3.2 * big)
                    toast(c, cam, xx, yy, aa, a=0.22 / k, scale=big)
            toast(c, cam, x, min(y, FLOOR - 3.2 * big), ang, scale=big)
            if 42 <= b < 46.5:
                label(c, "¡VUELTA ENTERA!", 30, YELLOW, 2, b - 42)
            if b >= 46:
                tw = b - 46
                for k in range(6):
                    a = k * math.pi / 3 + tw
                    r = 10 + tw * 8
                    c.rect(cam.X(x) + math.cos(a) * r, cam.Y(FLOOR - 4) - abs(math.sin(a)) * r, 2, 2, YELLOW,
                           a=clamp01(1 - tw / 4))
                if b >= 46.5:
                    label(c, "¡SALVADA!", 30, GREEN, 3, b - 46.5)
        return
    # desenlace: vuelta a la mesa normal; tres tostadas en el suelo
    cam, top = kitchen(c, b)
    spots = [(38, 180, 52.4), (90, 180, 53.4), (142, 360, 54.4)]
    for k, (x, ang, t0) in enumerate(spots):
        if b >= t0:
            p = clamp01((b - t0) / 0.5)
            y = (FLOOR - 90) + (90 - HALF) * p * p
            toast(c, cam, x, y, ang - 120 * (1 - p))
            if p >= 1:
                if ang == 180:
                    splat(cam, x, FLOOR, 0.8)
                    c.sprite(XMARK, x - 7, FLOOR - 28, {"#": PINK}, 2)
                else:
                    c.sprite(CHECK, x - 7, FLOOR - 28, {"#": GREEN}, 2)
    if b >= 55.3:
        t = b - 55.3
        p = ease_out_back(t * 3, 2.0)
        c.rect(0, 30, W, 54, NIGHT, a=0.72 * clamp01(t * 3))
        c.text("CASI 2 DE 3", 90, 36 + (1 - p) * 6, YELLOW, 2, "center")
        c.text("¡BOCABAJO!", 90, 60 + (1 - p) * 6, PINK, 2, "center")


def hook(c, b):
    """Fotograma 0: la pregunta, grande y legible desde el primer instante."""
    c.rect(0, 14, W, 100, NIGHT, a=0.72)
    c.rect(0, 114, W, 2, PINK, a=0.9)
    pulse = math.exp(-(b % 1) * 5)
    c.text("¿DE QUÉ", 90, 22, CREAM, 3, "center")
    c.text("LADO", 90, 52, CREAM, 3, "center")
    c.ox = round(math.sin(b * 40) * 1.5 * pulse)
    c.text("CAERÁ?", 90, 82, mix(YELLOW, CREAM, pulse * 0.3), 3, "center")
    c.ox = 0


# ---------- portada ----------
COVER_LINES = ["¿POR QUÉ", "CAE", "BOCABAJO?"]
COVER_ACCENT = 2


def cover_art(c):
    cam, top = kitchen(c, 12.0)
    for k in (1, 2, 3):
        xx, yy, aa = fall1(16.6 - k * 0.7)
        toast(c, cam, xx, yy, aa, a=0.3 / k, scale=1.8)
    x, y, ang = fall1(16.6)
    toast(c, cam, x, y, ang, scale=1.8)
    # flecha de giro
    for k in range(10):
        a = math.radians(-20 + k * 12)
        c.rect(cam.X(x) + math.cos(a) * 30, cam.Y(y) + math.sin(a) * 30, 2, 2, PINK)


SCENES = [
    (0, 58, None, s_main, False),
    (58, 64, None, s_outro, False),
]

SUBS = [
    (0.0, "¿SIEMPRE CAE", 0.6), (2.0, "DEL LADO MALO?", 0.6),
    (4.0, "TOSTADA CON", 0.6), (5.4, "MANTEQUILLA...", 0.6), (6.8, "¡AL BORDE!", 0.5),
    (8.3, "SE INCLINA", 0.6), (10.3, "Y GIRA", 0.6), (12.3, "MIENTRAS CAE...", 0.6),
    (18.0, "¡PLAF!", 0.5),
    (20.0, "NO ES CULPA DE", 0.5), (22.0, "LA MANTEQUILLA", 0.5),
    (24.5, "ES LA MESA:", 0.5), (26.0, "MIDE UNOS 75 CM", 0.5), (28.0, "Y SOLO DA PARA", 0.5),
    (29.3, "MEDIA VUELTA", 0.5),
    (30.8, "¿Y SI MIDIERA", 0.6), (32.6, "TRES METROS?", 0.6),
    (35.3, "CAE MÁS RATO...", 0.6), (38.5, "GIRA MÁS...", 0.6), (42.0, "¡VUELTA ENTERA!", 0.5),
    (46.6, "¡MANTEQUILLA", 0.5), (47.6, "ARRIBA!", 0.5),
    (49.0, "PERO TU MESA", 0.5), (50.5, "NO MIDE 3 M", 0.5),
    (52.3, "ASÍ QUE CAE", 0.5), (54.0, "BOCABAJO CASI", 0.5), (55.5, "2 DE CADA 3", 0.5),
]


def _notes_fall1():
    out = []
    for k, A in enumerate((45, 90, 135)):
        p = (A - A0) / (180 - A0)
        out.append((8 + 10 * p, f"note:{nt(k)}"))
    return out


def _notes_fall2():
    out = []
    for k in range(7):
        A = 45 * (k + 1)
        p = (A - A0) / (360 - A0)
        out.append((35 + 11 * p, f"note:{nt(k)}"))
    return out


SFX = (
    [(0, f"note:{nt(4)}"), (0.5, f"note:{nt(7)}"), (2, "tick"), (3, "tick")]
    + [(4 + k, f"pluck:{nt(k) - 12}") for k in range(4)]
    + [(8, "slide")] + _notes_fall1()
    + [(18, "splat"), (18.05, "thud"), (18.6, "power_down"), (18.6, "blip_up")]
    + [(20, "blip"), (22, "blip"), (24.6, "sweep_fast"), (26, "ding")]
    + [(29.3, "blip_up"), (30.1, "whoosh"), (30.8, "sweep_up"), (32.2, "sweep_up"), (33.1, "ding")]
    + [(34, "tick"), (34.5, "tick"), (35, "slide")] + _notes_fall2()
    + [(46, "thud"), (46.05, f"note:{nt(7)}"), (46.5, "power_up"), (47.6, "ding")]
    + [(49, "blip"), (50.5, "blip")]
    + [(52.0, "whoosh"), (52.9, "splat"), (53.9, "splat"), (54.9, f"note:{nt(7)}"), (55.3, "ding")]
    + outro_sfx(58)
)
