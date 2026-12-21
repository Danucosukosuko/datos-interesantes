"""Tema: ¿Qué probabilidad hay de que te toque el Gordo de Navidad? (matemáticas; serie navideña; 30 s)

Datos verificados (21-dic-2026; el sorteo es el 22-dic-2026):
- 100.000 bolas de números (00000-99999) en el bombo grande: «En el bombo grande entran las 100.000 bolas de
  números» (dossier de prensa Navidad 2026, Loterías y Apuestas del Estado).
- Bolas de madera de boj, 3 gramos y 18 mm de diámetro (mismo dossier) -> 100.000 x 18 mm = 1.800 m en fila.
- Probabilidad del Gordo con un número: 1 entre 100.000 (0,001 %) (Libertad Digital, 17-dic-2026; Diario de Avisos).
- Cuenta propia: 16 caras seguidas = 1/2^16 = 1 entre 65.536, MÁS probable que el Gordo; 17 serían 1 entre
  131.072 (menos probable). Por eso son 16.
- Cuenta propia: un número por sorteo y un sorteo al año -> de media, un Gordo cada 100.000 años.
Solo divulgación: no se anima a jugar ni se enseña ningún número. La cara de la moneda es una carita inventada.
Sin voz (no hay clave de ElevenLabs en esta ejecución): SUBS a mano.
"""
import math
import numpy as np
from PIL import Image, ImageDraw
from engine import gfx, audio
from engine.gfx import (W, H, CREAM, YELLOW, PINK, NIGHT, NAVY, PURPLE, LILAC, BLUE, TEAL, GREEN, DGREEN,
                        WOOD, DWOOD, mix, clamp01, ease_in_out, ease_out_back, ease_out_cubic, lerp, vgrad)
from engine.outro import s_outro, outro_sfx

TITLE = "¿Qué probabilidad hay de que te toque el Gordo?"
BEATS = 64
XMAS = True
MUSIC_SEED = 20261221
MUSIC_KEY = 55
BOARD_SEED = 1221

SCALE = [0, 2, 3, 5, 7, 8, 10, 12, 14, 15, 17, 19, 20, 22, 24, 26, 27, 29]


def nt(k):
    return MUSIC_KEY + 12 + SCALE[min(k, len(SCALE) - 1)]


GOLD = (255, 200, 60)
GOLD_D = (190, 116, 36)
GOLD_L = (255, 240, 160)
BOJ = (226, 176, 112)
BOJ_D = (158, 104, 62)
BOJ_L = (250, 218, 164)
VELVET = (170, 30, 66)
VELVET_D = (86, 14, 54)


# ---------- sonidos propios ----------
def wood(f, dur=.09, seed=1):
    """Golpe de bola de madera."""
    def make():
        n = int(dur * audio.SR); t = np.arange(n) / audio.SR
        x = np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 2.7 * t) * np.exp(-t * 90)
        x += np.random.default_rng(seed).normal(0, .5, n) * np.exp(-t * 500)
        return (x * np.exp(-t * 55) * .8).astype(np.float32)
    return make


def rattle(dur, n_hits, seed):
    """Bombo girando: muchas bolas de madera chocando."""
    def make():
        rng = np.random.default_rng(seed); N = int((dur + .1) * audio.SR); out = np.zeros(N, np.float32)
        for _ in range(n_hits):
            g = wood(rng.uniform(700, 2300), .05, int(rng.integers(1e6)))()
            i = int(rng.uniform(0, dur) * audio.SR)
            out[i:i + len(g)] += g[:N - i] * rng.uniform(.15, .6)
        return np.tanh(out)
    return make


def coin(land):
    def make():
        n = int((.32 if land else .5) * audio.SR); t = np.arange(n) / audio.SR
        x = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in
                ((3150, .6, 14), (5120, .5, 18), (7480, .3, 26)))
        if not land:                                   # el «tiiin» del pulgar, vibrando al girar
            x = x * (.6 + .4 * np.sin(2 * np.pi * 28 * t))
        return (x * np.minimum(1, t / .001) * .7).astype(np.float32)
    return make


def glass():
    n = int(.9 * audio.SR); t = np.arange(n) / audio.SR
    return (sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in
                ((1980, .6, 5), (4310, .35, 8), (6720, .2, 12))) * .8).astype(np.float32)


for _k in range(8):
    audio.CUSTOM[f"wood{_k}"] = (wood(620 + 110 * _k, .1, _k), .5)
audio.CUSTOM["rattle"] = (rattle(.468, 26, 3), .5)
audio.CUSTOM["rattle2"] = (rattle(.468, 26, 9), .5)
audio.CUSTOM["flick"] = (coin(False), .26)
audio.CUSTOM["land"] = (coin(True), .3)
audio.CUSTOM["glass"] = (glass, .5)

MUSIC_DUCK = [(0, 4, .55), (32.3, 36, .12), (40.5, 46, .45), (46, 48, .06), (48, 50, .4)]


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
    c.rect(90 - w / 2 - 7, y - 4, w + 14, 10 * sc + 8, NIGHT, a=.8 * clamp01(t * 4))
    c.text(txt, 90, y + (1 - p) * 6, col, sc, "center")


def ball(c, x, y, r, gold=False, face=None, spin=0.0):
    """Bola de boj (o la dorada, la tuya)."""
    m, d, l = (GOLD, GOLD_D, GOLD_L) if gold else (BOJ, BOJ_D, BOJ_L)
    c.disc(x, y, r, d)
    c.disc(x - r * .12, y - r * .14, r * .86, m)
    if r > 9:
        for k in range(3):                              # veta de la madera
            c.ring(x + r * .5, y + r * .7, r * (.5 + .32 * k), max(1, r * .05), mix(m, d, .35), .55, -170, -95)
    c.disc(x - r * .4, y - r * .42, max(1, r * .24), l)
    if face:
        s = max(1, int(r / 8))
        c.text(face, x + s * .5, y - 6.2 * s + math.sin(spin) * r * .15, DWOOD if not gold else (120, 50, 30), s, "center",
               shadow=False)


# ---------- el teatro y el bombo ----------
CX, CY, R = 90, 146, 57
_BG = {}


def theatre():
    if "t" in _BG:
        return _BG["t"]
    img = np.zeros((H, W, 3), np.float32); c = gfx.Canvas(img)
    vgrad(c, 0, H, (52, 22, 92), (120, 32, 92))
    for x in range(W):                                   # telón con pliegues
        f = .5 + .5 * math.sin(x * .42 + .6 * math.sin(x * .09))
        edge = clamp01(abs(x - 90) / 90)
        col = mix(VELVET_D, VELVET, f * (1 - .45 * edge))
        c.rect(x, 0, 1, 238, col)
        if f > .93:
            c.rect(x, 0, 1, 238, (226, 70, 96), .5)
    for k in range(5):                                   # guirnaldas de tela arriba
        for x in range(-20, 21):
            yy = 27 + 15 * math.cos(x / 20 * math.pi / 2)
            c.rect(18 + k * 36 + x, 0, 1, yy, mix(VELVET, VELVET_D, abs(x) / 24)); c.rect(18 + k * 36 + x, yy, 1, 3, GOLD)
            if x % 3 == 0:
                c.rect(18 + k * 36 + x, yy + 3, 1, 4, GOLD_D)
    vgrad(c, 238, H, (168, 98, 66), (70, 34, 54))        # tarima
    for k in range(-9, 10):
        c.line(90 + k * 14, 238, 90 + k * 34, H, (74, 36, 52), .8)
    c.rect(0, 236, W, 3, GOLD); c.rect(0, 239, W, 2, GOLD_D)
    for k in range(4):                                   # ponsetias y regalos al fondo
        x = (12, 34, 146, 168)[k]
        c.rect(x - 7, 222, 14, 16, (TEAL, PINK, BLUE, GREEN)[k]); c.rect(x - 1, 222, 3, 16, CREAM); c.rect(x - 7, 228, 14, 2, CREAM)
        for q in range(6):
            a = q * math.pi / 3; c.disc(x + 7 * math.cos(a), 211 + 6 * math.sin(a), 5, DGREEN)
        for q in range(5):
            a = q * 1.257 + .3; c.disc(x + 5 * math.cos(a), 211 + 5 * math.sin(a), 4, (236, 48, 70))
        c.disc(x, 211, 2, YELLOW)
    _BG["t"] = img
    return img


def beams(c, b, k=1.0):
    ys, xs = np.mgrid[0:H, 0:W]
    for i, x0 in enumerate((10, 170)):
        tx = 90 + 16 * math.sin(b * .5 + i * 2)
        cx = x0 + (tx - x0) * ys / 190
        w = 5 + ys * .22
        m = np.clip(1 - np.abs(xs - cx) / w, 0, 1) * np.clip(1 - ys / 270, 0, 1) * .3 * k
        c.img[:] = c.img + (np.array(YELLOW, np.float32) - c.img) * m[..., None]


# física sencilla: bolas dentro de una esfera que gira
NB = 74
_SIM = None


def sim():
    global _SIM
    if _SIM is not None:
        return _SIM
    rng = np.random.default_rng(4)
    r = np.full(NB, 5.0); r[0] = 10.0
    p = rng.uniform(-34, 34, (NB, 2)); v = np.zeros((NB, 2)); p[0] = (4, -8)
    dt = 1 / 60; out = []
    iu, ju = np.triu_indices(NB, 1)
    for f in range(60 * 12 + 90):
        v[:, 1] += 300 * dt
        d0 = np.hypot(p[:, 0], p[:, 1]) + 1e-6
        near = d0 > R - 14
        tang = np.stack([p[:, 1], -p[:, 0]], 1) / d0[:, None]
        v[near] += (tang[near] * -205 - v[near]) * .16   # la pared arrastra las bolas
        v[0] += (-p[0] * 9 + [0, -190]) * dt              # la dorada tiende al centro: que siempre se vea
        v *= .995
        p += v * dt
        for _ in range(4):
            dd = p[iu] - p[ju]; dist = np.hypot(dd[:, 0], dd[:, 1]) + 1e-6
            ov = r[iu] + r[ju] - dist; m = ov > 0
            n = dd[m] / dist[m, None]; push = n * ov[m, None] * .5
            np.add.at(p, iu[m], push); np.add.at(p, ju[m], -push)
            rel = ((v[iu[m]] - v[ju[m]]) * n).sum(1); imp = np.where(rel < 0, -rel * .7, 0)[:, None] * n
            np.add.at(v, iu[m], imp * .5); np.add.at(v, ju[m], -imp * .5)
            d0 = np.hypot(p[:, 0], p[:, 1]) + 1e-6; lim = R - 3 - r; m = d0 > lim
            n = p[m] / d0[m, None]; p[m] = n * lim[m, None]
            vn = (v[m] * n).sum(1); v[m] -= n * np.maximum(vn, 0)[:, None] * 1.4
        v = np.clip(v, -330, 330)
        if f >= 90:
            out.append(p.copy())
    _SIM = np.array(out)
    return _SIM


def drum(c, b, off=0.0, gold=True, spin=1.0):
    P = sim(); f = (max(0, b) * .46875 * 60 + off) % (len(P) - 2); i = int(f)
    p = P[i] + (P[i + 1] - P[i]) * (f - i)
    # soporte
    for s in (-1, 1):
        poly(c, [(CX + s * 62, CY - 5), (CX + s * 67, CY - 5), (CX + s * 74, 240), (CX + s * 62, 240)], GOLD_D)
        poly(c, [(CX + s * 63, CY - 5), (CX + s * 65, CY - 5), (CX + s * 69, 240), (CX + s * 64, 240)], GOLD)
        c.disc(CX + s * 63, CY, 7, GOLD_D); c.disc(CX + s * 63, CY, 5, GOLD); c.disc(CX + s * 62, CY - 1, 2, GOLD_L)
    c.rect(CX - 78, 238, 156, 6, GOLD_D); c.rect(CX - 78, 238, 156, 2, GOLD_L)
    c.disc(CX, CY, R, (40, 14, 56), .72)
    ph = b * .9 * spin
    for k in range(9):                                   # barrotes de detrás
        a = (ph + k * 2 * math.pi / 9) % (2 * math.pi)
        if math.cos(a) < 0:
            wire(c, math.sin(a), GOLD_D, .7)
    for k in range(NB - 1, -1, -1):
        x, y = CX + p[k, 0], CY + p[k, 1]
        if k == 0:
            if gold:
                c.disc(x, y, 16 + 2 * math.sin(b * math.pi), YELLOW, .28)
                ball(c, x, y, 10, True, "TÚ")
        else:
            ball(c, x, y, 5)
    for k in range(9):
        a = (ph + k * 2 * math.pi / 9) % (2 * math.pi)
        if math.cos(a) >= 0:
            wire(c, math.sin(a), GOLD, .8)
    c.ring(CX, CY, R - 1, 3, GOLD, 1, -180, 180); c.ring(CX, CY, R + 1, 1, GOLD_D, 1, -180, 180)
    c.ring(CX, CY, R - 7, 2, CREAM, .55, -150, -110)


def wire(c, s, col, a):
    last = None
    for x in range(-R + 2, R - 1, 3):
        y = R * s * math.sqrt(max(0, 1 - (x / R) ** 2))
        if last:
            c.line(CX + last[0], CY + last[1], CX + x, CY + y, col, a)
        last = (x, y)


def cup(c, x, y, s=1.0):
    """Copa de cristal; (x, y) = centro de la boca."""
    for k in range(int(22 * s)):
        hw = 17 * s * math.sqrt(max(0, 1 - (k / (23 * s)) ** 2))
        c.rect(x - hw, y + k, 2 * hw, 1, (170, 220, 255), .28); c.rect(x - hw, y + k, 2, 1, CREAM, .8); c.rect(x + hw - 2, y + k, 2, 1, (170, 220, 255), .8)
    c.rect(x - 18 * s, y - 1, 36 * s, 2, CREAM, .85)
    c.rect(x - 1.5, y + 22 * s, 4, 10 * s, (170, 220, 255), .8); c.rect(x - 11 * s, y + 32 * s, 22 * s, 3, CREAM, .8)


def shot_drum(c, b):
    c.img[:] = theatre(); beams(c, b)
    drum(c, b)
    if b < 8:
        for k in range(6):                                # bolas que van cayendo del bombo: cada una, una nota
            t = b - (k + .1) + .55
            if 0 <= t < 1.1:
                y = CY + R + 2 + 62 * t * t; x = CX + (k % 2 * 2 - 1) * 18 * t
                ball(c, x, min(y, 262), 6)
    c.rect(CX - 8, CY + R - 1, 16, 8, GOLD_D); c.rect(CX - 8, CY + R - 1, 16, 2, GOLD_L)


def hook(c, b):
    c.rect(0, 16, W, 66, NIGHT, a=.82); c.rect(0, 82, W, 2, PINK, .9)
    pulse = math.exp(-(b % 1) * 5)
    c.text("¿TE TOCA", 90, 18, CREAM, 3, "center")
    c.ox = round(math.sin(b * 40) * 1.5 * pulse)
    c.text("EL GORDO?", 90, 47, mix(YELLOW, CREAM, pulse * .3), 3, "center"); c.ox = 0


# ---------- la calle: 100.000 bolas en fila ----------
ZG = 74.0                       # posición de la bola dorada
S0, S1 = 9.0, 17.6


def cam(b):
    t = clamp01((b - S0) / (S1 - S0))
    return (ZG - 2.7) * (1 - (1 - t) ** 2.2)


def cam_inv(z):
    t = 1 - (1 - z / (ZG - 2.7)) ** (1 / 2.2)
    return S0 + t * (S1 - S0)


ARCH = [z for z in range(6, 70, 7)]
FOC, HOR = 96.0, 122.0


def street(c, b):
    z0 = cam(b)
    vgrad(c, 0, 80, (16, 16, 66), (72, 44, 142)); vgrad(c, 80, 126, (72, 44, 142), (240, 124, 150))
    for k in range(40):
        c.rect((k * 61) % 178, (k * 29) % 84, 1, 1, CREAM, .3 + .5 * ((k + int(b)) % 3) / 3)
    c.disc(90, 104, 16, YELLOW, .12); c.disc(90, 104, 10, (255, 240, 204))
    im = Image.fromarray(np.clip(c.img, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)

    def P(x, y, z):                                      # mundo -> pantalla (y hacia arriba, suelo = 0)
        zz = max(.35, z - z0)
        return (90 + x * FOC / zz, HOR + (1.55 - y) * FOC / zz)

    def fog(col, z):
        return tuple(int(v) for v in mix(col, (190, 100, 150), clamp01((z - z0) / 46) * .75))

    for k in range(int(HOR), H, 2):                       # calzada y aceras hasta el borde
        zz = 1.55 * FOC / max(1, k - HOR + 1)
        d.rectangle([0, k, W, k + 1], fill=fog((132, 116, 170), z0 + zz))
        hw = 2.7 * FOC / zz
        d.rectangle([90 - hw, k, 90 + hw, k + 1], fill=fog((74, 62, 122), z0 + zz))
        if ((z0 + zz) * .5) % 1 < .5:                      # rayas junto a la acera: se nota la velocidad
            for q in (-1, 1):
                d.rectangle([90 + q * hw * .8 - hw * .03, k, 90 + q * hw * .8 + hw * .03, k + 1], fill=fog((214, 200, 236), z0 + zz))
    n0 = int(z0 // 6)
    cols = [(206, 92, 98), (236, 164, 92), (92, 146, 184), (196, 112, 162), (112, 164, 128)]
    for n in range(n0 + 9, n0 - 1, -1):
        za, zb = n * 6, n * 6 + 6
        for s in (-1, 1):
            col = cols[(n * 2 + (s > 0)) % 5]; hh = 7.5 + (n * 7 + (s > 0) * 3) % 5
            za_ = max(za, z0 + .36)
            if zb <= z0 + .4:
                continue
            d.polygon([P(s * 3.6, 0, za_), P(s * 3.6, hh, za_), P(s * 3.6, hh, zb), P(s * 3.6, 0, zb)], fill=fog(col, za + 3))
            d.polygon([P(s * 3.6, hh - .5, za_), P(s * 3.6, hh, za_), P(s * 3.6, hh, zb), P(s * 3.6, hh - .5, zb)], fill=fog((90, 50, 90), za + 3))
            d.polygon([P(s * 3.6, 0, za_), P(s * 2.7, 0, za_), P(s * 2.7, 0, zb), P(s * 3.6, 0, zb)], fill=fog((150, 132, 180), za + 3))
            for fl in range(int(hh // 2)):
                for q in range(3):
                    a, e = za + .6 + q * 1.9, za + 1.7 + q * 1.9
                    if a < z0 + .5:
                        continue
                    lit = (n * 5 + fl * 3 + q * 7 + (s > 0)) % 4 != 0
                    wc = (255, 208, 110) if lit else (62, 54, 116)
                    if fl == 0:
                        wc = ((255, 170, 90), (120, 220, 210), (255, 120, 160))[(n + q) % 3]
                    y0 = .35 + fl * 2
                    d.polygon([P(s * 3.6, y0, a), P(s * 3.6, y0 + 1.3, a), P(s * 3.6, y0 + 1.3, e), P(s * 3.6, y0, e)], fill=fog(wc, a))
    c.img[:] = np.asarray(im, np.float32)
    items = [(z, "a", k) for k, z in enumerate(ARCH)] + [(k * .5, "b", k) for k in range(int(z0 * 2), int(z0 * 2) + 100)
                                                         if k * .5 < ZG - .6 or k * .5 > ZG + .6] + [(ZG, "g", 0)]
    for z, typ, k in sorted(items, reverse=True):
        dz = z - z0
        if dz < .42 or dz > 60:
            continue
        s = FOC / dz; a = clamp01((62 - dz) / 20)
        if typ == "a":                                    # arcos de luces navideñas
            n = 17
            for q in range(n):
                f = q / (n - 1) * 2 - 1
                x = 90 + f * 3.4 * s; y = HOR - (.9 + .9 * (1 - f * f)) * s
                col = gfx.XMAS_COLS[(q + k + int(b * 2)) % 5]; rr = max(1, .11 * s)
                if rr > 1.6:
                    c.disc(x, y, rr * 2.2, col, .25 * a)
                    c.disc(x, y, rr, col, a)
                else:
                    c.rect(x, y, 2, 2, col, a)
        else:
            r = (.24 if typ == "b" else .62) * s
            y = HOR + 1.55 * s - r
            if y - r > H:
                continue
            c.rect(90 - r, y + r * .85, 2 * r, max(1, r * .3), (40, 28, 84), .5)
            if typ == "g":
                c.disc(90, y, r * 1.5 + math.sin(b * math.pi) * 2, YELLOW, .25)
                ball(c, 90, y, r, True, "TÚ" if r > 7 else None)
            else:
                ball(c, 90, y, max(1, r))
    gfx.xmas_snow(c, b, 26, .7)


# ---------- el salón de casa: la moneda ----------
LANDS = [23.5, 24.5, 25.5, 26.25, 27, 27.5, 28, 28.5, 29, 29.5, 30, 30.5, 31, 31.5, 32.0, 36.0]


def room():
    if "r" in _BG:
        return _BG["r"]
    img = np.zeros((H, W, 3), np.float32); c = gfx.Canvas(img)
    vgrad(c, 0, 200, (30, 70, 116), (58, 124, 146))
    for k in range(15):                                  # papel pintado
        c.rect(k * 12, 0, 5, 200, (80, 150, 166), .22)
        for j in range(8):
            c.sprite([".#.", "###", ".#."], k * 12 + 7, 8 + j * 24 + (k % 2) * 12, {"#": (110, 184, 184)}, 1, .5)
    c.rect(8, 92, 52, 66, CREAM); vgrad(c, 96, 154, (22, 20, 70), (96, 66, 150), 12, 56)   # ventana
    for k in range(5):
        c.rect(13 + k * 9, 136 - (k * 7) % 12, 7, 30, (46, 38, 92)); c.rect(15 + k * 9, 142 - (k * 7) % 12, 2, 3, YELLOW)
    c.rect(12, 150, 44, 4, CREAM); c.rect(33, 96, 2, 58, CREAM); c.rect(12, 123, 44, 2, CREAM); c.rect(5, 157, 58, 4, (226, 206, 190))
    for s, x in ((0, 2), (1, 56)):
        for k in range(12):
            c.rect(x + k, 86, 1, 78 - (k if s == 0 else 11 - k), mix(PINK, (150, 40, 100), .5 + .5 * math.sin(k * 1.4)))
    c.rect(0, 84, 72, 3, GOLD)
    x0 = 152                                             # árbol
    for lay in range(4):
        for k in range(34):
            hw = 2 + (7 + lay * 6) * k / 34 + (1.5 if k % 6 > 3 else 0)
            c.rect(x0 - hw, 88 + lay * 19 + k, 2 * hw, 1, mix((26, 96, 76), (70, 166, 100), .5 + .5 * math.sin(k * .5)))
            c.rect(x0 + hw * .3, 88 + lay * 19 + k, hw * .7, 1, (14, 54, 66), .4)
    c.rect(66, 158, 60, 34, WOOD); c.rect(66, 158, 60, 3, (196, 132, 78)); c.rect(95, 162, 2, 28, DWOOD); c.disc(91, 176, 1.5, GOLD); c.disc(101, 176, 1.5, GOLD)
    c.rect(68, 112, 56, 42, (30, 26, 48)); c.rect(90, 154, 12, 4, (30, 26, 48))   # tele
    vgrad(c, 188, H, (214, 62, 84), (128, 26, 66))         # mesa con mantel
    for k in range(-7, 8):
        c.line(90 + k * 20, 188, 90 + k * 36, H, CREAM, .16, 3)
    for y in (196, 210, 230, 256, 290):
        c.rect(0, y, W, 3, CREAM, .14)
    c.rect(0, 186, W, 3, CREAM)
    _BG["r"] = img
    return img


def coin_face(c, x, y, r, w=1.0, heads=True):
    """Moneda vista con anchura vertical w (0..1) mientras gira."""
    w = max(.08, abs(w)); n = int(r)
    for k in range(-n, n + 1):
        hw = math.sqrt(max(0, r * r - k * k))
        c.rect(x - hw, y + k * w + 2, 2 * hw, 2, (120, 70, 40))
    for k in range(-n, n + 1):
        hw = math.sqrt(max(0, r * r - k * k)); hi = math.sqrt(max(0, (r * .72) ** 2 - k * k))
        c.rect(x - hw, y + k * w, 2 * hw, max(1, w + .3), (212, 214, 226))
        if hi > 0:
            c.rect(x - hi, y + k * w, 2 * hi, max(1, w + .3), GOLD)
    if w > .5:
        k = r / 20; dk = (124, 62, 30)
        if heads:
            c.rect(x - 7 * k, y - 6 * k * w, 3 * k, 5 * k, dk); c.rect(x + 4 * k, y - 6 * k * w, 3 * k, 5 * k, dk)
            for q in range(-6, 7):
                c.rect(x + q * k, y + (7 - q * q / 9) * k * w, k + .5, 2 * k, dk)


def salon(c, b):
    c.img[:] = room()
    for k in range(14):                                  # nieve tras el cristal
        c.rect(13 + (k * 17) % 42, 96 + (k * 23 + b * 6) % 53, 1, 1, CREAM, .9)
    for k in range(17):                                  # luces del árbol
        lay = k % 4; f = ((k * 5) % 7) / 6 * 2 - 1
        x = 152 + f * (7 + lay * 6); y = 112 + lay * 19 + (k % 3) * 3; col = gfx.XMAS_COLS[k % 5]
        on = (k + int(b)) % 2
        c.disc(x, y, 4, col, .3 * on); c.rect(x - 1, y - 1, 3, 3, mix(col, NIGHT, 0 if on else .4))
    c.sprite(["..#..", ".###.", "#####", ".###.", ".#.#."], 147, 80, {"#": YELLOW}, 2)
    c.rect(71, 115, 50, 36, VELVET); vgrad(c, 143, 151, (168, 98, 66), (110, 60, 60), 71, 121)   # el sorteo, en la tele
    c.ring(96, 131, 13, 2, GOLD, 1, -180, 180); c.disc(96, 131, 12, (60, 20, 60))
    for k in range(9):
        a = b * 2.6 + k * .7; q = 3 + (k * 5) % 7
        c.disc(96 + q * math.cos(a), 132 + q * math.sin(a), 2, GOLD if k == 0 else BOJ)
    c.rect(71, 115, 50, 36, SKYT, .06 + .05 * math.sin(b * 9)); c.line(74, 118, 82, 118, CREAM, .5)
    done = sum(1 for t in LANDS if t <= b)
    for k in range(16):                                  # 16 huecos en la mesa
        x = 20 + (k % 8) * 20; y = 204 + (k // 8) * 20
        c.disc(x, y, 8, (96, 18, 56), .8); c.ring(x, y, 7, 1, CREAM, .35, -180, 180)
        if k < done:
            p = ease_out_back((b - LANDS[k]) * 4, 2.2)
            if b - LANDS[k] < .8:
                c.disc(x, y, 13, YELLOW, .4 * (1 - (b - LANDS[k]) / .8))
            coin_face(c, x, y - (1 - p) * 14, 8)
    cur = next((k for k, t in enumerate(LANDS) if t > b), None)
    if cur is not None and b >= 20.5:                    # moneda en el aire
        t0 = LANDS[cur - 1] if cur else 22.4; t1 = LANDS[cur]
        f = clamp01((b - t0) / (t1 - t0)); last = cur == 15
        hh = 50 if last else 34 + 12 * (t1 - t0)
        y = 158 - hh * 4 * f * (1 - f); turns = 10 if last else max(2, round((t1 - t0) * 4))
        r = 24 + (6 * math.sin(math.pi * f) if last else 0)
        coin_face(c, 90, y, r, math.cos(math.pi * turns * f) if f < 1 else 1)
        if last:
            for q in range(8):
                a = q * math.pi / 4 + b * 2
                c.line(90 + 36 * math.cos(a), y + 36 * math.sin(a), 90 + 44 * math.cos(a), y + 44 * math.sin(a), YELLOW, .8, 2)
    elif cur is None:
        q = b - 36
        for k in range(3):
            c.ring(90, 150, 20 + q * 34 - k * 12, 3, (YELLOW, PINK, TEAL)[k], clamp01(1.2 - q * .6), -180, 180)
        coin_face(c, 90, 150 - 6 * abs(math.sin(q * math.pi)) * math.exp(-q), 32)
    return done


SKYT = (150, 200, 255)


# ---------- la bola que cae ----------
HITS = [41 + k for k in range(6)]        # cada escalón, una nota
STP = [(38, 86), (128, 106), (48, 128), (132, 150), (56, 172), (112, 190)]     # punto de golpe en cada rampa
DROP = 48.0
CUP = (90, 214)


def ball_pos(b):
    if b < HITS[0]:
        f = clamp01((b - 40) / 1); return lerp(90, STP[0][0], f), lerp(40, STP[0][1], f * f)
    for k in range(5):
        if b < HITS[k + 1]:
            f = b - HITS[k]; (x0, y0), (x1, y1) = STP[k], STP[k + 1]
            return lerp(x0, x1, f), lerp(y0, y1, f) - 11 * 4 * f * (1 - f) * (1 - f)
    if b < 47.4:                                         # se para en el borde, dudando
        f = clamp01((b - 46) / 1.4); x = 112 - 9 * f + 1.6 * math.sin(b * 9) * f
        return x, 190
    f = clamp01((b - 47.4) / .6)
    return lerp(103, 90, f), lerp(190, 226, f * f)


def chute(c, b):
    c.img[:] = theatre()
    c.rect(0, 0, W, H, (12, 8, 40), .55)
    bx, by = ball_pos(b)
    ys, xs = np.mgrid[0:H, 0:W]                          # foco que sigue a la bola
    m = np.clip(1.25 - np.hypot(xs - bx, ys - by) / 60, 0, 1)[..., None]
    c.img[:] = c.img * (1 - .5 * m) + theatre() * .5 * m + np.array((70, 50, 20), np.float32) * m
    for k, (x, y) in enumerate(STP):                     # rampas doradas
        s = 1 if k % 2 == 0 else -1
        hit = max(0, 1 - (b - HITS[k]) * 1.5) if b >= HITS[k] else 0
        x0, x1 = x - s * 24, x + s * (26 if k < 5 else 6)
        col = mix(GOLD, CREAM, hit)
        yy = y + 11
        c.line(x0, yy - 4, x1, yy + 3, GOLD_D, 1, 5); c.line(x0, yy - 5, x1, yy + 2, col, 1, 3)
        c.disc(x0, yy - 4, 4, GOLD_D); c.disc(x0, yy - 4, 2, GOLD_L)
        if hit:
            c.ring(x, y + 8, 8 + (1 - hit) * 22, 2, gfx.XMAS_COLS[k % 5], hit, -175, -5)
    if b < DROP:
        cup(c, *CUP, 1.0)
        q = .5 + .5 * math.sin(b * 6)
        c.disc(bx, by, 14, YELLOW, .15 + .1 * q)
        c.disc(bx, by, 10, (34, 22, 60)); c.ring(bx, by, 9, 2, GOLD_L, .9, -170, -60)
        c.text("?", bx + 1, by - 7, YELLOW, 1, "center", shadow=False)
        zoom(c, 1 + .5 * ease_in_out((b - 45.6) / 1.8), 98, 200)
    else:
        t = b - DROP
        c.rect(0, 0, W, H, (20, 10, 50), .45)
        for k in range(14):                               # rayos
            a = k * math.pi / 7 + b * .25
            poly(c, [(90, 150), (90 + 260 * math.cos(a), 150 + 260 * math.sin(a)), (90 + 260 * math.cos(a + .2), 150 + 260 * math.sin(a + .2))], PURPLE, .35)
        p = ease_out_back(t * 2.4, 2.2)
        ball(c, 90, 152, 46 * p, False, "NO" if t > .15 else None)
        if t < .35:
            c.rect(0, 0, W, H, CREAM, .8 * (1 - t / .35))


# ---------- 100.000 años ----------
def years(b):
    f = clamp01((b - 50.2) / 4.3)
    return 2026 + int(100000 * f ** 3)


def fut(c, b):
    t = clamp01((b - 50.2) / 4.3)
    c.img[:] = theatre()
    ph = 30 * t ** 2                                      # días y noches que pasan volando
    if b < 54.5:
        k = .5 + .5 * math.sin(ph * 2)
        c.img[:] = c.img * np.array(mix((.55, .55, 1.0), (1.15, 1.0, .8), k), np.float32)
    drum(c, 20 + 3 * t + (b - 50) * .5, 0, gold=b < 54.5, spin=1 + 2 * t)
    for (x, y, s) in ((26, 88, 1), (154, 88, -1)):         # telarañas y polvo
        for q in range(5):
            a = q * .39
            c.line(x, y, x + s * 30 * t * math.cos(a), y + 30 * t * math.sin(a), CREAM, .6 * t)
        for rr in (10, 18, 26):
            c.ring(x, y, rr * t, 1, CREAM, .5 * t, 0 if s > 0 else 90, 90 if s > 0 else 180)
    for x in range(CX - 40, CX + 41):                     # nieve/polvo acumulado encima
        yy = CY - math.sqrt(R * R - (x - CX) ** 2)
        hh = 9 * t * math.cos((x - CX) / 40 * math.pi / 2)
        c.rect(x, yy - hh, 1, hh + 1, CREAM)
    if b >= 54.5:
        q = b - 54.5
        c.rect(0, 0, W, H, (30, 12, 60), .5 * clamp01(q * 3))
        for k in range(14):
            a = k * math.pi / 7 + b * .3
            poly(c, [(90, 160), (90 + 260 * math.cos(a), 160 + 260 * math.sin(a)), (90 + 260 * math.cos(a + .22), 160 + 260 * math.sin(a + .22))], YELLOW, .22)
        p = ease_out_back(q * 2, 2.0); r = 42 * p; y = 160 + 2 * math.sin(b * math.pi)
        c.disc(90, y, r * 1.25, YELLOW, .25)
        ball(c, 90, y, r, True)
        if q > .2:                                         # cara de abuelo con barba
            for s in (-1, 1):
                c.rect(90 + s * 14 - 3, y - 12, 6, 2 if (b % 2) < .2 else 8, (90, 40, 30))
                c.rect(90 + s * 14 - 6, y - 21, 12, 4, CREAM)
            for k in range(-26, 27):
                hh = (34 + 5 * math.sin(k * .9)) * math.sqrt(max(0, 1 - (k / 27) ** 2))
                c.rect(90 + k, y + 8, 1, hh + 6, CREAM if k % 4 else (226, 214, 226))
            c.disc(82, y + 9, 7, CREAM); c.disc(98, y + 9, 7, CREAM); c.rect(85, y + 14, 11, 4, (170, 60, 60))
        for k in range(46):                                # confeti
            x = (k * 47 + 9 * math.sin(b * 2 + k)) % W; yy = (k * 31) % 90 - 90 + q * (70 + k % 40)
            c.rect(x, yy, 3, 3 + k % 3, gfx.XMAS_COLS[k % 5])
        if q < .3:
            c.rect(0, 0, W, H, CREAM, .75 * (1 - q / .3))


def s_main(c, l, d, b, h_):
    oy = c.oy; c.oy = 0
    if b < 9:
        shot_drum(c, b)
        q = ease_in_out((b - 4) / 5)
        zoom(c, 1 + .02 * b + .25 * q + (3 * (b - 8) ** 2 if b > 8 else 0), 90, 146, 0, oy)
        if b < 4:
            hook(c, b)
        else:
            gfx.xmas_garland(c, b)
            if b < 8.3:
                n = int(100000 * ease_out_cubic((b - 4) / 2))
                label(c, f"{n // 1000}.{n % 1000:03d}" if n >= 1000 else str(n), 30, YELLOW, 3, b - 3.6)
    elif b < 19.6:
        street(c, b)
        zoom(c, 1.02, 90, 122, 0, oy)
        if 10.2 <= b < 14.4:
            label(c, "1,8 KM", 26, YELLOW, 3, b - 10.2)
        if b < 9.5:
            c.rect(0, 0, W, H, GOLD_L, 1 - (b - 9) * 2)
    elif b < 40:
        done = salon(c, b)
        sh = 3 * math.exp(-(b - 36) * 4) if b >= 36 else 0
        zoom(c, 1.0 + (.12 * ease_in_out((b - 32.2) / 3.5) if b < 36 else .12 * math.exp(-(b - 36))), 90, 130, sh * math.sin(b * 50), oy)
        gfx.xmas_garland(c, b)
        if 1 <= done and b < 36:
            pop = math.exp(-(b - LANDS[done - 1]) * 5)
            col = mix(CREAM, YELLOW, pop)
            c.rect(52, 22, 76, 56, NIGHT, .8)
            c.text(str(done), 90, 11 - pop * 3, col, 6, "center")
        elif b >= 36:
            t = b - 36
            if t < .3:
                c.rect(0, 0, W, H, CREAM, .7 * (1 - t / .3))
            c.rect(0, 22, W, 56, NIGHT, .82); c.rect(0, 78, W, 2, PINK)
            if b < 37.6:
                c.text("¡16 CARAS!", 90, 34, YELLOW, 2, "center")
            else:
                c.text("MÁS FÁCIL", 90, 24, CREAM, 2, "center"); c.text("QUE EL GORDO", 90, 48, YELLOW, 2, "center")
        if b < 20:
            c.rect(0, 0, W, H, NIGHT, 1 - (b - 19.6) / .4)
    elif b < 50:
        chute(c, b)
        sh = 5 * math.exp(-(b - 48) * 4) if b >= 48 else 0
        zoom(c, 1.0, 90, 150, sh * math.sin(b * 55), oy)
        gfx.xmas_garland(c, b)
        if b >= 48.3:
            label(c, "NO ES LA TUYA", 40, YELLOW, 2, b - 48.3)
    else:
        fut(c, b)
        zoom(c, 1.02 + .02 * (b - 50), 90, 150, 0, oy)
        gfx.xmas_garland(c, b)
        c.rect(0, 22, W, 58, NIGHT, .82); c.rect(0, 80, W, 2, PINK)
        y = years(b)
        c.text("AÑO", 90, 22, CREAM, 2, "center")
        c.text(f"{y // 1000}.{y % 1000:03d}" if y > 9999 else str(y), 90, 45, YELLOW, 3, "center")
    c.oy = oy


# ---------- portada ----------
COVER_LINES = ["¿TE TOCA", "EL GORDO?"]
COVER_ACCENT = 1


COVER_OFF = 662.75      # la dorada, centrada bajo la lupa


def cover_art(c):
    c.img[:] = theatre(); beams(c, 4.2)
    drum(c, 5.2, COVER_OFF)
    zoom(c, 1.12, 90, 146, 0, 72)


SCENES = [
    (0, 58, None, s_main, False),
    (58, 64, None, s_outro, False),
]

SUBS = [
    (0.0, "LA DORADA", .5), (1.6, "ES LA TUYA...", .5),
    (4.0, "EN EL BOMBO HAY", .35), (6.0, "CIEN MIL BOLAS", .45),
    (9.4, "PUESTAS EN FILA:", .4), (11.4, "¡CASI DOS KILÓMETROS!", .5), (14.4, "Y SOLO UNA...", .5), (17.0, "ES LA TUYA", .5),
    (19.7, "¿ES MUY DIFÍCIL?", .4), (21.4, "TIRA UNA MONEDA", .4), (23.3, "¿SALEN 16 CARAS", .35), (25.2, "SEGUIDAS?", .4),
    (27.0, "CARA...", .4), (28.5, "CARA... CARA...", .5), (30.2, "¡OTRA CARA!", .5), (32.2, "SOLO FALTA UNA...", .5), (34.4, "¿SALDRÁ?", .4),
    (36.1, "¡LO LOGRASTE!", .4), (37.8, "¡Y ES MÁS FÁCIL!", .4),
    (40.0, "¿Y TU BOLA?", .4), (42.0, "AHÍ VA UNA...", .5), (44.4, "¿SERÁ?", .5), (46.2, "¿¿SERÁ??", .5), (48.2, "¡ERA OTRA!", .5),
    (50.1, "UN DÉCIMO AL AÑO...", .4), (52.2, "Y TE TOCARÍA,", .4), (53.4, "DE MEDIA,", .4), (54.6, "¡CADA CIEN MIL AÑOS!", .5),
]

SFX = (
    [(k, "rattle" if k % 2 == 0 else "rattle2") for k in range(9)]
    + [(k + .55, f"note:{nt((4, 2, 5, 3, 7, 9)[k])}") for k in range(6)] + [(k + .55, f"wood{k}") for k in range(6)]
    + [(6, "ding"), (8.3, "whoosh")]
    + [(cam_inv(z), f"note:{nt(k)}") for k, z in enumerate(ARCH)]
    + [(9.2 + k * .25, f"wood{k % 8}") for k in range(24)]
    + [(17.6, "power_up"), (19.5, "whoosh")]
    + [((LANDS[k - 1] if k else 22.4) + .06, "flick") for k in range(0, 16) if k < 4 or k == 15]
    + [(t, "land") for t in LANDS] + [(t, f"note:{nt(k)}") for k, t in enumerate(LANDS[:15])]
    + [(33 + k * .5, f"wood{k}") for k in range(6)]
    + [(36, f"note:{nt(14)}"), (36.25, f"note:{nt(16)}"), (36.5, f"note:{nt(17)}"), (37.6, "power_up")]
    + [(39.8, "whoosh")]
    + [(t, f"note:{nt(m)}") for t, m in zip(HITS, (11, 9, 8, 7, 5, 4))] + [(t, f"wood{7 - k}") for k, t in enumerate(HITS)]
    + [(46.4 + k * .25, "wood0") for k in range(4)]
    + [(48, "glass"), (48, "thud"), (48.4, "power_down")]
    + [(50.2 + 4.2 * (k / 22) ** .5, f"pluck:{nt(k % 14)}") for k in range(22)]
    + [(54.5, "glass"), (54.5, "power_up")] + [(55 + k * .5, f"note:{nt(m)}") for k, m in enumerate((7, 9, 11, 14, 16))]
    + outro_sfx(58)
)
