"""Tema: ¿Por qué se funde una bombilla del árbol y se apagan todas? (tecnología; serie navideña; 30 s)

Datos verificados (25-dic-2026):
- HowStuffWorks, «How Christmas Lights Work»: las minibombillas van «en serie», por un solo camino eléctrico;
  «cuando se funde el filamento de una bombilla, se abre el circuito y la electricidad no pasa». En las
  guirnaldas antiguas, una bombilla fundida apagaba toda la tira.
- Las bombillas modernas llevan un derivador («shunt»): un hilo con un recubrimiento de bastante resistencia
  hasta que falla el filamento; entonces el calor quema el recubrimiento y la corriente pasa por él, así que la
  tira sigue encendida. Pero si SACAS una bombilla de su casquillo, se abre el circuito y se apaga toda
  (HowStuffWorks).
- Energy.gov, «How Do Holiday Lights Work?»: las guirnaldas van en serie y en paralelo; el derivador es un
  hilo enrollado bajo el filamento, recubierto de una sustancia aislante que se derrite con el calor del
  fundido. Los LED normalmente no usan derivador: al fallar suelen quedarse en cortocircuito y la corriente
  sigue pasando (solo en el texto).
- Melodía de la vuelta de la luz: «Jingle Bells» (James Lord Pierpont, 1857), de dominio público.
Sin voz (no hay clave de ElevenLabs en esta ejecución): SUBS a mano.
"""
import math
import numpy as np
from PIL import Image, ImageDraw
from engine import gfx, audio
from engine.gfx import (W, H, CREAM, YELLOW, PINK, NIGHT, NAVY, PURPLE, LILAC, BLUE, TEAL, GREEN, DGREEN,
                        SKY2, WOOD, DWOOD, mix, clamp01, ease_in_out, ease_out_back, ease_out_cubic, lerp, vgrad)
from engine.outro import s_outro, outro_sfx

TITLE = "¿Por qué se funde una bombilla del árbol y se apagan todas?"
BEATS = 64
XMAS = True
MUSIC_SEED = 20261225
MUSIC_KEY = 60
BOARD_SEED = 1225

SCALE = [0, 2, 4, 5, 7, 9, 11, 12, 14, 16, 17, 19, 21, 23, 24]


def nt(k):
    return MUSIC_KEY + 12 + SCALE[max(0, min(k, len(SCALE) - 1))]


WIRE = (30, 70, 52)
COPPER = (232, 140, 70)
GLASS = (200, 220, 255)
SOCK = (40, 96, 70)
SPARK = (255, 250, 200)
OFFC = (40, 36, 70)
SKIN = (248, 196, 160)
SKIN_D = (214, 150, 120)


# ---------- sonidos propios ----------
def buzz():
    """Chisporroteo eléctrico corto (la bombilla que parpadea)."""
    n = int(.13 * audio.SR); t = np.arange(n) / audio.SR
    sq = np.sign(np.sin(2 * np.pi * 100 * t)) * .5 + np.sign(np.sin(2 * np.pi * 150 * t + 1)) * .3
    nz = np.random.default_rng(3).normal(0, 1, n) * (np.random.default_rng(4).random(n) > .9)
    return ((sq * .5 + nz * .6) * np.exp(-t * 18) * .8).astype(np.float32)


def clac():
    """¡Clac! del filamento al romperse: chasquido seco + pequeño «pop»."""
    n = int(.25 * audio.SR); t = np.arange(n) / audio.SR
    click = np.random.default_rng(7).normal(0, 1, n) * np.exp(-t * 160)
    pop = np.sin(2 * np.pi * np.cumsum(900 * np.exp(-t * 30) + 120) / audio.SR) * np.exp(-t * 22)
    return ((click * 1.2 + pop * .7) * .9).astype(np.float32)


def clic():
    """Clic de la bombilla nueva al encajar en el casquillo."""
    n = int(.08 * audio.SR); t = np.arange(n) / audio.SR
    x = np.random.default_rng(9).normal(0, 1, n) * np.exp(-t * 300)
    x += np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 90) * .6
    return (x * .9).astype(np.float32)


def sizzle():
    """El recubrimiento del atajo se derrite: siseo que sube."""
    n = int(.7 * audio.SR); t = np.arange(n) / audio.SR
    x = np.random.default_rng(11).normal(0, 1, n)
    k = 6
    x = np.convolve(x, np.ones(k) / k, "same")
    return (x * np.sin(np.pi * t / t[-1]) * .6).astype(np.float32)


audio.CUSTOM["buzz"] = (buzz, .5)
audio.CUSTOM["clac"] = (clac, .9)
audio.CUSTOM["clic"] = (clic, .7)
audio.CUSTOM["sizzle"] = (sizzle, .45)

# música más baja en el silencio tras el ¡clac!, bajo la melodía y en el siseo
MUSIC_DUCK = [(10.5, 14.2, .15), (38.8, 47.6, .18), (50.0, 51.8, .45)]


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
TX = 104          # eje del árbol
TOP, BASE = 52, 204


def tree_hw(y):
    return 4 + (y - TOP) * .36


def _bulb_path():
    rows = []
    for r in range(6):
        y = 80 + 23 * r
        hw = tree_hw(y + 4) * .82
        n = max(2, int(2 * hw / 14))
        pts = []
        for i in range(n + 1):
            f = i / n
            x = TX - hw + 2 * hw * f
            pts.append((x, y + 5 * math.sin(math.pi * f)))
        if r % 2:
            pts = pts[::-1]
        rows.append(pts)
    path, bulbs = [], []
    for r, pts in enumerate(rows):
        path += pts
        for i, (x, y) in enumerate(pts):
            if 0 < i < len(pts) - 1 or len(pts) <= 3:
                bulbs.append((x, y + 2))
    return path, bulbs


PATH, BULBS = _bulb_path()
CULPRIT = min(range(len(BULBS)), key=lambda k: (BULBS[k][0] - 96) ** 2 + (BULBS[k][1] - 150) ** 2)
CUX, CUY = BULBS[CULPRIT]
BCOLS = (PINK, YELLOW, (90, 220, 120), SKY2, (255, 150, 80), LILAC)

_BG = None


def background():
    """Salón de noche iluminado (sin bombillas: se dibujan aparte)."""
    global _BG
    if _BG is not None:
        return _BG
    img = np.zeros((H, W, 3), np.float32); c = gfx.Canvas(img)
    vgrad(c, 0, 202, (38, 30, 92), (92, 54, 128))                   # pared
    for j in range(11):                                             # papel pintado de estrellitas
        for i in range(8):
            x = i * 24 + (12 if j % 2 else 0); y = 6 + j * 18
            c.sprite([".#.", "###", ".#."], x, y, {"#": LILAC}, 1, .16)
    # ventana con noche nevada y luna
    c.rect(6, 36, 52, 92, DWOOD); c.rect(9, 39, 46, 86, (18, 22, 70))
    vgrad(c, 39, 125, (14, 16, 58), (58, 50, 138), 9, 55)
    for k in range(16):
        c.rect(10 + (k * 23) % 44, 42 + (k * 31) % 60, 1, 1, CREAM, .5 + .4 * (k % 2))
    c.disc(42, 56, 7, (255, 244, 214)); c.disc(40, 54, 2, (226, 206, 180))
    for x in range(9, 55):
        hh = 12 + 6 * math.sin(x * .25) + (8 if 20 < x < 34 else 0)
        c.rect(x, 125 - hh, 1, hh, (40, 36, 96)); c.rect(x, 125 - hh, 1, 2, (200, 204, 246))
        if 22 < x < 32 and x % 4 == 0:
            c.rect(x, 125 - hh + 5, 2, 3, (255, 210, 110))
    c.rect(31, 39, 2, 86, DWOOD); c.rect(9, 80, 46, 2, DWOOD)
    c.rect(3, 126, 58, 5, WOOD); c.rect(3, 130, 58, 2, DWOOD)
    # cuadro y enchufe en la pared
    c.rect(150, 40, 24, 30, DWOOD); c.rect(152, 42, 20, 26, (60, 120, 150))
    c.disc(162, 58, 6, (240, 200, 120), .8); c.rect(152, 60, 20, 8, (40, 96, 70))
    c.rect(160, 180, 12, 14, CREAM); c.rect(163, 185, 2, 4, NAVY); c.rect(167, 185, 2, 4, NAVY)
    # suelo de madera
    vgrad(c, 202, H, (120, 72, 46), (70, 40, 34))
    for y in range(206, H, 12):
        c.rect(0, y, W, 1, (60, 34, 28), .6)
        for k in range(5):
            c.rect((k * 47 + y * 3) % 190 - 4, y - 11, 1, 11, (60, 34, 28), .5)
    c.rect(0, 202, W, 3, (54, 30, 40))
    ell(c, 98, 262, 82, 22, (150, 40, 76)); ell(c, 98, 262, 74, 18, (186, 60, 96))   # alfombra
    for k in range(10):
        ell(c, 98, 262, 66 - k * 6, 15 - k * 1.4, (210, 90, 120) if k % 2 else (186, 60, 96), .5)
    # cable de la guirnalda hasta el enchufe
    c.line(150, 196, 166, 190, WIRE, 1, 2)
    # árbol
    c.rect(TX - 6, BASE - 2, 12, 12, DWOOD)
    poly(c, [(TX - 14, BASE + 8), (TX + 14, BASE + 8), (TX + 11, BASE + 20), (TX - 11, BASE + 20)], (190, 40, 60))
    c.rect(TX - 14, BASE + 8, 28, 2, (230, 90, 100))
    for y in range(TOP, BASE):
        lay = (y - TOP) % 30
        hw = tree_hw(y) * (.7 + .3 * lay / 30) + (1.5 if y % 6 > 3 else 0)
        c.rect(TX - hw, y, 2 * hw, 1, mix((24, 96, 74), (58, 154, 96), .5 + .5 * math.sin(y * .4)))
        c.rect(TX + hw * .25, y, hw * .75, 1, (14, 56, 64), .45)
        c.rect(TX - hw, y, 2, 1, (90, 190, 120), .5)
    for k in range(10):                                             # bolas
        y = TOP + 22 + (k * 13) % 130; hw = tree_hw(y) * .7
        x = TX - hw + ((k * 37) % 100) / 100 * 2 * hw
        c.disc(x, y, 3, (BLUE, (220, 60, 80), YELLOW, PURPLE)[k % 4]); c.rect(x - 1, y - 2, 1, 1, CREAM)
    # regalos
    for x, y, w, h, col, rib in ((52, 204, 22, 16, BLUE, YELLOW), (128, 200, 20, 20, (220, 60, 80), CREAM),
                                 (78, 212, 16, 12, GREEN, PINK), (148, 210, 18, 12, PURPLE, YELLOW)):
        c.rect(x, y, w, h, col); c.rect(x + w * .7, y, w * .3, h, (0, 0, 0), .25)
        c.rect(x + w / 2 - 1, y, 3, h, rib); c.rect(x, y + h / 2 - 1, w, 3, rib)
        c.disc(x + w / 2 - 3, y - 1, 3, rib); c.disc(x + w / 2 + 3, y - 1, 3, rib)
    _BG = img
    return img


def dark_of(img):
    """Versión a oscuras: solo queda la luz azul de la ventana."""
    d = img * np.array([.2, .22, .36], np.float32) + np.array([4, 4, 14], np.float32)
    d[39:125, 9:55] = img[39:125, 9:55] * .9
    return d


_BGD = None


def salon(c, b, L, flick=1.0, culprit_dead=False, tested=(), new_bulb=None, chase=None):
    """L = nivel de luz (1 encendido, 0 a oscuras). flick = brillo de la bombilla culpable."""
    global _BGD
    bg = background()
    if _BGD is None:
        _BGD = dark_of(bg)
    c.img[:] = bg * L + _BGD * (1 - L) if L < 1 else bg
    if L > 0:                                                       # brillo cálido del árbol
        c.disc(TX, 140, 80, (255, 190, 120), .07 * L)
    for i in range(len(PATH) - 1):                                  # cable
        x0, y0 = PATH[i]; x1, y1 = PATH[i + 1]
        c.line(x0, y0, x1, y1, mix((10, 16, 30), WIRE, .3 + .7 * L), 1)
    c.disc(TX, TOP - 4, 9, YELLOW, .25 * L)                         # estrella
    c.sprite(["...#...", "...#...", "#######", ".#####.", "..###..", ".##.##.", ".#...#."], TX - 5, TOP - 10,
             {"#": mix((70, 64, 40), YELLOW, .25 + .75 * L)}, 1.5)
    for k, (x, y) in enumerate(BULBS):
        col = BCOLS[k % len(BCOLS)]
        on = L
        if k == CULPRIT:
            on = 0 if culprit_dead else L * flick
            if new_bulb is not None:
                y -= new_bulb * 40
        if chase is not None:
            on = min(1, L * (.75 + .5 * chase(k)))
        if on > .05:
            c.disc(x, y + 1, 8, col, .3 * on)
        bc = mix(mix(col, OFFC, .75), col, on)
        if k == CULPRIT and culprit_dead and new_bulb is None:
            bc = (24, 20, 30)
        c.rect(x - 2, y - 3, 5, 6, bc); c.rect(x - 1, y - 4, 3, 1, bc); c.rect(x - 2, y + 3, 5, 2, SOCK)
        if on > .5:
            c.rect(x - 1, y - 2, 1, 2, CREAM, on)
        if k in tested:
            c.sprite(["....#", "...#.", "#.#..", ".#..."], x - 3, y - 10, {"#": (110, 240, 130)}, 1)


# ---------- gancho y parpadeo ----------
FLICK = [0.3, 1.4, 2.2, 3.1, 4.6, 5.6, 6.4, 7.1, 7.7, 8.2, 8.6, 9.0, 9.35, 9.7, 10.0, 10.25]
CLAC = 10.5


def flicker(b):
    for t0 in FLICK:
        if 0 <= b - t0 < .16:
            return .1
    return 1.0


def hook(c, b):
    c.rect(0, 14, W, 92, NIGHT, a=.8); c.rect(0, 106, W, 2, PINK, .9)
    c.text("¿SE", 90, 18, CREAM, 3, "center")
    c.text("APAGARÁN", 90, 46, CREAM, 3, "center")
    on = flicker(b) > .5
    c.text("TODAS?", 90, 76, YELLOW if on else mix(YELLOW, NIGHT, .55), 3, "center")


# ---------- dentro del cable: un solo camino ----------
DPATH = [(14, 96), (166, 96), (166, 158), (14, 158), (14, 220), (166, 220), (166, 242), (14, 242)]
DBULBS = [(42, 96), (90, 96), (138, 96), (138, 158), (90, 158), (42, 158), (42, 220), (90, 220), (138, 220)]
DBROKE = 4
D_ON, D_RUN, D_BREAK = 15.0, 16.0, 21.0
SEGL = [math.hypot(DPATH[i + 1][0] - DPATH[i][0], DPATH[i + 1][1] - DPATH[i][1]) for i in range(len(DPATH) - 1)]
PLEN = sum(SEGL)


def along(s):
    s = s % PLEN
    for i, L in enumerate(SEGL):
        if s <= L:
            f = s / L
            return lerp(DPATH[i][0], DPATH[i + 1][0], f), lerp(DPATH[i][1], DPATH[i + 1][1], f)
        s -= L
    return DPATH[-1]


def s_of_bulb(k):
    x, y = DBULBS[k]; s = 0
    for i, L in enumerate(SEGL):
        (x0, y0), (x1, y1) = DPATH[i], DPATH[i + 1]
        if abs(y0 - y1) < 1 and abs(y - y0) < 1 and min(x0, x1) <= x <= max(x0, x1):
            return s + abs(x - x0)
        s += L
    return 0


DS = [s_of_bulb(k) for k in range(len(DBULBS))]
RUN_V = PLEN / 4.6          # el punto guía recorre el camino en 4,6 beats


def big_mini(c, x, y, col, on, broken=False, sc=1.0):
    """Minibombilla de guirnalda vista de lado, sobre el cable (x, y = casquillo)."""
    if on > .05:
        c.disc(x, y - 12 * sc, 16 * sc, col, .22 * on)
        c.disc(x, y - 12 * sc, 9 * sc, col, .25 * on)
    gl = mix(mix(col, OFFC, .7), mix(col, CREAM, .35), on)
    ell(c, x, y - 12 * sc, 6 * sc, 9 * sc, gl)
    poly(c, [(x - 4 * sc, y - 18 * sc), (x + 4 * sc, y - 18 * sc), (x, y - 25 * sc)], gl)
    c.rect(x - 3 * sc, y - 15 * sc, 2 * sc, 4 * sc, CREAM, .4 + .4 * on)
    c.rect(x - 6 * sc, y - 4 * sc, 12 * sc, 7 * sc, SOCK); c.rect(x - 6 * sc, y - 4 * sc, 12 * sc, 1, (90, 160, 120))
    fc = mix((90, 70, 60), SPARK, on)                                   # filamento
    pts = [(x - 3 * sc, y - 11 * sc), (x - 2 * sc, y - 14 * sc), (x - 1 * sc, y - 11 * sc), (x, y - 14 * sc),
           (x + 1 * sc, y - 11 * sc), (x + 2 * sc, y - 14 * sc), (x + 3 * sc, y - 11 * sc)]
    for i in range(len(pts) - 1):
        if broken and i == 3:
            continue
        c.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], fc, 1)
    c.line(x - 3 * sc, y - 11 * sc, x - 3 * sc, y - 3 * sc, (150, 150, 170), .9)
    c.line(x + 3 * sc, y - 11 * sc, x + 3 * sc, y - 3 * sc, (150, 150, 170), .9)


def plug(c):
    c.rect(0, 88, 10, 162, (210, 214, 236)); c.rect(0, 88, 10, 2, CREAM); c.rect(8, 88, 2, 162, (150, 156, 190))
    c.sprite(["..##", ".##.", "####", ".##.", "##.."], 2, 166, {"#": YELLOW}, 1)


def diagram(c, b):
    vgrad(c, 0, H, (22, 20, 64), (40, 30, 96))
    for x in range(0, W, 12):                                        # cuadrícula de plano
        c.rect(x, 0, 1, H, LILAC, .05)
    for y in range(0, H, 12):
        c.rect(0, y, W, 1, LILAC, .05)
    broken = b >= D_BREAK
    on = 0.0 if broken or b < D_ON else clamp01((b - D_ON) * 5)
    plug(c)
    for i in range(len(DPATH) - 1):
        c.line(*DPATH[i], *DPATH[i + 1], mix(WIRE, (90, 200, 150), on * .6), 1, 2)
    # puntos de corriente
    ndots = 26
    if b >= D_ON:
        tt = min(b, D_BREAK) - D_ON
        for k in range(ndots):
            s = (k * PLEN / ndots + tt * 40) % PLEN
            if broken:                                              # se amontonan y tiemblan
                s = (k * PLEN / ndots + (D_BREAK - D_ON) * 40) % PLEN
            x, y = along(s)
            j = math.sin(b * 30 + k) * (1.2 if broken else 0)
            c.disc(x + j, y, 2, YELLOW if not broken else mix(YELLOW, OFFC, .5), .9)
    # punto guía que pasa por cada bombilla
    lead = None
    if D_RUN <= b < D_RUN + 4.6 and not broken:
        lead = (b - D_RUN) * RUN_V
        x, y = along(lead)
        c.disc(x, y, 6, CREAM, .35); c.disc(x, y, 3, CREAM)
    for k, (x, y) in enumerate(DBULBS):
        col = BCOLS[k % len(BCOLS)]
        boost = 0
        if lead is not None and 0 <= lead - DS[k] < 18:
            boost = 1 - (lead - DS[k]) / 18
        big_mini(c, x, y, col, min(1, on * (.8 + .4 * boost)), broken and k == DBROKE, 1.6 + .2 * boost)
    if broken:                                                       # chispa del fundido
        t = b - D_BREAK
        x, y = DBULBS[DBROKE]
        if t < .6:
            for k in range(8):
                an = k * math.pi / 4
                r = 4 + 18 * t
                c.rect(x + math.cos(an) * r, y - 20 + math.sin(an) * r, 2, 2, SPARK, 1 - t / .6)
            c.rect(0, 0, W, H, CREAM, .5 * (1 - t / .6))
        if t > 1.0:
            c.ring(x, y - 20, 24 + 2 * math.sin(b * 6), 2, PINK, .9, -180, 180)


# ---------- la búsqueda con la lupa ----------
SEARCH0 = 26.6


def _search_list():
    # empieza unas bombillas antes de la culpable, siguiendo el cable
    start = max(0, CULPRIT - 6)
    return list(range(start, CULPRIT + 1))


SEARCH = _search_list()
STEP = (34.0 - SEARCH0) / (len(SEARCH) - 1)
FOUND = 34.0
NEW_IN, NEW_CLIC = 36.6, 38.6
LIGHT_BACK = 39.0


def lens_pos(b):
    if b < SEARCH0:
        x0, y0 = BULBS[SEARCH[0]]
        return x0 + 30, y0 - 50 + 40 * ease_out_cubic((b - 26) / .6)
    f = (b - SEARCH0) / STEP
    i = min(int(f), len(SEARCH) - 1)
    if i >= len(SEARCH) - 1:
        return BULBS[SEARCH[-1]]
    u = ease_in_out(clamp01((f - i) * 2.2))
    (x0, y0), (x1, y1) = BULBS[SEARCH[i]], BULBS[SEARCH[i + 1]]
    return lerp(x0, x1, u), lerp(y0, y1, u) - 6 * math.sin(math.pi * u)


def lens(c, b):
    x, y = lens_pos(b)
    found = b >= FOUND
    gfx.magnifier(c, x - 7 * 3, y - 7 * 3, 3, glass=(255, 90, 90) if found else (140, 220, 255))
    if not found:
        c.disc(x - 1, y, 4, CREAM, .25)


def inset(c, b):
    """Lupa grande: el filamento roto de la culpable."""
    t = b - (FOUND + .4)
    if t < 0 or b >= NEW_IN:
        return
    p = ease_out_back(min(1, t * 2.5), 1.6)
    cx, cy, r = 90, 74, 46 * p
    c.disc(cx, cy, r + 3, CREAM); c.disc(cx, cy, r, (30, 26, 60))
    if p > .6:
        big_mini(c, cx, cy + 34, (255, 150, 80), 0, True, 3.0)
        c.ring(cx, cy - 4, 12 + math.sin(b * 8), 1.5, PINK, .9, -180, 180)
    c.line(cx + r * .6, cy + r * .6, CUX, CUY, CREAM, .6)


# ---------- vuelve la luz: «Jingle Bells» (1857, dominio público) ----------
JB = [(0, 2), (.5, 2), (1, 2), (2, 2), (2.5, 2), (3, 2), (4, 2), (4.5, 4), (5, 0), (5.75, 1), (6, 2)]
MEL = [(LIGHT_BACK + .4 + t, k) for t, k in JB]


def chase_fn(b):
    hits = [(t, k) for t, k in MEL if t <= b]
    if not hits:
        return lambda i: 0.0
    t, k = hits[-1]; n = len(hits)
    g = math.exp(-(b - t) * 5)
    return lambda i: g if (i + n) % 3 == 0 else 0.0


# ---------- el atajo (derivador) ----------
SH0 = 48.0
SNAP, MELT, PULL, OFF2 = 50.0, 50.3, 54.6, 55.2
BX, BY = 90, 150     # casquillo de la bombilla grande


def big_bulb(c, b, dy=0.0):
    snap = b >= SNAP
    melt = clamp01((b - MELT) / 1.2)
    on = 1.0 if b < SNAP else 0.0
    y = BY + dy
    if on:
        c.disc(BX, y - 52, 52, YELLOW, .18); c.disc(BX, y - 52, 34, YELLOW, .2)
    gl = mix((70, 74, 120), (255, 236, 170), on)
    ell(c, BX, y - 50, 30, 40, mix(gl, NIGHT, .1))
    poly(c, [(BX - 22, y - 76), (BX + 22, y - 76), (BX, y - 110)], mix(gl, NIGHT, .1))
    ell(c, BX - 12, y - 64, 6, 14, CREAM, .25)
    c.rect(BX - 26, BY - 8, 52, 30, SOCK); c.rect(BX - 26, BY - 8, 52, 2, (90, 160, 120))
    for k in range(4):
        c.rect(BX - 26, BY + k * 7, 52, 1, (20, 60, 44))
    # patillas
    c.line(BX - 14, y - 8, BX - 14, y - 66, (180, 184, 210), 1, 2)
    c.line(BX + 14, y - 8, BX + 14, y - 66, (180, 184, 210), 1, 2)
    # filamento
    fc = SPARK if on else (110, 90, 80)
    pts = [(BX - 14 + i * 4, y - 66 - (6 if i % 2 else 0)) for i in range(8)]
    for i in range(len(pts) - 1):
        if snap and i in (3,):
            continue
        dd = 3 * clamp01((b - SNAP) * 3) if snap else 0
        a0, a1 = pts[i], pts[i + 1]
        sgn = -1 if i < 3 else 1
        c.line(a0[0] + sgn * dd, a0[1] + (dd if snap else 0), a1[0] + sgn * dd, a1[1] + (dd if snap else 0), fc, 1, 2)
    # el atajo: espiral entre las patillas, más abajo
    coat = mix((150, 150, 160), COPPER, melt)
    for i in range(7):
        x = BX - 12 + i * 4
        c.ring(x, y - 34, 3, 1.5, coat, 1, -180, 180)
    if 0 < melt < 1:
        c.disc(BX, y - 34, 18, (255, 120, 40), .35 * math.sin(math.pi * melt))
        for k in range(4):                                         # gotas del recubrimiento
            u = (b - MELT - k * .2)
            if u > 0:
                c.rect(BX - 8 + k * 5, y - 30 + 30 * u * u, 2, 2, (170, 170, 180), clamp01(1 - u))
    if b >= MELT + 1.2 and b < PULL:                                # la corriente pasa por el atajo
        for k in range(6):
            u = ((b * 1.6 + k / 6) % 1)
            if u < .33:
                x, yy = BX - 14, lerp(y - 8, y - 34, u / .33)
            elif u < .66:
                x, yy = lerp(BX - 14, BX + 14, (u - .33) / .33), y - 34
            else:
                x, yy = BX + 14, lerp(y - 34, y - 8, (u - .66) / .34)
            c.disc(x, yy, 2, YELLOW)
    if snap and b - SNAP < .6:
        t = b - SNAP
        for k in range(8):
            an = k * math.pi / 4
            c.rect(BX + math.cos(an) * (4 + 20 * t), y - 66 + math.sin(an) * (4 + 20 * t), 2, 2, SPARK, 1 - t / .6)


def mini_row(c, b):
    """Fila de abajo: el resto de la guirnalda."""
    y = 226
    off = b >= OFF2
    c.line(6, y, 174, y, WIRE, 1, 2)
    for k in range(7):
        x = 12 + k * 26
        if k == 3:
            continue
        on = 0 if off else 1
        col = BCOLS[k % len(BCOLS)]
        if on:
            c.disc(x, y - 6, 8, col, .3)
        c.rect(x - 2, y - 10, 5, 8, mix(mix(col, OFFC, .75), col, on)); c.rect(x - 2, y - 2, 5, 3, SOCK)
    c.line(90, y, 90, BY + 22, WIRE, 1, 2)


def shunt_scene(c, b):
    vgrad(c, 0, H, (34, 22, 78), (70, 36, 108))
    for k in range(14):
        c.disc((k * 47 + 13) % 180, 20 + (k * 71) % 220, 8 + k % 6, BCOLS[k % 6], .07)
    mini_row(c, b)
    dy = 0.0
    if b >= PULL:
        u = b - PULL
        dy = -50 * ease_in_out(u / .6) if u < .6 else -50
        # mano que tira
    big_bulb(c, b, dy)
    if b >= PULL:
        u = b - PULL
        hx, hy = BX, BY - 52 + dy
        for s_ in (-1, 1):
            capsule(c, hx + s_ * 28, hy + 2, hx + s_ * 52, hy - 46, 8, SKIN_D)
            capsule(c, hx + s_ * 28, hy, hx + s_ * 52, hy - 48, 6.5, SKIN)
            c.disc(hx + s_ * 28, hy, 7, SKIN)
        if b < OFF2 + .5 and b >= OFF2:
            c.rect(0, 0, W, H, NIGHT, .4)
    # casquillo vacío
    if b >= PULL + .3:
        c.rect(BX - 26, BY - 8, 52, 30, SOCK); c.rect(BX - 20, BY - 8, 40, 6, (16, 30, 26))


# ---------- composición ----------
def s_main(c, l, d, b, h_):
    oy = c.oy; c.oy = 0
    if b < 14.2:
        L = 1.0 if b < CLAC else 0.0
        salon(c, b, L, flicker(b) if b < CLAC else 1.0, culprit_dead=b >= CLAC)
        z = 1.12 + .2 * ease_in_out((b - 4) / 6.5)
        if b >= CLAC:
            z = 1.32 - .2 * ease_in_out((b - CLAC) / 3)
        zoom(c, z, CUX, CUY - 10, 0, oy)
        if b < 4:
            hook(c, b)
        elif b < CLAC:
            gfx.xmas_garland(c, b)
            sx = CUX; sy = (CUY - (CUY - 10)) * z + CUY - 10
            c.ring(sx, sy, 10 + 2 * math.sin(b * 8), 1.5, PINK, .7, -180, 180)
            if 4.4 <= b < 10.2:
                label(c, "¿AGUANTARÁ?", 26, CREAM, 2, b - 4.4)
        else:
            t = b - CLAC
            if t < .2:
                c.rect(0, 0, W, H, SPARK, .6 * (1 - t / .2))
            label(c, "¡A OSCURAS!", 28, LILAC, 3, t)
        if b > 13.6:
            c.rect(0, 0, W, H, (22, 20, 64), clamp01((b - 13.6) / .6))
    elif b < 26:
        diagram(c, b)
        if b < 14.8:
            c.rect(0, 0, W, H, (22, 20, 64), 1 - (b - 14.2) / .6)
        if b < D_BREAK:
            if b >= 15:
                label(c, "UN SOLO CAMINO", 18, YELLOW, 2, b - 15)
        else:
            label(c, "¡CORTADO!", 12, PINK, 3, b - D_BREAK)
        if b > 25.4:
            c.rect(0, 0, W, H, NIGHT, (b - 25.4) / .6)
    elif b < 48:
        if b < LIGHT_BACK:
            salon(c, b, 0.0, culprit_dead=True,
                  tested=[SEARCH[i] for i in range(len(SEARCH) - 1) if b >= SEARCH0 + (i + .6) * STEP],
                  new_bulb=(1 - ease_out_cubic((b - NEW_IN) / 2.0)) if b >= NEW_IN else None)
            if b >= NEW_IN:
                # bombilla nueva que baja hasta su sitio
                pass
            z = 1.2
            zoom(c, z, CUX, CUY - 20, 0, oy)
            if b < FOUND + 1.2 or b >= NEW_IN:
                pass
            if b < NEW_IN:
                # la lupa se dibuja después del zoom, en coordenadas de pantalla
                lx, ly = lens_pos(b)
                sx = (lx - CUX) * z + CUX; sy = (ly - (CUY - 20)) * z + CUY - 20
                gfx.magnifier(c, sx - 21, sy - 21, 3, glass=(255, 90, 90) if b >= FOUND else (140, 220, 255))
            inset(c, b)
            if 26.4 <= b < FOUND:
                label(c, "¿CUÁL ES?", 18, CREAM, 3, b - 26.4)
            elif FOUND <= b < FOUND + .5:
                label(c, "¡ESTA!", 18, PINK, 3, b - FOUND)
            if b < 26.6:
                c.rect(0, 0, W, H, NIGHT, 1 - (b - 26) / .6)
        else:
            t = b - LIGHT_BACK
            ch = chase_fn(b)
            salon(c, b, clamp01(t * 4), chase=ch)
            z = 1.2 - .14 * ease_in_out(t / 3)
            zoom(c, z, CUX, CUY - 20, 0, oy)
            gfx.xmas_garland(c, b)
            if t < .25:
                c.rect(0, 0, W, H, SPARK, .5 * (1 - t / .25))
            if t < 3.6:
                label(c, "¡LUZ!", 24, YELLOW, 3, t)
            for k in range(10):                                     # destellos de alegría
                an = k * .63 + b * .8
                r = 70 + 6 * math.sin(b * 3 + k)
                c.rect(90 + math.cos(an) * r, 150 + math.sin(an) * r * 1.2, 2, 2, BCOLS[k % 6],
                       .7 * clamp01(t * 2) * (.5 + .5 * math.sin(b * 6 + k)))
            if b > 47.4:
                c.rect(0, 0, W, H, (34, 22, 78), (b - 47.4) / .6)
    else:
        shunt_scene(c, b)
        if b < 48.6:
            c.rect(0, 0, W, H, (34, 22, 78), 1 - (b - 48) / .6)
        if b < SNAP:
            label(c, "LAS MODERNAS...", 14, CREAM, 2, b - 48.2)
        elif b < MELT + 1.2:
            label(c, "¡CLAC!", 12, PINK, 3, b - SNAP)
        elif b < PULL:
            label(c, "¡UN ATAJO!", 12, YELLOW, 3, b - MELT - 1.2)
        elif b < OFF2:
            label(c, "¿Y SI LA QUITO?", 14, CREAM, 2, b - PULL)
        else:
            t = b - OFF2
            a = clamp01(t * 4)
            c.rect(0, 10, W, 68, NIGHT, .85 * a); c.rect(0, 78, W, 2, PINK, a)
            p = (1 - ease_out_back(t * 3, 2)) * 6
            c.text("¡SE APAGAN", 90, 14 + p, CREAM, 3, "center", a)
            c.text("TODAS!", 90, 44 + p, YELLOW, 3, "center", a)
    c.oy = oy


# ---------- portada ----------
COVER_LINES = ["¿SE", "APAGAN", "TODAS?"]
COVER_ACCENT = 2


def cover_art(c):
    salon(c, 9.9, 1.0, 1.0)
    c.disc(CUX, CUY, 10, SPARK, .35)
    zoom(c, 1.25, CUX, CUY, 0, 48)


SCENES = [
    (0, 58, None, s_main, False),
    (58, 64, None, s_outro, False),
]

SUBS = [
    (0.0, "ESTA BOMBILLA", .5), (1.8, "PARPADEA...", .6),
    (4.4, "SI SE FUNDE", .4), (6.0, "SOLO ESTA...", .4), (7.8, "¿QUÉ PASARÁ?", .4),
    (10.6, "¡CLAC!", .4), (11.8, "¡SE APAGAN TODAS!", .4),
    (14.4, "ESTAS LUCES", .4), (15.6, "VAN EN SERIE", .4), (17.0, "LA CORRIENTE", .4),
    (18.2, "PASA POR TODAS", .4), (19.4, "UNA TRAS OTRA", .4),
    (21.2, "SI UNA SE FUNDE", .4), (22.6, "SE CORTA", .4), (23.6, "EL CAMINO", .4), (24.6, "PARA TODAS", .4),
    (26.6, "HAY QUE BUSCAR", .4), (28.0, "UNA POR UNA...", .4), (30.2, "ESTA NO...", .4),
    (32.0, "ESTA TAMPOCO...", .4), (34.0, "¡AQUÍ ESTÁ!", .4), (35.4, "FILAMENTO ROTO", .4),
    (36.8, "LA CAMBIO...", .4), (39.2, "¡HAY LUZ!", .4), (43.0, "¡FELIZ NAVIDAD!", .4),
    (46.4, "LAS MODERNAS", .4), (47.6, "TRAEN UN TRUCO", .4),
    (50.0, "SI SE FUNDE...", .4), (51.2, "SE DERRITE", .4), (52.2, "UN ATAJO", .4),
    (53.2, "¡Y SIGUEN!", .4), (54.6, "PERO SI LA QUITAS...", .4), (56.2, "¡SE APAGAN TODAS!", .4),
]

SFX = (
    [(0, "whoosh")]
    # cada parpadeo, un chisporroteo; desde el segundo 2, cada uno una nota más aguda (tensión)
    + [(t, "buzz") for t in FLICK]
    + [(t, f"pluck:{nt(k)}") for k, t in enumerate(FLICK[4:])]
    + [(CLAC, "clac"), (CLAC + .05, "power_down")]
    + [(14.2, "whoosh"), (D_ON, "power_up"), (D_ON + .1, "ding")]
    # el punto guía pasa por cada bombilla: una nota por bombilla
    + [(D_RUN + DS[k] / RUN_V, f"note:{nt(k + 2)}") for k in range(len(DBULBS))]
    + [(D_BREAK, "clac"), (D_BREAK + .05, "power_down"), (22.4, "error"), (25.8, "whoosh")]
    # la lupa prueba cada bombilla: una nota cada una, y la culpable suena distinta
    + [(26.1, "whoosh")] + [(SEARCH0 + i * STEP, f"pluck:{nt(2 + i)}") for i in range(len(SEARCH) - 1)]
    + [(FOUND, "error"), (FOUND + .1, "ding"), (FOUND + .4, "sweep_up")]
    + [(NEW_IN, "slide"), (NEW_CLIC, "clic")]
    + [(LIGHT_BACK, "power_up")]
    + [(t, f"note:{nt(k + 7)}") for t, k in MEL] + [(t, f"pluck:{nt(k)}") for t, k in MEL]
    + [(47.6, "whoosh"), (SNAP, "clac"), (MELT, "sizzle"), (MELT + 1.2, "ding")]
    + [(MELT + 1.2 + k * .6, f"pluck:{nt(4 + k)}") for k in range(4)]
    + [(PULL, "whoosh"), (OFF2, "power_down"), (OFF2 + .1, "thud"), (OFF2 + .3, f"note:{nt(0)}")]
    + outro_sfx(58)
)
