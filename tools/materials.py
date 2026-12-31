"""Components in the scene's material: button, tab, selected item, bar and seat that look made together with the rest.
On a wooden shelf the button is a brass or wood plate; in a book the tab is a ribbon; on a noticeboard the price is a label.

  m = Material('wood')               wood, paper, leather, brass, ribbon, stone, game (the usual blue). color='8a4a20' changes the tone
  m.button(w, h, primary=True)       m.round_button(side, icon)   m.tab(w, h, active)     m.mark(w, h)
  m.bar(w, h, 0.6)                   m.plate(w, h)                m.seat(side)            m.label(w, h)
  m.name(w, h, full)                 m.cradle(w, h)               m.states(w, h, primary): normal, disabled, hover, pressed
  m.lettering, m.smooth              text colours that read on top of it

Every image comes with M free units around it, so the shadow is not cut off: c.paste_on(im, x - M, y - M), c.button_of(...).
  python tools/materials.py          sheet with every material
"""
import sys
import numpy as np
from PIL import Image
import ts3
from sculptor import *
from sculptor import _noise
M = 10
COLOR = {'wood': '8a4a20', 'paper': 'f3e8cd', 'leather': '6b2f1c', 'brass': 'c9973a', 'ribbon': 'a8322a', 'stone': '9a968c', 'game': '8fb6ec'}

def leather(t, d, color='6b2f1c', stitching=True, shadow=True):
    """Tanned leather: fine grain, turned edge and light stitching 4.5 from the edge."""
    if shadow: t.paint(hx('120804'), .55 * smooth(np.clip((t.shadow(d, 3, 4) + 6) / 12, 0, 1)) * (1 - t.cover(d)))
    nx, ny = t.normal(d); n = .55 * _noise(d.shape, 9, 9, 3) + .45 * _noise(d.shape, 260, 200, 4); lt = -(nx * .6 + ny) / 1.17; q = np.clip(1 - d / 3.5, 0, 1); k = .86 + .28 * n - .26 * q * lt
    t.paint(np.clip(hx(color) * k[..., None], 0, 255), t.cover(d))
    if stitching:
        u = np.where(np.abs(ny) > .7, t.X, t.Y) % 7; f = np.clip((4.6 - u) * 2, 0, 1) * np.clip(u * 2, 0, 1)
        for o, c, a in ((.9, '120804', .45), (0, 'e2bf86', .9)): t.paint(hx(c), a * f * np.clip(1.25 - np.abs(d - 4.5 - o) * 1.6, 0, 1) * (d > 0))
def stone(t, d, color='9a968c'):
    t.paint(hx('0c0c10'), .55 * smooth(np.clip((t.shadow(d, 3, 4) + 6) / 12, 0, 1)) * (1 - t.cover(d))); n = .5 * _noise(d.shape, 7, 7, 5) + .3 * _noise(d.shape, 40, 40, 6) + .2 * _noise(d.shape, 160, 160, 7)
    d = d + (_noise(d.shape, 26, 26, 9) - .5) * 1.6; nx, ny = t.normal(d); q = np.clip(1 - d / 4.5, 0, 1); k = .8 + .4 * n - .38 * q * (nx * .6 + ny) / 1.17; t.paint(np.clip(hx(color) * k[..., None], 0, 255), t.cover(d))
def ribbon(t, d, color='a8322a'):
    """Grosgrain ribbon: crosswise weave, soft shine in the middle, darker edge."""
    t.paint(hx('120804'), .45 * smooth(np.clip((t.shadow(d, 2, 3) + 5) / 10, 0, 1)) * (1 - t.cover(d))); v = (t.Y - t.Y.min()) / max(1, np.ptp(t.Y))
    k = (1.0 + .07 * np.sin(t.Y * 3.1)) * (1.1 - .2 * np.abs((t.X - t.X.mean()) / max(1, np.ptp(t.X)) * 2) ** 2) * np.interp(v, [0, .2, .3, .75, 1], [.92, 1.18, 1.04, .95, .6]) * (1 - .3 * np.clip(1.6 - d, 0, 1)); t.paint(np.clip(hx(color) * k[..., None], 0, 255), t.cover(d))
def groove(t, d, background='2a1406', strength=.75):
    """Recess: dark inside at top and left, thread of light outside at the bottom. It is what seats one thing in another."""
    o = t.cover(d + 1.2) * (1 - t.cover(d)); nx, ny = t.normal(d); t.paint(hx('fff0d0'), .4 * o * np.clip(-(nx * .5 + ny), 0, 1)); t.paint(hx(background), strength * t.cover(d)); s = np.clip(1 - np.minimum(d, t.shadow(d, 1.5, 2.5)) / 5, 0, 1); t.paint(hx('0a0502'), .5 * s ** 1.5 * t.cover(d))
def nail(t, x, y, r=2.6): d = t.circle(x, y, r); t.paint(hx('120804'), .55 * t.cover(t.circle(x + .8, y + 1.2, r + .4))); t.paint(ramp(np.hypot(t.X - x + r * .35, t.Y - y + r * .4) / r, [0, .5, 1.4], ['fff3c4', 'd9a83e', '6b4310']), t.cover(d))

def _outline(w, h):
    """The rectangle the eye sees of the wide button: the game's texture has 1 or 2 of transparent margin."""
    return ts3.stretch(ts3.texture('efcc8e0b'), round(w), round(h)).getchannel('A').point(lambda v: 255 * (v > 200)).getbbox()
def _edge(im, m): g = Image.new('RGBA', (im.width + 2 * m, im.height + 2 * m)); g.paste(im, (m, m)); return g

def light_up(im):
    """States of a round piece in its own colour: normal, disabled (no colour, shape stays), hover (lights up), pressed (deeper)."""
    v = np.asarray(im).astype(float); g = (v[..., :3] @ [.299, .587, .114])[..., None]; f = lambda c, a=1: Image.fromarray(np.dstack([np.clip(c, 0, 255), v[..., 3] * a]).astype(np.uint8), 'RGBA')
    return [im, f(v[..., :3] * .25 + g * .675 + 18, .75), f(v[..., :3] * 1.22 + 14), f(v[..., :3] * .72)]
class Material:
    def __init__(s, name, color=None):
        s.kind, s.color = name, color or COLOR[name]; l = hx(s.color) @ [.299, .587, .114]; s.dark = l < 135; s.lettering, s.smooth = ('fff3d6', 'ecd3a4') if s.dark else ('2f190b', '4a2a12')
        if name == 'game': s.lettering, s.smooth = '0b246e', '163996'
        if name == 'brass': s.lettering, s.smooth = '2f190b', '3f240f'
    def coat(s, t, d, k=1.0):
        c = '%02x%02x%02x' % tuple(int(v) for v in np.clip(hx(s.color) * k, 0, 255)); {'wood': lambda: wood(t, d, c, True, 5), 'paper': lambda: paper(t, d, c, 4), 'leather': lambda: leather(t, d, c), 'brass': lambda: metal(t, d, c, 3.5), 'ribbon': lambda: ribbon(t, d, c), 'stone': lambda: stone(t, d, c), 'game': lambda: t.paint(hx(c), t.cover(d))}[s.kind]()
    def _t(s, w, h): return Shape(round(w) + 2 * M, round(h) + 2 * M, -M, -M)
    def plate(s, w, h, r=4): t = s._t(w, h); s.coat(t, t.box(0, 0, w, h, r)); return t.image()
    PAIR = {'paper': ('leather', 'sand'), 'brass': ('leather', 'cream'), 'game': (None, None)}      # (primary, secondary): both stand out from the material and from each other
    def pair(s, primary): return s.PAIR.get(s.kind, ('amber', 'cream') if s.dark or s.kind in ('ribbon', 'stone') else ('leather', 'cream'))[0 if primary else 1]
    def button_ink(s, primary): return '0b246e' if s.kind == 'game' else 'fffcf2' if s.pair(primary) == 'leather' else '2f190b'
    def states(s, w, h, primary=False):
        """The game button's four original states, in the right tone for this material: normal, disabled, hover, pressed."""
        tone = s.pair(primary); game = s.kind == 'game'; w, h = round(w), round(h); B = s.cradle(w, h)
        def L(im): g = B.copy(); g.alpha_composite(im, (M, M)); return g      # the cradle goes with every state: it never changes, and shows even on top of a selected item
        P = [ts3.stretch(ts3.texture(i), w, h) for i in (('efcc8e0b' if primary else 'a4943adf') if game else 'efcc8e0b', '7e688206', '3bae25dd')]; P = P if game else [reskin(p, tone) for p in P]
        if tone == 'leather': a = np.asarray(P[0]).astype(float); a[..., :3] *= .88; P[0] = Image.fromarray(a.astype('uint8'), 'RGBA')      # light lettering needs 4.5 contrast on hover too
        d = np.asarray(P[1]).astype(float); g = (d[..., :3] @ [.299, .587, .114])[..., None]; d[..., :3] = d[..., :3] * .3 + g * .7; d[..., 3] *= .8; d = Image.fromarray(d.astype('uint8'), 'RGBA')
        n = np.asarray(P[0]).astype(float); c = n[..., :3]; X0, Y0, X1, Y1 = _outline(w, h); yy, xx = np.mgrid[0:h, 0:w]; e = np.minimum(np.minimum(xx - X0, X1 - 1 - xx), np.minimum(yy - Y0, Y1 - 1 - yy)); wire = np.clip(1 - np.abs(e - 1) / 1.6, 0, 1)[..., None] * .7
        c = np.clip(c * (1.09 if tone == 'leather' else 1.1) + (2 if tone == 'leather' else 5), 0, 255); n[..., :3] = c + (255 - c) * wire      # lights up the face and the rim in the same colour
        if game and primary: a = np.asarray(P[0]).astype(float); a[..., :3] *= np.linspace(.66, .9, h)[:, None, None]; P[2] = Image.fromarray(a.astype('uint8'), 'RGBA')      # pressed in its own colour, with the light at the bottom
        return [L(P[0]), L(d), L(Image.fromarray(n.astype('uint8'), 'RGBA')), L(P[2])]
    def button(s, w, h, primary=False): return s.states(w, h, primary)[0]
    def cradle(s, w, h, r=4):
        """Recess shaped like the button, 3 bigger on each side (2 on light material): dark on top, light thread below. It is painted on the background."""
        t = s._t(w, h); k = 3 if s.dark or s.kind in ('brass', 'game') else 2; b = _outline(w, h) if r == 4 else (0, 0, w, h); d = t.box(b[0] - k, b[1] - k, b[2] + k, b[3] + k, r + k); groove(t, d, '1c3568' if s.kind == 'game' else '1c0d05' if k == 3 else 'a88e63', .8 if k == 3 else .6); return t.image()
    def label(s, w, h, strong=False):
        """Cardboard tag with an eyelet, for price and name. Not a button."""
        s._scene_only('a cardboard tag', 'write the price with c.text'); t = s._t(w, h); d = t.box(0, 0, w, h, 5); e = np.minimum(d, (t.X + np.minimum(t.Y, h - t.Y) * 1.0 - 9) / 1.41); paper(t, e, 'e2c48c' if strong else 'ecdcb4', 6); t.paint(hx('8a5a26'), .55 * np.clip(1.1 - np.abs(e - 3.2) * 1.5, 0, 1) * (e > 0)); groove(t, t.circle(12, h / 2, 2.6), '3a2210', 1); t.paint(hx('b98a3c'), np.clip(1.2 - np.abs(t.circle(12, h / 2, 3.7)) * 1.4, 0, 1)); return t.image()
    def _scene_only(s, what, usage):
        if s.kind == 'game': raise SystemExit(f"the game's blue window does not use {what}: {usage}")
    def name(s, w, h, full=True):
        """Label holder: written paper inside a recess flush with the wood, with two rivets. Empty, only the recess is left. It casts no shadow, so it does not look like a button."""
        s._scene_only('a name plate', 'write the name with c.text'); t = s._t(w, h); groove(t, t.box(0, 0, w, h, 3), '1c0d05' if s.dark else '8a6e42', .6)
        if full: d = t.box(2, 2, w - 2, h - 2, 1.5); t.paint(hx('cfae72') * (1 + .05 * (_noise(d.shape, 40, 9, 4) - .5))[..., None], t.cover(d)); t.paint(hx('3a1c08'), .28 * t.cover(d) * np.clip(1 - (t.Y - 2) / 4, 0, 1))
        for x in (7, w - 7): nail(t, x, h / 2, 1.7)
        return t.image()
    def round_button(s, side, icon=None, color=None):
        """Round button of the material. ribbon = wax seal."""
        s._scene_only('a brass or wax button', "use the game's orb, piece 7a91827e"); t = s._t(side, side); r = side / 2; q = np.hypot(t.X - r, t.Y - r)
        if s.kind in ('ribbon', 'paper'):
            a = np.arctan2(t.Y - r, t.X - r); c = color or 'b3281f'; metal(t, r - 1.5 + r * .045 * np.sin(a * 5 + .6) + r * .03 * np.sin(a * 9 + 2) - q, c, r * .17); e = r * .7 - q; t.paint(hx('4e0d0a'), .55 * np.clip(1 - np.abs(e) / 1.5, 0, 1)); g = (.5 * (t.X - r) + .85 * (t.Y - r)) / r; t.paint(hx(c) * (.86 + .2 * g)[..., None], t.cover(e - .8))
        else:
            metal(t, r - q, 'c9973a', 2.6); groove(t, r - 3.4 - q, '2a1406', 1); g = (.5 * (t.X - r) + .85 * (t.Y - r)) / r; b = hx(color or (s.color if s.kind != 'brass' else 'd8ab52')); t.paint(np.clip(b * (1.18 - .32 * g)[..., None], 0, 255), t.cover(r - 5 - q)); t.paint(hx('ffffff'), .28 * np.clip((r - 6 - q) * 2, 0, 1) * np.clip(-.15 - g, 0, 1) ** .8)
        im = t.image()
        if icon is not None and s.kind in ('brass', 'stone'): icon = silhouette(icon, tuple(int(v) for v in hx('3a220c')), *icon.size, max(icon.size))      # white vanishes on light
        if icon is not None: i = icon.crop(icon.getbbox()); z = side * .44 / max(i.size); i = i.resize((max(1, round(i.width * z)), max(1, round(i.height * z))), Image.LANCZOS); im.alpha_composite(i, ((im.width - i.width) // 2, (im.height - i.height) // 2))
        return im
    def seat(s, side):
        """Round cradle for a game button: flush brass ring and inner shadow. Paste it first, with 4 of room around the button."""
        t = s._t(side, side); r = side / 2; d = r - np.hypot(t.X - r, t.Y - r); metal(t, d, 'c9973a' if s.kind != 'stone' else '9aa7b4', 2.4, False); groove(t, d - 2.6, '1a0c04', 1); return t.image()
    def tab(s, w, h, active=False):
        """Rises from behind the page: the bottom third darkens and disappears under it. Paste it BEFORE the page, with 12 hidden."""
        s._scene_only('a material tab', "use the game's tabs, pieces d88f30e4 and 60920c1f"); t = s._t(w, h); d = t.box(0, 0, w, h + 20, 5); s.coat(t, d, 1.0 if active else .84); v = np.clip((t.Y - h * .55) / (h * .45), 0, 1); t.c = t.c * (1 - (.12 if active else .4) * v)[..., None]; return t.image()
    def mark(s, w, h):
        """Selected item: the same sheet, lighter and raised, with a whole golden thread around it."""
        s._scene_only('a sheet of paper', "use the game's mark, piece 1d22a854"); t = s._t(w, h); d = t.box(0, 0, w, h, 4); t.paint(hx('1a0e04'), .5 * smooth(np.clip((t.shadow(d, 2.5, 4) + 8) / 15, 0, 1)) * (1 - t.cover(d))); c = 'fff8e2' if not s.dark else s.color
        if s.dark: s.coat(t, d, 1.35)
        else: paper(t, d, c, 9)
        for o, k, a in ((1.6, 'b07a24', .95), (2.7, 'ffe9ae', .75)): t.paint(hx(k), a * np.clip(1.15 - np.abs(d - o) * 1.3, 0, 1))
        return t.image()
    def bar(s, w, h, v, color=None):
        s._scene_only('a brass bar', 'use the factory progress block'); t = s._t(w, h); d = t.box(0, 0, w, h, h / 2)
        if s.dark or s.kind == 'brass': metal(t, t.box(-2.5, -2.5, w + 2.5, h + 2.5, h / 2 + 2.5), 'c9973a', 2.2)
        groove(t, d, '2a1406' if s.dark or s.kind == 'brass' else 'a88a5c', .92)
        if v > 0:
            e = t.box(1, 1, max(h, w * v) - 1, h - 1, h / 2 - 1); g = t.Y / h; b = hx(color or 'c8802a'); t.paint(np.clip(b * np.interp(g, [0, .22, .5, 1], [1.25, 1.42, 1.0, .68])[..., None], 0, 255), t.cover(e)); t.paint(hx('ffffff'), .38 * t.cover(t.box(h * .45, h * .2, max(h, w * v) - h * .45, h * .4, h * .1)))
        return t.image()

if __name__ == '__main__':
    from PIL import ImageDraw
    import check; S = Image.new('RGBA', (1240, len(COLOR) * 150)); D = ImageDraw.Draw(S); ic = ts3.texture('e89ab064')
    for j, n in enumerate(COLOR):
        m = Material(n); y = j * 150; k = Shape(1240, 150, 0, y); m.coat(k, k.box(-9, y, 1249, y + 149, 0)); S.alpha_composite(k.image(), (0, y)); D.text((8, y + 4), n, fill='#' + m.lettering)
        def put(im, x, dy, tx='', color=None): S.alpha_composite(im, (x, y + dy)); tx and D.text((x + im.width / 2, y + dy + im.height / 2), tx, font=check._font(11), anchor='mm', fill='#' + (color or m.lettering))
        for p in (0, 1):
            for i, e in enumerate(m.states(130, 36, p)): put(e, 10 + i * 150, 18 + p * 62, ('Accept' if p else 'Back') if i != 1 else 'Disabled', m.button_ink(p))
        if n == 'game': continue      # the rest of the blue window is the game's own pieces
        put(m.name(124, 22), 620, 18, 'Name', '2f190b'); put(m.name(124, 22, False), 620, 50); put(m.label(110, 30), 620, 84, '  §250', '2f190b')
        put(m.round_button(52, ic), 770, 30); put(m.tab(92, 40, True), 850, 18, 'Today'); put(m.tab(92, 40), 850, 78, 'All'); put(m.mark(170, 50), 970, 14, 'Selected', None if m.dark else '2f190b'); put(m.bar(170, 12, .6), 970, 90)
    p = ts3.output('sheets', 'materials.png'); S.convert('RGB').save(p); print('saved to', p)
