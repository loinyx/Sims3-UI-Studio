"""Screen factory: you describe WHAT the screen has, it builds it with the game's original frames, with fitting,
spacing, room for other languages, selected item and states already right.

  python tools/factory.py screen.json FOLDER    drawing.package, drawing.png, ids.json and Ids.cs (constants for the mod script)
  python tools/factory.py frames                a sheet with every frame and the usable area of each
  python tools/factory.py theme grocery         theme taken from the colors of a game building or object, with a sample

screen.json: {"name": "garden", "id": "0x7E570000", "theme": "game" | "place:NAME" | {"frame": "7a3423", "plate": "faf2d8", "action": "e6a03c"},
  "parts": [{"frame": "dialog", "x": 0, "y": 0, "w": 420, "h": 380, "blocks": [BLOCK, ...]}, ...]}   two parts = window and corner strip, for example
BLOCK ("name" becomes the id in the script; "weight" splits the leftover height; blocks that do not stretch measure themselves):
  {"kind": "title", "text": "Garden", "photo": "object:apple"}
  {"kind": "text", "text": "...", "align": "left|center|right", "font": 10}
  {"kind": "grid" | "list", "name": "plants", "items": [ITEM, ...], "columns": 3, "more": 40}      more = scrollbar; the number is the total of items, so the bar gets the right size
  {"kind": "card", "name": "chosen", "item": ITEM, "rows": [["Rarity", "Uncommon"], ...], "total": ["One harvest is worth", "§27 to §45"]}      details of the selected item, on a sheet
  {"kind": "poster", "name": "chosen", "item": ITEM}          a single item, large
  {"kind": "progress", "name": "harvest", "value": 0.6, "text": "3 of 5"}
  {"kind": "bands", "name": "schedule", "columns": ["Today", ...], "bands": [{"name": "Tomato", "from": 0, "to": 3, "photo": F}]}
  {"kind": "buttons", "buttons": [{"name": "sow", "text": "Plant", "tip": "...", "primary": true, "enabled": true}]}
  {"kind": "tabs", "tabs": ["Today", "All"], "active": 0, "blocks": [...]}
  {"kind": "space", "name": "details", "height": 90}          empty spot for a control the game fills (see adapt.py); without height, it stretches
  {"kind": "row", "weights": [2, 1], "blocks": [...]}   side by side;  {"kind": "column", "blocks": [...]}   one under the other
ITEM: {"photo": "object:MODEL[#state]" | "file.png", "name": "...", "sub": "2 days", "value": "§80", "text": "poster only",
  "rating": 3, "progress": 0.6, "selected": true, "missing": true}      missing = not obtained yet: the same photo as a silhouette, always with the name
  Model pose: "object:FishTuna@-90/6" (turn, tilt). Fish, tools and cars read better from the side.
WORK PANEL, instead of blocks, to change the parts of ONE object beside a game panel (sample: examples/workpanel):
  {"frame": "work panel", "name": "chair", "title": "Chair", "active": 1, "rows": 3, "page": [1, 2], "folded": false, "empty": "what to do when there is nothing",
   "tabs": [{"model": M, "tip": "Whole chair", "all": true}, {"model": "MODEL^.57/9", "tip": "Back"}, ...],      the tab icon comes from the model; "icon": "id" uses a game one
   "preview": {"models": [["MODEL^.57/9", x, y, z, turn], ...], "lit": 0 | "all", "text": "Back"},      blue drawing with the part being changed lit
   "items": [{"photo": "object:...", "name": "...", "selected": true}], "actions": [{"name": "remove", "icon": "trash" | "folder" | "id", "tip": "...", "enabled": false}]}
  MODEL^low/high or ^low/high/back/front = only what is between those heights (and depths), in metres: how to get the parts of an object that comes in one piece.
Did not fit? It stops and says what to do, instead of squeezing. For your own scenery and gesture, use Screen(...) in Python and draw with c.paint before c.save().
"""
import colorsys, json, os, sys
import numpy as np
from PIL import Image, ImageDraw
import ts3, check, layout as _l
from assembler import *
from materials import Material
from assembler import Scene

# name: (piece, natural width and height, can stretch?, usable areas or None = measure, X, check button, what for). X and check button = distance to the right and top (check: to the bottom), measured in game screens that use the piece
FRAMES = {
 'dialog': ('99f7748c', 420, 360, 1, None, 0, 0, 'a quick decision'), 'dialog with check': ('85dd0fa7', 477, 457, 1, None, 0, (68, 70, 56, 93, 56, 29), 'choose and confirm'),
 'window': ('5f93a2af', 503, 480, 1, None, 0, 0, 'tall window'), 'window with x': ('04c6a16b', 451, 560, 1, None, (51, 18), 0, 'look up, then close'), 'wide window': ('163462cf', 777, 616, 1, None, 0, (65, 65, 48), 'schedule, diagram'),
 'side': ('57b55d94', 409, 564, 1, None, (55, 35), 0, 'tweak and watch the world'), 'drawer': ('3111de84', 407, 177, 1, None, 0, 0, 'check without pausing'), 'block': ('231d61de', 300, 120, 1, None, 0, 0, 'corner strip'),
 'balloon': ('500bc980', 279, 180, 1, None, 0, 0, 'note tied to a spot'), 'golden': ('8c0ee51a', 459, 459, 1, None, 0, (67, 69, 56), 'fame and party'), 'tree': ('75059033', 644, 540, 1, None, 0, (73, 74, 56), 'relationships'),
 'paper': ('29a847fa', 300, 230, 1, None, 0, 0, 'note, poster, letter'), 'metal': ('0fa5948c', 870, 700, 0, [(70, 70, 730, 560)], 0, 0, 'technology'),
 'album': ('5ee09e8f', 1024, 763, 0, [(125, 330, 245, 240), (395, 70, 515, 500)], 0, 0, 'memories, collection'), 'passport': ('904a2fb6', 1085, 769, 0, [(152, 90, 350, 560), (562, 90, 340, 560)], 0, 0, 'personal record'),
 'book': ('ec00968a', 961, 628, 0, [(108, 52, 340, 510), (512, 52, 345, 510)], 0, 0, 'story, spell, adventure'), 'frame': ('5f57bee8', 649, 649, 0, [(122, 124, 384, 384)], 0, 0, 'something hung on the wall'),
}

def usable_area(im, margin_=6, lim=9):
    """Largest smooth, opaque rectangle of the frame: content fits there without touching a curve or corner."""
    k = 4; a = np.asarray(im.convert('RGBA')).astype(float); L = a[..., :3] @ [.299, .587, .114]; H, W = L.shape[0] // k, L.shape[1] // k
    L = L[:H * k, :W * k].reshape(H, k, W, k); A = a[:H * k, :W * k, 3].reshape(H, k, W, k).min((1, 3)); q = L.mean((1, 3)); g = np.zeros_like(q)
    g[1:] = np.abs(q[1:] - q[:-1]); g[:, 1:] = np.maximum(g[:, 1:], np.abs(q[:, 1:] - q[:, :-1])); ok = (A > 240) & (L.max((1, 3)) - L.min((1, 3)) < 2 * lim) & (g < lim); m = (0, 0, 0, 0, 0); height_of = np.zeros(W, int)
    for y in range(H):
        height_of = np.where(ok[y], height_of + 1, 0); P = []
        for x in range(W + 1):
            c = int(height_of[x]) if x < W else 0; i = x
            while P and P[-1][1] >= c: i, b = P.pop(); m = max(m, (b * (x - i), i, y - b + 1, x - i, b))
            P.append((i, c))
    return tuple(int(v) for v in (m[1] * k + margin_, m[2] * k + margin_, m[3] * k - 2 * margin_, m[4] * k - 2 * margin_))

# ---------- theme ----------
GAME = dict(frame=None, sheet=None, action=None, lettering=NAVY, soft='163996', number=NAVY, empty='a9c3e2', bar='3fd04a')
def _hls(c): return colorsys.rgb_to_hls(*(hx(c) / 255))
def _hex(h, l, s): return '%02x%02x%02x' % tuple(round(255 * v) for v in colorsys.hls_to_rgb(h, l, s))
def CHECK(l): i = ts3.texture('e89ab064'); i = i.crop(i.getbbox()); z = l * .46 / max(i.size); return i.resize((round(i.width * z), round(i.height * z)), Image.LANCZOS)
def theme_from(colors):
    """Full theme from three colors: frame (the heavy material), plate (the light background) and action (tabs and buttons). Keeps text readable."""
    (hm, lm, sm), (hp, lp, sp), (ha, la, sa) = (_hls(colors[k]) for k in ('frame', 'plate', 'action')); sm, sp, sa = min(sm, .75), min(sp, .85), min(sa, .9); sm = max(sm, .06)
    plate = [_hex(hp, l, sp) for l in (.80, .855, .90, .94, .975)]; r = [_hex(hm, l, sm) for l in (.06, .15, .27, .40)]
    return dict(frame=([0, .16, .34, .46, .56, .66, .76, .88, 1], r + plate), sheet=([0, .3, .55, .74, .86, 1], [_hex(hm, .14, sm), _hex(hp, .42, sp * .6), _hex(hp, .70, sp * .7)] + plate[2:]),
                action=([0, .25, .45, .62, .78, .92, 1], [_hex(ha, l, sa) for l in (.10, .24, .40, .56, .70, .82, .92)]), lettering=_hex(hm, .13, max(sm, .3)), soft=_hex(hm, .27, max(sm * .8, .25)), number=_hex(hm, .13, max(sm, .3)), empty=_hex(hp, .68, sp * .45), bar=_hex(ha, .45, sa))
def colors_of_place(name):
    """Frame, plate and action taken from the textures of a building or object."""
    import objects
    V = [np.asarray((t if isinstance(t, Image.Image) else objects.texture(t)).convert('RGBA').resize((48, 48), Image.BOX)).reshape(-1, 4) for t in {id(m['tex']) if isinstance(m['tex'], Image.Image) else m['tex']: m['tex'] for m in objects.meshes(name)}.values()]
    return colors_of_pixels(np.concatenate(V).astype(float))
def colors_of_pixels(v):
    """The same three colours from RGBA pixels, of a photo for instance: there, what is big weighs more."""
    v = v[v[:, 3] > 200][:, :3] / 255; H = np.array([colorsys.rgb_to_hls(*c) for c in v[:: max(1, len(v) // 6000)]]); h, l, s = H.T; alive_f = s * (1 - np.abs(2 * l - 1))
    def peak(w, avoid=None):
        w = w.copy()
        if avoid is not None: w[np.abs((h - avoid + .5) % 1 - .5) < .07] = 0
        if w.sum() < 1e-6: return None
        b = np.bincount((h * 24).astype(int) % 24, w, 24); b = b + .5 * (np.roll(b, 1) + np.roll(b, -1)); m = (h * 24).astype(int) % 24 == b.argmax(); m &= w > 0; return (float(np.average(h[m], weights=w[m])), float(np.average(l[m], weights=w[m])), float(np.average(s[m], weights=w[m]))) if m.any() else None
    m = peak(alive_f * (1 - l) ** 2) or (.08, .25, .3); a = peak(alive_f ** 2, m[0]) or ((m[0] + .06) % 1, .5, .7); p = peak((l > .6) * (l < .97) * (1 - s * .5)) or (a[0], .9, .4)
    return dict(frame=_hex(m[0], .30, max(m[2], .2)), plate=_hex(p[0], .92, min(p[2], .6)), action=_hex(a[0], .55, max(a[2], .55)))
def theme(t):
    if t in (None, 'game'): return dict(GAME)
    return theme_from(colors_of_place(t.split(':', 1)[1]) if isinstance(t, str) else t)

# ---------- measure ----------
SLACK = 1.3      # a translation grows up to 30%
def measure(s, f): return check._font(f).getlength(s)
def rows(s, f, w): return len(check.breaks(s, check._font(f), w / (SLACK if any(q.isalpha() for q in s) else 1.04)))
def fits(s, f, w, n): F_ = w / (SLACK if any(q.isalpha() for q in s) else 1.04); return rows(s, f, w) <= n and all(measure(p, f) <= F_ for p in s.split())
def height_of(f, n=1): return round(f * 1.6 * n + 3)
class DoesNotFit(SystemExit): pass
_F = {}
def photo(q, side, color=(16, 22, 46)):
    """(image with the shadow on the floor, mask of the object only)"""
    import hashlib, pickle; p = ts3.output('photos', 'cache', hashlib.md5(repr((3, q, side, color, os.path.getmtime(q) if os.path.exists(q) else 0)).encode()).hexdigest())      # drawing a model takes seconds: keep it
    if (q, side, color) not in _F and os.path.exists(p): _F[q, side, color] = pickle.load(open(p, 'rb'))
    if (q, side, color) not in _F:
        if q.startswith('object:'):
            import objects; n, _, z = q[7:].partition('@'); z = [float(v) for v in z.replace('/', ',').split(',')] if z else [-28, 24]
            try: im = objects.on_floor(n, max(160, min(512, side * 3)), color=color, turn=z[0], tilt=(z + [24])[1])
            except ValueError as e: raise SystemExit(f'{e}. Similar: {", ".join(objects.find(n.split("#")[0][:5])[:8]) or "none"}')
            if objects.re.split('[#:^]', n)[0] in objects.NO_COLOR: print(f'WARNING {n} comes out gray: pick another object')
        else: im = Image.open(q).convert('RGBA'); im = (im, im.getchannel('A'))
        _F[q, side, color] = im; pickle.dump(im, open(p, 'wb'))
    return _F[q, side, color]

class Screen(Scene):
    def __init__(s, name, folder, w, h, id=0x7E570000, theme_='game'): super().__init__(name, folder, w, h, id); s.t = theme(theme_); s.ids = {}; s.plate = True
    def mark_id(s, name, id): 
        if name in s.ids: raise SystemExit(f'name used twice on the screen: {name}')
        s.ids[name] = '0x%08X' % id; return id
    def image(s, name, im, x, y, visible=True, photo=False):
        """Window with its own image, which the script can swap or hide."""
        import re; n = f'{s.name}_{re.sub(chr(92) + "W", "_", name)}_{len(s.J)}' + ('_photo' if photo else ''); p = os.path.join(s.folder, 'tex', n + '.png'); im.save(p); s.png[n] = p; s.J.append(_l.background(s._new_id(), _l.R(round(x), round(y), *im.size), n, flags='0x00000013' if visible else '0x00000012')); return s.mark_id(name, s.id)
    def write_text(s, name, x, y, w, h, t, f, al='l', color=None): i = s.text(x, y, w, h, t, f, al, color or s.t['lettering']); return s.mark_id(name, i) if name else i
    def window(s, name, x, y, w=None, h=None, tip='Close'):
        """A frame from FRAMES in place, with the X in its cutout. Returns the smooth area (x, y, w, h) where content fits."""
        id, w0, h0, stretch, A, x_, *_ = FRAMES[name]; w, h = (w or w0, h or h0) if stretch else (w0, h0); s.piece(id, x, y, w, h); x_ and s.close_x(x + w - x_[0], y + x_[1], s.t['action'], tip); a = usable_area(s.art(id, w, h)); return (x + a[0], y + a[1], a[2], a[3])
    def object_(s, name, q, x, y, w, h, pe=True, missing=False):
        """Photo with contact shadow, in one window. All weigh the same to the eye: thin ones grow, full ones shrink.
        pe=True rests on the bottom of the area (grid); False centers on the height (list row)."""
        color = tuple(int(v * .5) for v in hx(s.t['lettering'])); g, plain = photo(q, round(max(w, h)), color); so = plain.point(lambda v: 255 * (v > 40)); b = so.getbbox(); bw, bh = b[2] - b[0], b[3] - b[1]; filled = (np.asarray(so) > 0).sum() / (bw * bh)
        gb = g.getchannel('A').point(lambda v: 255 * (v > 24)).getbbox(); falls = max(0, gb[3] - b[3]) if pe else 0; pe_ = max(4, h * .07); z = min((h - 6) / (bh + falls), (w - 4) / bw, (h - 4 - (pe_ if pe else 0)) / bh, .76 * (w * h) ** .5 / (bw * bh * filled) ** .5); pe_ = max(pe_, falls * z + 2); m = 8 + round(max(w, h) * .12); L = (round(w) + 2 * m, round(h) + 2 * m)      # m = room for the shadow to end inside the image
        im = g.resize((round(g.width * z), round(g.height * z)), Image.LANCZOS); t = Image.new('RGBA', L); cy = L[1] - m - pe_ - bh * z / 2 if pe else L[1] / 2; t.paste(im, (round(L[0] / 2 - (b[0] + b[2]) / 2 * z), round(cy - (b[1] + b[3]) / 2 * z)))
        if missing:      # solid silhouette, no shadow: detail goes, the invitation stays
            a = Image.new('L', L); z_ = plain.resize(im.size, Image.LANCZOS); a.paste(z_, (round(L[0] / 2 - (b[0] + b[2]) / 2 * z), round(cy - (b[1] + b[3]) / 2 * z))); t = Image.new('RGBA', L, tuple(int(v) for v in hx(s.t['soft']) * .45 + hx(s.t['empty']) * .55) + (255,)); t.putalpha(a)
        s.image(name, t, round(x) - m, round(y) - m, photo=q.startswith('object:')); s.det += [dict(kind='silhouette' if missing else 'photo', name=name, area=[round(x), round(y), round(w), round(h)])]
    def stars(s, name, n, x, y, l=11):
        g = Image.new('RGBA', (5 * (l + 2), l)); e = ts3.texture('bea4e53f')
        for k in range(5): g.alpha_composite(silhouette(e, tuple(int(v) for v in hx(s.t['soft'] if k < n else s.t['empty'])), l * 4, l * 4, l * 4).resize((l, l), Image.BOX), (k * (l + 2), 0))
        s.image(name, g, x, y)
    def bar(s, name, v, x, y, w, h=11):
        def f(t):
            d = t.box(0, 0, w, h, h / 2); t.paint(hx(s.t['lettering']), .55 * t.cover(d)); t.paint(hx(s.t['empty']), t.cover(d - 1))
            if v > 0: d = t.box(0, 0, max(h, w * v), h, h / 2); c = s.t['bar']; H_, L_, S_ = _hls(c); t.paint(ramp(t.Y / h, [0, .25, .6, 1], [_hex(H_, min(.92, L_ + .25), S_), _hex(H_, min(.85, L_ + .12), S_), c, _hex(H_, L_ * .72, S_)]), t.cover(d - 1.2))
        t = Shape(round(w), h); f(t); s.image(name, t.image(), x, y)

    # ---------- blocks: natural(b, w) = fixed height, or None if it stretches; put(b, x, y, w, h) ----------
    def natural(s, b, w):
        k = b['kind']
        if k == 'title': return 56 if b.get('photo') else 34
        if k == 'text': f = b.get('font', 10); return height_of(f, rows(b['text'], f, w))
        if k == 'progress': return 11 + (height_of(10) + 3 if b.get('text') else 0)
        if k == 'buttons': return 40
        if k == 'space': return b.get('height')
        if k in ('row', 'column'):
            N = [s.natural(q, w) for q in b['blocks']]
            return None if None in N else max(N) if k == 'row' else sum(N) + 10 * (len(N) - 1)
    def column(s, B, x, y, w, h):
        N = [s.natural(b, w) for b in B]; free = h - sum(n or 0 for n in N) - 10 * (len(B) - 1); P = sum(b.get('weight', 1) for b, n in zip(B, N) if n is None)
        if free < (60 if P else 0): raise DoesNotFit(f'this part is {60 - free:.0f} short in height: raise "h", remove a block or split into tabs')
        for b, n in zip(B, N): n = n if n is not None else free * b.get('weight', 1) / P; s.put(b, x, y, w, n); y += n + 10
    def put(s, b, x, y, w, h):
        x, y, w, h = round(x), round(y), round(w), round(h); getattr(s, 'b_' + b['kind'])(b, x, y, w, h)
    def b_column(s, b, x, y, w, h): s.column(b['blocks'], x, y, w, h)
    def b_row(s, b, x, y, w, h):
        P = b.get('weights', [1] * len(b['blocks'])); u = (w - 14 * (len(P) - 1)) / sum(P)
        for q, p in zip(b['blocks'], P): n = s.natural(q, u * p); d = 31 if not n and q['kind'] in ('card', 'grid', 'list', 'poster') and any(v['kind'] == 'tabs' for v in b['blocks']) else 0; s.put({**q, 'relief': True} if d and q['kind'] == 'card' else q, x, y + d + ((h - n) / 2 if n and h > n else 0), u * p, n or h - d); x += u * p + 14      # d = tab height
    def b_title(s, b, x, y, w, h):
        if b.get('photo'): s.piece('5f5a0e99', x, y + 1, 54, 54, s.t['sheet']); s.object_(b.get('name', 'title') + '.photo', b['photo'], x + 7, y + 8, 40, 40, False); s.det[-2]['inside'] = s.det[-1]['area']; x += 64; w -= 64
        f = next((f for f in (15, 13, 12) if fits(b['text'], f, w, 1)), None)
        if not f: raise DoesNotFit(f'title too long: "{b["text"]}"')
        if b.get('sub'): s.write_text(b.get('name', 'title'), x, y + 6, w, height_of(f), b['text'], f); s.write_text(b.get('name', 'title') + '.sub', x, y + 6 + height_of(f), w, height_of(10), b['sub'], 10, color=s.t['soft'])
        else: s.write_text(b.get('name', 'title'), x, y, w, h, b['text'], f)
    def b_text(s, b, x, y, w, h): s.write_text(b.get('name'), x, y, w, h, b['text'], b.get('font', 10), dict(left='l', center='c', right='r')[b.get('align', 'left')], s.t['soft' if b.get('soft') else 'lettering'])
    def b_space(s, b, x, y, w, h): s.mark_id(b['name'], 0); s.ids[b['name']] = [x, y, w, h]
    def b_progress(s, b, x, y, w, h):
        s.bar(b['name'], b['value'], x, y, w); b.get('text') and s.write_text(b['name'] + '.text', x, y + 14, w, height_of(10), b['text'], 10, color=s.t['soft'])
    def b_buttons(s, b, x, y, w, h):
        B = b['buttons']; L = [max(84, measure(q['text'], 12 if q.get('primary') else 10) * SLACK + 34) for q in B]
        if sum(L) + 10 * (len(L) - 1) > w: raise DoesNotFit('the buttons do not fit side by side: shorter words, or fewer buttons')
        if len(B) == 1 and B[0].get('primary'): L[0] = max(L[0], min(w, 200)); x += (w - L[0]) / 2; gap = 0
        else: gap = (w - sum(L)) / max(1, len(B) - 1)
        for q, l in zip(B, L):
            p = q.get('primary'); a = 38 if p else 29; x, l, Y = round(x), round(l), round(y + (h - a) / 2); tone = s.t['action']
            if tone:      # outside the blue: cradle in the material, secondary in the same light, almost no color
                s.comp(Material('paper').cradle(l, a), x, Y)
                if not p and len(B) > 1: tone = (tone[0], ['%02x%02x%02x' % tuple(int(v) for v in hx(k) * .4 + (hx(k) @ [.299, .587, .114]) * .54) for k in tone[1]])
            s.mark_id(q['name'], s.button(x, Y, l, a, q['text'], q.get('tip', q['text']), 12 if p else 10, q.get('enabled', True), tone, s.t['lettering'])); x += l + gap
    def b_tabs(s, b, x, y, w, h):
        A = b['tabs']; a = b.get('active', 0); l = round(min(150, max(max(measure(n, 10) * SLACK for n in A) + 24, 88)))
        if l * len(A) + 10 > w: raise DoesNotFit('too many tabs for the width: merge categories or raise "w"')
        for i in range(len(A)): i != a and s.piece('d88f30e4', x + 10 + i * (l + 1), y, l, 43, s.t['action'])
        s.piece('1d22a854', x, y + 31, w, h - 31, s.t['sheet']); s.piece('60920c1f', x + 10 + a * (l + 1), y, l, 43, s.t['sheet'])
        for i, n in enumerate(A): s.write_text(None, x + 16 + i * (l + 1), y + 2, l - 12, 28, n, 10, 'c', s.t['lettering' if i == a else 'soft'] if not s.t['action'] else s.t['lettering']); s.mark_id(f'{b.get("name", "tab")}.{i}', s.zone(x + 10 + i * (l + 1), y, l, 32, n))
        s.column(b['blocks'], x + 14, y + 45, w - 28, h - 59)
    def _mark(s, name, x, y, w, h, on): s.image(name, s.art('1d22a854', round(w), round(h), s.t['sheet']), x, y, bool(on))
    def _area(s, b, x, y, w, h):
        if s.plate: s.piece('766f8cac', x, y, w, h, s.t['sheet'] and LIGHT_TONES(s.t))
        return (w - 24) if b.get('more') else w
    def b_grid(s, b, x, y, w, h):
        I = b['items']; W = s._area(b, x, y, w, h); n = len(I); op = []
        for c in ([b['columns']] if b.get('columns') else range(1, 9)):
            r = -(-n // c); cw, ch = (W - 8) // c, (h - 8) // r; tw = cw - 24
            f = next((f for f in (11, 10, 9) if all(fits(i.get('name', ''), f, tw, 2) for i in I)), None)
            if not f: continue
            nl = max(rows(i.get('name', ''), f, tw) for i in I); tx = height_of(f, nl) + (height_of(10) if any(i.get('value') or i.get('sub') for i in I) else 0) + (14 if any('rating' in i for i in I) else 0); fh = ch - tx - 18
            if fh < 34 or any(measure(i.get('sub', ''), 9) * SLACK + measure(i.get('value', ''), 11) + 8 > tw for i in I): continue
            op.append((abs(np.log((cw / ch))) + (r * c - n) * .06, c, r, cw, ch, f, nl, fh))
        if not op:
            C = []
            for c in ([b['columns']] if b.get('columns') else range(1, 9)):
                f = next((f for f in (11, 10, 9) if all(fits(i.get('name', ''), f, (W - 8) // c - 24, 2) for i in I)), None)
                if f: C.append((-(-n // c) * (height_of(f, max(rows(i.get('name', ''), f, (W - 8) // c - 24) for i in I)) + (height_of(10) if any(i.get('value') or i.get('sub') for i in I) else 0) + (14 if any('rating' in i for i in I) else 0) + 53) + 8, c))
            C = [q for q in C if q[0] > h]; raise DoesNotFit(f'{n} items do not fit readably in {w}x{h}: ' + (f'with {min(C)[1]} columns the grid needs {min(C)[0]} of height ({min(C)[0] - h} short); raise "h" of the part or show fewer items' if C else 'names or values do not fit this width: fewer columns, a wider part or a "list"'))
        _, c, r, cw, ch, f, nl, fh = min(op); fh = min(fh, cw * .85); under = (ch - 18 - fh - height_of(f, nl) - (height_of(10) if any(i.get('value') or i.get('sub') for i in I) else 0) - (14 if any('rating' in i for i in I) else 0)) / 2; dx = (W - c * cw) // 2; dy = (h - r * ch) // 2; N = b['name']
        for k, i in enumerate(I):
            X, Y = x + dx + k % c * cw, y + dy + k // c * ch; q = f'{N}.{k}'; s._mark(q + '.mark', X + 2, Y + 2, cw - 4, ch - 4, i.get('selected')); na = max(rows(v.get('name', ''), f, cw - 24) for v in I[k // c * c:k // c * c + c]); T = Y + 7 + under + (height_of(f, nl) - height_of(f, na)) / 2      # na = name lines in this row: a row of short names leaves no hole
            if i.get('photo'): s.object_(q + '.photo', i['photo'], X + 6, T, cw - 12, fh - 5, missing=i.get('missing'))
            T += fh
            if 'rating' in i: s.stars(q + '.rating', i['rating'], X + (cw - 63) / 2, T + 1); T += 14
            ni = rows(i.get('name', ''), f, cw - 24); ve = len(check.breaks(i.get('name', ''), check._font(f), cw - 24)); s.write_text(q + '.name', X + 12, T + height_of(f, na) - height_of(f, ni) + (height_of(f, ni) - height_of(f, ve)) / 2, cw - 24, height_of(f, ni), i.get('name', ''), f, 'c'); T += height_of(f, na)
            if i.get('sub') and i.get('value'): m = round(measure(i['sub'], 9) * SLACK + 4); s.write_text(q + '.sub', X + 12, T, m, height_of(10), i['sub'], 9, color=s.t['soft']); s.write_text(q + '.value', X + 12 + m, T, cw - 24 - m, height_of(10), i['value'], 11, 'r', s.t['number'])
            elif i.get('sub') or i.get('value'): s.write_text(q + ('.sub' if i.get('sub') else '.value'), X + 12, T, cw - 24, height_of(10), i.get('sub') or i['value'], 11 if i.get('value') else 9, 'c', s.t['number'])
            s.mark_id(q, s.zone(X + 2, Y + 2, cw - 4, ch - 4, i.get('tip', i.get('name', ''))))
        if b.get('more'): s.scrollbar(x + W + 2, y + 2, h - 4, s.t['action'], tam=.45 if b['more'] is True else max(.12, min(1, n / b['more'])))
    def b_list(s, b, x, y, w, h):
        I = b['items']; W = s._area(b, x, y, w, h); n = len(I); rh = min(76, (h - 8) // n); vw = max([measure(i.get('value', ''), 12) * 1.05 for i in I]) + 6; fw = min(rh - 6, 58) if any(i.get('photo') for i in I) else 0; tw = W - fw - vw - 34
        two = any(i.get('sub') or 'rating' in i or 'progress' in i for i in I); f = next((f for f in (12, 11, 10) if rh >= height_of(f) + (28 if two else 8) and all(fits(i.get('name', ''), f, tw, 1) for i in I)), None)
        if not f: raise DoesNotFit(f'{n} rows do not fit readably in {w}x{h}: show fewer with "more": true, or shorten the names')
        dy = (h - n * rh) / 2; N = b['name']
        for k, i in enumerate(I):
            Y = y + dy + k * rh; q = f'{N}.{k}'; X = x + 8; s._mark(q + '.mark', x + 3, Y + 1, W - 6, rh - 2, i.get('selected'))
            if i.get('photo'): s.object_(q + '.photo', i['photo'], X, Y + (rh - fw) / 2, fw, fw, False, i.get('missing'))
            X += fw + 8 if fw else 4; a = height_of(f) + (17 if two else 0); T = Y + (rh - a) / 2; s.write_text(q + '.name', X, T, tw, height_of(f), i.get('name', ''), f); T += height_of(f)
            if 'progress' in i: s.bar(q + '.progress', i['progress'], X, T + 3, round(tw * (.5 if i.get('sub') else .95))); sx = X + tw * .5 + 8
            elif 'rating' in i: s.stars(q + '.rating', i['rating'], X, T + 3); sx = X + 73
            else: sx = X
            if i.get('sub'):
                if not fits(i['sub'], 9, X + tw - sx, 1): raise DoesNotFit(f'"{i["sub"]}" does not fit the row: shorten it')
                s.write_text(q + '.sub', sx, T, X + tw - sx, 17, i['sub'], 9, color=s.t['soft'])
            if i.get('value'): s.write_text(q + '.value', x + W - vw - 12, Y, vw, rh, i['value'], 12, 'r', s.t['number'])
            s.mark_id(q, s.zone(x + 3, Y + 1, W - 6, rh - 2, i.get('tip', i.get('name', ''))))
        if b.get('more'): s.scrollbar(x + W + 2, y + 2, h - 4, s.t['action'], tam=.45 if b['more'] is True else max(.12, min(1, n / b['more'])))
    def b_poster(s, b, x, y, w, h):
        i, q = b['item'], b['name']; lying_o = w > h * 1.5; tw = w * .56 - 10 if lying_o else w; f = next((f for f in (18, 15, 13, 12) if fits(i['name'], f, tw, 2)), 12); L = [('name', i['name'], f, 'lettering')] + [(k, i[k], g, c) for k, g, c in (('text', 11, 'soft'), ('sub', 11, 'soft'), ('value', 18, 'number')) if i.get(k)]
        A = [height_of(g, rows(t, g, tw)) for _, t, g, _ in L]; tot = sum(A) + 6 * (len(A) - 1) + (24 if 'rating' in i else 0); fh = h if lying_o else h - tot - 8
        if fh < 60 or tot > h: raise DoesNotFit(f'the poster for "{i["name"]}" needs more height (or less text)')
        fh = min(fh, 260); Y = y + (h - (max(tot, 0) if lying_o else tot + 8 + fh)) / 2; X = x; al = 'c'
        if lying_o: s.object_(q + '.photo', i['photo'], x, y + (h - min(h, w * .42)) / 2, w * .42, min(h, w * .42)); X = x + w * .44; al = 'l'
        else: s.object_(q + '.photo', i['photo'], x + (w - min(w, fh * 1.3)) / 2, Y, min(w, fh * 1.3), fh); Y += fh + 8
        for (k, t, g, c), a in zip(L, A):
            s.write_text(f'{q}.{k}', X, Y, tw, a, t, g, al, s.t[c]); Y += a + 6
            if k == 'name' and 'rating' in i: s.stars(q + '.rating', i['rating'], X + (0 if lying_o else (tw - 80) / 2), Y, 14); Y += 24
    def b_card(s, b, x, y, w, h):
        """Sheet with one item: photo, name, label and value rows, and the number that matters at the bottom."""
        i, q, L, tt = b['item'], b['name'], b.get('rows', []), b.get('total'); s.piece('1d22a854', x, y, w, h, s.t['sheet']) if b.get('relief') else s.piece('766f8cac', x, y, w, h, s.t['sheet'] and LIGHT_TONES(s.t)); X, W = x + 14, w - 28
        f = next((f for f in (15, 13, 12, 11) if fits(i['name'], f, W, 2)), None); fv = next((v for v in (15, 13, 12, 11) if tt and fits(tt[1], v, W, 1)), 11)
        bad = next((r for r in L if (measure(r[0], 10) + measure(r[1], 11)) * SLACK + 10 > W), None)
        if not f or bad: raise DoesNotFit(f'the card is {w} wide and "{" ".join(bad) if bad else i["name"]}" does not fit with room to spare' + (f' (needs {(measure(bad[0], 10) + measure(bad[1], 11)) * SLACK + 39:.0f})' if bad else '') + ': widen the part (or "weights") or shorten it')
        hn = height_of(f, rows(i['name'], f, W)); hs = height_of(10) if i.get('sub') else 0; ht = height_of(10) + height_of(fv) + 14 if tt else 0; rl = 30; fh = min(h - 28 - hn - hs - rl * len(L) - ht - 14, W * .85); bx = photo(i['photo'], 200, tuple(int(v * .5) for v in hx(s.t['lettering'])))[1].point(lambda v: 255 * (v > 40)).getbbox(); fh = max(min(fh, 60), min(fh, W * (bx[3] - bx[1]) / (bx[2] - bx[0]) * 1.15 + 16))      # a lying object leaves no hole above
        if fh < 60: raise DoesNotFit(f'the card is {60 - fh:.0f} short in height: raise "h" or remove a row')
        leftover = h - 28 - fh - 14 - hn - hs - rl * len(L) - ht; Y = y + 14 + leftover / 3; lf = min(W, fh * 1.3); s.object_(q + '.photo', i['photo'], X + (W - lf) / 2, Y, lf, fh, missing=i.get('missing')); Y += fh + 14
        s.write_text(q + '.name', X, Y, W, hn, i['name'], f, 'c'); Y += hn
        if hs: s.write_text(q + '.sub', X, Y, W, hs, i['sub'], 10, 'c', s.t['soft']); Y += hs
        Y += leftover / 3
        for k, (r, v) in enumerate(L):
            m = round(W * measure(r, 10) / (measure(r, 10) + measure(v, 11))); s.write_text(f'{q}.label.{k}', X, Y, m, rl, r, 10, color=s.t['soft']); s.write_text(f'{q}.value.{k}', X + m, Y, W - m, rl, v, 11, 'r'); Y += rl
            s.piece('ce94bff5', X, Y - 1, W, 1, s.t['sheet'])
        if tt: Y = y + h - 14 - height_of(10) - height_of(fv); s.write_text(q + '.total.label', X, Y, W, height_of(10), tt[0], 10, 'c', s.t['soft']); s.write_text(q + '.total', X, Y + height_of(10), W, height_of(fv), tt[1], fv, 'c', s.t['number'])
    def b_bands(s, b, x, y, w, h):
        C, F_ = b['columns'], b['bands']; s._area(b, x, y + 24, w, h - 24); cw = w / len(C); rh = min(64, (h - 32) / max(1, len(F_)))
        if rh < 34 or not all(fits(c, 10, cw - 6, 1) for c in C): raise DoesNotFit('too many bands or narrow columns: fewer days, or a larger part')
        for k, c in enumerate(C): s.write_text(f'{b["name"]}.column.{k}', x + k * cw + 3, y, cw - 6, 22, c, 10, 'c', s.t['soft']); k and s.piece('ce94bff5', x + k * cw, y + 26, 1, h - 28, s.t['sheet'])
        for k, f in enumerate(F_):
            X, Y, W, q = x + f['from'] * cw + 4, y + 28 + k * rh, (f['to'] - f['from']) * cw - 8, f'{b["name"]}.{k}'; fh = rh - 6; s._mark(q + '.mark', X, Y, W, fh, True); p = min(fh - 6, 44) if f.get('photo') and W > 90 else 0
            if p: s.object_(q + '.photo', f['photo'], X + 4, Y + (fh - p) / 2, p, p, False)
            n = 2 if fh >= height_of(10, 2) else 1
            if not fits(f['name'], 10, W - p - 14, n): raise DoesNotFit(f'"{f["name"]}" does not fit the band: shorten the name or widen the part')
            s.write_text(q + '.name', X + p + 8, Y, W - p - 14, fh, f['name'], 10); s.mark_id(q, s.zone(X, Y, W, fh, f.get('tip', f['name'])))

    def work_panel(s, p):
        """The panel that opens under or beside one of the game's to change the parts of something, with the result live in the world.
        Every measure comes from the modular furniture panel: one outline, tabs outside it held by a long S, drawing, frames, footer."""
        if s.t['frame']: raise SystemExit('a work panel sits next to a game panel: use theme "game"')
        import icons; X0, Y0 = p.get('x', 0), p.get('y', 0); W, H, r, top = panel_size(p); T = p['tabs']; I = p.get('items', []); N = p.get('name', 'panel'); v = p.get('preview'); folded = p.get('folded'); BY = H - 53; bottom = top + r * 96 + 6
        if not 2 <= len(T) <= 7: raise DoesNotFit('a work panel takes 2 to 7 tabs: with more, scroll the tabs in the script and keep one neighbour in sight')
        if len(I) > 3 * r: raise DoesNotFit(f'{len(I)} items for {3 * r} frames: raise "rows" or send one page, with "page": [1, 2]')
        if folded and not v: raise SystemExit('"folded" hides the preview: describe it anyway, the arrow needs to know what comes back')
        M = {(m if isinstance(m, str) else m[0]).split('^')[0].split('#')[0] for m in (v or {}).get('models', [])}
        if len(M) > 1: print(f'WARNING the drawing shows {len(M)} models ({", ".join(sorted(M))}). A work panel changes ONE object: go on only if they are parts of the same one')
        ty = [78 + 47 * i + 12 * (i > 0 and bool(T[0].get('all'))) for i in range(len(T))]      # the whole object stands a little apart from its parts
        if ty[-1] + 50 + 47 > BY: raise DoesNotFit(f'{len(T)} tabs do not fit beside this height: "rows" must grow')
        def outline(t):
            f = t.side_curve(t.box(11, 18, 346, BY, 11, arc_top=-8.3, arc_bottom=8.3), 346, 380, ty[0], ty[-1] + 46); t.frame(f, 11, 346); t.plate(t.box(22, 25.5, 335, BY - 6.5, 9, arc_top=-8.3, arc_bottom=8.3), 22, 335)
            if v and not folded: t.well(t.box(26, 60, 330, 60 + 171, 8), 60, 60 + 171)
            t.well(t.box(26, top, 330, bottom, 8), top, bottom)
        t = Shape(W, H); outline(t); s.paste_on(t.image(), X0, Y0)
        def arrow(turn, side, tone='selected'): q = icons.draw(lambda d: d.polygon([(200, 50), (345, 345), (200, 268), (55, 345)], fill=255)).rotate(turn); return icons.icon(q, side + 14, side + 14, side, tone)
        def put(name, im, x, y, tip, enabled=True):      # plain picture as a button, with its states
            n = f'{s.name}_{len(s.J)}'; d = os.path.join(s.folder, 'tex'); states(d, n, im); s.png.update({n + q: os.path.join(d, n + q + '.png') for q in ('', '_d', '_h', '_p')}); s.J.append(_l.button(s._new_id(), _l.R(round(X0 + x), round(Y0 + y), *im.size), n, tip=tip, enabled=enabled)); s.mark_id(name, s.id)
        title = p['title'] + (': ' + T[p.get('active', 0)]['tip'] if folded and not T[p.get('active', 0)].get('all') else '')
        if not fits(title, 12, 240, 1): raise DoesNotFit(f'title too long: "{title}"')
        s.write_text(N + '.title', X0 + 50, Y0 + 32, 257, 24, title, 12, 'c')
        if v: put(N + '.fold', arrow(180 if folded else 0, 14), 302, 31, 'Show the drawing' if folded else 'Hide the drawing')
        for i, q in enumerate(T):
            a = i == p.get('active', 0); e = ts3.texture('74767973' if a else '416d061a').transpose(Image.FLIP_LEFT_RIGHT).copy(); e.paste((0, 0, 0, 0), (0, 0, 8, e.height)); put(f'{N}.tab.{i}', e, 330, ty[i], q['tip'])
            m = ts3.texture(q['icon']) if q.get('icon') else tab_mask(tuple(q['models']) if q.get('models') else (q['model'],), not q.get('all')); s.image(f'{N}.tab.{i}.icon', icons.icon(m, 34, 34, 27, 'selected' if a else 'light'), X0 + 338, Y0 + ty[i] + 8)
        if v and not folded:
            import objects; d, _ = objects.drawing(v['models'], 320, v.get('lit'), v.get('turn', -28), v.get('tilt', 20)); b = d.getbbox(); d = d.crop(b); k = min(158 / d.height, 170 / d.width); k = max(k, min(136 / d.height, 284 / d.width)); k = min(1, k); d = d.resize((round(d.width * k), round(d.height * k)), Image.LANCZOS)
            s.image(N + '.preview', d, X0 + (178 - d.width / 2 if d.width > 170 else 318 - d.width), Y0 + (226 - d.height if d.width > 170 else 66 + (159 - d.height) / 2)); s.write_text(N + '.part', X0 + 36, Y0 + 66, 120, 20, v['text'], 10)
        fr = {}
        for on in (False, True): q = Shape(104, 104); q.picture_frame(8, 8, 88, on); fr[on] = q.image()
        for i, q in enumerate(I):
            x, y = 30 + 96 * (i % 3), top + 2 + 96 * (i // 3); put(f'{N}.item.{i}', fr[bool(q.get('selected'))], x, y, q['name']); s.object_(f'{N}.item.{i}.photo', q['photo'], X0 + x + 13, Y0 + y + 13, 78, 78, pe=False)
        if not I: s.write_text(N + '.empty', X0 + 50, Y0 + top + 20, 256, bottom - top - 40, p.get('empty', 'Nothing here yet'), 10, 'c', s.t['soft'])
        x = 34
        for q in p.get('actions', []): e = icons.icon(ts3.texture(ICON.get(q['icon'], q['icon'])), 30, 30, 20, 'selected'); put(f'{N}.{q["name"]}', e if q.get('enabled', True) else disabled(e), x, bottom + 5, q['tip'], q.get('enabled', True)); x += 36
        if p.get('page') and p['page'][1] > 1:
            n, m = p['page']; put(N + '.previous', arrow(90, 12) if n > 1 else disabled(arrow(90, 12)), 232, bottom + 7, 'Previous', n > 1); s.write_text(N + '.page', X0 + 258, Y0 + bottom + 9, 42, 22, f'{n}/{m}', 10, 'c'); put(N + '.next', arrow(-90, 12) if n < m else disabled(arrow(-90, 12)), 300, bottom + 7, 'Next', n < m)

    def part(s, p, scenery=None):
        if p.get('frame') == 'work panel': return s.work_panel(p)
        id, w0, h0, stretch, A, x_, check_button, _ = FRAMES[p.get('frame', 'dialog')]
        if p.get('frame') == 'golden' and s.t['frame']: raise SystemExit('the golden frame has its own color: use theme "game" on it, or pick "dialog with check" to change the color')
        w, h, x, y = p.get('w', w0), p.get('h', h0), p.get('x', 0), p.get('y', 0)
        if not stretch: k = min(w / w0, h / h0); w, h = round(w0 * k), round(h0 * k); im = ts3.texture(id).resize((w, h), Image.LANCZOS)
        else: q = ts3.texture(id); im = (ts3.shrink if w < q.width or h < q.height else ts3.stretch)(q, w, h)
        A = [usable_area(im)] if A is None else [tuple(round(v * k) for v in a) for a in A]
        if p.get('theme', True) and s.t['frame'] and stretch and p.get('frame') != 'paper': im = reskin(im, s.t['frame'])
        if p.get('frame') == 'frame': q = A[0]; s.paint(x + q[0] - 14, y + q[1] - 14, q[2] + 42, q[3] + 42, lambda t: t.paint(ramp(t.Y, [y + q[1], y + q[1] + 40], ['cfd8e2', 'eef4fa'] if not s.t['sheet'] else s.t['sheet'][1][-3:-1]), 1.))
        s.paste_on(im, x, y); scenery and scenery(s); B = p['blocks']; s.plate = stretch and p.get('frame') not in ('paper', 'balloon')   # paper is already the light background
        if not stretch and p.get('frame') != 'frame' and s.t['sheet']: s.t['soft'] = s.t['lettering']; s.t['empty'] = _hex(_hls(s.t['empty'])[0], .52, _hls(s.t['empty'])[2])   # stained paper needs dark ink
        if len(A) > 1 and not isinstance(B[0], list): raise SystemExit(f'the frame "{p["frame"]}" has {len(A)} pages: "blocks" is one list per page, [[...], [...]]')
        for a, b in zip(A, B if isinstance(B[0], list) else [B]): s.column(b, x + a[0], y + a[1], a[2], a[3])
        if check_button: n = p.get('check', 'Done'); s.mark_id(p.get('name', 'part') + '.check', s.button(x + w - check_button[0], y + h - check_button[1], check_button[2], check_button[2], None, n, piece='7a91827e', tone=s.t['action'], icon=CHECK(check_button[2])))
        if check_button and len(check_button) > 3: i = ts3.texture('a11c98cf'); i = reskin(i, ([0, .5, 1], ['b9a27c', 'efe2c6', 'fffaf0'])) if s.t['action'] else i; s.mark_id(p.get('name', 'part') + '.close', s.button(x + w - check_button[3], y + h - check_button[4], check_button[5], check_button[5], None, p.get('close', 'Cancel'), piece='ea7394e8', tone=s.t['action'], icon=i))      # the smaller orb is never empty
        if x_: s.mark_id(p.get('name', 'part') + '.close', s.close_x(x + w - x_[0], y + x_[1], s.t['action']))
    def save(s):
        json.dump(s.ids, open(os.path.join(s.folder, 'ids.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False); import re
        open(os.path.join(s.folder, 'Ids.cs'), 'w', encoding='utf-8').write('// Generated by the factory. Names come from the screen description.\npublic static class Ids_' + re.sub(r'\W', '_', s.name) + '\n{\n' + ''.join(f'    public const uint k_{re.sub(chr(92) + "W", "_", n)} = {i};\n' for n, i in s.ids.items() if isinstance(i, str)) + '}\n'); return super().save()

ICON = {'trash': '61451b37', 'folder': '0de16a4e'}
def disabled(im): a = np.asarray(im).astype(float); return Image.fromarray(np.dstack([np.broadcast_to(hx('5f7199'), a[..., :3].shape), a[..., 3] * .75]).astype(np.uint8), 'RGBA')
def panel_size(p):
    """(width, height, rows of frames, top of the frames) of a work panel. Folding the drawing gives one more row and a shorter panel."""
    v, folded = p.get('preview'), p.get('folded'); r = p.get('rows', 3) + bool(v and folded); top = 60 if folded or not v else 239; return 412, top + r * 96 + 6 + 52 + 53, r, top
def tab_mask(models, front=False):
    """White pictogram of a model with its inner lines cut out, for a tab. front = seen straight on, clearer for a single part. Kept on disk."""
    import hashlib, objects; f = ts3.output('photos', 'cache', 'tab3_' + hashlib.md5(repr((models, front)).encode()).hexdigest() + '.png')
    if not os.path.exists(f): objects.drawing(list(models), 150, None, *((0, 12) if front else (-28, 20)))[1].save(f)
    return Image.open(f).convert('L')

def LIGHT_TONES(t):
    """The game's white area in the theme skin: the lightest plate color."""
    c = t['sheet'][1][-1]; return ([0, 1], [t['sheet'][1][-2], c])

def build(d, folder, before=None):
    """d = the description (dict). before(c) = your function that draws scenery between the first part's frame and the content."""
    for f in ('drawing.png', 'drawing.package'):      # if this description is refused, the previous drawing must not pass for the new one
        f = os.path.join(folder, f); os.path.exists(f) and os.remove(f)
    P = d['parts']; tam = lambda p: (p.get('x', 0) + panel_size(p)[0], p.get('y', 0) + panel_size(p)[1]) if p.get('frame') == 'work panel' else (p.get('x', 0) + p.get('w', FRAMES[p.get('frame', 'dialog')][1]), p.get('y', 0) + p.get('h', FRAMES[p.get('frame', 'dialog')][2]))
    c = Screen(d['name'], folder, max(tam(p)[0] for p in P) + 4, max(tam(p)[1] for p in P) + 4, int(str(d.get('id', '0x7E570000')), 0), d.get('theme', 'game'))
    for i, p in enumerate(P): c.part(p, before if i == 0 else None)
    c.save(); return c

def self_test():
    """Content of varied sizes in different frames: nothing may overflow, and what does not fit must say so."""
    import tempfile, finish
    I = [{'name': n, 'sub': '3 days', 'value': '§120', 'rating': 3, 'selected': k == 1} for k, n in enumerate(('Leek', 'Tomato in season', 'Rose', 'Potato', 'Fig', 'Lemon'))]
    for t in ('game', {'frame': '7a3423', 'plate': 'faf2d8', 'action': 'e6a03c'}):
        for m, B in (('window', [{'kind': 'title', 'text': 'Garden'}, {'kind': 'list', 'name': 'p', 'items': I[:4]}, {'kind': 'buttons', 'buttons': [{'name': 'b', 'text': 'Plant', 'primary': True}]}]), ('window', [{'kind': 'card', 'name': 'f', 'item': {'photo': 'objeto:apple#foodWhole', 'name': 'Apple', 'missing': True}, 'rows': [['Rarity', 'Uncommon'], ['Each', '§9']], 'total': ['Worth', '§27 to §45']}]), ('side', [{'kind': 'grid', 'name': 'p', 'items': I[:4], 'more': 40}])):
            with tempfile.TemporaryDirectory() as d:
                c = build({'name': 'self_test', 'theme': t, 'parts': [{'frame': m, 'blocks': B}]}, d); r = check.open_package(os.path.join(d, 'drawing.package')); v = check.errors_in(r) + [a for a in check.warnings(r) if 'palette' not in a and 'game panels do not use' not in a] + finish.finish(r); assert not v, (m, t, v)
    import objects; g = np.asarray(objects.on_floor('apple#foodWhole', 256, tilt=35)[0].getchannel('A')); assert max(g[0].max(), g[-1].max()) < 24, 'shadow cut at the photo edge'
    for w in range(300, 420, 12):      # name at the width limit: the factory must never create a defect itself
        with tempfile.TemporaryDirectory() as d:
            build({'name': 'limit', 'parts': [{'frame': 'window', 'w': w + 60, 'h': 420, 'blocks': [{'kind': 'grid', 'name': 'p', 'columns': 2, 'items': [{'name': n, 'value': '§18 to §54'} for n in ('Flaming Fruits', 'Fruit of Life', 'Fig', 'Leek')]}]}]}, d); r = [x for x in finish.spacing(check.open_package(os.path.join(d, 'drawing.package'))) if 'touch' in x or 'same line' in x]; assert not r, (w, r)
    W = {'frame': 'work panel', 'title': 'Chair', 'active': 1, 'tabs': [{'model': 'chairDiningQuaint', 'tip': 'Whole', 'all': True}, {'model': 'chairDiningQuaint^.57/9', 'tip': 'Back'}], 'preview': {'models': ['chairDiningQuaint'], 'text': 'Back'}, 'items': [{'photo': 'object:chairDiningQuaint^.57/9', 'name': 'Quaint', 'selected': True}]}
    for q in ({}, {'folded': True}, {'items': []}):
        with tempfile.TemporaryDirectory() as d: build({'name': 'wp', 'parts': [dict(W, **q)]}, d); r = check.open_package(os.path.join(d, 'drawing.package')); assert not check.errors_in(r), check.errors_in(r)
    try: Screen('x', tempfile.gettempdir(), 412, 640).work_panel(dict(W, items=W['items'] * 10)); assert 0
    except DoesNotFit: pass
    try: Screen('x', tempfile.gettempdir(), 90, 90).b_grid({'name': 'p', 'items': I}, 0, 0, 90, 90); assert 0
    except DoesNotFit: pass
    with tempfile.TemporaryDirectory() as d:
        ok = {'name': 'x', 'parts': [{'frame': 'window', 'w': 400, 'h': 400, 'blocks': [{'kind': 'title', 'text': 'A'}]}]}; build(ok, d); assert os.path.exists(os.path.join(d, 'drawing.png')); ok['parts'][0]['blocks'][0]['text'] = 'A title far too long ' * 20
        try: build(ok, d); assert 0
        except DoesNotFit: assert not os.path.exists(os.path.join(d, 'drawing.png')) and not os.path.exists(os.path.join(d, 'drawing.package'))
    print('factory ok')

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); a = sys.argv[1:]
    if a == ['--test']: self_test()
    elif a == ['frames']:
        S = Image.new('RGB', (1500, 1260), (150, 160, 170)); d = ImageDraw.Draw(S)
        for i, (n, (id, w, h, e, A, *_, u)) in enumerate(FRAMES.items()):
            im = ts3.stretch(ts3.texture(id), w, h); D = ImageDraw.Draw(im); [D.rectangle([q[0], q[1], q[0] + q[2], q[1] + q[3]], outline=(230, 40, 40, 255), width=4) for q in A or [usable_area(im)]]; im.thumbnail((285, 270)); x, y = i % 5 * 298 + 6, i // 5 * 312 + 4; S.paste(im, (x, y + 28), im); d.text((x, y), f'{n} ({id}): {u}', fill=(11, 36, 110), font=check._font(9)); d.text((x, y + 14), f'{w}x{h}' + ('' if e else ', scales evenly only'), fill=(40, 50, 90), font=check._font(9))
        p = ts3.output('sheets', 'frames.png'); S.save(p); print('saved to', p)
    elif a[:1] == ['theme'] and len(a) > 1: print(colors_of_place(a[1]))
    elif len(a) == 2: c = build(json.load(open(a[0], encoding='utf-8')), a[1]); print('done:', os.path.join(a[1], 'drawing.png'), f'({len(c.ids)} named windows in ids.json)')
    else: sys.exit(__doc__)
