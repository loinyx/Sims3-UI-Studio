"""Builds a screen from the game's original pieces and writes the drawing package and the image.

  from assembler import *
  c = Scene('idea_a', 'options/A', 700, 520, 0x7E570000)          name, folder, size, first id (unique per screen)
  c.piece('id', x, y, w, h, tone=None)   original piece, stretched as the game does; tone = a reskin() skin
  c.paint(x, y, w, h, fn)                your own drawing: fn gets a sculptor Shape already in that position
  c.photo(image, cx, base, side)         object resting at y=base, with a contact shadow
  c.text(x, y, w, h, 'name', 10, 'l')    l left, c centre, r right
  c.button(x, y, w, h, 'Accept', 'tip')  the game's wide button; piece= swaps the piece, icon= adds a picture
  c.picture_frame(x, y, 54, image)       icon centred in the game's portrait frame
  c.comp(im, x, y)                       piece from materials.py;  c.button_of(material, x, y, w, h, 'Accept', 'tip', 11, primary)
  c.round_button_of(material, x, y, side, 'tip', icon)
  c.zone(x, y, w, h, 'tip')              clickable area with no drawing of its own
  c.scrollbar(x, y, h)                   original arrows, track and bar
  c.close_x(x, y)                        the 32x32 X (in a factory window use c.window, which already puts it in the cutout)
  c.standing(model, x, y, w, h)          model with thin legs or uneven base, with the shadow tied to each foot
  c.save()                               drawing.package and drawing.png in the folder

Call order is layer order. The functions do not pick positions: the layout is yours, starting from "ts3.py path".
"""
import json, os
import numpy as np
from PIL import Image
import ts3, check, layout as _l
from sculptor import *
from materials import light_up
NAVY = '0b246e'

class Scene:
    def __init__(s, name, folder, w, h, id):
        s.name, s.folder, s.w, s.h, s.id, s.id0, s.im, s.J, s.png = name, folder, w, h, id, id, Image.new('RGBA', (w, h)), [], {}; s.det = []      # det = pieces pasted on the background, for the details gate to find
        os.makedirs(os.path.join(folder, 'tex'), exist_ok=True)
    def _new_id(s): s.id += 1; return s.id
    def paste_on(s, im, x, y): g = Image.new('RGBA', s.im.size); g.paste(im, (round(x), round(y))); s.im = Image.alpha_composite(s.im, g)
    def art(s, id, w=None, h=None, tone=None): i = ts3.texture(id); w, h = round(w or i.width), round(h or i.height); i = (ts3.shrink if min(i.size) >= 250 and (w < i.width or h < i.height) else ts3.stretch)(i, w, h); return reskin(i, tone) if tone else i
    def piece(s, id, x, y, w=None, h=None, tone=None):
        i = s.art(id, w, h, tone); s.paste_on(i, x, y)
        if id == '5f5a0e99': s.det += [dict(kind='frame', area=[round(x), round(y), *i.size])]
    def paint(s, x, y, w, h, fn): t = Shape(w, h, x, y); fn(t); s.paste_on(t.image(), x, y)
    def photo(s, im, cx, base, side, shadow=.5):
        im = im.crop(im.getbbox()); x, y = round(cx - side / 2 - 14), round(base - side - 4); z = side / max(im.size); s.det += [dict(kind='photo', area=[round(cx - im.width * z / 2), round(base - im.height * z), round(im.width * z), round(im.height * z)])]; s.paint(x, y, round(side) + 28, round(side) + 22, lambda t: set_down(t, im, cx, base, side, shadow))
    def standing(s, q, x, y, w, h, **k3):
        """Game model with the shadow tied to the last point of each foot. k3 = turn, tilt, lighting from objects.photo."""
        import objects; from PIL import ImageFilter
        g = objects.photo(q, 400, **{'lighting': 1.25, **k3}); g = g.crop(g.getchannel('A').point(lambda v: 255 * (v > 60)).getbbox()); k = min(w / g.width, h / g.height); g = g.resize((round(g.width * k), round(g.height * k)), Image.LANCZOS); a = np.asarray(g.getchannel('A')) > 120; H, L = a.shape; m = np.zeros((H + 24, L + 24))
        for i in range(L):
            v = np.nonzero(a[:, i])[0]
            if len(v) and v[-1] > H * .62: m[v[-1] + 10:v[-1] + 15, i + 13] = 255 * (.55 + .45 * (v[-1] > H * .8))
        b = Image.fromarray(m.astype('uint8')).filter(ImageFilter.GaussianBlur(1.8)).point(lambda v: round(min(255, v * 1.1) * .6)); im = Image.new('RGBA', b.size, (16, 22, 46, 0)); im.putalpha(b); im.alpha_composite(g, (12, 10)); X, Y = round(x + (w - L) / 2), round(y + h - H); s.paste_on(im, X - 12, Y - 10); s.det += [dict(kind='photo', area=[X, Y, L, H])]
    def comp(s, im, x, y): s.paste_on(im, x - 10, y - 10)       # materials.py component: comes with 10 free units around it
    def picture_frame(s, x, y, l, im, tone=None, fill_ratio=.7):
        """The game's portrait frame with an icon or photo at the optical centre, not touching the edge."""
        s.piece('5f5a0e99', x, y, l, l, tone); i = im.crop(im.getchannel('A').point(lambda v: 255 * (v > 40)).getbbox()); z = l * fill_ratio / max(i.size); i = i.resize((max(1, round(i.width * z)), max(1, round(i.height * z))), Image.LANCZOS)
        a = np.asarray(i.getchannel('A')).astype(float); cx = (a.sum(0) * (np.arange(i.width) + .5)).sum() / a.sum(); cy = (a.sum(1) * (np.arange(i.height) + .5)).sum() / a.sum(); m = lambda c, t: (c + t / 2) / 2      # halfway between the weight and the box
        X, Y = round(x + l / 2 - m(cx, i.width)), round(y + l / 2 - m(cy, i.height)); s.paste_on(i, X, Y); s.det[-1]['inside'] = [X, Y, i.width, i.height]
    def button_of(s, mat, x, y, w, h, label_text, tip, f=11, primary=False):
        """Game button in the tone that stands out on this material, seated in a cradle carved into it."""
        id = s.button(x - 10, y - 10, w + 20, h + 20, None, tip, piece=None, states_=mat.states(w, h, primary)); s.text(x + 6, y, w - 14, h, label_text, f, 'c', mat.button_ink(primary)); return id
    def round_button_of(s, mat, x, y, side, tip, icon, color=None): s.comp(mat.cradle(side, side, side / 2), x, y) if mat.kind not in ('ribbon', 'paper') else None; return s.button(x - 10, y - 10, side + 20, side + 20, None, tip, piece=None, states_=light_up(mat.round_button(side, icon, color)))
    def text(s, x, y, w, h, t, f=10, al='l', color=NAVY): s.J.append(_l.text(s._new_id(), _l.R(round(x), round(y), round(w), round(h)), _l.FONT[f], {'l': 1, 'r': 2, 'c': 4}[al], '0xff' + color, t)); return s.id
    def button(s, x, y, w, h, label_text, tip, f=11, enabled=True, tone=None, color=NAVY, piece='efcc8e0b', icon=None, states_=None):
        im = s.art(piece if enabled else '7e688206', w, h, tone) if piece else Image.new('RGBA', (round(w), round(h)))
        if icon: im.alpha_composite(icon, ((im.width - icon.width) // 2, (im.height - icon.height) // 2))
        n = f'{s.name}_{len(s.J)}'; d = os.path.join(s.folder, 'tex'); states(d, n, im)
        if states_: im = states_[0]; [e.save(os.path.join(d, n + q + '.png')) for q, e in zip(('', '_d', '_h', '_p'), states_)]
        for q in ('', '_d', '_h', '_p'): s.png[n + q] = os.path.join(d, n + q + '.png')
        s.J.append(_l.button(s._new_id(), _l.R(round(x), round(y), *im.size), n, tip=tip, enabled=enabled)); id = s.id
        if label_text: s.text(x + 6, y, w - (14 if piece in ('efcc8e0b', 'a4943adf') else 12), h, label_text, f, 'c', color)      # the wide button's face ends 3 before the texture edge
        return id
    def control(s, which, x, y, w=None, h=None, tip='', tone=None, text=''):
        """A whole game control (controls.py): checkbox, radio, slider, list, counter, field or (class, screen)."""
        import controls
        if which == 'field': s.piece('8abe699c', x, y, w or 220, 36, tone); x, y, w = x + 8, y + 6, (w or 220) - 16
        o = controls.clone(which, s._new_id(), x, y, w, h, tip, text); n = f'{s.name}_c{s.id - s.id0}'
        if tone:
            for k, im in controls.dress(o, tone, n).items(): s.png[k] = os.path.join(s.folder, 'tex', k + '.png'); im.save(s.png[k])
            for q in ('Text Colors', 'Colors'):
                p = ts3.prop(o, q)
                if p is not None: p[0].text = '0xfffff3d6' if tone == 'leather' else '0xff2f190b'
        s.J.append(ts3.ET.tostring(o, 'unicode')); return s.id
    def zone(s, x, y, w, h, tip): return s.button(x, y, w, h, None, tip, piece=None)
    def scrollbar(s, x, y, h, tone=None, pos=0, tam=.45):
        for id, a, b, w, z in (('8af6409d', x, y + 18, 20, h - 36), ('07670b7c', x + 1, y + 20 + (h - 40) * pos, 17, round((h - 40) * tam)), ('af9e7e2a', x - 2, y - 1, None, None), ('27873013', x - 2, y + h - 20, None, None)): s.piece(id, a, b, w, z, tone)
    def close_x(s, x, y, tone=None, tip='Close'): i = ts3.texture('0051e730'); i = reskin(i, tone) if tone else i; return s.button(x, y, 32, 32, None, tip, piece='3ed2a546', tone=tone, icon=i.resize((32, 32), Image.LANCZOS))
    def save(s):
        f = s.name + '_background'; s.png[f] = os.path.join(s.folder, 'tex', f + '.png'); s.im.save(s.png[f])
        json.dump(s.det, open(os.path.join(s.folder, 'assembly.json'), 'w'))
        x = _l.layout(_l.background(s.id0, _l.R(0, 0, s.w, s.h), None, [_l.background(s._new_id(), _l.R(0, 0, s.w, s.h), f)] + s.J, _l.VISIBLE)); N = [s.name + '_layout'] + sorted(s.png); p = os.path.join(s.folder, 'drawing.package')
        ts3.write_package(p, [(ts3.LAYO, 0, ts3.fnv64(N[0]), x.encode())] + [(ts3.PNG, 0, ts3.fnv64(k), open(s.png[k], 'rb').read()) for k in N[1:]], N)
        check.preview(check.open_package(p)).convert('RGB').save(os.path.join(s.folder, 'drawing.png')); return p

if __name__ == '__main__': import sys; sys.stdout.reconfigure(encoding='utf-8'); print(__doc__, f'\nAll functions and parameters: python tools/ts3.py help assembler')
