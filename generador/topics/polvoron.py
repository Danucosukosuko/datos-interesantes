"""Tema: ¿Por qué el polvorón se deshace en la boca? (cocina; serie navideña; formato de 30 s)

Datos verificados (23-dic-2026):
- RAE (citada por Directo al Paladar): polvorón = «torta [...] de harina, manteca y azúcar, cocida en horno
  fuerte y que se deshace en polvo al comerla»; el nombre viene de «polvo» (partículas de un sólido).
- Ingredientes básicos: harina de trigo, manteca de cerdo y azúcar glas (Maldita Ciencia); el polvorón suele
  llevar almendra (Maldita; Directo al Paladar).
- La grasa recubre la harina y le impide absorber agua, lo que frena la formación de gluten: la masa queda
  «corta» y se desmorona (IFST, «Fats and oils: shortening»; Wikipedia, «Shortcrust pastry»: harina recubierta
  de grasa = textura «crumbly»; el azúcar también frena el gluten y la masa «breaks up easily in the mouth»).
- Las masas fuertes y elásticas (pan) llevan poca o ninguna grasa (Exploratorium).
- La harina del polvorón se tuesta (Directo al Paladar: tostar la harina le quita humedad).
- Mucha gente lo aplasta antes de abrirlo (Ondavasca, 21-dic-2026, aunque una experta en protocolo lo
  desaconseja). Apretarlo compacta las partículas: el vídeo lo cuenta como costumbre, no como regla.
- Estepa (Sevilla) produce unos 15 millones de kilos de mantecados y polvorones por campaña (Alimarket, sep-2026;
  Europa Press, 2024): solo se usa en el texto.
Sin voz (no hay clave de ElevenLabs en esta ejecución): SUBS a mano.
"""
import math
import numpy as np
from PIL import Image, ImageDraw
from engine import gfx, audio
from engine.gfx import (W, H, CREAM, YELLOW, PINK, NIGHT, NAVY, PURPLE, LILAC, BLUE, TEAL, GREEN, DGREEN,
                        SKY2, WOOD, DWOOD, mix, clamp01, ease_in_out, ease_out_back, ease_out_cubic, lerp, vgrad)
from engine.outro import s_outro, outro_sfx

TITLE = "¿Por qué el polvorón se deshace en la boca?"
BEATS = 64
XMAS = True
MUSIC_SEED = 20261223
MUSIC_KEY = 57
BOARD_SEED = 1223

SCALE = [0, 2, 4, 5, 7, 9, 11, 12, 14, 16, 17, 19, 21, 23, 24]


def nt(k):
    return MUSIC_KEY + 12 + SCALE[max(0, min(k, len(SCALE) - 1))]


POLV = (228, 184, 122)
POLV_D = (176, 120, 72)
POLV_DD = (126, 80, 52)
POLV_L = (248, 222, 172)
FLOUR = (238, 222, 190)
FLOUR_D = (196, 172, 132)
TOAST = (214, 160, 98)
TOAST_D = (160, 104, 62)
LARD = (255, 246, 226)
WATER = (90, 170, 255)
GLUTEN = (255, 206, 84)
PLATE = (226, 230, 248)
PLATE_D = (164, 172, 218)
CLOTH = (170, 36, 62)
CLOTH_D = (120, 22, 50)
SKIN = (248, 196, 160)
SKIN_D = (214, 150, 120)
SLEEVE = (40, 132, 98)
SLEEVE_D = (24, 92, 72)
PAPER = (246, 236, 226)
PAPER_D = (206, 190, 196)
PRINT = (220, 60, 80)

CX, CY = 90, 186          # centro de la cara de arriba del polvorón (plano corto)
RX, RY, TH = 40, 13, 15   # radios y grosor


# ---------- sonidos propios ----------
def crumble(n, dur, bright, seed):
    """Desmoronarse: muchos golpecitos sordos de arena (granitos que se sueltan)."""
    def make():
        rng = np.random.default_rng(seed)
        N = int((dur + .1) * audio.SR)
        out = np.zeros(N)
        for _ in range(n):
            t0 = dur * rng.beta(1.2, 2.6)
            m = int(rng.uniform(.003, .012) * audio.SR)
            t = np.arange(m) / audio.SR
            g = rng.normal(0, 1, m) * np.exp(-t * rng.uniform(300, 700))
            g = np.convolve(g, np.ones(3) / 3, "same") * rng.uniform(.3, 1)
            i = int(t0 * audio.SR)
            out[i:i + m] += g[:max(0, N - i)]
        t = np.arange(N) / audio.SR
        out = out / (np.abs(out).max() + 1e-6)
        k = max(1, int(audio.SR / bright))
        out = np.convolve(out, np.ones(k) / k, "same")
        out = out / (np.abs(out).max() + 1e-6)
        out += .5 * np.sin(2 * np.pi * np.cumsum(90 * np.exp(-t * 10) + 50) / audio.SR) * np.exp(-t * 14)
        return (out * .8).astype(np.float32)
    return make


def puff():
    """¡Puf! de polvo: soplido de ruido suave que se abre."""
    n = int(.55 * audio.SR); t = np.arange(n) / audio.SR
    x = np.random.default_rng(4).normal(0, 1, n)
    x = np.convolve(x, np.ones(18) / 18, "same")
    return (x * np.exp(-t * 6) * (1 - np.exp(-t * 80)) * 3.2).astype(np.float32)


def paper(seed):
    """Crujido de papel de seda."""
    def make():
        rng = np.random.default_rng(seed)
        n = int(.32 * audio.SR); out = np.zeros(n)
        for _ in range(40):
            i = int(rng.uniform(0, .26) * audio.SR); m = int(.004 * audio.SR)
            out[i:i + m] += rng.normal(0, 1, m) * rng.uniform(.2, 1)
        t = np.arange(n) / audio.SR
        return (out * np.sin(np.pi * t / t[-1]) * .7).astype(np.float32)
    return make


def drop():
    """Gota que cae: «plic» con altura que sube."""
    n = int(.12 * audio.SR); t = np.arange(n) / audio.SR
    f = 700 + 1600 * t / t[-1]
    return (np.sin(2 * np.pi * np.cumsum(f) / audio.SR) * np.exp(-t * 30) * .9).astype(np.float32)


def boing():
    n = int(.45 * audio.SR); t = np.arange(n) / audio.SR
    f = 180 + 90 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 5)
    return (np.sin(2 * np.pi * np.cumsum(f) / audio.SR) * np.exp(-t * 6) * .9).astype(np.float32)


audio.CUSTOM["crumble"] = (crumble(260, .7, 2400, 7), 1.0)
audio.CUSTOM["crumb_s"] = (crumble(30, .16, 3000, 9), .55)
audio.CUSTOM["puff"] = (puff, .7)
audio.CUSTOM["drop"] = (drop, .45)
audio.CUSTOM["boing"] = (boing, .5)
for _k in range(3):
    audio.CUSTOM[f"paper{_k}"] = (paper(20 + _k), .55)
    audio.CUSTOM[f"crack{_k}"] = (crumble(14, .06, 4500, 40 + _k), .6)

MUSIC_DUCK = [(4.4, 10.5, .35), (8.8, 11.5, .15), (36, 39.6, .3), (41.5, 46.5, .35), (49.2, 51, .25)]


# ---------- utilidades ----------
def poly(c, pts, col, a=1.0):
    im = Image.new("L", (W, H), 0)
    ImageDraw.Draw(im).polygon([(x + c.ox, y + c.oy) for x, y in pts], fill=255)
    m = np.asarray(im) > 0
    c.img[m] = c.img[m] * (1 - a) + np.array(col, np.float32) * a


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


def capsule(c, x0, y0, x1, y1, r, col, a=1.0):
    n = int(max(abs(x1 - x0), abs(y1 - y0)) / 2) + 1
    for i in range(n + 1):
        f = i / n
        c.disc(lerp(x0, x1, f), lerp(y0, y1, f), r, col, a)


def zoom(c, z, cx, cy, dx=0, dy=0):
    xs = np.clip(np.round((np.arange(W) - dx - cx) / z + cx), 0, W - 1).astype(int)
    ys = np.clip(np.round((np.arange(H) - dy - cy) / z + cy), 0, H - 1).astype(int)
    c.img[:] = c.img[ys][:, xs]


def label(c, txt, y, col=YELLOW, sc=2, t=1.0):
    p = ease_out_back(t * 3, 2.0)
    w = gfx.font.text_width(txt, sc)
    c.rect(90 - w / 2 - 7, y - 4, w + 14, 10 * sc + 8, NIGHT, a=.8 * clamp01(t * 3))
    c.text(txt, 90, y + (1 - p) * 6, col, sc, "center")


# ---------- el salón ----------
_BG = None
TREE = (160, 178, 120)


def background():
    global _BG
    if _BG is not None:
        return _BG
    img = np.zeros((H, W, 3), np.float32); c = gfx.Canvas(img)
    vgrad(c, 0, 172, (44, 30, 92), (104, 58, 128))                  # pared
    for j in range(9):                                              # papel pintado de rombos
        for i in range(8):
            x = i * 24 + (12 if j % 2 else 0); y = 8 + j * 20
            c.sprite(["..#..", ".#.#.", "#...#", ".#.#.", "..#.."], x, y, {"#": LILAC}, 1, .18)
    # ventana con la noche nevada
    c.rect(6, 34, 62, 92, DWOOD); c.rect(9, 37, 56, 86, (18, 22, 70))
    vgrad(c, 37, 123, (16, 18, 62), (60, 54, 140), 9, 65)
    for k in range(18):
        c.rect(10 + (k * 23) % 54, 40 + (k * 31) % 60, 1, 1, CREAM, .5 + .4 * (k % 2))
    c.disc(50, 56, 8, (255, 244, 214)); c.disc(47, 54, 2, (226, 206, 180))
    for x in range(9, 65):                                         # tejados y nieve de fuera
        hh = 14 + 6 * math.sin(x * .2) + (8 if 24 < x < 40 else 0)
        c.rect(x, 123 - hh, 1, hh, (40, 36, 96)); c.rect(x, 123 - hh, 1, 2, (200, 204, 246))
        if 26 < x < 38 and (x % 4 == 0):
            c.rect(x, 123 - hh + 5, 2, 3, (255, 210, 110))
    c.rect(36, 37, 2, 86, DWOOD); c.rect(9, 78, 56, 2, DWOOD)
    c.rect(3, 124, 68, 5, WOOD); c.rect(3, 128, 68, 2, DWOOD)
    for k in range(5):                                              # velas en el alféizar
        c.rect(14 + k * 12, 116, 3, 8, CREAM); c.disc(15 + k * 12, 114, 2, YELLOW)
    # lámpara cálida
    c.disc(110, 20, 46, (255, 180, 110), .08); c.disc(110, 20, 26, (255, 200, 130), .1)
    c.rect(108, 0, 3, 12, NAVY); poly(c, [(98, 12), (122, 12), (128, 24), (92, 24)], (236, 140, 90))
    c.rect(92, 24, 36, 2, (255, 220, 150))
    # árbol de Navidad
    x0, yb, th = TREE
    c.rect(x0 - 5, yb - 8, 10, 12, DWOOD)
    for lay in range(4):
        top = yb - th + lay * 26; hh = 42
        for k in range(hh):
            hw = 3 + (10 + lay * 7.5) * k / hh + (1.5 if k % 7 > 4 else 0)
            c.rect(x0 - hw, top + k, 2 * hw, 1, mix((26, 100, 76), (60, 156, 98), .5 + .5 * math.sin(k * .45)))
            c.rect(x0 + hw * .3, top + k, hw * .7, 1, (16, 58, 66), .4)
    for k in range(9):                                              # bolas del árbol
        lay = k % 4; f = ((k * 37) % 10) / 10
        hw = 9 + lay * 7.5
        c.disc(x0 - hw * .8 + 1.6 * hw * f, yb - th + lay * 26 + 34, 3, gfx.XMAS_COLS[k % 5])
        c.rect(x0 - hw * .8 + 1.6 * hw * f - 1, yb - th + lay * 26 + 32, 1, 1, CREAM)
    # mesa con mantel
    vgrad(c, 172, H, CLOTH, CLOTH_D)
    for k in range(0, 200, 16):                                     # mantel de cuadros
        c.rect(k - 20 + 0, 172, 5, H - 172, (46, 120, 84), .35)
    for y in range(180, H, 18):
        c.rect(0, y, W, 4, (46, 120, 84), .3)
        c.rect(0, y + 8, W, 1, CREAM, .12)
    c.rect(0, 172, W, 3, (210, 70, 90))
    # cosas de la mesa: bandeja con más polvorones, vaso de leche, figuritas
    ell(c, 30, 182, 26, 7, (210, 170, 70)); ell(c, 30, 181, 23, 5.5, (240, 208, 110))
    for k in range(4):
        wx = 16 + k * 9
        ell(c, wx, 178, 5, 3, PAPER); c.rect(wx - 7, 177, 2, 3, gfx.XMAS_COLS[k % 5]); c.rect(wx + 5, 177, 2, 3, gfx.XMAS_COLS[k % 5])
        c.rect(wx - 2, 177, 4, 1, PRINT)
    _BG = img
    return img


def tree_lights(c, b):
    x0, yb, th = TREE
    for k in range(12):
        lay = k % 4; f = ((k * 53) % 11) / 11
        hw = 8 + lay * 7.5
        x = x0 - hw * .9 + 1.8 * hw * f; y = yb - th + lay * 26 + 24 + 8 * f
        on = (k + int(b * 2)) % 3 != 0
        col = gfx.XMAS_COLS[(k + 2) % 5]
        if on:
            c.disc(x, y, 4, col, .28)
        c.rect(x - 1, y - 1, 2, 2, col if on else mix(col, NIGHT, .5))
    y = yb - th - 2
    g = .5 + .5 * math.sin(b * math.pi)
    c.disc(x0, y, 8 + 2 * g, YELLOW, .2)
    c.sprite(["...#...", "...#...", "#######", ".#####.", "..###..", ".##.##.", ".#...#."], x0 - 5, y - 6, {"#": YELLOW}, 1.5)


def salon(c, b):
    c.img[:] = background()
    tree_lights(c, b)
    for k in range(5):                                              # llamitas de las velas
        c.disc(15 + k * 12, 113 + .6 * math.sin(b * 9 + k), 3, YELLOW, .25)


def plate(c):
    ell(c, 92, 218, 76, 19, (90, 20, 50), .5)                       # sombra
    ell(c, 90, 212, 74, 18, PLATE_D); ell(c, 90, 210, 72, 16, PLATE)
    ell(c, 90, 211, 54, 11, (206, 212, 240)); ell(c, 90, 210, 52, 10, PLATE)
    for k in range(18):                                             # cenefa azul
        a = k / 18 * 2 * math.pi
        c.rect(90 + 63 * math.cos(a) - 1, 210 + 13 * math.sin(a), 3, 2, BLUE, .8)
    c.rect(40, 204, 14, 2, CREAM, .7)


# ---------- el polvorón ----------
DOTS = [((k * 37) % 73 / 73 * 2 - 1, (k * 53) % 41 / 41 * 2 - 1) for k in range(70)]
CRACKS = [[(0, 0), (-8, 2), (-15, 1), (-24, 5), (-31, 4)],
          [(0, 0), (6, 4), (14, 3), (21, 7), (30, 6)],
          [(0, 0), (-3, 5), (-9, 9), (-12, 12)],
          [(0, 0), (4, -4), (11, -6), (19, -9)],
          [(0, 0), (-6, -4), (-14, -6), (-22, -8)],
          [(0, 0), (2, 6), (6, 10), (9, 12)]]


def polvoron(c, cx, cy, sq=0.0, crack=0.0, compact=0.0, hue=None):
    """Polvorón ovalado visto en 3/4: cara de arriba en (cx, cy)."""
    top = hue or POLV
    th = TH - 2 * compact
    ell(c, cx, cy + th, RX, RY, POLV_DD)                            # cara de abajo
    c.rect(cx - RX, cy, 2 * RX + 1, th, POLV_D)
    for k in range(7):                                              # textura del canto
        c.rect(cx - RX + 4 + k * 11, cy + 3 + (k % 3) * 3, 3, 2, POLV_DD, .6)
        c.rect(cx - RX + 8 + k * 11, cy + 6 + (k % 2) * 4, 2, 2, POLV_L, .35)
    ell(c, cx, cy, RX, RY, top)                                     # cara de arriba
    ell(c, cx - 6, cy - 3, RX - 12, RY - 5, mix(top, POLV_L, .5))
    for dx, dy in DOTS:                                             # azúcar glas
        if dx * dx + dy * dy < .85:
            c.rect(cx + dx * RX * .9, cy + dy * RY * .8, 1 + (abs(dx * 7) % 1 > .6), 1, CREAM, .85)
    if compact > 0:                                                 # huellas de apretar con el papel
        for k in range(5):
            c.line(cx - 26 + k * 12, cy - 6, cx - 22 + k * 12, cy + 7, POLV_D, .35 * compact)
    if sq > 0:                                                      # hundido bajo el pulgar
        ell(c, cx + 6, cy - 1, 11 + 4 * sq, 4 + 2 * sq, POLV_D, .45 * min(1, sq * 1.4))
    if crack > 0:
        for k, cr in enumerate(CRACKS):
            n = len(cr) - 1
            reach = clamp01(crack * 1.6 - k * .12) * n
            for i in range(int(math.ceil(reach))):
                f = min(1, reach - i)
                x0, y0 = cr[i]; x1, y1 = cr[i + 1]
                x1, y1 = lerp(x0, x1, f), lerp(y0, y1, f)
                c.line(cx + 6 + x0, cy + y0 * .9, cx + 6 + x1, cy + y1 * .9, (96, 56, 40), 1, 2)
                c.line(cx + 7 + x0, cy + 1 + y0 * .9, cx + 7 + x1, cy + 1 + y1 * .9, POLV_L, .5)


def hand(c, out=0.0, press=0.0, open_=0.0):
    """Mano que entra por la derecha: pulgar encima del polvorón, dedos debajo."""
    dx = out * 120; dy = -out * 30
    tx, ty = CX + 6 + dx, CY - 8 + press * 5 + dy - open_ * 14
    # dedos por debajo (detrás)
    for k in range(3):
        capsule(c, 146 + dx, 198 + k * 5 + dy, CX + 20 - k * 6 + dx, CY + TH + 3 + k * 3 + dy, 6, SKIN_D)
        capsule(c, 146 + dx, 197 + k * 5 + dy, CX + 20 - k * 6 + dx, CY + TH + 2 + k * 3 + dy, 4.5, SKIN)
    # manga de jersey navideño y puño
    poly(c, [(162 + dx, 162 + dy), (190, 140 + dy), (190, 240 + dy), (170 + dx, 222 + dy)], SLEEVE)
    for k in range(6):
        y = 166 + k * 11 + dy
        c.rect(170 + dx + k, y, 14, 2, CREAM, .55)
        c.sprite(["#.#", ".#.", "#.#"], 172 + dx + k + (k % 2) * 5, y + 4, {"#": PINK}, 1, .9)
    poly(c, [(158 + dx, 164 + dy), (166 + dx, 160 + dy), (174 + dx, 222 + dy), (166 + dx, 226 + dy)], (230, 216, 200))
    for k in range(8):
        c.rect(160 + dx + k * 1.2, 168 + k * 7 + dy, 8, 2, (196, 180, 170))
    # palma
    c.disc(150 + dx, 188 + dy, 19, SKIN_D); c.disc(150 + dx, 187 + dy, 18, SKIN)
    c.disc(156 + dx, 182 + dy, 10, mix(SKIN, CREAM, .25))
    # pulgar (con contorno, nudillo y uña)
    capsule(c, 144 + dx, 177 + dy, tx, ty, 8.5, SKIN_D)
    capsule(c, 144 + dx, 176 + dy, tx, ty - 1, 7.2, SKIN)
    capsule(c, 142 + dx, 172 + dy, tx + 4, ty - 5, 2.2, mix(SKIN, CREAM, .35), .8)
    c.line(tx + 18, ty - 6, tx + 20, ty + 4, SKIN_D, .9)
    ell(c, tx + 1, ty - 3, 5.5, 3.6, (214, 150, 140))
    ell(c, tx + 1, ty - 4, 4.5, 2.6, (255, 226, 214))
    c.rect(tx - 2, ty - 6, 3, 1, CREAM, .9)


# ---------- explosión de polvo ----------
BREAK = 9.5
CHUNKS = [(-26, 0, 9, 6), (-10, -3, 11, 7), (8, -2, 10, 6), (24, 1, 9, 6), (-18, 8, 8, 5), (2, 9, 9, 5), (18, 9, 7, 5)]
LAND = [BREAK + .9 + k * .32 for k in range(len(CHUNKS))]


def chunk_pos(k, b):
    x0, y0, w, h = CHUNKS[k]
    t = (b - BREAK); tl = LAND[k] - BREAK
    vx = x0 * .9
    if b < LAND[k]:
        f = t / tl
        return CX + x0 + vx * f, CY + y0 - 14 * math.sin(math.pi * f * .7) + (26 - y0 * .4) * f * f, w, h
    return CX + x0 + vx, CY + y0 + 26 - y0 * .4 - 14 * math.sin(math.pi * .7), w, h


def crumbs(c, b):
    for k in range(len(CHUNKS)):
        x, y, w, h = chunk_pos(k, b)
        ell(c, x, y + h * .5, w, h * .7, POLV_D)
        ell(c, x, y, w, h * .6, POLV)
        c.rect(x - 2, y - 1, 2, 1, CREAM, .8)
    t = b - BREAK
    pile = clamp01(t * .8)
    ell(c, CX + 2, 204, 46 * pile, 6 * pile, POLV_L, .9)
    for k in range(40):
        f = ((k * 41) % 100) / 100
        c.rect(CX - 44 + f * 88, 202 + (k * 7) % 6 - 2, 2, 1, POLV_D if k % 3 else CREAM, .7 * pile)


def dust(c, b, t0, cx, cy, n=160, spread=1.0, a0=1.0):
    t = b - t0
    if t < 0 or t > 7:
        return
    for k in range(n):
        an = (k * 2.399) % (2 * math.pi); sp = (.3 + ((k * 37) % 100) / 100) * spread
        r = 70 * sp * (1 - math.exp(-t * 2.2))
        x = cx + math.cos(an) * r * 1.2 + math.sin(t * 1.3 + k) * 3 * t
        y = cy + math.sin(an) * r * .55 - 10 * t * (k % 3 == 0) + 4 * t * (k % 3 == 1)
        a = clamp01(1 - t / (4 + (k % 4))) * a0
        q = 1 + (k % 5 == 0)
        c.rect(x, y, q, q, (CREAM, POLV_L, FLOUR)[k % 3], a * .9)
    c.disc(cx, cy, 40 * (1 - math.exp(-t * 3)), POLV_L, .35 * clamp01(1 - t / 2.5) * a0)


def scene_break(c, b):
    salon(c, b)
    plate(c)
    if b < BREAK:
        press = clamp01((b - 4.6) / 4.6)
        trem = .6 * math.sin(b * 40) * (b > 4.4)
        c.ox = round(trem * press)
        polvoron(c, CX, CY, sq=.3 + .7 * press, crack=clamp01((b - 5) / 4.3))
        hand(c, press=.3 + .9 * press)
        c.ox = 0
    else:
        crumbs(c, b)
        hand(c, press=1.2, open_=clamp01((b - BREAK) * 2), out=ease_in_out((b - BREAK - 1.2) / 2.2))
        dust(c, b, BREAK, CX + 6, CY + 2)
    gfx.xmas_snow(c, b, 16, .5)


# ---------- dentro: pan contra polvorón ----------
PA, PB = (40, 136), (146, 242)


def grains(top, toast=False):
    out = []
    for j in range(3):
        for i in range(5):
            x = 20 + i * 35 + (12 if j % 2 else 0) - (8 if j % 2 and i == 4 else 0)
            y = top + (36 + j * 24 if toast else 30 + j * 26) + ((i * 7 + j * 3) % 5 - 2)
            out.append((x, y, 9 + (i + j) % 3))
    return out


GA = grains(PA[0])
GB = grains(PB[0], True)
GLUE = [(a, b_) for a in range(15) for b_ in range(a + 1, 15)
        if math.hypot(GA[a][0] - GA[b_][0], GA[a][1] - GA[b_][1]) < 42]
WET = [21.6, 22.1, 22.6, 23.1]          # gotas en el pan
LINK = [23.6 + k * .3 for k in range(8)]   # hilos de gluten (en tandas)
COAT = [27.6 + k * .45 for k in range(3)]  # manteca, fila a fila
BOUNCE = [30.6, 31.1, 31.6, 32.1]       # gotas que resbalan en la manteca
PRESS_B = 35.8
POP = [36.4 + k * .2 for k in range(15)]


def grain(c, x, y, r, col, dcol, a=1.0):
    c.disc(x + 1, y + 2, r, dcol, a)
    c.disc(x, y, r, col, a)
    c.disc(x - r * .3, y - r * .35, r * .45, mix(col, CREAM, .5), a)
    c.rect(x + r * .2, y + r * .1, 2, 2, dcol, .7 * a)


def panel(c, P, col0, col1):
    vgrad(c, P[0], P[1], col0, col1)
    c.frame(4, P[0], 172, P[1] - P[0], CREAM, 1, .35)


def drop_shape(c, x, y, a=1.0):
    c.disc(x, y, 4, WATER, a); poly(c, [(x - 3, y - 1), (x + 3, y - 1), (x, y - 9)], WATER, a)
    c.rect(x - 2, y - 2, 2, 2, CREAM, .8 * a)


def micro(c, b):
    vgrad(c, 0, H, (30, 22, 70), (24, 54, 120))
    for k in range(12):
        c.disc((k * 47 + 13) % 180, 20 + (k * 71) % 280, 8 + k % 6, gfx.XMAS_COLS[k % 5], .08)
    # --- PAN (arriba)
    panel(c, PA, (70, 44, 110), (52, 40, 112))
    sqA = 0.0
    if 26.2 <= b < 28.4:                                            # se aprieta y vuelve (elástico)
        t = b - 26.2
        sqA = .35 * math.sin(math.pi * min(1, t / .8)) if t < .8 else -.12 * math.sin((t - .8) * 9) * math.exp(-(t - .8) * 3)
    yb = PA[1] - 8
    posA = [(x, yb - (yb - y) * (1 - sqA), r) for x, y, r in GA]
    wet = clamp01((b - WET[0]) * .8)
    for n, (a_, b_) in enumerate(GLUE):
        t0 = LINK[n % len(LINK)]
        f = clamp01((b - t0) * 2.5)
        if f <= 0:
            continue
        x0, y0, _ = posA[a_]; x1, y1, _ = posA[b_]
        xe, ye = lerp(x0, x1, f), lerp(y0, y1, f)
        m = 7
        for i in range(m):                                          # hilo ondulado
            u0, u1 = i / m, (i + 1) / m
            w0 = 2 * math.sin(u0 * math.pi * 3 + b * 3); w1 = 2 * math.sin(u1 * math.pi * 3 + b * 3)
            nx, ny = -(ye - y0), (xe - x0); nl = math.hypot(nx, ny) or 1
            c.line(lerp(x0, xe, u0) + nx / nl * w0, lerp(y0, ye, u0) + ny / nl * w0,
                   lerp(x0, xe, u1) + nx / nl * w1, lerp(y0, ye, u1) + ny / nl * w1, GLUTEN, .95, 2)
    for x, y, r in posA:
        grain(c, x, y, r, mix(FLOUR, (200, 210, 236), .35 * wet), FLOUR_D)
    for k, t0 in enumerate(WET):                                    # gotas de agua
        t = b - (t0 - .6)
        if 0 <= t < .6:
            gx, gy, _ = GA[(k * 4 + 2) % 15]
            drop_shape(c, gx, lerp(PA[0] + 4, gy - 8, t / .6))
        elif 0 <= t < 1.2:
            gx, gy, _ = GA[(k * 4 + 2) % 15]
            c.ring(gx, gy, 6 + (t - .6) * 22, 1.5, WATER, 1 - (t - .6) / .6, -180, 180)
    if 26.2 <= b < 27.2:                                            # dedo que aprieta
        c.rect(30, PA[0] + 2, 120, 6 + 30 * sqA, (120, 110, 160), .7)
    c.text("PAN", 12, PA[0] + 6, CREAM, 2)
    if b >= 23.6:
        t = b - 23.6
        c.rect(96, PA[0] + 4, 76, 18, NIGHT, .75 * clamp01(t * 3))
        c.text("GLUTEN", 134, PA[0] + 7 + (1 - ease_out_back(t * 3, 2)) * 4, GLUTEN, 2, "center")
    if 26.4 <= b < 28.6:
        c.text("¡BOING!", 134, PA[1] - 22, YELLOW, 2, "center", a=clamp01((28.6 - b) * 2))
    # --- POLVORÓN (abajo)
    dim = clamp01((27 - b) * 2) * .55
    panel(c, PB, (96, 50, 76), (66, 36, 84))
    press = 0.0
    if b >= PRESS_B:
        press = ease_out_cubic((b - PRESS_B) / .6) * (1 - ease_in_out((b - 38.4) / 1.2) if b > 38.4 else 1)
    for k, (x, y, r) in enumerate(GB):
        t = b - POP[k]
        row = k // 5
        coat = clamp01((b - COAT[row]) * 2)
        if t >= 0:                                                  # se suelta: polvo
            an = (k * 2.4) % (2 * math.pi)
            x += math.cos(an) * 34 * (1 - math.exp(-t * 3)); y += abs(math.sin(an)) * 16 * (1 - math.exp(-t * 3)) - 6 * t
            y = min(y, PB[1] - 10)
            if t < .5:
                c.ring(x, y, r + 3 + t * 14, 1.5, CREAM, 1 - t * 2, -180, 180)
        else:
            y += press * 5
        if coat > 0:
            c.disc(x, y, r + 1 + 3.5 * coat, LARD, .9 * coat)
            c.ring(x, y, r + 1 + 3.5 * coat, 1, (255, 255, 240), coat, -160, -40)
        grain(c, x, y, r, TOAST, TOAST_D)
    for k, t0 in enumerate(BOUNCE):                                 # el agua resbala
        t = b - (t0 - .55)
        gx, gy, r = GB[(k * 3 + 1) % 15]
        if 0 <= t < .55:
            drop_shape(c, gx, lerp(PB[0] + 4, gy - r - 8, t / .55))
        elif .55 <= t < 1.4:
            u = t - .55
            drop_shape(c, gx + (1 if k % 2 else -1) * 30 * u, gy - r - 8 - 24 * u + 40 * u * u, clamp01(1.2 - u))
    if press > 0:
        c.rect(30, PB[0] + 2, 120, 4 + 8 * press, (120, 110, 160), .7 * press)
    if dim > 0:
        c.rect(4, PB[0], 172, PB[1] - PB[0], NIGHT, dim)
    c.text("POLVORÓN", 12, PB[0] + 6, CREAM, 2)
    if 27.6 <= b < 32.4:
        label(c, "+ MANTECA", 8, LARD, 2, b - 27.6)
    elif 32.4 <= b < 36.4:
        label(c, "NO SE PEGAN", 8, PINK, 2, b - 32.4)
    elif b >= 36.6:
        label(c, "¡POLVO!", 5, YELLOW, 3, b - 36.6)


# ---------- el truco: apretarlo envuelto ----------
SQZ = [42.0, 43.4, 44.8]
COUNT = [46.4, 47.4, 48.4]
OPEN = 49.4


def wrapper(c, b, sq):
    """Polvorón envuelto en papel de seda con los extremos retorcidos."""
    cx, cy = CX, CY + 4
    for s in (-1, 1):                                               # extremos retorcidos
        x0 = cx + s * (RX - 2)
        poly(c, [(x0, cy - 6), (x0 + s * 10, cy + 2), (x0 + s * 24, cy - 10 - 2 * sq), (x0 + s * 26, cy + 14 + 2 * sq),
                 (x0 + s * 10, cy + 6), (x0, cy + 14)], PAPER_D)
        poly(c, [(x0 + s * 10, cy + 2), (x0 + s * 24, cy - 10 - 2 * sq), (x0 + s * 18, cy + 4)], PAPER)
        c.line(x0 + s * 12, cy + 3, x0 + s * 22, cy - 6, PRINT, .6)
    ell(c, cx, cy + TH - 4, RX + 2 - sq * 2, RY + 1, PAPER_D)
    c.rect(cx - RX - 2 + sq * 2, cy - 2, 2 * RX + 5 - sq * 4, TH - 2, mix(PAPER, PAPER_D, .4))
    ell(c, cx, cy - 2, RX + 2 - sq * 2, RY + 1 - sq, PAPER)
    for k in range(5):                                              # estampado
        c.sprite([".#.", "###", ".#."], cx - 30 + k * 14, cy - 6 + (k % 2) * 5, {"#": PRINT}, 1, .8)
    c.sprite(["#.#.#.#", ".#.#.#."], cx - 7, cy + 3, {"#": PRINT}, 2, .7)
    for k in range(int(sq * 8)):                                    # arrugas al apretar
        x = cx - 32 + (k * 19) % 64
        c.line(x, cy - 8 + (k % 3) * 4, x + 6, cy - 2 + (k % 3) * 4, PAPER_D, .8)


def scene_trick(c, b):
    salon(c, b)
    plate(c)
    sq = 0.0
    for t0 in SQZ:
        t = b - t0
        if -.3 <= t < .9:
            sq = max(sq, math.sin(math.pi * clamp01((t + .3) / 1.2)))
    tot = clamp01((b - SQZ[0]) / 4)
    if b < OPEN:
        trem = .5 * math.sin(b * 40) * sq
        c.ox = round(trem)
        wrapper(c, b, sq + tot * .6)
        c.ox = 0
        hand(c, press=sq * 1.4, out=1 - ease_out_cubic((b - 40.2) / 1.4) if b < 41.6 else
             (ease_in_out((b - 45.8) / 1.0) if b > 45.8 else 0))
    else:
        t = b - OPEN
        saved = c.img.copy()
        polvoron(c, CX, CY, compact=1.0)
        if b >= 52.4:                                               # mordisco
            ys, xs = np.mgrid[0:H, 0:W]
            m = np.zeros((H, W), bool)
            for bx, by, br in ((CX - RX + 2, CY + 3, 11), (CX - RX + 10, CY - 5, 8), (CX - RX + 9, CY + 13, 9)):
                m |= (xs - bx) ** 2 + (ys - by) ** 2 <= br * br
            edge = np.zeros_like(m)
            for bx, by, br in ((CX - RX + 2, CY + 3, 13), (CX - RX + 10, CY - 5, 10), (CX - RX + 9, CY + 13, 11)):
                edge |= (xs - bx) ** 2 + (ys - by) ** 2 <= br * br
            changed = np.abs(c.img - saved).sum(2) > 1
            e = edge & ~m & changed
            c.img[e] = c.img[e] * .4 + np.array(POLV_L, np.float32) * .6
            c.img[m] = saved[m]
            for k in range(10):                                     # migas que caen
                u = b - 52.4 - k * .05
                if u > 0:
                    y = min(CY + 4 + 40 * u * u + k, 206)
                    c.rect(CX - RX - 2 + (k * 7) % 14, y, 2, 2, POLV if k % 2 else POLV_L)
        for s in (-1, 1):                                           # el papel se abre y sale volando
            dx = s * 70 * ease_out_cubic(t * 1.2); dy = -30 * ease_out_cubic(t * 1.2) + 20 * t * t
            a = clamp01(1.4 - t)
            if a > 0:
                poly(c, [(CX + dx, CY - 8 + dy), (CX + s * 44 + dx, CY - 12 + dy), (CX + s * 56 + dx, CY + 6 + dy),
                         (CX + s * 40 + dx, CY + 18 + dy), (CX + dx, CY + 14 + dy)], PAPER, a)
                c.sprite([".#.", "###", ".#."], CX + s * 24 + dx, CY + dy, {"#": PRINT}, 1, a)
        if b >= 50.2:                                               # brillo de «¡aguanta!»
            u = b - 50.2
            for k in range(8):
                an = k * math.pi / 4 + .3
                rr = 44 + 10 * math.sin(u * 6)
                c.rect(CX + math.cos(an) * rr, CY + 4 + math.sin(an) * rr * .5, 2, 2, YELLOW, clamp01(1.5 - (u % 2)))
        if b >= 52.4:                                               # mordisco: polvo en la boca
            dust(c, b, 52.4, CX - 10, CY - 4, 90, .7, .9)
    gfx.xmas_snow(c, b, 16, .5)


# ---------- gancho ----------
def hook(c, b):
    c.rect(0, 18, W, 64, NIGHT, a=.8); c.rect(0, 82, W, 2, PINK, .9)
    pulse = math.exp(-(b % 1) * 5)
    c.text("¿SE", 90, 21, CREAM, 3, "center")
    c.ox = round(math.sin(b * 40) * 1.5 * pulse)
    c.text("ROMPERÁ?", 90, 51, mix(YELLOW, CREAM, pulse * .3), 3, "center")
    c.ox = 0


def s_main(c, l, d, b, h_):
    oy = c.oy; c.oy = 0
    if b < 18.6:
        scene_break(c, b)
        z = 1.2 + .1 * ease_in_out((b - 4) / 5)
        sh = 0
        if b >= BREAK:
            sh = 4 * math.exp(-(b - BREAK) * 3)
            z = 1.3 - .1 * ease_in_out((b - BREAK) / 3)
        if b > 16:
            z += 4 * ease_in_out((b - 16) / 2.6) ** 2               # la cámara se mete en una miga
        zoom(c, z, CX + 10, CY + 10, sh * math.sin(b * 60), oy + sh * math.cos(b * 47))
        if b < 4:
            hook(c, b)
        else:
            gfx.xmas_garland(c, b)
            if 4.4 <= b < 9.4:
                label(c, "APRETANDO...", 34, CREAM, 2, b - 4.4)
            elif BREAK <= b < 12.6:
                t = b - BREAK
                if t < .25:
                    c.rect(0, 0, W, H, CREAM, .7 * (1 - t / .25))
                label(c, "¡PUF!", 30, YELLOW, 3, t)
            elif 13 <= b < 16.6:
                label(c, "¿POR QUÉ?", 32, PINK, 3, b - 13)
        if b > 17.6:
            c.rect(0, 0, W, H, (36, 30, 84), clamp01((b - 17.6) / 1))
    elif b < 40:
        micro(c, b)
        if b < 19.6:
            c.rect(0, 0, W, H, (36, 30, 84), 1 - (b - 18.6))
        if 18.6 <= b < 21.4:
            label(c, "HARINA", 8, FLOUR, 2, b - 18.6)
        if b > 39.4:
            c.rect(0, 0, W, H, CREAM, (b - 39.4) / .6 * .8)
    else:
        scene_trick(c, b)
        z = 1.2 + .1 * ease_in_out((b - 41) / 8) - (.06 * ease_in_out((b - 50) / 2) if b > 50 else 0)
        sh = 0
        for t0 in SQZ:
            if 0 <= b - t0 < .5:
                sh = 1.5 * math.exp(-(b - t0) * 6)
        zoom(c, z, CX + 10, CY + 10, sh * math.sin(b * 60), oy)
        gfx.xmas_garland(c, b)
        if b < 40.6:
            c.rect(0, 0, W, H, CREAM, .8 * (1 - (b - 40) / .6))
        if 41.2 <= b < 46.2:
            label(c, "¡APRIÉTALO!", 32, CREAM, 2, b - 41.2)
        for k, t0 in enumerate(COUNT):
            if t0 <= b < t0 + 1:
                p = ease_out_back((b - t0) * 3, 2.0)
                c.rect(0, 30, W, 56, NIGHT, .72)
                c.text(str(3 - k), 90, 24 + (1 - p) * 8, (CREAM, PINK, YELLOW)[k], 6, "center")
        if 50.2 <= b < 52.4:
            label(c, "¡AGUANTA!", 30, YELLOW, 3, b - 50.2)
        elif b >= 52.4:
            t = b - 52.4
            a = clamp01(t * 4)
            c.rect(0, 20, W, 66, NIGHT, .8 * a); c.rect(0, 86, W, 2, PINK, a)
            p = (1 - ease_out_back(t * 3, 2)) * 6
            w1 = gfx.font.text_width("POLVO", 3); w2 = gfx.font.text_width("RÓN", 3)
            x0 = 90 - (w1 + w2 + 4) / 2
            c.text("POLVO", x0, 24 + p, YELLOW, 3, a=a); c.text("RÓN", x0 + w1 + 4, 24 + p, CREAM, 3, a=a)
            c.text("VIENE DE POLVO", 90, 60 + p, LILAC, 2, "center", a)
    c.oy = oy


# ---------- portada ----------
COVER_LINES = ["¿SE ROMPE", "EL", "POLVORÓN?"]
COVER_ACCENT = 2


def cover_art(c):
    scene_break(c, 8.6)
    zoom(c, 1.3, CX, CY + 10, 0, 30)


SCENES = [
    (0, 58, None, s_main, False),
    (58, 64, None, s_outro, False),
]

SUBS = [
    (0.0, "¿AGUANTARÁ", .5), (1.6, "ESTE POLVORÓN?", .6),
    (4.6, "LO APRIETO", .4), (6.0, "UN POQUITO...", .4), (7.6, "SOLO UN POCO...", .4),
    (9.6, "¡SE HIZO POLVO!", .4), (12.0, "UN PAN NO", .4), (13.4, "SE ROMPE ASÍ", .4), (15.2, "¿POR QUÉ ÉL SÍ?", .4),
    (18.8, "EL SECRETO", .4), (20.0, "ESTÁ EN LA HARINA", .4), (21.4, "EN EL PAN,", .4), (22.6, "HARINA Y AGUA", .4),
    (24.0, "HACEN GLUTEN:", .4), (25.4, "UNA RED ELÁSTICA", .4),
    (27.6, "EL POLVORÓN", .4), (28.8, "LLEVA MANTECA", .4), (30.4, "QUE RECUBRE", .4), (31.6, "LA HARINA", .4),
    (32.8, "Y NO DEJA", .4), (33.8, "QUE SE PEGUE", .4), (35.4, "SIN RED...", .4), (36.8, "¡SE DESHACE!", .4),
    (40.4, "POR ESO MUCHOS", .4), (41.8, "LO APRIETAN", .4), (43.2, "ANTES DE", .4), (44.4, "ABRIRLO", .4),
    (46.4, "ASÍ SE", .4), (47.6, "COMPACTA...", .4), (49.6, "¡Y AGUANTA!", .4),
    (52.6, "HASTA QUE", .4), (53.6, "LO MUERDES", .4), (55.0, "¡Y SE HACE", .4), (56.2, "POLVO!", .4),
]


SFX = (
    [(0, "whoosh"), (0.5, f"pluck:{nt(2)}"), (1.5, f"pluck:{nt(3)}"), (2.5, f"pluck:{nt(4)}"), (3.5, f"pluck:{nt(5)}")]
    # cada grieta del polvorón, una nota más aguda (tensión que sube)
    + [(4.6 + k * .62, f"crack{k % 3}") for k in range(8)]
    + [(4.6 + k * .62, f"note:{nt(k)}") for k in range(8)]
    + [(BREAK, "puff"), (BREAK, "crumble"), (BREAK, "thud")]
    # cada miga que cae en el plato, una nota que baja
    + [(t, "crumb_s") for t in LAND] + [(t, f"pluck:{nt(9 - k)}") for k, t in enumerate(LAND)]
    + [(13, "blip_up"), (16, "sweep_up"), (18.6, "whoosh")]
    + [(19.0, f"pluck:{nt(0)}"), (19.4, f"pluck:{nt(2)}"), (19.8, f"pluck:{nt(4)}")]
    + [(t, "drop") for t in WET] + [(t, f"note:{nt(4 + k)}") for k, t in enumerate(WET)]
    + [(t + .2, f"note:{nt(7 + k % 5)}") for k, t in enumerate(LINK[::2])]
    + [(26.2, "boing")]
    + [(t + .2, f"note:{nt(2 + 2 * k)}") for k, t in enumerate(COAT)] + [(27.6, "slide")]
    + [(t, "drop") for t in BOUNCE] + [(t + .1, "blip_up") for t in BOUNCE]
    + [(32.4, "error"), (PRESS_B, "thud")]
    + [(t, f"pluck:{nt(14 - k)}") for k, t in enumerate(POP)] + [(36.4, "puff")]
    + [(40, "whoosh")]
    + [(t, f"paper{k}") for k, t in enumerate(SQZ)] + [(t, f"note:{nt(3 + 2 * k)}") for k, t in enumerate(SQZ)]
    + [(t, f"pluck:{nt(2 * k)}") for k, t in enumerate(COUNT)]
    + [(OPEN, "paper0"), (OPEN + .1, "whoosh"), (50.2, "power_up"), (50.3, "ding")]
    + [(52.4, "crumb_s"), (52.45, "puff"), (52.6, f"note:{nt(7)}"), (52.9, f"note:{nt(9)}"), (53.2, f"note:{nt(11)}")]
    + outro_sfx(58)
)
