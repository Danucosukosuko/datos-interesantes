"""Portada 1080x1920 (JPG) con el mismo estilo que los vídeos.
Zona segura: todo lo importante entre y=50 y y=270 del lienzo (recorte 3:4 de la cuadrícula de Instagram).
Cada tema puede definir COVER_LINES (lista de líneas del título) y cover_art(c) (dibujo grande)."""
import math
import textwrap
import numpy as np
from PIL import Image

from . import gfx, font
from .gfx import Canvas, AMBER, ORANGE, RED, DARK, PANEL, HOT


def _lines(topic):
    if hasattr(topic, "COVER_LINES"):
        return topic.COVER_LINES
    words = topic.TITLE.upper().split()
    out, cur = [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if font.text_width(test, 3) <= 168:
            cur = test
        else:
            out.append(cur); cur = w
    out.append(cur)
    return out


def render_cover_serie(topic, path):
    """Plantilla fija de la serie (formato de 30 s): escena del vídeo a pantalla completa detrás
    (cover_art(c) sin argumentos de posición), pregunta arriba en 2-3 líneas de tamaño 3 sobre una
    franja oscura semitransparente y la lupa del canal (igual en todas) debajo. Todo dentro de y=50..270."""
    img = np.zeros((gfx.H, gfx.W, 3), np.float32)
    img[:] = gfx.NIGHT
    c = Canvas(img)
    topic.cover_art(c)
    lines = _lines(topic)
    accent = getattr(topic, "COVER_ACCENT", len(lines) - 1)   # línea con la palabra clave
    top = 52
    bandh = len(lines) * 30 + 14
    c.rect(0, top - 6, gfx.W, bandh, gfx.NIGHT, a=0.78)
    c.rect(0, top - 6 + bandh, gfx.W, 2, gfx.PINK, a=0.9)
    y = top + 2
    for k, ln in enumerate(lines):
        c.text(ln, 90, y, gfx.YELLOW if k == accent else gfx.CREAM, 3, "center")
        y += 30
    # icono fijo del canal: lupa, centrada bajo la franja (con gorro en la serie navideña)
    xmas = getattr(topic, "XMAS", False)
    gfx.magnifier(c, 90 - 13, top - 6 + bandh + (16 if xmas else 7), 2)
    if xmas:
        gfx.santa_hat(c, 90 - 17, top - 6 + bandh + 4, 2)
        gfx.xmas_garland(c, 2, top - 18)
    out = gfx.CRT(subtle=True).apply(img)
    Image.fromarray(out).save(path, quality=92)
    return path


def render_cover(topic, path):
    if getattr(topic, "BEATS", 128) < 128 or getattr(topic, "COVER_STYLE", "") == "serie":
        return render_cover_serie(topic, path)
    board = gfx.Board(getattr(topic, "BOARD_SEED", 7))
    img = board.draw(0.37, 0.8)
    c = Canvas(img)
    # marco de pantalla
    c.frame(3, 3, 174, 314, ORANGE, t=2)
    c.frame(7, 7, 166, 306, DARK)
    # etiqueta superior
    tag = "DATO CURIOSO"
    w = font.text_width(tag, 2)
    c.box(90 - w / 2 - 8, 52, w + 16, 24, RED, RED)
    c.text(tag, 90, 53, HOT, 2, "center")
    # título grande
    lines = _lines(topic)
    y = 92
    for k, ln in enumerate(lines):
        col = AMBER if k < len(lines) - 1 else ORANGE
        c.text(ln, 90, y, col, 3, "center")
        y += 34
    # dibujo del tema
    if hasattr(topic, "cover_art"):
        topic.cover_art(c, y + 4)
    # pie
    c.text("¡SÍGUEME PARA MÁS!", 90, 292, gfx.DIM, 1, "center", shadow=False)
    out = gfx.CRT().apply(img)
    Image.fromarray(out).save(path, quality=92)
    return path
