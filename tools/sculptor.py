"""Draws new interface pieces in the material of The Sims 3.

Every shape is a distance field: positive inside, negative outside, in layout units.
Shape -> material -> image. The colours come from measuring the original textures (ts3.py measure).
Draws at 4x and shrinks to 1x, the interface's native size.
Quick draft: `import sculptor; sculptor.Q = 2` BEFORE `from sculptor import *`. The final version is always 4.
"""
import colorsys, os
import numpy as np
from PIL import Image, ImageFilter
import ts3

Q = 4
# Colours by role, measured in the game. Use the role name, never a new hex.
COLORS = {
    'text': '0b246e', 'text_soft': '163996', 'icon_light': 'ffffff', 'icon_light_base': 'cfe2ff', 'icon_selected': '1e3478', 'icon_shadow': '0a1a4e',
    'frame': '486daf', 'frame_dark': '34548c', 'fillet': '0a2250', 'plate': '94c0f3', 'well_top': 'b2dcfa', 'well_bottom': '8db0e1', 'recess': '30539b',
    'frame_edge': '0f73c8', 'frame_top': 'cbe7ff', 'frame_bottom': 'adcff7', 'glow': '64c8ff', 'glow_core': '9be6ff', 'wire_light': 'a7e0ff'}
hx = lambda s: np.array([int(s[i:i+2], 16) for i in (0, 2, 4)], float)
def ramp(v, xs, cs):
    cs = np.array([hx(c) for c in cs]); return np.stack([np.interp(v, xs, cs[:, i]) for i in range(3)], -1)
def join_shapes(a, b, k):
    """Union with a rounded weld of radius ~k. It is what avoids the 'glued on' seam."""
    h = np.clip(k - np.abs(a - b), 0, None) / k; return np.maximum(a, b) + h * h * k / 4
def cut(a, b, k): return -join_shapes(-a, b, k)
smooth = lambda t: t * t * (3 - 2 * t)

class Shape:
    def __init__(s, w, h, x0=0, y0=0):
        s.w, s.h = w, h; X, Y = np.meshgrid((np.arange(int(w * Q)) + .5) / Q, (np.arange(int(h * Q)) + .5) / Q)
        s.X, s.Y = X + x0, Y + y0; s.c = np.zeros(X.shape + (3,)); s.a = np.zeros(X.shape)

    # ---- shapes ----
    def box(s, x0, y0, x1, y1, r=6, arc_top=0, arc_bottom=0):
        """Rectangle with corners r. arc_top/arc_bottom curve the edges, as on the game's panels:
        negative top = corners higher than the middle; positive bottom = corners higher than the middle."""
        cx, m = (x0 + x1) / 2, (x1 - x0) / 2; t = np.clip((s.Y - y0) / (y1 - y0), 0, 1); u = ((s.X - cx) / m) ** 2
        Y = s.Y - arc_top * u * (1 - t) + arc_bottom * u * t
        q, p = np.abs(s.X - cx) - m + r, np.abs(Y - (y0 + y1) / 2) - (y1 - y0) / 2 + r
        return r - np.hypot(np.maximum(q, 0), np.maximum(p, 0)) - np.minimum(np.maximum(q, p), 0)
    def segment(s, a, b, width_=2):
        """Line at any angle, from a=(x,y) to b, with round ends. The layout cannot rotate images: a slanted line has to be drawn."""
        dx, dy = b[0] - a[0], b[1] - a[1]; k = np.clip(((s.X - a[0]) * dx + (s.Y - a[1]) * dy) / max(1e-6, dx * dx + dy * dy), 0, 1); return width_ / 2 - np.hypot(s.X - a[0] - k * dx, s.Y - a[1] - k * dy)
    def circle(s, x, y, r): return r - np.hypot(s.X - x, s.Y - y)
    def side_curve(s, f, x0, x1, y0, y1, opens=64):
        """Adds to shape f a side that goes from x0 out to x1 in a long S and comes back mirrored.
        It is fully open between y0 and y1; each S takes 'opens' units."""
        a, b = y0 + 13 - opens, y1 - 13 + opens
        t = np.minimum(smooth(np.clip((s.Y - a) / opens, 0, 1)), smooth(np.clip((b - s.Y) / opens, 0, 1)))
        R = x0 + (x1 - x0) * t; d = (R - s.X) / np.hypot(1, np.gradient(R, axis=0) * Q)
        return np.where((s.Y > a) & (s.Y < b) & (s.X > x0 - 40), np.maximum(f, d), f)

    # ---- painting ----
    def cover(s, d): return np.clip(d * Q + .5, 0, 1)
    def shadow(s, d, dx, dy): i, j = int(dy * Q), int(dx * Q); return np.pad(d, ((i, 0), (j, 0)), mode='edge')[:d.shape[0], :d.shape[1]]
    def normal(s, d): gy, gx = np.gradient(d); m = np.hypot(gx, gy) + 1e-6; return gx / m, gy / m
    def paint(s, color, al):
        color = np.broadcast_to(color, s.c.shape); al = np.broadcast_to(al, s.a.shape); L, C = np.flatnonzero((al > 0).any(1)), np.flatnonzero((al > 0).any(0))
        if not len(L): return
        j = np.s_[L[0]:L[-1] + 1, C[0]:C[-1] + 1]; color, al, a, c = color[j], al[j], s.a[j], s.c[j]; o = al + a * (1 - al)   # only the touched part
        s.c[j] = np.where(o[..., None] > 0, (color * al[..., None] + c * (a * (1 - al))[..., None]) / np.maximum(o, 1e-6)[..., None], 0); s.a[j] = o

    # ---- materials, in stacking order ----
    def frame(s, d, x0, x1):
        """Outer dark blue (measured on 57b55d94): light in the middle, #0a2250 fillet, shadow down and right."""
        t = np.clip((s.shadow(d, 6, 6) + 7.5) / 15, 0, 1); s.paint(hx('00061c'), .74 * smooth(t) * (1 - s.cover(d)))
        c = ramp((s.X - x0) / (x1 - x0), [0, .13, .2, .3, .5, .7, .8, .87, 1], ['34548c', '385a93', '486daf', '5d8bdb', '89ccee', '5d8bdb', '486daf', '385a93', '34548c'])
        c = c * (1 - .15 * np.clip(1 - (d - 1) / 1.4, 0, 1))[..., None]; e = np.clip((1.15 - d) * Q + .5, 0, 1)[..., None]
        s.paint(c * (1 - e) + hx('0a2250') * e, s.cover(d) * np.maximum(.905, e[..., 0]))
    def plate(s, d, x0, x1):
        """Inner light blue."""
        b = ramp((s.X - x0) / (x1 - x0), [0, .12, .3, .5, .7, .88, 1], ['88aeea', '8bb2ed', '9bc6f3', 'addffa', '9bc6f3', '8bb2ed', '88aeea']) * .45 + hx('94c0f3') * .55
        nx, ny = s.normal(d); lt = np.clip(.5 + .75 * (nx + ny), 0, 1); t = np.clip((s.shadow(d, 2.2, 2.6) + 3.5) / 7, 0, 1)
        s.paint(hx('10204a'), .6 * t * (1 - s.cover(d)) * (s.a > .5))
        q = np.interp(d, [1, 2.5, 4, 14], [.78, .90, .94, 1]); q = q * lt + (q - .06 * np.clip(1 - (d - 1) / 8, 0, 1)) * (1 - lt); e = np.clip((1.2 - d) * Q + .5, 0, 1)[..., None]
        s.paint(np.clip(b * q[..., None], 0, 255) * (1 - e) + hx('2a3b7b') * e, s.cover(d))
    def well(s, d, y0, y1):
        """Sunken area where the items sit (measured on e0ed38c3)."""
        nx, ny = s.normal(d); lt = np.clip(.5 + .8 * (nx + ny), 0, 1); f = ramp((s.Y - y0) / (y1 - y0), [0, .5, 1], ['b2dcfa', 'a2c8ef', '8db0e1'])
        s.paint(ramp(d, [-4, -2, -1, 0], ['8bbbf2', '6b97ce', '4e77b0', '4e77b0']), np.clip((d + 4) / 3, 0, 1) * lt * (1 - s.cover(d)))
        s.paint(hx('a7e0ff'), np.clip((d + 2.2) / 1.6, 0, 1) * (1 - lt) * (1 - s.cover(d)) * .9)
        k = np.interp(d, [0, 1, 2, 3, 4, 5.5], [.50, .62, .76, .85, .94, 1]); k = 1 - (1 - k) * lt; s.paint(f * k[..., None], s.cover(d))
    def tabs(s, x0, y0, x1, y1, tabs, active=0, r=8):
        """Content area with tabs on top, in one piece. tabs = [(x0, x1, y0), ...], all within x0..x1.
        The active tab IS the content (same colour, no line between them); the others tuck behind the edge."""
        assert all(a >= x0 and b <= x1 for a, b, _ in tabs), 'tab goes past the content edge'
        for i, (a, b, t) in enumerate(tabs):
            if i == active: continue
            d = s.box(a, t, b, y0 + 14, r); v = np.clip((s.Y - t) / (y0 - t), 0, 1); s.paint(hx('36568e'), s.cover(d)); s.paint(ramp(v, [0, 1], ['a3cfff', '6f9be8']), s.cover(d - 1.2))
            s.paint(hx('ffffff'), .5 * np.clip(1 - np.abs(d - 1.9) / .8, 0, 1) * (v < .4)); s.paint(hx('10204a'), .30 * np.clip((s.Y - y0 + 7) / 7, 0, 1) * s.cover(d))
        a, b, t = tabs[active]; d = s.box(x0, y0, x1, y1, r); q = s.box(a, t, b, y0 + 20, r); d = np.maximum(d, q) if a - x0 < r or x1 - b < r else join_shapes(d, q, 5)
        if a - x0 < r: d = np.maximum(d, s.box(x0, t, b, y0 + 30, r))
        s.well(d, t, y1)

    def picture_frame(s, x, y, l=88, selected=False):
        """Item frame, normal or selected (measured on the CAS grid)."""
        d = s.box(x, y, x + l, y + l, 8); v = (s.Y - y) / l
        if selected:
            s.paint(hx('ffffff'), .8 * np.exp(-(np.clip(-d - 3, 0, None) / 2.6) ** 2)); s.paint(hx('ffffff'), s.cover(d + 2.4))
            c = ramp(v, [0, .18, .5, .8, 1], ['5f84dc', '749df4', '93bdfd', 'c0eaff', 'd6faff']); s.paint(c + (255 - c) * (.35 * np.clip(1 - d / 6, 0, 1))[..., None], s.cover(d - .4))
        else:
            s.paint(hx('0f73c8'), s.cover(d)); s.paint(ramp(v, [0, 1], ['cbe7ff', 'adcff7']), s.cover(d - 1.15)); s.paint(hx('ffffff'), .45 * np.clip(1 - np.abs(d - 1.9) / .9, 0, 1) * (v < .5))
    def dialog(s, x0, y0, x1, y1, check_button=True, cancel=False, close_x=False):
        """Ready dialog window (measured on dc8f5eac, 163462cf and 722dc7dd): top and bottom bulging OUT,
        glow in the centre, bump for the check button at bottom right and cutout for the X at top right.
        Returns where to put the buttons: {'check': (x, y, 56), 'cancel': (x, y, 32), 'close': (x, y, 32)} (centre and side)."""
        a = min(20, (x1 - x0) * .029); where = {}; f = s.box(x0, y0, x1, y1, 11, arc_top=a, arc_bottom=a); b = s.box(x0 + 11, y0 + 5.5, x1 - 11, y1 - 5.5, 8, arc_top=a, arc_bottom=a * 1.35)
        for name, uses, x, y, r in (('check', check_button, x1 - 27, y1 - 9, 27), ('cancel', check_button and cancel, x1 - 66, y1 - 5, 16)):
            if uses: f = join_shapes(f, s.circle(x, y, r), 6); b = cut(b, s.circle(x, y, r + 1), 5); where[name] = (x, y, 56 if r > 20 else 32)
        if close_x: b = cut(b, s.box(x1 - 39, y0 - 40, x1 + 40, y0 + a + 24, 10), 4); where['close'] = (x1 - 21, y0 + a + 7, 32)
        s.frame(f, x0, x1); nx, ny = s.normal(b); lt = np.clip(.5 + .75 * (nx + ny), 0, 1); s.paint(hx('10204a'), .5 * np.clip((s.shadow(b, 1.5, 2) + 3) / 6, 0, 1) * (1 - s.cover(b)) * (s.a > .5))
        q = np.hypot((s.X - (x0 + x1) / 2) / ((x1 - x0) / 2), (s.Y - (y0 + y1) / 2) / ((y1 - y0) / 2)); c = ramp(q, [0, .2, .4, .6, .8, 1, 1.4], ['b9f0ff', 'b3e7fc', 'a9daf8', '9ecbf4', '94bdf0', '8bb1ec', '86ace9'])
        k = 1 - .16 * np.clip(1 - b / 8, 0, 1) * (.45 + .55 * lt); e = np.clip((1.2 - b) * Q + .5, 0, 1)[..., None]; s.paint(np.clip(c * k[..., None], 0, 255) * (1 - e) + hx('2a3b7b') * e, s.cover(b)); return where
    def recess(s, d, x0, x1):
        """Deep dark area inside the frame, for rows of round buttons (measured on the Create a Style tab)."""
        c = ramp((s.X - x0) / (x1 - x0), [0, 1], ['30539b', '446fbf']); nx, ny = s.normal(d); s.paint(c, s.cover(d) * .925)
        o = np.clip(1 - np.abs(d + .3), 0, 1) * np.clip(-(nx + ny), 0, 1) * .35 * (s.a > .5); s.c = s.c * (1 - o[..., None]) + hx('8fb4f0') * o[..., None]
    def track(s, d):
        """Light groove that says 'these items go together'. Use inside the recess."""
        nx, ny = s.normal(d); lt = (nx + ny) / 1.4; c = s.c * .5 + hx('3c6ada') * .5; c = c * (1 - .13 * np.clip(1 - np.abs(d - .5) / 1.3, 0, 1) * np.clip(lt, 0, 1))[..., None]
        al = s.cover(d)[..., None]; s.c = s.c * (1 - al) + c * al; o = (np.clip(1 - np.abs(d + .6) / 1.1, 0, 1) * np.clip(-lt, 0, 1) * .45 * (s.a > .5))[..., None]; s.c = s.c * (1 - o) + hx('a9dcff') * o
    def disc(s, x, y, r, selected=False, light=False):
        """Create a Style round button (measured on 144e813f and dde09700). White ring = selected.
        light=True lightens the core, for an on/off button (favourite): then the icon is navy blue."""
        q = np.hypot(s.X - x, s.Y - y); d = r - q; g = (.55 * (s.X - x) + .85 * (s.Y - y)) / r; z = min(1, r / 25)
        s.paint(hx('000b40'), .34 * np.clip(1 - np.abs(d) / 1.5, 0, 1))
        s.paint(ramp(g, [-1, -.85, 0, .55, 1], ['ffffff', 'ffffff', 'c9d2da', '7d7a72', '55534f'] if selected else ['66b3ff', '66b3ff', '5285ca', '4670b2', '3d5c99']), s.cover(d))
        s.paint(ramp(g, [-.85, .85], ['405ea7', '223261']), s.cover(d - 2 * z)); s.paint(ramp(g, [-1, -.85, -.55, 0, .55, .85], ['e6f8ff', 'd9f3ff', 'c3e6ff', 'b0d8ff', '9cc6f8', '8db6ee'] if light else ['94ccff', '8ec6ff', '7dafff', '6f9be8', '577bc0', '4d6cae']), s.cover(d - 3.3 * z))
    def wire(s, x0, x1, y):
        """Line of light linking an item to what it controls."""
        r = np.hypot(np.maximum(np.maximum(x0 - s.X, s.X - x1), 0), s.Y - y); s.paint(hx('64c8ff'), .55 * np.exp(-(r / 2.6) ** 2)); s.paint(hx('9be6ff'), np.clip(1.6 - r * 1.4, 0, 1))
    def original(s, id, x, y, radius, texture_radius):
        """Pastes one of the game's own textures, centred on x,y. Orb: ea3bde17, radius 43.5."""
        i = ts3.texture(id); k = radius / texture_radius * Q; x0, y0 = s.X[0, 0] - .5 / Q, s.Y[0, 0] - .5 / Q
        a = np.asarray(i.transform((s.X.shape[1], s.X.shape[0]), Image.AFFINE, (1 / k, 0, (i.width - 1) / 2 - (x - x0) * Q / k, 0, 1 / k, (i.height - 1) / 2 - (y - y0) * Q / k), Image.BICUBIC)).astype(float)
        s.paint(a[..., :3], a[..., 3] / 255)

    def image(s): return Image.fromarray(np.dstack([np.clip(s.c, 0, 255), s.a * 255]).round().astype(np.uint8), 'RGBA').resize((round(s.w), round(s.h)), Image.BOX)

def family(color, steps=5):
    """Scale of a new colour with the same light steps as the game's blue, light (top) to dark (bottom).
    For a category, warning or state that blue cannot solve. The frame and plate stay blue."""
    h, l, s = colorsys.rgb_to_hls(*(hx(color) / 255)); r = []
    for c in ('94ccff', '7dafff', '6f9be8', '577bc0', '4d6cae')[:steps]:
        _, lb, sb = colorsys.rgb_to_hls(*(hx(c) / 255)); r.append('%02x%02x%02x' % tuple(round(v * 255) for v in colorsys.hls_to_rgb(h, lb, min(1, s * 1.6) * sb)))
    return r

def silhouette(img, color, cw, ch, side):
    """Single colour pictogram, centred in a cw x ch image, with its longest side = side."""
    a = img.getchannel('A'); a = a.crop(a.getbbox()); z = side / max(a.size); a = a.resize((max(1, round(a.width * z)), max(1, round(a.height * z))), Image.LANCZOS)
    o = Image.new('RGBA', (cw, ch), color + (0,)); m = Image.new('L', (cw, ch)); m.paste(a, ((cw - a.width) // 2, (ch - a.height) // 2)); o.putalpha(m); return o

def states(folder, name, img):
    """Saves a button's four states: normal, _h (hover: more light, colour not washed out), _p (pressed: same colour, deeper), _d (disabled: no colour, shape stays)."""
    os.makedirs(folder, exist_ok=True); a = np.asarray(img).astype(float); c = a[..., :3]
    for suf, color, al in (('', c, 1), ('_h', c * 1.17 + 14, 1), ('_p', c * .66, 1), ('_d', c * .28 + (c @ [.299, .587, .114])[..., None] * .62 + 18, .72)):
        Image.fromarray(np.dstack([np.clip(color, 0, 255), a[..., 3] * al]).round().astype(np.uint8), 'RGBA').save(os.path.join(folder, name + suf + '.png'))

def tint(img, color):
    """The same piece in another colour, as the game does in the celebrity journal: changes hue, keeps light and volume.
    White, grey and shadow stay as they are."""
    import colorsys as cs
    h, _, s = cs.rgb_to_hls(*(hx(color) / 255)); a = np.asarray(img.convert('RGBA')).astype(float); c = a[..., :3] / 255
    M, m = c.max(-1), c.min(-1); l = (M + m) / 2; S = np.where(M - m > 1e-4, (M - m) / np.maximum(1e-6, 1 - np.abs(2 * l - 1)), 0) * min(1, s * 1.25)
    hot = max(0, 1 - abs(h - .13) / .07)  # dark yellow turns olive: in the game gold's shadow leans orange and the face gets lighter
    H = h - hot * .03 * np.clip((.78 - l) / .4, 0, 1); S = np.clip(S * (1 + .55 * hot), 0, 1); l = l + hot * .06 * np.clip(l * 2, 0, 1) * (1 - l)
    k = (np.array([0, 8, 4])[None, None] + H[..., None] * 12) % 12; q = S * np.minimum(l, 1 - l)
    o = l[..., None] - q[..., None] * np.clip(np.minimum(k - 3, 9 - k), -1, 1); return Image.fromarray(np.dstack([np.clip(o * 255, 0, 255), a[..., 3]]).round().astype(np.uint8), 'RGBA')

def paper(t, d, color='f4ecd6', seed_=1):
    """Sheet of paper in shape d: light fibre, worn edge and short shadow. Base for a journal, letter, poster, label."""
    r = np.random.default_rng(seed_); n = np.zeros(d.shape)
    for p, f in ((6, .5), (24, .3), (90, .2)):
        g = Image.fromarray((r.random((max(2, d.shape[0] // p + 2), max(2, d.shape[1] // p + 2))) * 255).astype(np.uint8)).resize(d.shape[::-1], Image.BICUBIC); n += np.asarray(g) / 255. * f
    t.paint(hx('1a1408'), .5 * smooth(np.clip((t.shadow(d, 3, 4) + 6) / 12, 0, 1)) * (1 - t.cover(d)))
    c = hx(color) * (.955 + .09 * n)[..., None]; e = np.clip(1 - d / 9, 0, 1) ** 2; t.paint(c * (1 - e[..., None] * .16) , t.cover(d + (n - .5) * 1.6))

def _noise(shape_, px, py, seed_):
    r = np.random.default_rng(seed_); g = Image.fromarray((r.random((max(2, int(shape_[0] / py) + 2), max(2, int(shape_[1] / px) + 2))) * 255).astype(np.uint8)); return np.asarray(g.resize(shape_[::-1], Image.BICUBIC)) / 255.

# Skins: each game piece has a dark frame and a light core. The ramp swaps colours and keeps light, shine and relief.
TONES = {'frame': ([0, .16, .34, .46, .56, .61, .72, .84, 1], ['1e0a05', '46180e', '7a3423', 'a9543a', 'd08a62', 'ead6a2', 'f3e6bd', 'faf2d4', 'fffbea']),
        'cream': ([0, .3, .55, .74, .86, 1], ['3a2410', '8a6636', 'd2b87c', 'efe0b4', 'faf2d8', 'fffdf4']),
        'amber': ([0, .25, .45, .62, .78, .92, 1], ['2e1406', '6e3c12', 'b87424', 'e6a03c', 'f8c566', 'ffe3a0', 'fff4d2']),
        'leather': ([0, .25, .5, .72, .88, 1], ['1c0a04', '43190c', '71301a', '96492a', 'bd7348', 'e6b48c']),
        'sand': ([0, .25, .5, .72, .9, 1], ['3a200c', '7a5226', 'b08447', 'cfa668', 'e6c792', 'fbecc8']),
        'green': ([0, .25, .45, .62, .8, 1], ['0c2413', '1d4a28', '2f7440', '57a563', '9bd49c', 'e6f7e2'])}
def reskin(im, tone):
    """Original piece in another skin. tone = name in TONES or (light points, colors), always dark to light."""
    a = np.asarray(im.convert('RGBA')).astype(float); L = (a[..., :3] * [.299, .587, .114]).sum(-1) / 255
    m = (a[..., 3] > 215) & (a[..., 3] < 249); c = a[..., 3] >= 252      # in the game's windows the frame has alpha 232 to 247 and the core 255: so the frame's shine does not become plate colour
    if a.shape[0] > 100 and c.mean() > .3 and m.mean() > .008: L = np.where(m, L * .68, L)
    T = TONES[tone] if isinstance(tone, str) else tone; r = ramp(L, *T)
    if a.shape[0] > 100 and c.mean() > .3 and m.mean() > .008: k = [i for i, v in enumerate(T[0]) if not .25 < v < .55]; r = np.where(m[..., None], r, ramp(L, [T[0][i] for i in k], [T[1][i] for i in k]))      # at the border, straight from dark to plate: no coloured thread
    return Image.fromarray(np.dstack([r, a[..., 3]]).round().clip(0, 255).astype(np.uint8), 'RGBA')

def wood(t, d, color='c99a5b', lying=True, seed_=1, plank=0):
    """Painted wood in the game's light: long grain, light corner at top and left, dark corner on the other side.
    plank = width of each plank (0 = one whole piece). Take the colour from the place's texture (objects.py place)."""
    n = d.shape; a, b = (520, 5) if lying else (5, 520); axis_map = t.Y if lying else t.X; g = .55 * _noise(n, a, b, seed_) + .3 * _noise(n, a / 3, b / 2, seed_ + 1) + .15 * _noise(n, 160, 160, seed_ + 2)
    v = .82 + .3 * g + .035 * np.sin((axis_map + 9 * _noise(n, 400, 400, seed_ + 3)) * 1.7); 
    if plank:
        k = np.floor(axis_map / plank); v = v * (.94 + .12 * ((np.sin(k * 12.9898 + seed_) * 43758.5453) % 1)); u = np.abs(axis_map / plank - np.round(axis_map / plank)) * plank; v = v * np.interp(u, [0, .5, 1.3], [.55, .8, 1])
    t.paint(hx('180c04'), .55 * smooth(np.clip((t.shadow(d, 3, 5) + 6) / 12, 0, 1)) * (1 - t.cover(d)))
    nx, ny = t.normal(d); lt = np.clip(.5 + .6 * (nx * .7 + ny), 0, 1); q = np.clip(1 - d / 3.2, 0, 1); v = v * (1 + q * (lt * .42 - (1 - lt) * .42)); e = np.clip((1 - d) * Q + .5, 0, 1)
    t.paint(np.clip(hx(color) * v[..., None] * (1 - e[..., None] * .5), 0, 255), t.cover(d))

def fabric(t, d, x0, y0, x1, y1, colors=('3f8a4e', 'f2f1e6'), bands=12, waves=True):
    """Striped awning: stripes opening downwards, a front fold and a wavy hem. d clips the outside."""
    cx = (x0 + x1) / 2; v = np.clip((t.Y - y0) / (y1 - y0), 0, 1); f = (x1 - x0) / bands; X = cx + (t.X - cx) * (1.06 - .06 * v); k = np.floor((X - x0) / f); u = (X - x0) / f - k
    if waves: d = np.minimum(d, (y1 - 7 + 7 * np.sqrt(np.clip(1 - (2 * u - 1) ** 2, 0, 1)) - t.Y) * .8)
    t.paint(hx('0c1408'), .5 * smooth(np.clip((t.shadow(d, 2, 9) + 8) / 16, 0, 1)) * (1 - t.cover(d)))
    m = np.clip(np.minimum(u, 1 - u) * f * Q + .5, 0, 1); pair = (k % 2)[..., None]; c = hx(colors[0]) * (1 - pair) + hx(colors[1]) * pair; fold = y0 + (y1 - y0) * .74
    l = np.interp(t.Y, [y0, y0 + (y1 - y0) * .25, fold - 3, fold, fold + 4, y1], [.8, 1.05, 1.0, 1.07, .92, .8]) * (1 + .05 * np.cos((u - .4) * 6.28)) * (.97 + .06 * _noise(d.shape, 5, 5, 3))
    t.paint(np.clip(c * l[..., None] * (.9 + .1 * m)[..., None], 0, 255), t.cover(d))

def metal(t, d, color='c9973a', bevel=5, shadow=True):
    """Worn metal: bevel catching light at top and left, light brushing, dark fillet. Brass c9973a, steel 9aa7b4, copper b8683c."""
    if shadow: t.paint(hx('120b04'), .65 * smooth(np.clip((t.shadow(d, 4, 5) + 6) / 12, 0, 1)) * (1 - t.cover(d)))
    nx, ny = t.normal(d); m = np.clip(1 - np.abs(d - bevel * .55) / (bevel * .55), 0, 1) * -(nx * .6 + ny) / 1.17; v = (t.Y - t.Y.min()) / max(1, np.ptp(t.Y))
    k = 1.06 - .22 * v + .42 * np.clip(-m, 0, 1) - .34 * np.clip(m, 0, 1) + .07 * (_noise(d.shape, 260, 3, 5) - .5) + .1 * (_noise(d.shape, 120, 120, 8) - .5)
    c = hx(color) * k[..., None]; c = c + (255 - c) * (.28 * np.clip(-m, 0, 1))[..., None]; e = np.clip((1.2 - d) * Q + .5, 0, 1)[..., None]
    t.paint(np.clip(c, 0, 255) * (1 - e) + hx(color) * .28 * e, t.cover(d))

def set_down(t, img, x, base, side, shadow=.5):
    """Sets the photo of an object on the base line, with a contact shadow. side = longest size. It is what removes the collage look."""
    a = img.convert('RGBA'); a = a.crop(a.getbbox()); z = side * Q / max(a.size); a = a.resize((max(1, round(a.width * z)), max(1, round(a.height * z))), Image.LANCZOS)
    w, h = a.width / Q, a.height / Q; x0, y0 = round((x - w / 2 - t.X[0, 0]) * Q), round((base - h - t.Y[0, 0]) * Q); g = Image.new('RGBA', (t.X.shape[1], t.X.shape[0])); g.paste(a, (x0, y0))
    # the shadow follows the bottom outline: dark where the object touches the floor, gone where it lifts
    v = np.asarray(a.getchannel('A')) > 120; foot = v.shape[0] - 1 - v[::-1].argmax(0); f = np.where(v.any(0), np.clip(1 - (v.shape[0] - 1 - foot) / (.38 * v.shape[0]), 0, 1), 0)
    for thick, smudge, k in ((max(2, h * .035), max(1.2, h * .016), 1.15), (max(4, h * .11), max(3, h * .05), .6)):
        m = np.zeros((t.X.shape[0], t.X.shape[1]), np.float32); C = np.arange(v.shape[1]) + x0 + round(w * .02 * Q); ok = (C >= 0) & (C < m.shape[1]) & (f > 0); yy = np.arange(m.shape[0])[:, None]; m[:, C[ok]] = (np.abs(yy - (foot[ok] + y0)) < thick * Q / 2) * f[ok]
        m = np.asarray(Image.fromarray((m * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(smudge * Q))) / 255.; t.paint(hx('1a0e04'), np.clip(shadow * k * 1.5 * m, 0, .8))
    g = np.asarray(g).astype(float); t.paint(g[..., :3], g[..., 3] / 255); return w, h
