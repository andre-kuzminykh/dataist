#!/usr/bin/env python3
"""Анимации разделов для письма — те же, что в веб-газете, но гифками: почта не выполняет скриптов.

laser(src, out)  — Лаборатория: кадр гаснет, салатовый лазер выжигает его сверху вниз, как в приборе ночного видения, и он «остывает»
sketch(src, out) — Академия: картинка теряет цвет, и за жёлтой линией маркера цвет заливает её по диагонали

Первый кадр — готовая картинка: её покажет Outlook, который гифки не проигрывает. Дальше круг: пауза, анимация, снова готовая картинка.
Нужны Pillow и numpy. С gifsicle файл заметно легче и чётче; без него гифка делается меньшего размера.
Не вышло или всё равно тяжелее LIMIT — в письме остаётся обычная картинка.
"""
import io
import shutil
import struct
import subprocess
import sys
from pathlib import Path

SIZES = ((680, 382), (560, 315))      # колонка письма 560, на телефоне около 350; второй размер — если первый вышел тяжёлым
HOLD, STEP = 340, 7                   # пауза на готовой картинке и шаг анимации, сотые доли секунды
LIMIT = 1_300_000                     # тяжелее — письмо долго грузится по мобильной сети


# ───────────── цвет: те же фильтры, что в стилях газеты ─────────────
def _mat(np, a, m):
    return np.clip(a @ np.array(m, dtype=np.float32).T, 0, 1)


def _gray(np, a):
    return np.repeat((a @ np.array([.2126, .7152, .0722], dtype=np.float32))[..., None], 3, axis=2)


def _night(np, a):
    """grayscale(1) sepia(1) hue-rotate(48deg) saturate(5) brightness(1.08) contrast(1.15)"""
    c, s, k = np.cos(np.radians(48)), np.sin(np.radians(48)), 5
    a = _mat(np, _gray(np, a), [[.393, .769, .189], [.349, .686, .168], [.272, .534, .131]])
    a = _mat(np, a, [[.213 + c * .787 - s * .213, .715 - c * .715 - s * .715, .072 - c * .072 + s * .928],
                     [.213 - c * .213 + s * .143, .715 + c * .285 + s * .140, .072 - c * .072 - s * .283],
                     [.213 - c * .213 - s * .787, .715 - c * .715 + s * .715, .072 + c * .928 + s * .072]])
    a = _mat(np, a, [[.213 + .787 * k, .715 - .715 * k, .072 - .072 * k], [.213 - .213 * k, .715 + .285 * k, .072 - .072 * k],
                     [.213 - .213 * k, .715 - .715 * k, .072 + .928 * k]])
    return np.clip((np.clip(a * 1.08, 0, 1) - .5) * 1.15 + .5, 0, 1)


def _ease(x1, y1, x2, y2):
    """cubic-bezier из CSS: время 0…1 → положение 0…1."""
    f = lambda t, a, b: 3 * (1 - t) ** 2 * t * a + 3 * (1 - t) * t * t * b + t ** 3

    def at(x):
        lo, hi = 0.0, 1.0
        for _ in range(24):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if f(m, x1, x2) < x else (lo, m)
        return f(lo, y1, y2)
    return at


# ───────────── запись GIF: у каждого кадра своя палитра, хранятся только изменившиеся места ─────────────
KEEP = 216                            # цветов готовой картинки в общей части палитры; остальные — для маркера


def _palette(np, Image, px, n):
    """n самых нужных цветов для точек px (хватает выборки)."""
    px = px[::max(1, len(px) // 40_000)]
    side = -(-len(px) // 512)
    strip = np.resize(px, (side * 512, 3)).reshape(side, 512, 3)
    got = Image.fromarray(strip).quantize(colors=n, method=Image.Quantize.MEDIANCUT, kmeans=2).getpalette()[:n * 3]
    return got + [0] * (n * 3 - len(got))


def _write(np, Image, frames, out, lite=False, thr=5, block=4, lossy=45):
    """frames: [(картинка 0…1, пауза, приём)]. Приёмы: dither — плавные переходы точками, flat — без точек,
    still — первый кадр и всё, что уже стало таким же: эти места повторяются точь-в-точь, круг замыкается без мигания.
    lite — промежуточные кадры проще: меньше цветов и без точек."""
    body, ref, first, first_idx, first_pal = [], None, None, None, None
    for a, delay, mode in frames:
        cur = (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)
        h, w = cur.shape[:2]
        if ref is None:
            ref, ch = cur.copy(), np.ones((h, w), bool)
        else:
            d = np.abs(cur.astype(np.int16) - ref).max(axis=2)
            hb, wb = -(-h // block), -(-w // block)
            pad = np.zeros((hb * block, wb * block), d.dtype); pad[:h, :w] = d
            hot = pad.reshape(hb, block, wb, block).max(axis=(1, 3)) >= thr
            ch = np.repeat(np.repeat(hot, block, 0), block, 1)[:h, :w]
            if not ch.any():
                body[-1][1] += delay
                continue
            ref[ch] = cur[ch]
        ys, xs = np.where(ch.any(1))[0], np.where(ch.any(0))[0]
        y0, y1, x0, x1 = ys[0], ys[-1] + 1, xs[0], xs[-1] + 1
        same = None
        if mode == "still" and first is None:
            first_pal = _palette(np, Image, ref[ch], KEEP)
            table = first_pal + first_pal[:3] * (255 - KEEP)            # свободные места заняты повтором цвета № 0
        elif mode == "still":
            same = np.abs(ref.astype(np.int16) - first).max(axis=2) <= 3
            new = ref[ch & ~same]
            table = first_pal + (_palette(np, Image, new, 255 - KEEP) if len(new) else first_pal[:3] * (255 - KEEP))
        else:
            n = 96 if lite and first is not None else 255
            table = _palette(np, Image, ref[ch], n); table += table[:3] * (255 - n)
            mode = "flat" if n < 255 else mode
        pal = Image.new("P", (1, 1)); pal.putpalette(table + table[:3])
        q = Image.fromarray(ref[y0:y1, x0:x1]).quantize(palette=pal, dither=Image.Dither.NONE if mode == "flat" else Image.Dither.FLOYDSTEINBERG)
        idx = np.array(q)
        idx[idx >= (KEEP if first is None and mode == "still" else 255)] = 0         # повтор цвета № 0; 255 — прозрачность
        if first is None:
            first, first_idx = ref.copy(), idx.copy()
        elif same is not None:
            m = same[y0:y1, x0:x1]; idx[m] = first_idx[y0:y1, x0:x1][m]
        idx[~ch[y0:y1, x0:x1]] = 255
        p = Image.fromarray(idx, "P"); p.putpalette(table + [0, 0, 0])
        b = io.BytesIO(); p.save(b, "GIF", optimize=False, interlace=0)
        body.append([_data(b.getvalue()), delay, (x0, y0, x1 - x0, y1 - y0), bytes(table + [0, 0, 0])])
    h, w = frames[0][0].shape[:2]
    gif = [b"GIF89a", struct.pack("<HHBBB", w, h, 0x70, 0, 0), b"\x21\xff\x0bNETSCAPE2.0\x03\x01\x00\x00\x00"]
    for data, delay, (x, y, bw, bh), table in body:
        gif += [b"\x21\xf9\x04", struct.pack("<BHB", 0x05, delay, 255), b"\x00", b"\x2c", struct.pack("<HHHHB", x, y, bw, bh, 0x87), table, data]
    out = Path(out)
    out.write_bytes(b"".join(gif) + b"\x3b")
    if shutil.which("gifsicle"):
        subprocess.run(["gifsicle", "-w", "-O3", f"--lossy={lossy}", "-b", str(out)], check=True, timeout=60)
    return out.stat().st_size


def _data(b):
    """Сжатые точки единственного кадра из файла, который записал Pillow."""
    i = 13 + (3 << ((b[10] & 7) + 1) if b[10] & 0x80 else 0)
    while b[i] == 0x21:                                    # служебные блоки
        i += 2
        while b[i]:
            i += b[i] + 1
        i += 1
    flags = b[i + 9]
    i += 10 + (3 << ((flags & 7) + 1) if flags & 0x80 else 0)
    return b[i:b.rindex(b"\x3b")]


def _open(np, Image, src, size):
    return np.asarray(Image.open(src).convert("RGB").resize(size, Image.LANCZOS), dtype=np.float32) / 255


# ───────────── Лаборатория ─────────────
def laser_frames(np, Image, src, size=SIZES[0]):
    base = _open(np, Image, src, size); h, w = base.shape[:2]; k = w / 560
    night, dark = _night(np, base), base * .07 + np.array([.004, .02, 0], dtype=np.float32)
    lime, hot, glow = (np.array(c, dtype=np.float32) / 255 for c in ((157, 255, 30), (241, 255, 214), (130, 255, 0)))
    ys = np.arange(h, dtype=np.float32)[:, None]
    xs = np.linspace(0, 1, w, dtype=np.float32)[None, :]
    edge = np.clip(np.minimum(xs, 1 - xs) / .08, 0, 1)                        # к краям луч гаснет
    core = (1 - np.abs(xs - .5) * 2)[..., None] * (hot - lime) + lime          # посередине почти белый
    # уголки видоискателя, как у картинок Лаборатории в газете
    pad, arm, th = round(13 * k), round(24 * k), max(2, round(2 * k))
    corner = np.zeros((h, w, 1), dtype=np.float32)
    for y in (0, 1):
        for x in (0, 1):
            cy, cx = (h - pad - th if y else pad), (w - pad - th if x else pad)
            corner[cy:cy + th, (cx + th - arm if x else cx):(cx + th if x else cx + arm)] = 1
            corner[(cy + th - arm if y else cy):(cy + th if y else cy + arm), cx:cx + th] = 1

    def finder(a, o):
        return a * (1 - corner * o) + lime * corner * o

    yield base, HOLD, "dither"
    for i in range(1, 4):                                                       # гаснет
        yield finder(base + (dark - base) * (i / 3), i / 3), STEP, "dither"
    go, n, tail = _ease(.6, 0, .35, 1), 18, 110 * k
    for i in range(1, n + 1):                                                   # луч идёт сверху вниз
        y = go(i / n) * (h + 14 * k) - 4 * k
        up = y - ys                                                             # сколько точек до луча: выше него — больше нуля
        a = np.where((up >= 0)[..., None], night, dark)
        trail = np.interp(up[:, 0], [0, 8 * k, tail / 2, tail], [.85, .5, .14, 0], left=0)[:, None, None]
        a = a + (glow + (lime - glow) * trail - a) * trail
        d = np.abs(up)
        halo = (.75 * np.exp(-(d / (6 * k)) ** 2) + .4 * np.exp(-(d / (17 * k)) ** 2)) * edge
        a = a + (glow - a) * np.clip(halo, 0, 1)[..., None]
        line = np.clip(1.6 * k - d, 0, 1) * edge
        a = a + (core - a) * line[..., None]
        yield finder(a, 1), STEP, "flat"
    yield finder(night, 1), STEP, "flat"
    m = 9
    for i in range(1, m):                                                       # остывает до настоящих цветов
        t = 1 - (1 - i / m) ** 1.7
        yield finder(night + (base - night) * t, 1 - t), STEP + 2, "dither"


# ───────────── Академия ─────────────
def sketch_frames(np, Image, src, size=SIZES[0]):
    base = _open(np, Image, src, size); h, w = base.shape[:2]; k = w / 560
    pencil = np.clip(((_gray(np, base) - .5) * 1.08 + .5) * 1.05, 0, 1)         # grayscale(1) contrast(1.08) brightness(1.05)
    yellow = np.array([1, .8, 0], dtype=np.float32)
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
    lean = (h / 2 - ys) * np.tan(np.radians(20))                                # линия наклонена, как в газете
    yield base, HOLD, "still"
    for i in range(1, 5):                                                       # цвет уходит
        yield base + (pencil - base) * (i / 4), STEP + 1, "flat" if i == 4 else "dither"
    yield pencil, 45, "flat"
    go, n, out = _ease(.65, 0, .3, 1), 20, h / 2 * np.tan(np.radians(20)) + 26 * k
    for i in range(1, n + 1):                                                   # маркер ведёт цвет слева направо
        x = -out + go(i / n) * (w + 2 * out)
        d = xs - lean - x                                                       # справа от линии — больше нуля
        a = np.where((d > 0)[..., None], pencil, base)
        halo = np.clip(.62 * np.exp(-(d / (11 * k)) ** 2), 0, 1)
        a = a + (yellow - a) * halo[..., None]
        line = np.clip(1.9 * k - np.abs(d), 0, 1)
        a = a + (yellow - a) * line[..., None]
        yield a, STEP, "still"


def make(kind, src, out, limit=LIMIT):
    """kind: laser | sketch. Возвращает путь к гифке или None — тогда в письме останется обычная картинка."""
    out = Path(out)
    try:
        import numpy as np
        from PIL import Image
        for size in SIZES:
            frames = list((laser_frames if kind == "laser" else sketch_frames)(np, Image, src, size))
            if _write(np, Image, frames, out, lite=size != SIZES[0]) <= limit:
                return out
        print(f"анимация {out.name}: тяжелее {limit // 1000} КБ, оставляю картинку", file=sys.stderr)
    except Exception as e:
        print(f"анимация {out.name}:", e, file=sys.stderr)
    out.unlink(missing_ok=True)
    return None


if __name__ == "__main__":
    print(make(*sys.argv[1:4]))
