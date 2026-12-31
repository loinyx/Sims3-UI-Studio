"""Finish gate: shadow, shape, spacing and color, measured on the final image. validate.py calls this file.

  python tools/finish.py MOD.package          this gate only
  python tools/finish.py --original SCREEN...   the same measures on a game screen, to compare
"""
import io, re, struct, sys
import numpy as np
from PIL import Image
import ts3, check

def pngs(rec): return {k[2]: Image.open(io.BytesIO(b)).convert('RGBA') for k, b in rec.items() if k[0] == ts3.PNG}

def names(rec):
    """Name of each image, from the package name list."""
    b = next((b for k, b in rec.items() if k[0] == ts3.NMAP), None); r = {}; o = 8
    for _ in range(struct.unpack_from('<I', b, 4)[0] if b else 0): i, l = struct.unpack_from('<QI', b, o); r[i] = b[o + 12:o + 12 + l].decode('utf-8', 'replace'); o += 12 + l
    return r

def same_silhouette(a, b):
    """0 to 1: how much two drawings share the same outline, ignoring color and content. a, b = images on a plain background."""
    def m(i):
        v = np.asarray(i.convert('RGB')).astype(int); q = np.abs(v - v[-1, -1]).max(-1) > 24; y, x = np.where(q)
        if not len(x): return np.zeros((96, 96), bool), 1.
        q = q[y.min():y.max() + 1, x.min():x.max() + 1]; return np.asarray(Image.fromarray((q * 255).astype(np.uint8)).resize((96, 96), Image.BOX)) > 127, q.shape[1] / q.shape[0]
    (p, u), (q, v) = m(a), m(b); return float((p & q).sum() / max(1, (p | q).sum()) * min(u, v) / max(u, v))

def outlines(I, md=''):
    """Pairs of options that look like the same screen from afar. I = {letter: image}; md = PROJECT.md, to know which are full-screen scenes."""
    k = sorted(I); r = []; scene = {l: bool(re.search(rf'^[-*\s]*{l}\s*:.*shape\s+`?scene', md, re.M | re.I)) for l in k}
    for i, a in enumerate(k):
        for b in k[i + 1:]:
            if scene[a] == scene[b] and (q := same_silhouette(I[a], I[b])) > .9: r.append(f'{a} and {b} have the same outline ({q:.0%} alike): from afar it is the same screen. Change the structure of one, not the color')
    return r

def shadow(name, im):
    """Shadow or glow dying at the image edge becomes a straight cut; a shadow going up or left contradicts the game light."""
    r = []; a = np.asarray(im).astype(float); A = a[..., 3]; h, w = A.shape
    if h < 12 or w < 12: return r
    for side, b, v, d in (('top', A[0], A[1], A[min(4, h - 1)]), ('bottom', A[-1], A[-2], A[-5]), ('left', A[:, 0], A[:, 1], A[:, min(4, w - 1)]), ('right', A[:, -1], A[:, -2], A[:, -5])):
        q = (b > 24) & (b < 200) & (d < 225) & (v - b < 80)      # opaque d, or big jump at the second pixel: the piece edge, not shadow
        if q.sum() > max(5, .12 * len(b)): r.append(f'{name}: shadow or glow cut straight at the {side} (alpha {b[q].max():.0f} at the edge, must reach 0): enlarge the image or shorten the shadow')
    L = a[..., :3].max(-1); s = (A > 8) & (A < 190) & (L < 70); c = A > 230
    if max(h, w) > 64 and s.sum() > .06 * A.size and c.sum() > .45 * A.size:
        ys, xs = np.nonzero(s); yc, xc = np.nonzero(c); p = A[s]; dy = (ys * p).sum() / p.sum() - yc.mean(); dx = (xs * p).sum() / p.sum() - xc.mean()
        if dy < -3 or dx < -4: r.append(f'{name}: shadow on the wrong side ({dx:+.0f}, {dy:+.0f}); in the game it falls down and to the right')
    return r

def jaggies(name, im):
    """A curved outline with no transition pixels looks cut with scissors."""
    A = np.asarray(im)[..., 3].astype(int); c = A > 127
    if c.all() or not c.any(): return []
    dv, dh = c[1:] != c[:-1], c[:, 1:] != c[:, :-1]; deg = int((dv[:, 1:] & dh[1:]).sum() + (dv[:, :-1] & dh[1:]).sum()); middle = int(((A > 25) & (A < 230)).sum())
    return [f'{name}: jagged outline; draw at 4x and shrink'] if deg > 12 and middle < deg * .8 else []

def ink(im, background, x, y, w, h):
    """Box of what was actually drawn inside the area."""
    a, b = [np.asarray(i.convert('RGB').crop((round(x), round(y), round(x + w), round(y + h)))).astype(int) for i in (im, background)]; ys, xs = np.nonzero(np.abs(a - b).max(-1) > 40)
    return (x + xs.min(), y + ys.min(), x + xs.max() + 1, y + ys.max() + 1) if len(xs) else None

def _strength(im):
    a = np.asarray(im.convert('L')).astype(int); g = np.zeros(a.shape, int); g[1:] = np.abs(a[1:] - a[:-1]); g[:, 1:] = np.maximum(g[:, 1:], np.abs(a[:, 1:] - a[:, :-1])); return g

def breathing(background, boxes, k=1, minimum_=6):
    """Text needs air: no edge, frame or other text closer than 'minimum_'. background = screen WITHOUT the texts.
    boxes = [(x0, y0, x1, y1, text)] already at image size; k = image pixels per unit."""
    g = _strength(background); r = []; m = round(minimum_ * k)
    for x0, y0, x1, y1, s in boxes:
        x0, y0, x1, y1 = map(round, (x0, y0, x1, y1)); minimum_ = 2 if re.fullmatch(r'\+?\d{1,2}', s) else 6      # number inside a round badge
        for side, q in (('top', g[max(0, y0 - m):y0, x0:x1].max(1)[::-1]), ('bottom', g[y1:y1 + m, x0:x1].max(1)), ('left', g[y0:y1, max(0, x0 - m):x0].max(0)[::-1]), ('right', g[y0:y1, x1:x1 + m].max(0))) if x1 > x0 and y1 > y0 else ():
            n = np.flatnonzero(q > 34)
            if len(n) and (n[0] + 1) / k < (minimum_ if side in ('left', 'right') else min(minimum_, 4)): r.append(f'"{s}": edge {n[0] / k:.0f} away at the {side}; the minimum is {minimum_ if side in ("left", "right") else min(minimum_, 4)}')
    for i, a in enumerate(boxes):
        for b in boxes[i + 1:]:
            if min(a[3], b[3]) - max(a[1], b[1]) > 3 * k and (d := max(a[0], b[0]) - min(a[2], b[2])) < 6 * k: r.append(f'"{a[4]}" and "{b[4]}" touch ({d / k:.0f}; the minimum is 6), at {a[0] / k:.0f},{a[1] / k:.0f} and {b[0] / k:.0f},{b[1] / k:.0f}')
    return r

def _seen(rec, o, x, y, w, h):
    """The visible rectangle of the button: the window may have transparent room for shadow and cradle."""
    i = [(q.get('key') or '').split(':')[-1] for q in o.iter('value') if q.get('type') == 'image' and q.get('key')]; p = pngs(rec).get(int(i[0], 16)) if i and i[0] else None
    b = p.getchannel('A').point(lambda v: 255 * (v > 150)).getbbox() if p else None
    return (x + b[0], y + b[1], b[2] - b[0], b[3] - b[1]) if b else (x, y, w, h)

def loose_tabs(im, buttons, k=1):
    """Row of tabs on top of content: exactly one must continue into it, with no line between. buttons = [(x, y, w, h)]."""
    a = np.asarray(im.convert('L')).astype(int); r = []; F = {}
    for x, y, w, h in buttons: F.setdefault((round(y), round(h)), []).append((x, w))
    for (y, h), v in F.items():
        v.sort()
        if len(v) < 2 or not 28 <= h <= 60 or min(q[1] for q in v) < 56 or max(q[1] for q in v) > 1.6 * min(q[1] for q in v) or any(v[i + 1][0] - v[i][0] - v[i][1] > 12 for i in range(len(v) - 1)): continue
        y0, y1 = round((y + h - 5) * k), round((y + h + 12) * k); D = []
        for x, w in v: q = np.median(a[y0:y1, round((x + w * .12) * k):round((x + w * .2) * k)], 1); D.append(np.abs(q[2:] - q[:-2]).max() if len(q) > 3 else 0)
        if max(D) > 24 and sum(d <= 12 for d in D) != 1: r.append(f'tabs at y={y}: {sum(d <= 12 for d in D)} joined to the content; must be exactly 1, the active one (use Screen.b_tabs)')
    return r

def spacing(rec):
    from validate import visible_windows
    r = []; J = [(o, n, x, y, w, h, ts3.prop(o, 'ControlID').get('value')) for o, n, x, y, w, h in visible_windows(rec)]; B = [j for j in J if 'Button' in (j[0].get('cls') or '')]
    g = {}
    for o, n, x, y, w, h, id in B: g.setdefault((n, round(w), round(h)), []).append((x, y, id))
    for (n, w, h), v in g.items():      # equal ones in a row: all gaps equal
        for e, name in ((0, 'row'), (1, 'column')):
            L = {}
            for p in v: L.setdefault(round(p[1 - e]), []).append(p[e])
            for pos, c in L.items():
                c = sorted(c); d = [round(b - a, 1) for a, b in zip(c, c[1:])]
                if len(d) > 1 and max(d) - min(d) > 1 and max(d) < 2.2 * min(d): r.append(f'{w}x{h} buttons in {name} {pos}: different gaps {sorted(set(d))}')
    T = [j for j in J if j[0].get('cls') == 'Text' and ts3.prop(j[0], 'Caption') is not None and ts3.prop(j[0], 'Caption').get('value')]
    if T:
        im = check.preview(rec); bare = check.preview({k: (re.sub(rb'(name="Caption"[^>]*value=")[^"]*"', rb'\1"', b) if k[0] == ts3.LAYO else b) for k, b in rec.items()}); K = []
        for o, n, x, y, w, h, id in T:
            s = ts3.prop(o, 'Caption').get('value'); pt = check.PT.get(int(ts3.prop(o, 'TextFont').get('value'), 0), 12); l = check._font(pt).getlength(s) + 8; a = ts3.prop(o, 'HorizontalAlign').get('value')
            X, W = (x - 2, w + 4) if l > w or a not in ('1', '2', '4') else ({'1': x - 2, '2': x + w - l + 2, '4': x + (w - l) / 2}[a], l)      # own line only: a loose box may cover the neighbor's letters
            H = min(h + 4, len(check.breaks(s, check._font(pt), w)) * pt * 1.6 + 6); q = ink(im, bare, X, y + h / 2 - H / 2, W, H); s = s[:18]      # nor the line above or below
            if not q: continue
            K.append((q, s, h, ts3.prop(o, 'TextFont').get('value')))
            for bo, _, bx, by, bw, bh, bid in B:      # text inside a button: breathing room and centering
                if bx <= q[0] and by <= q[1] and bx + bw >= q[2] and by + bh >= q[3] and bh < 70 and bw < 400:
                    f = min(q[0] - bx, bx + bw - q[2])
                    if f < 5: r.append(f'"{s}" {f:.0f} from the edge of button {bid}; the minimum is 5')
        r += breathing(bare, [(*q, s) for q, s, *_ in K]) + loose_tabs(im, [_seen(rec, o, x, y, w, h) for o, _, x, y, w, h, _ in B])
        for a, sa, ha, fa in K:      # same visual line: same center
            for b, sb, hb, fb in K:
                if a is not b and a[0] < b[0] and b[0] - a[2] < 140 and fa == fb:
                    d = abs((a[1] + a[3]) / 2 - (b[1] + b[3]) / 2)
                    if 2.5 < d < 6 and not re.search('[gjpqyçQ,;]', sa + sb): r.append(f'"{sa}" and "{sb}" almost on the same line: {d:.0f} apart, at {a[0]:.0f},{a[1]:.0f} and {b[0]:.0f},{b[1]:.0f}')
    return r

def color(im, margin=(96, 84, 70)):
    """Weight of the whole screen. The ranges come from original screens: see --original."""
    a = np.asarray(im.convert('RGB').resize((im.width // 3, im.height // 3), Image.BOX)).astype(float); m = np.abs(a - margin).max(-1) > 14
    if m.sum() < 200: return {}
    c = a[m] / 255; M, n = c.max(1), c.min(1); L = check._luma(c * 255) ** (1 / 2.2); S = np.where(M > 0, (M - n) / np.maximum(M, 1e-6), 0); d = np.maximum(M - n, 1e-6); H = np.select([M == c[:, 0], M == c[:, 1]], [((c[:, 1] - c[:, 2]) / d) % 6, (c[:, 2] - c[:, 0]) / d + 2], (c[:, 0] - c[:, 1]) / d + 4) * 60
    brown = (H > 12) & (H < 48) & (S > .35) & (L < .62); vivid = (S > .62) & (M > .5)
    return {'lighting': float(L.mean()), 'dark': float((L < .33).mean()), 'brown': float(brown.mean()), 'vivid': float(vivid.mean()), 'contrast': float(np.percentile(L, 95) - np.percentile(L, 5))}

def weight(im):
    m = color(im); r = []
    if not m: return r
    if m['lighting'] < .47: r.append(f'heavy screen: average light {m["lighting"]:.2f}; game screens sit between 0.55 and 0.85. Lighten the background material, not the content')
    if m['dark'] > .30: r.append(f'{m["dark"]:.0%} of the screen is dark; in the game only frame and fillet are dark')
    if m['brown'] > .32: r.append(f'{m["brown"]:.0%} medium brown: too much wood flattens everything. Wood is support, up to 32%')
    if m['vivid'] > .45: r.append(f'{m["vivid"]:.0%} vivid color: nothing stands out. Keep vivid color for the content')
    if m['contrast'] < .3: r.append(f'washed out screen: contrast {m["contrast"]:.2f} between lights and darks')
    return r

def finish(rec, scene=None):
    r = []
    N = names(rec)
    for i, im in pngs(rec).items(): n = f'image {N.get(i, format(i, "016x"))}'; r += [] if n.endswith('_d') and n[6:-2] in N.values() else  shadow(n, im) + jaggies(n, im)
    q = scene or rec; return r + [a for a in check.warnings(q) if 'cut off' in a] + spacing(q) + weight(check.preview(q))

def self_test():
    from PIL import ImageDraw, ImageFilter
    c = Image.new('RGBA', (40, 40)); ImageDraw.Draw(c).ellipse([6, 6, 38, 38], fill=(0, 0, 0, 150)); c = c.filter(ImageFilter.GaussianBlur(3)); assert shadow('x', c), 'cut shadow'
    b = Image.new('RGBA', (60, 60)); b.paste(c, (6, 6)); assert not shadow('x', b), 'whole shadow'
    s = Image.new('RGBA', (60, 60)); ImageDraw.Draw(s).ellipse([5, 5, 55, 55], fill=(90, 120, 200, 255)); assert jaggies('x', s) and not jaggies('x', s.resize((240, 240), 0).resize((60, 60), Image.BOX).filter(ImageFilter.GaussianBlur(.6)))
    assert weight(Image.new('RGB', (300, 300), (110, 70, 40)))
    from layout import background, text, R, FONT, layout, VISIBLE
    t = lambda i, x, w, l: text(i, R(x, 40, w, 18), FONT[9], 4, '0xff0b246e', l); P = lambda d: {(ts3.LAYO, 0, 1): layout(background(1, R(0, 0, 400, 100), None, [t(2, 20, 112, 'Clown Fish'), t(3, 20 + d, 112, 'Anchovy')], VISIBLE)).encode()}
    assert not [x for x in spacing(P(88)) if 'touch' in x], 'a loose box over the neighbor is not a defect'; assert [x for x in spacing(P(60)) if 'touch' in x], 'letters close to letters is a defect'
    I = {l: Image.new('RGB', (400, 300), (96, 84, 70)) for l in 'ABC'}; [ImageDraw.Draw(I[l]).rectangle((10, 10, x, y), fill=(120, 160, 230)) for l, x, y in (('A', 300, 200), ('B', 305, 205), ('C', 380, 90))]; r = outlines(I); assert len(r) == 1 and r[0].startswith('A and B') and not outlines(I, 'A: free; screen CAF; shape scene; bet'), r
    print('finish ok')

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); a = sys.argv[1:]
    if a[:1] == ['--test']: self_test()
    elif a[:1] == ['--original']:
        for n in a[1:]: print(n, {k: round(v, 2) for k, v in color(ts3.screen(n), (92, 96, 88)).items()})
    elif a: print('\n'.join(finish(check.open_package(a[0]))) or 'finish approved')
    else: sys.exit(__doc__)
