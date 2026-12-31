"""Detail gate: measures seating, crooked icons, faded photos and pieces from another world, and crops everything enlarged so you can look.

  python tools/details.py FOLDER [FOLDER...]      ALL the measures (seating, finish, warnings, text slack), the zoom_N.png sheets and details.json to fill in
After the first review, the sheets bring only the whole screen and the crops that CHANGED; what stayed the same, pixel by pixel, keeps its comment.
The folder is that of one option (drawing.package, drawing.png and assembly.json, written by the assembler or the factory).
"""
import hashlib, io, json, os, re, sys
import numpy as np
from PIL import Image, ImageDraw
import ts3, check

def _luma(a): return a[..., :3].astype(float) @ [.299, .587, .114]
def _screen(rec):
    js = [j for k, b in rec.items() if k[0] == ts3.LAYO for j in ts3.windows(b.decode('utf-8-sig'))]; png = {k[2]: b for k, b in rec.items() if k[0] == ts3.PNG}
    return js, lambda q: Image.open(io.BytesIO(png[int(q, 16)])).convert('RGBA') if int(q, 16) in png else ts3.texture(q)
def _background(rec):
    """Only what is behind the buttons and texts."""
    js, get_ = _screen(rec); q = next((ts3.images(j[0])[0], j) for j in js if ts3.images(j[0]) and j[0].get('cls') == 'Window'); return get_(q[0]), q[1]

def seat(background, icon, x, y):
    """0 to 1: how much of the button outline rests on a single surface. A frame fillet running underneath lowers the score."""
    a = np.asarray(icon.getchannel('A')) > 150; H, W = a.shape; p = 7; A = np.pad(a, p); d = A.copy(); D = []
    for k in range(6):
        d = d | np.roll(d, 1, 0) | np.roll(d, -1, 0) | np.roll(d, 1, 1) | np.roll(d, -1, 1); D.append(d)
    g = Image.new('RGBA', (W + 2 * p, H + 2 * p), (96, 84, 70, 255)); g.alpha_composite(background.crop((round(x) - p, round(y) - p, round(x) + W + p, round(y) + H + p))); L = _luma(np.asarray(g))
    n = 24; yy, xx = np.nonzero(D[4] & ~D[1]); t = ((np.arctan2(yy - H / 2 - p, xx - W / 2 - p) / (2 * np.pi) % 1) * n).astype(int); m = np.array([np.median(L[yy[t == i], xx[t == i]]) if (t == i).any() else np.nan for i in range(n)]); m = m[~np.isnan(m)]
    return float((np.abs(m - np.median(m)) < 26).mean()) if len(m) else 1.

def _dist(a, b):
    """Color distance as the eye sees it (light weighs more than hue)."""
    a, b = np.asarray(a, float), np.asarray(b, float); L = lambda v: v @ [.299, .587, .114]; c = lambda v: v - L(v); return float((L(a) - L(b)) ** 2 * 2 + ((c(a) - c(b)) ** 2).sum() / 2) ** .5
def _outlined(im, b):
    """Does the button have a line much darker than the surface around its face, like the game's?"""
    a = np.asarray(im).astype(float); h, w = a.shape[:2]; c = [t[t[:, 3] > 200][:, :3] @ [.299, .587, .114] for t in (a[h // 2, :w // 4], a[h // 2, -(w // 4):][::-1], a[:h // 2, w // 2])]; l = np.asarray(b) @ [.299, .587, .114]
    return all(len(v) and v.min() < l - 45 for v in c)
def _face(im): a = np.asarray(im).astype(float); m = a[..., 3] > 235; return (np.median(a[m][:, :3], 0), m) if m.sum() > 60 else (None, m)
def _tone(c):
    import colorsys; h, l, s = colorsys.rgb_to_hls(*(np.asarray(c) / 255)); return h, (max(c) - min(c)) / 255
def around(background, x, y, w, h, k=9):
    """Color of the surface the button sits on, measured outside the cradle."""
    X, Y = round(x), round(y); a = np.asarray(background.crop((X - k - 5, Y - k - 5, X + round(w) + k + 5, Y + round(h) + k + 5))).astype(float); m = a[..., 3] > 200; m[5:-5, 5:-5] = False; return np.median(a[m][:, :3], 0) if m.sum() > 40 else None
def bad_states(E):
    """E = normal, disabled, hover, pressed. Says what is wrong with how the button reacts."""
    N, m = _face(E[0]); r = []
    if N is None or any(e.size != E[0].size for e in E): return r
    F = [np.median(np.asarray(e).astype(float)[m][:, :3], 0) for e in E]; L = [float(f @ [.299, .587, .114]) for f in F]; A = [np.asarray(e).astype(float) for e in E]; total_ = lambda i: float(np.abs(A[i] - A[0]).max(-1).mean())
    if _dist(F[2], F[0]) < 7 and total_(2) < 9: r.append('hover is barely noticeable')
    if L[2] < L[0] - 6: r.append('hover darkens; in the game it lights up')
    if L[0] < 150 and L[2] > L[0] + 62: r.append('hover washes out the color; light text vanishes')
    if L[3] > L[0] - 5 and total_(3) < 14: r.append('pressed does not sink: it must be darker than normal')
    h0, s0 = _tone(F[0]); h1, s1 = _tone(F[3]); d = abs(h0 - h1); d = min(d, 1 - d)
    if min(s0, s1) > .16 and d > .13: r.append('pressed changes color; it is the same color, deeper')
    if _dist(F[1], F[0]) < 12 and np.asarray(E[1])[..., 3][m].mean() > 225: r.append('disabled looks enabled: remove the color and lower the contrast')
    return r

def rim(background, icon, x, y, w, h, k=2):
    """How much of the ring 2 away from the button already falls outside the window. In game screens it is 0 to 6%: there is frame all around."""
    a = np.asarray(icon.getchannel('A')) > 150; yy, xx = np.nonzero(a); cx, cy, r = x + (xx.min() + xx.max() + 1) / 2, y + (yy.min() + yy.max() + 1) / 2, ((xx.max() - xx.min() + 1) / 2 + k, (yy.max() - yy.min() + 1) / 2 + k); A = np.asarray(background.getchannel('A')); t = np.linspace(0, 2 * np.pi, 72, endpoint=False)
    X, Y = np.round(cx + r[0] * np.cos(t)).astype(int), np.round(cy + r[1] * np.sin(t)).astype(int); d = (X >= 0) & (Y >= 0) & (X < A.shape[1]) & (Y < A.shape[0]); return 1 - float((A[Y[d], X[d]] > 200).sum()) / 72

def crooked_frame(background, area, inside=None):
    """Margins of the art inside the picture frame: (left, top, right, bottom)."""
    x, y, w, h = area
    if inside: a, b, c, d = inside; return a - x, b - y, x + w - a - c, y + h - b - d
    v = np.asarray(background.crop((x, y, x + w, y + h)).convert('RGB')).astype(int); q = np.abs(v - np.median(v.reshape(-1, 3), 0)).max(-1) > 70; q[:3] = q[-3:] = False; q[:, :3] = q[:, -3:] = False; yy, xx = np.nonzero(q)
    return (int(xx.min()), int(yy.min()), int(w - 1 - xx.max()), int(h - 1 - yy.max())) if len(xx) else None

def foreign(im):
    """A blue game piece hung on a scene of another material. Returns its area, or None."""
    v = np.asarray(im.convert('RGB')).astype(int); outside = np.abs(v - v[-1, -1]).max(-1) < 14; r, g, b = v[..., 0], v[..., 1], v[..., 2]; blue = (b > r + 30) & (b > 70) & ~outside; tot = max(1, (~outside).sum())
    if blue.sum() / tot > .45 or blue.sum() / tot < .035: return None
    k = 6; H, W = blue.shape[0] // k, blue.shape[1] // k; q = blue[:H * k, :W * k].reshape(H, k, W, k).mean((1, 3)) > .5; visible_ = np.zeros_like(q); m = (0,)
    for y, x in zip(*np.nonzero(q)):
        if visible_[y, x]: continue
        P, C = [(y, x)], []; visible_[y, x] = True
        while P:
            a, c = P.pop(); C.append((a, c))
            for i, j in ((a + 1, c), (a - 1, c), (a, c + 1), (a, c - 1)):
                if 0 <= i < H and 0 <= j < W and q[i, j] and not visible_[i, j]: visible_[i, j] = True; P.append((i, j))
        m = max(m, (len(C), min(c for _, c in C) * k, min(a for a, _ in C) * k, max(c for _, c in C) * k + k, max(a for a, _ in C) * k + k))
    return m[1:] if m[0] * k * k > .035 * tot and m[3] - m[1] > 120 and (m[3] - m[1]) * (m[4] - m[2]) < .45 * tot else None

def targets(rec, assembly):
    """Everything that deserves a zoom: [(kind, area)]."""
    js, get_ = _screen(rec); r = []; seen = set()
    for o, n, x, y, w, h in js:
        if o.get('cls') not in ('Window', 'Text') and ts3.images(o) and w < 420:
            i = get_(ts3.images(o)[0]); 
            if np.asarray(i.getchannel('A')).max() < 40: continue
            r.append(('button', (x, y, w, h)))
    r += [(d['kind'], tuple(d['area'])) for d in assembly]; s = []
    for t, a in r:
        k = tuple(round(v / 6) for v in a)
        if k not in seen: seen.add(k); s.append((t, a))
    return s

def measures(rec, assembly, im):
    r = []; js, get_ = _screen(rec); background, _ = _background(rec); check_button = set(); wides = []; rating = lambda t, a, s: r.append(f'{t} at {round(a[0])},{round(a[1])}: {s}')
    for o, n, x, y, w, h in js:
        if 'Button' in o.get('cls') and w < 420:
            K = [(v.get('key') or '').split(':')[-1] for v in o.iter('value') if v.get('type') == 'image'][:4]
            if len(K) == 4 and all(K):
                E = [get_(k) for k in K]; f, m = _face(E[0])
                for z in [z for z in bad_states(E) if K[2] != K[0] or 'hover' not in z] if K[0] not in check_button else (): rating('button', (x, y), z)
                check_button.add(K[0])
                if f is not None and w >= 24:
                    yy, xx = np.nonzero(m); X, Y = x + xx.min(), y + yy.min(); W, H = xx.max() - xx.min() + 1, yy.max() - yy.min() + 1; b = around(background, X, Y, W, H)      # from the drawing, not the window, which has slack
                    q = _dist(f, b) if b is not None else 99
                    if q < 24 and w <= 2.2 * h: c = np.asarray(E[0]).astype(float)[m][:, :3]; q = float(np.percentile([_dist(v, b) for v in c[::max(1, len(c) // 300)]], 85))      # small round one: the icon and the glow make it stand out
                    blue = b is not None and min(f[2] - f[0], b[2] - b[0]) > 25 and _outlined(E[0], b)      # the game's blue pair: the dark outline separates them

                    if q < (12 if blue else 24): rating('button', (x, y), f'same color as the surface it sits on (difference {q:.0f}, minimum 24): it vanishes. Use c.button_of with the scene Material (Material("game") on the blue window)')
                    if w > 2.2 * h: wides.append((x, y, w, h, f, K[0]))
        if o.get('cls') in ('Window', 'Text') or not ts3.images(o) or max(w, h) > 80: continue
        i = get_(ts3.images(o)[0]); a = np.asarray(i.getchannel('A'))
        if a.max() < 150: continue
        z = rim(background, i, x, y, w, h)
        if z > .1: rating('button', (x, y), f'{z:.0%} of its ring falls outside the window: it hangs on the rim. In the game the X and the check button have frame all around; use the measured position (factory.FRAMES) or move it inwards')
        q = seat(background, i, x, y)
        if q < .4: rating('button', (x, y), f'only {q:.0%} of the outline rests on a single surface; the frame fillet runs underneath. Make it a cradle (Material.seat, a cut from the original frame) or move it away from the edge')
    for i, p in enumerate(wides):       # in a scene, the primary action cannot look like the secondary one
        for q in wides[i + 1:]:
            if abs(p[1] - q[1]) <= 6 and _dist(p[4], q[4]) < 14 and not (p[4][2] > p[4][0] + 25) and abs(p[2] - q[2]) > 1: rating('buttons', p, f'same as the one at {q[0]:.0f},{q[1]:.0f}: the primary action needs another tone (primary=True)')
    F = []
    for d in assembly:
        a = d['area']
        if d['kind'] == 'frame':
            m = crooked_frame(background, a, d.get('inside'))
            if m and (abs(m[0] - m[2]) > 5 or abs(m[1] - m[3]) > 6): rating('icon in frame', a, f'crooked: margins {m} (left, top, right, bottom). Use c.picture_frame()')
            if m and min(m) < 5: rating('icon in frame', a, f'touches the edge: margins {m}; the minimum is 5')
        if d['kind'] == 'photo':
            x, y, w, h = map(round, a); c = np.asarray(im.crop((x, y, x + w, y + h)).convert('RGB')).astype(int); b = np.median(np.concatenate([c[0], c[-1], c[:, 0], c[:, -1]]), 0); q = np.abs(c - b).max(-1) > 34
            if q.sum() < 30: rating('photo', a, 'barely visible against the background'); continue
            yy, xx = np.nonzero(q); cw, ch = np.percentile(xx, 98) - np.percentile(xx, 2), np.percentile(yy, 98) - np.percentile(yy, 2); v = c[q]; F.append((q.sum() ** .5, a)); L = _luma(v)
            x0, y0 = x + np.percentile(xx, .5), y + np.percentile(yy, .5); x1 = x + np.percentile(xx, 99.5); K = []
            for o, n, X, Y, W, H in js:      # the smallest solid card around it
                if o.get('cls') == 'Text' or not ts3.images(o) or not (X <= x + w / 2 <= X + W and Y <= y + h / 2 <= Y + H) or W * H > 9 * w * h or W * H < w * h: continue
                f = np.asarray(get_(ts3.images(o)[0]).getchannel('A')); f = np.argwhere(f > 235)
                if len(f) > .7 * W * H and (len(f) < W * H * 1.01): K.append((W * H, X + f[:, 1].min(), Y + f[:, 0].min(), X + f[:, 1].max(), Y + f[:, 0].max()))
            if K:
                _, X, Y, X1, Y1 = min(K); g = min(x0 - X, X1 - x1, y0 - Y)
                if g < 4: rating('photo', a, f'only {g:.0f} from the edge of its card; the minimum is 4. Smaller photo, or another pose')
            if max(cw, ch) < 26: rating('photo', a, f'the object is {cw:.0f}x{ch:.0f}; under 26 it turns into a smudge')
            if np.percentile(L, 80) < 62: rating('photo', a, 'too dark: the details vanish. Another pose, more light (objects.photo(..., lighting=1.4)) or another object')
            if v.std(0).mean() < 9 and q.sum() > 400: rating('photo', a, 'a one-color blob: nobody recognizes it. Show the object, or an empty plaque with the name')
    if len(F) > 2:
        t = np.median([f for f, _ in F])
        for f, a in F:
            g = [q for q, b in F if abs(b[2] - a[2]) <= 8 and abs(b[3] - a[3]) <= 8]
            if len(g) > 2 and f < .62 * np.median(g): rating('photo', a, f'small next to its neighbors ({f / np.median(g):.0%} of their size): change the model pose (object:NAME@turn/tilt, for example @-28/60), which nearly always fixes it; outside the factory, use c.object_. If it is already big, it lacks contrast: change the object or the background')
    r += [x for x in check.warnings(rec) if 'text cut off' in x]
    e = foreign(im); e and r.append(f"blue game piece at {e} hung on a scene of another material: redo it with materials.Material in the scene's material, or put the whole scene inside the game window")
    return r

def states(rec):
    """Each distinct button in its four states, on the surface it sits on."""
    js, get_ = _screen(rec); background, _ = _background(rec); L = []; v = set()
    for o, n, x, y, w, h in js:
        K = [(q.get('key') or '').split(':')[-1] for q in o.iter('value') if q.get('type') == 'image'][:4] if 'Button' in o.get('cls') else []
        if len(K) < 4 or not all(K) or w > 420: continue
        E = [get_(k) for k in K]; c = (_face(E[0])[0], round(w), round(h))
        if c[0] is None or (k := (tuple(c[0].astype(int) // 8), c[1] // 12, c[2])) in v: continue
        v.add(k); g = Image.new('RGBA', (c[1] + 24, c[2] + 24), (96, 84, 70, 255)); g.alpha_composite(background.crop((round(x) - 12, round(y) - 12, round(x) + c[1] + 12, round(y) + c[2] + 12))); l = Image.new('RGBA', (g.width * 4 + 18, g.height), (34, 38, 54, 255))
        for i, e in enumerate((E[0], E[2], E[3], E[1])): q = g.copy(); q.alpha_composite(e if e.size == (c[1], c[2]) else e.resize((c[1], c[2])), (12, 12)); l.paste(q, (i * (g.width + 6), 0))
        L.append(l)
    if not L: return Image.new('RGB', (300, 30), (34, 38, 54))
    S = Image.new('RGB', (max(l.width for l in L), sum(l.height + 6 for l in L)), (34, 38, 54)); y = 0
    for l in L: S.paste(l.convert('RGB'), (0, y)); y += l.height + 6
    return S

def magnifier(im, A, z=3, width_=1500, est=None, so=None):
    """Enlarged, numbered crops, with margin around to see the seating. Number 1 is the whole screen."""
    F = [('whole screen', im, 1)]
    for t, (x, y, w, h) in A: F.append((t, im.crop((max(0, round(x) - 14), max(0, round(y) - 14), min(im.width, round(x + w) + 14), min(im.height, round(y + h) + 14))), z if max(w, h) < 90 else 2))
    W, H = im.size
    for n, c in (('top left corner', (0, 0)), ('top right corner', (W - 130, 0)), ('bottom left corner', (0, H - 130)), ('bottom right corner', (W - 130, H - 130))): F.append((n, im.crop((*c, c[0] + 130, c[1] + 130)), z))
    if est: F.append(('states of each button: normal, hover, pressed, disabled', est, max(1, min(2, 1400 // est.width, 1400 // est.height))))
    S = []; g = None; x = y = 8; tall = 0; H = [hashlib.sha1(repr((n, c.size)).encode() + c.convert('RGB').tobytes()).hexdigest()[:12] for n, c, _ in F]
    for i, (n, c, k) in enumerate(F, 1):
        if so is not None and not so(i, H[i - 1]): continue
        c = c.resize((c.width * k, c.height * k), Image.LANCZOS)
        if c.width > width_ - 16: c = c.resize((width_ - 16, round(c.height * (width_ - 16) / c.width)), Image.LANCZOS)
        if x + c.width > width_ - 8: x = 8; y += tall + 26; tall = 0
        if g is None or y + c.height > 1480 and y > 8: g = Image.new('RGB', (width_, 1500), (34, 38, 54)); S.append(g); x = y = 8; tall = 0
        g.paste(c.convert('RGB'), (x, y + 18)); ImageDraw.Draw(g).text((x, y + 1), f'{i}. {n}', fill='white', font=check._font(9)); x += c.width + 10; tall = max(tall, c.height)
    return S, H

def summarize(R, n=3):
    """Defects of the same kind nearly always share a cause: shows n of each and counts the rest."""
    g = {}; r = []
    for x in R: g.setdefault(re.sub(r'"[^"]*"|image \S+|0x\w+|[-\d.,]+', '#', x), []).append(x)
    for v in g.values(): r += v[:n] + ([f'... and {len(v) - n} more like these: the cause is usually just one'] if len(v) > n else [])
    return r
def sisters(folder):
    """The outline against the other letters, from the first version on: finding out after the review costs the whole letter."""
    import finish
    d, l = os.path.split(os.path.abspath(folder))
    if os.path.basename(d) != 'options': return []
    f = os.path.join(d, '..', 'PROJECT.md'); I = {n: Image.open(os.path.join(d, n, 'drawing.png')).convert('RGB') for n in sorted(os.listdir(d)) if re.fullmatch('[A-H]', n) and os.path.exists(os.path.join(d, n, 'drawing.png'))}
    return [x for x in finish.outlines(I, open(f, encoding='utf-8').read() if os.path.exists(f) else '') if re.match(rf'{l} and |\w and {l} ', x)]
def mark(folder): return hashlib.sha1(np.asarray(Image.open(os.path.join(folder, 'drawing.png')).convert('RGB')).tobytes()).hexdigest()[:12]
def _read(folder, n, p): f = os.path.join(folder, n); return json.load(open(f, encoding='utf-8')) if os.path.exists(f) else p
AREAS = {'ui': 'the pieces are from the same world and the states show', 'ux': 'you can understand, act, go back and close', 'hierarchy': 'what the eye sees first, second and third', 'spacing': 'equal margins and gaps between siblings, air around the text',
         'layout': 'columns, baselines and edges that line up, no empty space without a job', 'depth': 'what is recessed, what is flat and what is in front, with one light', 'integration': 'nothing looks placed on top; it fits next to the game screens that stay open'}
FIXES = {'ui': "swap the piece for the component of the scene's material", 'ux': 'a clearer word, one choice fewer, show the result before confirming', 'hierarchy': 'make the 1st bigger, lower the contrast of the 3rd; never enlarge everything', 'spacing': '4 to 8 inside a group, 12 to 20 between groups, the same margin on all four sides',
            'layout': 'pull everything to the same 2 or 3 vertical lines', 'depth': "button in its cradle, photo with the model's shadow, selected item raised", 'integration': "follow the neighbor's curve and edge, repeat its material, lettering and X"}
def hierarchy(rec):
    """Few text sizes, a bigger one in charge, and edges that almost line up."""
    from validate import visible_windows
    T = [(x, y, w, h, check.PT.get(int(ts3.prop(o, 'TextFont').get('value'), 0), 12), ts3.prop(o, 'Caption').get('value'), ts3.prop(o, 'HorizontalAlign').get('value')) for o, n, x, y, w, h in visible_windows(rec) if o.get('cls') == 'Text' and ts3.prop(o, 'Caption') is not None and ts3.prop(o, 'Caption').get('value')]
    r = []; F = sorted({t[4] for t in T}, reverse=True)
    if len(T) > 5 and F[0] < 1.25 * F[-1]: r.append(f'hierarchy: text nearly all the same size ({F[0]} to {F[-1]}); the title must lead')
    if len(F) > 6: r.append(f'hierarchy: {len(F)} text sizes; use up to 6, each with one job')
    for i, a in enumerate(T):
        for b in T[i + 1:]:
            if a[6] == b[6] == '1' and 2 <= abs(a[0] - b[0]) <= 4 and min(abs(a[1] + a[3] - b[1]), abs(b[1] + b[3] - a[1])) < 24: r.append(f'layout: "{a[5][:20]}" and "{b[5][:20]}" almost aligned (off by {abs(a[0] - b[0]):.0f}); align them or separate them on purpose')
    return r
def round_(folder):
    """Keeps each version of the image in rounds/N.png, so the adjustment round has a before and after."""
    d = os.path.join(folder, 'rounds'); os.makedirs(d, exist_ok=True); L = sorted(os.listdir(d), key=lambda f: int(f[:-4])); im = Image.open(os.path.join(folder, 'drawing.png')).convert('RGB'); [os.remove(os.path.join(d, f)) for f in L[1:-7]]      # the first and the last ones are enough
    if not L or np.asarray(Image.open(os.path.join(d, L[-1]))).tobytes() != np.asarray(im).tobytes(): im.save(os.path.join(d, f'{int(L[-1][:-4]) + 1 if L else 1}.png'))
def adjustments(folder):
    """The first version is never the final one: every area is reviewed and the image must really have changed."""
    d = os.path.join(folder, 'rounds'); L = sorted(os.listdir(d), key=lambda f: int(f[:-4])) if os.path.isdir(d) else []; r = []; j = _read(folder, 'adjustments.json', {}); a, b = (Image.open(os.path.join(d, L[0])), Image.open(os.path.join(folder, 'drawing.png')).convert('RGB')) if L else (None, None)
    if not L or a.size == b.size and (np.abs(np.asarray(a).astype(int) - np.asarray(b)).max(2) > 12).mean() < .003: r.append('the adjustment round is missing: this is still the first version. Run details.py, review the 7 areas, fix and run again')
    for k, q in AREAS.items():
        v = j.get(k) if isinstance(j.get(k), dict) else {}
        if len(str(v.get('saw', ''))) < 25 or len(str(v.get('changed', ''))) < 15: r.append(f'adjustments.json is missing "{k}" ({q}): write "saw" and "changed"')
    if not r and len({str(j[k]['saw']) for k in AREAS}) < 7: r.append('adjustments.json has the same sentence in different areas: review them one by one')
    return r
def gate(folder):
    """What stops this letter from being shown: a measured defect, a crop without comment, a defect seen and not fixed, an image changed after the review."""
    import glob; rec = check.open_package(next(iter(glob.glob(os.path.join(folder, '*.package'))))); m = _read(folder, 'assembly.json', None); im = Image.open(os.path.join(folder, 'drawing.png')).convert('RGB')
    if m is None: return ['assembly.json is missing: build with the assembler or the factory, so icons and photos pasted on the background get checked too']
    r = measures(rec, m, im) + hierarchy(rec) + adjustments(folder); j = _read(folder, 'details.json', None); n = 6 + len(targets(rec, m))
    if j is None: return r + ['details.json is missing: run details.py and look at the crops']
    if j.get('image') != mark(folder): return r + ['the image changed after the review: run details.py and review again']
    V = [str(j.get('crops', {}).get(str(i), '')).strip() for i in range(1, n + 1)]; empties = [i + 1 for i, v in enumerate(V) if len(v) < 25]
    if empties: r.append(f'crops without a comment (what you see, 25 letters or more): {empties[:12]}')
    elif len(set(V)) < .8 * len(V): r.append('repeated comments: look at each crop and write what is in it')
    if not str(j.get('who', '')).strip(): r.append('"who" reviewed is missing: it must be another agent, or a fresh read after closing the drawing')
    return r + [f'defect seen and not fixed: {d}' for d in j.get('defects', [])]

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); a = sys.argv[1:]
    if a == ['--test']:
        o = Image.new('RGBA', (32, 32)); ImageDraw.Draw(o).ellipse((1, 1, 30, 30), fill=(200, 160, 60, 255)); plain = Image.new('RGBA', (120, 120), (60, 90, 160, 255)); crossing = plain.copy(); D = ImageDraw.Draw(crossing); D.rectangle((56, 0, 120, 120), fill=(230, 240, 255, 255))
        assert seat(plain, o, 40, 40) > .95 and seat(crossing, o, 40, 40) < .6
        S = lambda *c: [Image.new('RGBA', (90, 30), v + (255,)) for v in c]; assert not bad_states(S((200, 150, 60), (150, 150, 150), (240, 200, 120), (140, 95, 30)))
        assert len(bad_states(S((200, 150, 60), (200, 150, 60), (200, 150, 60), (60, 90, 190)))) == 3 and _dist((124, 67, 32), (138, 74, 32)) < 24 < _dist((124, 67, 32), (240, 220, 180))
        q = Image.new('RGBA', (54, 54), (240, 240, 240, 255)); ImageDraw.Draw(q).rectangle((12, 4, 40, 30), fill=(20, 20, 60, 255)); assert crooked_frame(q, (0, 0, 54, 54)) == (12, 4, 13, 23), crooked_frame(q, (0, 0, 54, 54))
        J = Image.new('RGBA', (120, 120)); ImageDraw.Draw(J).rectangle((0, 20, 90, 119), fill=(60, 90, 160, 255)); assert rim(J, o, 30, 50, 32, 32) == 0 and rim(J, o, 66, 12, 32, 32) > .2
        c = Image.new('RGB', (600, 400), (120, 70, 30)); assert foreign(c) is None; ImageDraw.Draw(c).rectangle((150, 330, 450, 390), fill=(30, 70, 150)); c.putpixel((599, 399), (0, 0, 0)); assert foreign(c)
        r = summarize([f'text 0x{i:X} "a{i}" cut off' for i in range(9)] + ['other']); assert len(r) == 5 and '6 more' in r[3], r
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            c.save(os.path.join(d, 'drawing.png')); round_(d); round_(d); assert os.listdir(os.path.join(d, 'rounds')) == ['1.png'] and len(adjustments(d)) == 8
            Image.new('RGB', (600, 400)).save(os.path.join(d, 'drawing.png')); round_(d); json.dump({k: {'saw': k + ' with a defect described here', 'changed': 'I fixed its measure'} for k in AREAS}, open(os.path.join(d, 'adjustments.json'), 'w')); assert not adjustments(d), adjustments(d)
        print('details ok'); sys.exit()
    if not a: sys.exit(__doc__)
    import glob, subprocess
    if len(a) > 1:      # several letters at once
        P = [(p, subprocess.Popen([sys.executable, __file__, p], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8')) for p in a]; [print(f'== {p}\n{q.communicate()[0].strip()}') for p, q in P]; sys.exit(max(q.returncode for _, q in P))
    p = a[0]
    if not glob.glob(os.path.join(p, '*.package')): sys.exit(f'{p} has no drawing.package: generate the screen first (factory or assembler)')
    rec = check.open_package(next(iter(glob.glob(os.path.join(p, '*.package'))))); m = _read(p, 'assembly.json', []); im = Image.open(os.path.join(p, 'drawing.png')).convert('RGB'); old = _read(p, 'details.json', {}); C = old.get('crops', {}); V = old.get('shape', {}); vanish = old.get('defects', []) if str(old.get('who', '')).strip() else list(dict.fromkeys(old.get('check_gone', []) + old.get('defects', []))); found = {q for d in old.get('defects', []) for q in re.findall(r'\d+', str(d))}
    said = {**old.get('memory', {}), **{h: C[i] for i, h in V.items() if i != '1' and i not in found and len(str(C.get(i, '')).strip()) >= 25}}; same = lambda i, h: i > 1 and h in said      # the whole screen and everything that had a defect is always looked at again
    if old.get('image') == mark(p) and (V or any(map(str.strip, map(str, C.values())))):      # the same image: the existing review is left alone
        S, N = [], []; f = sum(len(str(v).strip()) < 25 for v in C.values()); print(f'same image as last time; {f} crops still without a comment')
        if not V: old['shape'] = {str(i): h for i, h in enumerate(magnifier(im, targets(rec, m), est=states(rec), so=lambda i, h: False)[1], 1)}; json.dump(old, open(os.path.join(p, 'details.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    else:
        S, N = magnifier(im, targets(rec, m), est=states(rec), so=lambda i, h: not same(i, h)); new_ones = [i for i, h in enumerate(N, 1) if not same(i, h)]
        json.dump({'image': mark(p), 'who': '', 'recheck': new_ones, 'check_gone': vanish, 'crops': {str(i): said[h] if i not in new_ones else '' for i, h in enumerate(N, 1)}, 'defects': [], 'shape': {str(i): h for i, h in enumerate(N, 1)}, 'memory': said}, open(os.path.join(p, 'details.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
        [os.remove(f) for f in glob.glob(os.path.join(p, 'zoom_*.png'))]; [s.save(os.path.join(p, f'zoom_{i}.png')) for i, s in enumerate(S, 1)]; print(f'{len(S)} zoom_N.png sheets with {len(new_ones)} of {len(N)} crops to review')
    round_(p); os.path.exists(os.path.join(p, 'adjustments.json')) or json.dump({k: {'question': q, 'usual_fix': FIXES[k], 'saw': '', 'changed': ''} for k, q in AREAS.items()}, open(os.path.join(p, 'adjustments.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    import finish, validate
    md = next((open(q, encoding='utf-8').read() for q in (os.path.join(p, *k, 'PROJECT.md') for k in ((), ('..', '..'))) if os.path.exists(q)), ''); q = re.search(r'^[-*\s]*color reference:\s*(.+)$', md, re.M | re.I); check.REFERENCE[:] = q[1].replace(',', ' ').split() if q else []; ok = validate.accepted(md)
    R = list(dict.fromkeys(['ERROR ' + x for x in check.errors_in(rec)] + measures(rec, m, im) + hierarchy(rec) + finish.finish(rec) + check.warnings(rec) + validate.ergonomics(rec))); R = [x for x in R if x.startswith('ERROR') or not any(a in x.lower() for a, _ in ok)]
    color = [x for x in R if "colors the game panels" in x]; R = [x for x in R if x not in color] + ([f"{len(color)} images with colors outside the game's blue ({color[0]}...). On purpose? Write in PROJECT.md, in the project folder: color reference: SCREEN or place:MODEL"] if color else [])
    R = sisters(p) + R; missing = [x for x in adjustments(p) if 'adjustments.json' in x]
    print('\n'.join('DEFECT ' + x for x in summarize(R)) or 'no measured defect; now look at the crops')
    if not R and missing: print('before the reviewer, adjustments.json still needs ("saw" with 25 letters, "changed" with 15): '
 + (', '.join(k for k in AREAS if any(f'"{k}"' in x for x in missing)) or missing[0]))
    sys.exit(1 if R else 0)
