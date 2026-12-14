"""Tema: ¿Por qué se empañan las gafas al entrar en casa? (física; invierno; formato de 30 s)

Datos verificados (14-dic-2026):
- Las gafas se enfrían en la calle. Al entrar, el aire caliente y húmedo de casa que toca el cristal
  frío se enfría por debajo de su punto de rocío y parte del vapor de agua pasa a líquido: miles de
  gotitas diminutas sobre el cristal (USGS, «Water condensing on chilled eye glasses»: «small water
  droplets coat the surface via condensation»; Billiken, oct-2026, citando a NOAA y ASHRAE: el punto de
  rocío es «la temperatura a la que el aire alcanza la saturación»; por debajo de él se forma
  condensación).
- Cada gotita tiene una superficie curva que «refracta, refleja y dispersa la luz en distintas
  direcciones»: por eso se ve blanco aunque una gota sola sea transparente (Billiken).
- Divulgameteo (J. M. Viñas): sobre el cristal frío se forma «una delgada película de microgotas».
- Punto de rocío del aire a 20 °C y 50 % de humedad: ~9,3 °C (fórmula de Magnus, calculado aquí).
- Si la superficie se mantiene por encima del punto de rocío, no se forman gotas (Billiken): al
  calentarse la gafa, las gotitas se evaporan y se desempaña.
Sin voz (no hay clave de ElevenLabs en esta ejecución): SUBS a mano.
"""
import math
import numpy as np
from engine import gfx
from engine.gfx import (W, H, CREAM, YELLOW, PINK, NIGHT, NAVY, PURPLE, LILAC, BLUE, TEAL, GREEN, DGREEN,
                        SKY1, SKY2, SKY3, WOOD, DWOOD, SHADOW, RED, mix, clamp01, ease_in_out,
                        ease_out_back, ease_out_cubic)
from engine.outro import s_outro, outro_sfx

TITLE = "¿Por qué se empañan las gafas al entrar en casa?"
BEATS = 64
MUSIC_SEED = 20261214
MUSIC_KEY = 55
BOARD_SEED = 1214

SCALE = [0, 2, 3, 5, 7, 8, 10, 12, 14, 15, 17, 19]


def nt(k):
    return MUSIC_KEY + 12 + SCALE[k % len(SCALE)] + 12 * (k // len(SCALE))


SKIN = (246, 198, 164)
SKIN_D = (214, 150, 120)
HAIR = (70, 40, 34)
COAT = (40, 150, 150)
COAT_D = (26, 104, 112)
BEANIE = (255, 196, 60)
BEANIE_D = (220, 140, 40)
FRAME = (30, 24, 40)
SNOW = (214, 214, 244)
SNOW_D = (150, 146, 200)
WARM1 = (255, 196, 150)
WARM2 = (246, 150, 120)
TILE_L = (250, 238, 214)
FOG = (236, 240, 252)
VAPOR = (110, 190, 255)

FX = 90          # centro de la cara
FY = 160
LX, RX = FX - 17, FX + 17   # centros de las lentes
LR = 14                      # radio de la lente

_rng = np.random.default_rng(1214)
BLOBS = []
for _ in range(46):
    ang = _rng.uniform(0, 2 * math.pi)
    rr = math.sqrt(_rng.uniform(0, 1)) * (LR - 2)
    BLOBS.append((math.cos(ang) * rr, math.sin(ang) * rr, _rng.uniform(2.2, 4.2),
                  0.55 * rr / (LR - 2) + 0.45 * _rng.uniform(0, 1)))


# ---------- piezas ----------
def half_disc_top(c, cx, cy, r, col, a=1.0):
    """Media circunferencia superior rellena (por filas de 2 px)."""
    for y in range(int(cy - r), int(cy), 2):
        dy = cy - y
        hw = math.sqrt(max(0.0, r * r - dy * dy))
        c.rect(cx - hw, y, 2 * hw, 2, col, a)


def snow(c, b, n=30, a=0.85, y1=H):
    for k in range(n):
        sp = 3 + (k * 7) % 5
        x = ((k * 37) % 97) / 97 * W + math.sin(b * 0.8 + k) * 3
        y = (k * 53 + b * sp * 2.2) % y1
        s = 2 if k % 3 else 1
        c.rect(x, y, s, s, CREAM, a=a)


def lights(c, b, y0=14, y1=22, sag=10):
    """Guirnalda de luces de Navidad que parpadean."""
    cols = [PINK, YELLOW, VAPOR, GREEN, (255, 140, 60)]
    for x in range(0, W, 2):
        f = x / W
        y = y0 + (y1 - y0) * f + sag * math.sin(f * math.pi)
        c.rect(x, y, 2, 1, (40, 60, 40))
    for k in range(13):
        x = 6 + k * 14
        f = x / W
        y = y0 + (y1 - y0) * f + sag * math.sin(f * math.pi) + 3
        on = (k + int(b * 2)) % 3 != 0
        col = cols[k % len(cols)]
        if on:
            c.disc(x, y, 4, col, a=0.25)
        c.disc(x, y, 2, col if on else mix(col, NIGHT, 0.6))


def pharmacy(c, b, x=6, y=92):
    """Letrero de farmacia: cruz verde y la temperatura de la calle (2 grados)."""
    c.rect(x + 16, y - 8, 4, 8, NAVY)
    c.rect(x - 2, y - 2, 40, 46, SHADOW, a=0.6)
    c.rect(x, y, 36, 42, NIGHT)
    g = 0.75 + 0.25 * math.sin(b * 3)
    col = mix(DGREEN, (120, 255, 140), g)
    c.disc(x + 18, y + 13, 16, (80, 255, 120), a=0.12)
    c.rect(x + 14, y + 3, 8, 20, col)
    c.rect(x + 8, y + 9, 20, 8, col)
    c.text("2", x + 11, y + 26, col, 2, shadow=False)
    c.ring(x + 25, y + 28, 2, 1.5, col, 1.0, -180, 180)


def lamp_post(c, b, x=162):
    c.disc(x - 6, 104, 34, YELLOW, a=0.07)
    c.disc(x - 6, 104, 20, YELLOW, a=0.10)
    c.rect(x, 100, 4, 120, NAVY)
    c.rect(x - 12, 96, 16, 3, NAVY)
    c.rect(x - 14, 99, 10, 6, YELLOW)
    c.rect(x - 14, 99, 10, 1, CREAM)


def street_bg(c, b):
    gfx.vgrad(c, 0, 214, NIGHT, PURPLE)
    for k in range(30):                                     # estrellas
        x = (k * 61) % 176 + 2; y = (k * 29) % 120 + 4
        c.rect(x, y, 1, 1, LILAC, a=0.4 + 0.4 * ((k + int(b * 2)) % 2))
    c.disc(146, 40, 10, CREAM)
    c.disc(150, 37, 9, NIGHT, a=0.9)                        # luna creciente
    off = -clamp01((b - 4) / 10) * 14                         # parallax: vas caminando
    # edificios del fondo con ventanas encendidas
    for k, (bx, bh, col) in enumerate([(-10, 120, NAVY), (24, 96, (52, 44, 100)), (60, 132, NAVY),
                                       (104, 104, (52, 44, 100)), (140, 124, NAVY), (176, 98, (52, 44, 100))]):
        x0 = bx + off
        c.rect(x0, 214 - bh, 38, bh, col)
        c.rect(x0, 214 - bh, 38, 3, SNOW)                    # nieve en el tejado
        for j in range(3):
            for i in range(3):
                lit = (k * 3 + i + j * 2) % 4 != 0
                c.rect(x0 + 5 + i * 11, 214 - bh + 12 + j * 16, 6, 8,
                       YELLOW if lit else (30, 30, 70), a=0.9 if lit else 1.0)
    lights(c, b, 52, 60, 12)
    lamp_post(c, b)
    pharmacy(c, b)
    gfx.vgrad(c, 214, H, SNOW, SNOW_D)
    for k in range(8):                                       # huellas en la nieve
        c.rect(14 + k * 22 + off * 2 % 22, 226 + (k % 2) * 8, 6, 3, SNOW_D, a=0.7)
    snow(c, b)


def kitchen_bg(c, b, steam=1.0):
    gfx.vgrad(c, 0, 118, WARM1, WARM2)
    # azulejos
    for y in range(118, 212, 12):
        for x in range(0, W, 12):
            c.rect(x, y, 12, 12, TILE_L)
            c.rect(x, y, 12, 1, TEAL, a=0.5)
            c.rect(x, y, 1, 12, TEAL, a=0.5)
            if (x // 12 + y // 12) % 3 == 0:
                c.disc(x + 6, y + 6, 2, TEAL, a=0.6)
    # ventana con la noche nevada (y empañada por las esquinas)
    wx, wy, ww, wh = 6, 30, 46, 64
    c.rect(wx - 3, wy - 3, ww + 6, wh + 6, CREAM)
    gfx.vgrad(c, wy, wy + wh, NIGHT, PURPLE, wx, wx + ww)
    for k in range(10):
        x = wx + (k * 17) % ww; y = wy + (k * 23 + b * 6) % wh
        c.rect(x, y, 2, 2, CREAM, a=0.8)
    for (dx, dy) in ((0, 0), (ww, 0), (0, wh), (ww, wh)):
        c.disc(wx + dx, wy + dy, 14, FOG, a=0.35)
    c.rect(wx + ww / 2 - 1, wy, 2, wh, CREAM)
    c.rect(wx, wy + wh / 2 - 1, ww, 2, CREAM)
    # reloj
    c.disc(150, 50, 13, CREAM)
    c.disc(150, 50, 11, (255, 250, 236))
    c.line(150, 50, 150, 42, NAVY)
    ang = b * 0.8
    c.line(150, 50, 150 + math.cos(ang) * 8, 50 + math.sin(ang) * 8, PINK)
    lights(c, b, 6, 12, 6)
    # encimera, fogón y olla de cocido
    c.rect(118, 212, 62, 6, (60, 60, 80))
    c.rect(124, 206, 50, 6, SHADOW)
    c.rect(126, 180, 44, 28, RED)
    c.rect(122, 178, 52, 5, (180, 30, 40))
    c.rect(128, 188, 40, 3, (255, 140, 140), a=0.6)
    for k in range(4):                                        # vapor que sube de la olla
        f = ((b * 0.45 + k / 4) % 1.0)
        x = 148 + math.sin(b * 1.5 + k * 2) * 6 + (k - 1.5) * 6
        y = 176 - f * 80
        c.disc(x, y, 4 + f * 7, FOG, a=0.55 * (1 - f) * steam)
    gfx.vgrad(c, 218, H, WOOD, DWOOD)
    c.disc(150, 210, 60, YELLOW, a=0.05)


def head(c, b, fog=0.0, cy=FY, cold=0.0, mouth="smile", eyes=True, blink=False, sparkle=0.0, bob=0.0, pompom=True):
    cy = cy + bob
    # abrigo y bufanda
    c.disc(FX, cy + 150, 104, COAT)
    c.disc(FX, cy + 150, 104, COAT_D, a=0.0)
    c.rect(FX - 3, cy + 56, 6, 80, COAT_D)
    for k in range(4):
        c.disc(FX + 8, cy + 66 + k * 14, 2, CREAM)
    c.rect(FX - 16, cy + 30, 32, 14, SKIN_D)                 # cuello
    # pelo y orejas
    c.disc(FX, cy - 4, 42, HAIR)
    c.disc(FX - 40, cy + 4, 7, SKIN); c.disc(FX + 40, cy + 4, 7, SKIN)
    c.disc(FX - 40, cy + 4, 3, SKIN_D); c.disc(FX + 40, cy + 4, 3, SKIN_D)
    # cara
    c.disc(FX, cy + 4, 37, SKIN)
    c.disc(FX + 8, cy + 14, 30, SKIN_D, a=0.12)
    c.disc(FX - 24, cy + 18, 7, PINK, a=0.3 + 0.35 * cold)
    c.disc(FX + 24, cy + 18, 7, PINK, a=0.3 + 0.35 * cold)
    c.disc(FX, cy + 12, 4, SKIN_D)
    c.disc(FX, cy + 13, 2.5, mix(SKIN_D, PINK, 0.3 + 0.5 * cold))
    # boca
    if mouth == "smile":
        c.ring(FX, cy + 20, 8, 2, (150, 60, 70), 1.0, 20, 160)
    elif mouth == "o":
        c.disc(FX, cy + 26, 4, (150, 60, 70))
        c.disc(FX, cy + 27, 2, (90, 30, 40))
    else:
        c.rect(FX - 6, cy + 26, 12, 2, (150, 60, 70))
    # bufanda de rayas
    for k in range(10):
        c.rect(FX - 46 + k * 9.2, cy + 38, 9.2, 14, PINK if k % 2 == 0 else CREAM)
    c.rect(FX + 18, cy + 50, 12, 40, PINK)
    for k in range(4):
        c.rect(FX + 18, cy + 56 + k * 9, 12, 3, CREAM)
    # gorro de lana con pompón
    half_disc_top(c, FX, cy - 22, 44, BEANIE)
    for k in range(-40, 44, 8):
        c.rect(FX + k, cy - 58 + abs(k) * 0.5, 2, 30 - abs(k) * 0.4, BEANIE_D, a=0.5)
    c.rect(FX - 46, cy - 30, 92, 12, BEANIE_D)
    for k in range(12):
        c.rect(FX - 44 + k * 8, cy - 30, 3, 12, BEANIE, a=0.6)
    if pompom:
        c.disc(FX, cy - 68, 10, CREAM)
        c.disc(FX - 3, cy - 71, 4, (255, 255, 246), a=0.7)
    # ojos
    for ex in (LX, RX):
        ey = cy + 2
        if eyes and not blink:
            c.disc(ex, ey, 4, CREAM)
            c.disc(ex + 1, ey, 3, NIGHT)
            c.rect(ex + 1, ey - 2, 2, 2, CREAM)
        elif eyes:
            c.rect(ex - 4, ey, 8, 2, NIGHT)
    # cejas (suben con la sorpresa)
    c.rect(LX - 6, cy - 16, 12, 3, HAIR)
    c.rect(RX - 6, cy - 16, 12, 3, HAIR)
    # gafas
    for ex in (LX, RX):
        ey = cy + 2
        c.disc(ex, ey, LR, SKY2, a=0.18 + 0.15 * cold)
        if fog > 0:
            lens_fog(c, ex, ey, fog)
        c.ring(ex, ey, LR, 3, FRAME, 1.0, -180, 180)
        c.rect(ex - 8, ey - 9, 3, 3, CREAM, a=0.55 * (1 - fog))           # brillo
        if sparkle > 0:
            s = sparkle
            c.rect(ex + 4, ey - 10 - 3 * s, 2, 4 + 6 * s, CREAM, a=s)
            c.rect(ex + 1 - 3 * s, ey - 7, 4 + 6 * s + 2, 2, CREAM, a=s)
    c.rect(FX - 4, cy - 1, 8, 3, FRAME)
    c.rect(FX - 42, cy - 2, 12, 3, FRAME)
    c.rect(FX + 30, cy - 2, 12, 3, FRAME)


def lens_fog(c, ex, ey, amt):
    """Vaho sobre la lente: velo + manchitas; las del borde son las últimas en salir y las primeras en irse."""
    c.disc(ex, ey, LR - 1, FOG, a=0.75 * clamp01(amt * 1.3))
    for dx, dy, r, thr in BLOBS:
        if amt > thr:
            k = clamp01((amt - thr) * 6)
            c.disc(ex + dx, ey + dy, r * k, FOG, a=0.9)
            c.disc(ex + dx - 1, ey + dy - 1, r * k * 0.4, (255, 255, 255), a=0.35)


def breath(c, b, t0, cy=FY):
    """Vaho de la boca: nube que sube y se deshace."""
    f = (b - t0) / 1.6
    if 0 <= f < 1:
        for k in range(4):
            x = FX + 8 + f * (18 + k * 6) + k * 3
            y = cy + 30 - f * 26 - k * 3
            c.disc(x, y, 3 + f * (6 + k), FOG, a=0.6 * (1 - f))


def label(c, txt, y, col=YELLOW, sc=2, t=1.0):
    p = ease_out_back(t * 3, 2.0)
    w = gfx.font.text_width(txt, sc)
    c.rect(90 - w / 2 - 6, y - 4, w + 12, 7 * sc + 8 + 3 * sc, NIGHT, a=0.8 * clamp01(t * 3))
    c.text(txt, 90, y + (1 - p) * 6, col, sc, "center")


def hook(c, b):
    """Fotograma 0: la pregunta, grande y legible desde el primer instante."""
    c.rect(0, 10, W, 72, NIGHT, a=0.8)
    c.rect(0, 82, W, 2, PINK, a=0.9)
    pulse = math.exp(-(b % 1) * 5)
    c.text("¿SE VAN A", 90, 18, CREAM, 3, "center")
    c.ox = round(math.sin(b * 40) * 1.2 * pulse)
    c.text("EMPAÑAR?", 90, 48, mix(YELLOW, CREAM, pulse * 0.3), 3, "center")
    c.ox = 0


# ---------- escenas ----------
STEPS = [4 + k for k in range(10)]          # pasos por la nieve (cada uno una nota)
BREATHS = [0.6, 2.6, 5.0, 7.0, 9.0, 11.0, 13.0]
COUNT = [17.0, 18.0, 19.0]
FOG_AT = 20.0
DROPS = [28.4 + k * 0.5 for k in range(10)]  # cada gotita que se forma: una nota
DROP_Y = [74 + k * 16 + (k % 3) * 3 for k in range(10)]
RAYS = [34.2 + k * 0.55 for k in range(6)]
CLEAR = [48.0 + k * 0.5 for k in range(8)]


def s_main(c, l, d, b, h):
    # ----- plano 1: la calle, a 2 grados (0-14) -----
    if b < 14:
        street_bg(c, b)
        st = max([s for s in STEPS if s <= b], default=None)
        bob = -2 * math.exp(-(b - st) * 6) if st is not None else 0
        head(c, b, cold=1.0, mouth="flat", bob=bob)
        for t0 in BREATHS:
            breath(c, b, t0, FY + bob)
        if b < 4:
            hook(c, b)
        elif 9.6 <= b < 13.8:
            label(c, "GAFAS FRÍAS", 30, VAPOR, 2, b - 9.6)
        return
    # ----- plano 2: entras en casa (14-22) -----
    if b < 22:
        if b < 15:                                  # la puerta se abre: luz cálida
            street_bg(c, b)
            head(c, b, cold=1.0, mouth="flat")
            f = ease_in_out(b - 14)
            c.rect(0, 0, W, H, (255, 210, 150), a=0.9 * f)
            return
        kitchen_bg(c, b)
        fog = clamp01((b - (FOG_AT - 0.5)) / 0.8)
        surprised = b >= FOG_AT
        head(c, b, fog=fog, cold=clamp01(1 - (b - 15) / 6), mouth="o" if surprised else "smile",
             eyes=fog < 0.6)
        c.rect(0, 0, W, H, (255, 210, 150), a=0.9 * clamp01(1 - (b - 15) * 1.5))
        for k, t0 in enumerate(COUNT):
            if t0 <= b < t0 + 1:
                p = ease_out_back((b - t0) * 3, 2.0)
                n = 3 - k
                c.rect(0, 22, W, 52, NIGHT, a=0.55)
                c.text(str(n), 90, 26 + (1 - p) * 8, YELLOW, 6, "center")
        if b >= FOG_AT + 0.2:
            label(c, "¡EMPAÑADAS!", 30, CREAM, 2, b - FOG_AT - 0.2)
        return
    # ----- plano 3: dentro del cristal (22-38) -----
    if b < 38:
        micro(c, b)
        return
    # ----- plano 4: el punto de rocío (38-46) -----
    if b < 46:
        thermo(c, b)
        return
    # ----- plano 5: se desempaña (46-52) -----
    if b < 52:
        kitchen_bg(c, b)
        fog = 1 - clamp01((b - 47.8) / 3.9)
        head(c, b, fog=fog, mouth="flat" if fog > 0.3 else "smile", eyes=fog < 0.6,
             blink=51.6 <= b < 51.8)
        if b < 47.6:
            label(c, "¿Y AHORA?", 30, YELLOW, 2, b - 46.2)
        return
    # ----- desenlace (52-58) -----
    kitchen_bg(c, b, steam=1.5)
    # el vapor invisible del aire de casa, ahora visible
    vis = clamp01((b - 52.2) / 1.2)
    for k in range(34):
        x = (k * 47 + b * (4 + k % 5) * 2) % W
        y = 20 + (k * 71) % 200 + math.sin(b * 2 + k) * 4
        c.disc(x, y, 3, VAPOR, a=0.9 * vis)
        c.disc(x - 3, y - 2, 1.5, CREAM, a=0.9 * vis)
        c.disc(x + 3, y - 2, 1.5, CREAM, a=0.9 * vis)
    sp = math.exp(-((b - 52.2) % 2.0) * 3) if b >= 52.2 else 0
    head(c, b, fog=0.0, mouth="smile", sparkle=sp)
    if b >= 54.4:
        tt = b - 54.4
        p = ease_out_back(tt * 3, 2.0)
        c.rect(0, 12, W, 62, NIGHT, a=0.82 * clamp01(tt * 3))
        c.rect(0, 74, W, 2, PINK, a=0.9 * clamp01(tt * 3))
        c.text("¡ESTABA EN", 90, 18 + (1 - p) * 6, CREAM, 2, "center")
        c.text("EL AIRE!", 90, 42 + (1 - p) * 6, YELLOW, 3, "center")


GX = 124   # superficie del cristal en el plano microscópico


def molecule(c, x, y, a=1.0, s=1.0):
    c.disc(x, y, 2.6 * s, VAPOR, a)
    c.disc(x - 2.6 * s, y - 2 * s, 1.3 * s, CREAM, a)
    c.disc(x + 2.6 * s, y - 2 * s, 1.3 * s, CREAM, a)


def micro(c, b):
    t = b - 22
    z = ease_out_cubic(t / 1.2)
    gfx.vgrad(c, 0, H, (120, 66, 150), (214, 104, 136))
    c.disc(40, 150, 90, (255, 170, 120), a=0.12)
    # cristal frío
    gx = GX + (1 - z) * 60
    gfx.vgrad(c, 0, H, SKY2, BLUE, gx, W)
    for k in range(6):
        c.line(gx + 8 + k * 10, 0, gx + 40 + k * 10, 320, CREAM, a=0.12)
    for k in range(10):
        x = gx + 10 + (k * 13) % 50; y = (k * 37 + 20) % 240 + 20
        c.rect(x, y, 2, 2, CREAM, a=0.5 + 0.5 * math.sin(b * 4 + k))   # escarcha brillante
    c.rect(gx, 0, 2, H, CREAM, a=0.8)
    # moléculas de vapor moviéndose por el aire caliente
    for k in range(22):
        x = 8 + ((k * 41 + b * (9 + (k % 4) * 3)) % 104)
        y = 40 + (k * 59) % 200 + math.sin(b * 3 + k) * 6
        molecule(c, x, y, a=0.9 * z)
    # cada gotita: una molécula se acerca al cristal, se enfría y se pega
    for k, (td, yd) in enumerate(zip(DROPS, DROP_Y)):
        if td - 1.0 <= b < td:
            f = ease_in_out(b - (td - 1.0))
            molecule(c, gfx.lerp(40, gx - 3, f), gfx.lerp(yd + 20, yd, f), 1.0, 1.0)
        if b >= td:
            g = clamp01((b - td) * 3)
            r = (3 + (k % 3)) * g + min(3.0, (b - td) * 0.4)
            c.disc(gx - 1, yd, r, FOG, a=0.92)
            c.disc(gx - 1 - r * 0.3, yd - r * 0.3, r * 0.35, (255, 255, 255), a=0.8)
            if b - td < 0.4:
                c.ring(gx - 1, yd, r + 2 + (b - td) * 14, 2, YELLOW, (0.4 - (b - td)) * 2.2, -180, 180)
    # luz que se desvía en las gotitas
    for k, tr in enumerate(RAYS):
        if b >= tr - 0.5:
            yd = DROP_Y[(k * 2 + 1) % 10]
            f = clamp01((b - (tr - 0.5)) / 0.5)
            c.line(0, yd, gx * f, yd, YELLOW, a=0.9, t=2)
            if b >= tr:
                q = clamp01((b - tr) * 2)
                for j, ang in enumerate((-60, -25, 15, 50, 160, 200)):
                    rr = 30 * q
                    c.line(gx, yd, gx + math.cos(math.radians(ang)) * rr,
                           yd + math.sin(math.radians(ang)) * rr, YELLOW, a=0.7 * (1 - 0.4 * q))
    # etiquetas (una a la vez)
    if 23.0 <= b < 27.6:
        label(c, "VAPOR DE AGUA", 30, VAPOR, 2, b - 23.0)
    elif 31.6 <= b < 34.0:
        label(c, "¡GOTITAS!", 30, CREAM, 3, b - 31.6)
    elif 35.4 <= b < 38:
        label(c, "LUZ DESVIADA", 30, YELLOW, 2, b - 35.4)


def tY(T):
    return 222 - T * 6


def thermo(c, b):
    kitchen_bg(c, b)
    c.rect(0, 0, W, H, NIGHT, a=0.6)
    t = b - 38
    a = clamp01(t * 3)
    tx = 62
    # tubo y bulbo
    c.rect(tx - 9, tY(24) - 4, 18, tY(-2) - tY(24) + 8, CREAM, a=a)
    c.disc(tx, tY(24) - 4, 9, CREAM, a=a)
    c.disc(tx, 236, 14, CREAM, a=a)
    c.disc(tx, 236, 11, RED, a=a)
    lvl = 20 * ease_out_cubic(t / 1.4)
    c.rect(tx - 4, tY(lvl), 8, 236 - tY(lvl), RED, a=a)
    for T in range(0, 24, 2):
        c.rect(tx + 9, tY(T), 4 if T % 10 else 7, 1, NAVY, a=a)
    # marca de la casa: 20
    if t >= 0.8:
        c.text("20", tx - 14, tY(20) - 6, PINK, 2, "right")
        house_icon(c, 20, tY(20) - 30, clamp01((t - 0.8) * 3))
    # punto de rocío: 9
    if b >= 40.4:
        f = clamp01((b - 40.4) * 2)
        for x in range(10, int(10 + 160 * f), 8):
            c.rect(x, tY(9), 5, 2, YELLOW)
        c.text("9", tx - 14, tY(9) - 6, YELLOW, 2, "right")
    # las gafas bajan hasta 2 grados
    if b >= 42.0:
        g = ease_in_out((b - 42.4) / 1.6)
        gy = gfx.lerp(tY(20), tY(2), g)
        fog = clamp01((gy - tY(9)) / 10)
        mini_glasses(c, 128, gy, fog)
        if g > 0.95:
            c.text("2", 160, tY(2) - 6, VAPOR, 2)
    if 40.4 <= b < 44.3:
        label(c, "PUNTO DE ROCÍO", 30, YELLOW, 2, b - 40.4)
    elif b >= 44.4:
        label(c, "¡SE EMPAÑA!", 30, CREAM, 2, b - 44.4)


def house_icon(c, x, y, a=1.0):
    c.rect(x - 9, y, 18, 14, WARM1, a)
    for k in range(10):
        c.rect(x - 11 + k, y - k * 0.9, 22 - 2 * k, 1.2, RED, a)
    c.rect(x - 3, y + 6, 6, 8, DWOOD, a)
    c.rect(x + 4, y + 3, 4, 4, YELLOW, a)


def mini_glasses(c, x, y, fog):
    for ex in (x - 14, x + 14):
        c.disc(ex, y, 11, SKY2, a=0.3)
        if fog > 0:
            c.disc(ex, y, 10, FOG, a=0.9 * fog)
        c.ring(ex, y, 11, 3, CREAM, 1.0, -180, 180)
    c.rect(x - 4, y - 1, 8, 3, CREAM)


# ---------- portada ----------
COVER_LINES = ["¿POR QUÉ", "SE EMPAÑAN", "LAS GAFAS?"]
COVER_ACCENT = 1


CY = 236


def cover_art(c):
    kitchen_bg(c, 21.0)
    c.rect(0, 0, W, H, NIGHT, a=0.12)
    head(c, 21.0, fog=0.0, cy=CY, mouth="o", eyes=False, pompom=False)
    # solo una lente empañada: el antes y el después
    lens_fog(c, LX, CY + 2, 1.0)
    c.ring(LX, CY + 2, LR, 3, FRAME, 1.0, -180, 180)
    c.ring(RX, CY + 2, LR, 3, FRAME, 1.0, -180, 180)
    for ex in (RX,):
        c.disc(ex, CY + 2, 4, CREAM); c.disc(ex + 1, CY + 2, 3, NIGHT); c.rect(ex + 1, CY, 2, 2, CREAM)


SCENES = [
    (0, 58, None, s_main, False),
    (58, 64, None, s_outro, False),
]

SUBS = [
    (0.0, "CADA INVIERNO", 0.6), (1.8, "LA MISMA DUDA", 0.6),
    (4.0, "VUELVES A CASA", 0.5), (5.6, "EN DICIEMBRE...", 0.5),
    (7.2, "FUERA HAY", 0.5), (8.2, "DOS GRADOS", 0.5),
    (9.6, "Y TUS GAFAS", 0.5), (10.8, "SE ENFRÍAN", 0.5), (12.0, "COMO EL AIRE", 0.5),
    (14.0, "ABRES LA PUERTA...", 0.4), (15.6, "COCIDO, CALOR...", 0.5),
    (17.0, "TRES...", 0.5), (18.0, "DOS...", 0.5), (19.0, "UNO...", 0.5),
    (20.2, "¡NO VES NADA!", 0.4),
    (22.0, "¿DE DÓNDE", 0.5), (23.0, "SALE EL AGUA?", 0.5),
    (24.4, "EL AIRE DE CASA", 0.4), (25.6, "LLEVA VAPOR", 0.5), (26.8, "DE AGUA INVISIBLE", 0.4),
    (28.4, "AL TOCAR", 0.5), (29.2, "EL CRISTAL FRÍO", 0.4), (30.4, "SE ENFRÍA...", 0.5),
    (31.6, "¡Y SE CONVIERTE", 0.4), (32.6, "EN GOTITAS!", 0.5),
    (34.0, "MILES DE GOTAS", 0.4), (35.4, "DESVÍAN LA LUZ", 0.4), (36.6, "Y LO VES BLANCO", 0.4),
    (38.2, "CON 20 GRADOS", 0.5), (39.4, "EN CASA...", 0.5),
    (40.4, "POR DEBAJO", 0.5), (41.4, "DE UNOS 9", 0.5),
    (42.4, "EL VAPOR", 0.5), (43.2, "SE VUELVE AGUA", 0.4),
    (44.4, "¡Y TUS GAFAS", 0.5), (45.2, "VENÍAN A 2!", 0.4),
    (46.4, "¿Y CÓMO", 0.5), (47.2, "SE QUITA?", 0.5),
    (48.2, "LA GAFA", 0.5), (49.0, "SE CALIENTA...", 0.5),
    (50.2, "Y LAS GOTAS", 0.5), (51.0, "SE EVAPORAN", 0.5),
    (52.2, "NO ERA AGUA", 0.5), (53.2, "DE LA CALLE:", 0.5),
    (54.4, "ERA EL VAPOR", 0.5), (55.4, "DE TU CASA", 0.5),
]

SFX = (
    [(0, "whoosh"), (0.05, f"note:{nt(4)}"), (0.5, f"note:{nt(7)}"), (0.6, "slide"), (2.6, "slide"),
     (2, "tick"), (3, "tick")]
    + [(s, "thud") for s in STEPS]
    + [(s + 0.02, f"pluck:{nt(k)}") for k, s in enumerate(STEPS)]          # cada paso: una nota más
    + [(t0, "slide") for t0 in BREATHS[2:]]                                 # vaho
    + [(9.6, "blip"), (10.8, "error")]                                     # gafas frías
    + [(14.0, "whoosh"), (14.3, "ding"), (14.6, "sweep_up"), (15.6, "hum")]  # puerta y cocina
    + [(t0, "tick") for t0 in COUNT]
    + [(t0 + 0.02, f"note:{nt(7 + 2 * k)}") for k, t0 in enumerate(COUNT)]   # 3, 2, 1
    + [(FOG_AT - 0.4, "sea"), (FOG_AT, "power_down"), (FOG_AT + 0.2, "error")]
    + [(22.0, "sweep_fast"), (22.3, "whoosh"), (24.4, "bits"), (25.6, "blip"), (26.8, "blip")]
    + [(td, f"note:{nt(k)}") for k, td in enumerate(DROPS)]               # cada gotita: una nota
    + [(31.6, "ding")]
    + [(tr, f"pluck:{nt(7 + k)}") for k, tr in enumerate(RAYS)]           # cada rayo desviado
    + [(38.0, "whoosh"), (38.2, "blip_up"), (40.4, "ding"), (41.4, "tick")]
    + [(42.4 + k * 0.25, f"pluck:{nt(9 - k)}") for k in range(7)]          # las gafas bajan de 20 a 2
    + [(44.2, "sea"), (44.4, "error")]
    + [(46.2, "whoosh"), (46.4, "blip")]
    + [(t0, f"note:{nt(k)}") for k, t0 in enumerate(CLEAR)]               # cada trocito que se aclara
    + [(51.6, "ding")]
    + [(52.0, "power_up"), (52.2, "ding"), (53.0, "bits"), (54.4, f"note:{nt(7)}"), (55.4, f"note:{nt(11)}")]
    + outro_sfx(58)
)
