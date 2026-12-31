"""Searches the game's world: finds objects and places by name and photographs the 3D model, with the original texture.

  python tools/objects.py find apple,grocery           model names containing the word (in English)
  python tools/objects.py photo apple#foodWhole [side] PNG photo with transparent background (#state and :material are optional)
  python tools/objects.py sheet apple,garlic,...       several photos on one sheet, with the name below
  python tools/objects.py study mausoleum              ONE sheet with everything about a place or object: views, close-ups, colours, materials, theme
  python tools/objects.py place groceryGreekRevival    photo and textures of a building, to take colours and materials from
  python tools/objects.py table Ingredients            column names and 3 sample rows
  python tools/objects.py table Ingredients show=Name,Price [Field=v]   every row, only those columns
  Pose: apple@-90/6 (turn/tilt), in photo and sheet. Part of an object: chairDiningClub^-1/.40 (between heights, in metres) or ^-1/9/-9/-.13 (and depths)

The first time it reads every package and keeps an index in the "game" folder (about a minute).
For previews and reference. Inside the game, use UIManager.GetThumbnailImage: it takes the photo itself.
"""
import glob, io, os, pickle, re, struct, subprocess, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw
import ts3
MODL, MLOD, MATD, MTST = 0x01661233, 0x01D10F34, 0x01D0E75D, 0x02019972
VPXY, RIG, FTPT, OBJK, OBJD = 0x736884F1, 0x8EAF13DE, 0xD382BF57, 0x02DC343F, 0x319E4F1D  # VPXY and OBJK link the object name to the model
KINDS = {MODL, MLOD, MATD, MTST, ts3.DDS, ts3.XML}
_IX = None

def _one(p):
    n, k, m, c = {}, {}, {}, {}
    for e in ts3.index_(p):
        if e[0] == VPXY:
            b = ts3.read_resource(p, e); o = b.find(b'VPXY'); T = []
            if o > 0: o += 12 + struct.unpack_from('<I', b, o + 8)[0]; T = [struct.unpack_from('<IIQ', b, o + 4 + 16 * q) for q in range((len(b) - o - 4) // 16)]
            M = [t[2] for t in T if t[0] == MODL]
            for t in T:
                if M and t[0] in (RIG, FTPT): m.setdefault(t[2], M[0])
        elif e[0] in (OBJD, OBJK):
            b = ts3.read_resource(p, e); T = (OBJK if e[0] == OBJD else VPXY).to_bytes(4, 'little'); o = b.rfind(T)
            if o >= 0 and len(b) >= o + 16: c.setdefault((e[0], e[2]), struct.unpack_from('<Q', b, o + 8)[0])
        elif e[0] in KINDS: k[e[:3]] = (p,) + e
        elif e[0] == ts3.NMAP:
            try: b = ts3.read_resource(p, e); q, = struct.unpack_from('<I', b, 4); o = 8
            except Exception: continue
            for _ in range(q):
                i, l = struct.unpack_from('<QI', b, o); n[i] = b[o + 12:o + 12 + l].decode('utf-8', 'replace'); o += 12 + l
    return n, k, m, c

FILES = os.path.join(ts3.OUTPUT, 'objects.pkl')
def _build_index():
    root = ts3.game_folder(); L = [p for d in ('Game', 'GameData', 'EP*', 'SP*') for p in glob.glob(os.path.join(root, d, '**', '*.package'), recursive=True)]
    L.sort(key=lambda p: (0 if 'FullBuild' in p else 1 if 'DeltaBuild' in p and 'DeltaPackages' not in p else 2, p)); n, k, m, C = {}, {}, {}, {}
    with Pool(min(6, os.cpu_count() or 2)) as q:
        for a, b, c, d in q.imap(_one, L): n.update(a); k.update(b); m.update(c); C.update(d)
    for (t, i), j in C.items():  # catalogue object -> OBJK -> model
        if t == OBJD: m.setdefault(i, C.get((OBJK, j), j))
    os.makedirs(ts3.OUTPUT, exist_ok=True); pickle.dump((n, k, m), open(FILES + '.tmp', 'wb')); os.replace(FILES + '.tmp', FILES)

def index_():
    """(names, resources, models). Update packages beat the originals."""
    global _IX
    if not _IX:
        # in its own process: so any script can call it, with or without the __main__ guard
        if not os.path.exists(FILES): subprocess.run([sys.executable, os.path.abspath(__file__), 'index'], check=True)
        _IX = pickle.load(open(FILES, 'rb'))
    return _IX

_BY = {}
def _by_id():
    if not _BY:
        for q in index_()[1]: _BY.setdefault((q[0], q[2]), []).append(q)
    return _BY
def data(t, i, g=None):
    k = index_()[1]
    for c in ([(t, g, i)] if g is not None else []) + [(t, 0, i), (t, 1, i)] + _by_id().get((t, i), []):
        if c in k: e = k[c]; return ts3.read_resource(e[0], e[1:])
def find(word):
    """Only models that open in this install: the base game also carries names from expansions you may not have."""
    n, _, m = index_(); w = word.lower(); return sorted({n[i] for i in m if i in n and w and w in n[i].lower() and _by_id().get((MODL, m[i])) and not n[i].endswith('_ftp_autoGen') and '_ftp_' not in n[i]}, key=lambda s: (len(s), s))

# ---------- model ----------
def _rcol(b):
    v, pub, _, ne, ni = struct.unpack_from('<5I', b, 0); o = 20; le = lambda m, o: [struct.unpack_from('<QII', b, o + 16 * i) for i in range(m)]
    it = le(ni, o); ex = le(ne, o + 16 * ni); o += 16 * (ni + ne); return pub, [b[p:p + s] for p, s in (struct.unpack_from('<II', b, o + 8 * i) for i in range(ni))], ex, it
class _R:
    def __init__(s, b): s.pub, s.ch, s.ex, s.it = _rcol(b)
    def get_(s, r):
        """Follows a reference: returns (block bytes, owner) or the external key."""
        if not r: return None
        i, t = (r & 0x0FFFFFFF) - 1, r >> 28
        if t == 3: x = s.ex[i]; b = data(x[1], x[0], x[2]); return (_R(b).ch[0], _R(b)) if b and x[1] in (MODL, MLOD, MATD, MTST) else ('key', x)
        return s.ch[i + (s.pub if t == 1 else 0)], s
_F = {0: ('<f4', 1, 1), 1: ('<f4', 2, 1), 2: ('<f4', 3, 1), 3: ('<f4', 4, 1), 4: ('u1', 4, 1), 5: ('u1', 4, 255), 6: ('<i2', 2, 1), 7: ('<i2', 4, 1), 8: ('u1', 4, 255), 9: ('<i2', 2, 32767), 10: ('<i2', 4, 32767), 11: ('<u2', 2, 65535), 12: ('<u2', 4, 1), 15: ('<f2', 2, 1), 16: ('<f2', 4, 1)}
DIFFUSE, UV_SCALE, COLOR = 0x6CC0FD85, 0x420520E9, 0x637DAA05

def _material(pair, state):
    b, d = pair
    if b[:4] == b'MTST':
        v, name, r, q = struct.unpack_from('<4I', b, 4); L = [struct.unpack_from('<2I', b, 20 + 8 * i) for i in range(q)] if v < 0x300 else [struct.unpack_from('<2I', b, 20 + 12 * i) for i in range(q)]
        L = {e: m for m, e in L}; r = L.get(state) or L.get(0x2EA8FB98) or (list(L.values()) or [r])[0]; p = d.get_(r)
        if not p or p[0] == 'key': return {}
        b, d = p
    if b[:4] != b'MATD': return {}
    o = b.find(b'MTNF'); o = o if o > 0 else b.find(b'MTRL')
    if o < 0: return {}
    n, = struct.unpack_from('<I', b, o + 12); r = {'shader': struct.unpack_from('<I', b, 12)[0]}
    for i in range(n):
        h, t, c, of = struct.unpack_from('<4I', b, o + 16 + 16 * i)
        if t == 1: r[h] = struct.unpack_from('<%df' % c, b, o + of)
        elif t == 4:
            if c == 4:
                p = d.get_(struct.unpack_from('<I', b, o + of)[0]); r[h] = p[1] if p and p[0] == 'key' else None
            else: i_, t_, g_ = struct.unpack_from('<QII', b, o + of); r[h] = (i_, t_, g_)
    return r

def model_(name):
    """(resource, bytes) of an installed model, or (0, None). Same search for the photo and for the table's warning."""
    n, _, L = index_(); name = re.split('[#:]', name)[0]
    return next(((q, x) for q in [ts3.fnv64(name)] + [q for q, w in n.items() if w.lower() == name.lower()] for x in [data(MODL, L.get(q, q))] if x), (0, None))

def _above(P, y, ax=1):
    """What is left of the meshes above height y, cut clean: triangles that cross it are trimmed, not dropped."""
    O = []
    for p in P:
        K = [k for k in ('pos', 'uv', 'nrm') if p.get(k) is not None]; V = {k: list(p[k]) for k in K}; T = []
        for t in p['tri']:
            q = []
            for i in range(3):
                a, b = int(t[i]), int(t[(i + 1) % 3]); ya, yb = V['pos'][a][ax] - y, V['pos'][b][ax] - y
                if ya >= 0: q.append(a)
                if ya * yb < 0: f = ya / (ya - yb); [V[k].append(V[k][a] + (V[k][b] - V[k][a]) * f) for k in K]; q.append(len(V['pos']) - 1)
            T += [(q[0], q[i], q[i + 1]) for i in range(1, len(q) - 1)]
        if T: O.append(dict(p, tri=np.array(T), **{k: np.array(V[k]) for k in K}))
    return O
def slice_(P, lo, hi, ax=1):
    m = np.ones(3); m[ax] = -1; flip = lambda P: [dict(p, pos=p['pos'] * m) for p in P]; return flip(_above(flip(_above(P, lo, ax)), -hi, ax))

def meshes(name):
    """Parts of a model: vertices, uv, triangles and texture. name = model[#state][:material][^low/high[/back/front]]
    ^low/high keeps only what is between those heights, in metres: chairDiningQuaint^.5/9 is the back of the chair above the seat.
    /back/front also cuts in depth, for a part that goes down to the floor: the back of a chair with its rear legs."""
    if '^' in name:
        name, _, z = name.partition('^'); lo, hi, *q = map(float, z.split('/')); P = slice_(meshes(name), lo, hi); P = slice_(P, *q, 2) if q else P
        if not P: raise ValueError(f'nothing of {name} between {lo} and {hi} metres; its height is {size_of(name)[1]:.2f}')
        return P
    m = re.match(r'([^#:]+)(?:#([^:]+))?(?::(.+))?$', name); model, geo, mat = m.groups(); n, _, L = index_(); owner, b = model_(model)
    if not b: raise ValueError('model not found: ' + model + '. Either the name is wrong (search with "find") or it is from an expansion that is not installed')
    R = _R(b); lods = []
    for c in R.ch:
        if c[:4] == b'MLOD': lods.append((c, R))
        elif c[:4] == b'MODL':
            v, q = struct.unpack_from('<II', c, 4); o = 12 + 24 + (0 if v < 258 else 4 + 24 * struct.unpack_from('<I', c, 36)[0] + 8)
            for i in range(q):
                r, fl, lid, shadow = struct.unpack_from('<IIHH', c, o + 20 * i)
                if lid == 0 and not shadow:
                    p = R.get_(r)
                    if p and p[0] != 'key' and p[0][:4] == b'MLOD': lods.insert(0, p)
    if not lods: raise ValueError('model with no mesh: ' + model)
    pr = [0]; c, d = lods[0]; ver, n = struct.unpack_from('<II', c, 4); o = 12; output = []
    for _ in range(n):
        s = o + 4; o = s + struct.unpack_from('<I', c, o)[0]; _nm, mt, vf, vb, ib, pt, so, sv, si, mv, vc, pc = struct.unpack_from('<7I5i', c, s)
        if not (vf and vb and ib) or pt & 0xFF != 3: continue
        q = s + 48 + 24; sk, nj = struct.unpack_from('<II', c, q); q += 8 + 4 * nj; ms, ng = struct.unpack_from('<II', c, q); q += 8
        E = {struct.unpack_from('<I', c, q + 20 * i)[0]: struct.unpack_from('<4i', c, q + 20 * i + 4) for i in range(ng)} if ng < 200 else {}
        if geo and E:
            if ts3.fnv32(geo) not in E: continue
            si, mv, vc, pc = E[ts3.fnv32(geo)]
        F = d.get_(vf)[0]; step, q = struct.unpack_from('<ii', F, 8); V = d.get_(vb)[0][16:]; I = d.get_(ib)[0]; fl, = struct.unpack_from('<I', I, 8); I = I[16:]; t = '<i4' if fl & 2 else '<i2'
        ix = np.frombuffer(I[:len(I) // np.dtype(t).itemsize * np.dtype(t).itemsize], t).astype(np.int64); ix = (np.cumsum(ix) if fl & 1 else ix) & (0xFFFFFFFF if fl & 2 else 0xFFFF)
        tri = ix[si:si + pc * 3]; tri = tri[:len(tri) // 3 * 3].reshape(-1, 3)
        if not len(tri): continue
        a = np.frombuffer(V[so:so + (len(V) - so) // step * step], np.uint8).reshape(-1, step); k = int(tri.max()) + 1
        if k > len(a): continue
        a = a[:k]; x = dict(tri=tri)
        for u, ui, f, of in (struct.unpack_from('<4B', F, 20 + 4 * i) for i in range(q)):
            if f not in _F or (u, ui) not in ((0, 0), (1, 0), (2, 0)): continue
            t, w, dv = _F[f]; z = a[:, of:of + np.dtype(t).itemsize * w].copy().view(t).astype(float) / dv
            if u == 0:
                if f in (7, 12): e = z[:, 3:4].copy(); e[e == 0] = 511 if f == 12 else 512; z = z[:, :3] / e
                x['pos'] = z[:, :3]
            elif u == 1: x['nrm'] = z[:, [2, 1, 0]] * 2 - 1 if f in (4, 5, 8) else z[:, :3]
            else: x['uv'] = z[:, :2]; x['short'] = f in (6, 7)
        p = d.get_(mt); M = _material(p, ts3.fnv32(mat) if mat else 0) if p and p[0] != 'key' else {}; k = M.get(DIFFUSE)
        if k and not data(ts3.DDS, k[0]) or not k:      # no ready texture: it is recolourable, and the colour is in the model's preset
            if pr[0] == 0: pr[0] = _preset(L.get(owner, owner))
            k = (pr[0],) if pr[0] else k
            if not pr[0]: NO_COLOR.add(model)
        if 'pos' not in x or x['pos'].shape[1] < 3 or 'uv' not in x or not k: continue
        uv_scale = M.get(UV_SCALE); x['uv'] = x["uv"] * (uv_scale[0] if uv_scale else 1 / 32767. if x['short'] else 1); x['tex'] = k[0]; x['color'] = M.get(COLOR); output.append(x)
    if not output: raise ValueError('nothing to draw in ' + name)
    return output

NO_COLOR = set()      # models that came out grey: the game only colours them at run time
_T = {}
def texture(i):
    if i not in _T:
        b = data(ts3.DDS, i); _T[i] = Image.open(io.BytesIO(b)).convert('RGBA') if b else Image.new('RGBA', (4, 4), (150, 150, 150, 255))
    return _T[i]

def _hue(t, d):
    """The colour tweak the pattern stores: added to hue, saturation and brightness."""
    if not t or not d: return t
    a = np.asarray(t.convert('RGB').convert('HSV')).astype(float) / 255 + [float(q) for q in d.split(',')]; a[..., 0] %= 1
    q = Image.fromarray((a.clip(0, 1) * 255).round().astype(np.uint8), 'HSV').convert('RGB'); q.putalpha(t.getchannel('A')); return q
def _preset(i):
    """Texture of a recolourable object, built as the game does: each mask zone's colour, times the model's lighting, with the fixed details on top."""
    b = data(ts3.XML, i, 1); s = b.decode('utf-8', 'replace') if b else ''
    if 'Multiplier' not in s: return None
    val = lambda t: dict(re.findall(r'<value key="([^"]+)" value="([^"]*)"', t)); im = lambda v: (lambda b: Image.open(io.BytesIO(b)).convert('RGBA') if b else None)(data(ts3.DDS, int(v.split(':')[-1], 16)) if v and v.count(':') == 3 else None); num = lambda v: [float(q) for q in v.split(',')]
    G = val(s.split('<pattern')[0]); lighting = im(G.get('Multiplier'))
    if not lighting: return None
    w, h = lighting.size; arr = lambda q: np.asarray(q.resize((w, h), Image.BILINEAR)).astype(float) / 255; L = arr(lighting); mk = im(G.get('Mask')); M = arr(mk) if mk else np.dstack([np.ones((h, w)), np.zeros((h, w, 3))]); base = np.ones((h, w, 3)) * .8
    def side(t, rep):
        t = np.asarray(t).astype(float) / 255; y = (np.arange(h) * rep[1] / h * t.shape[0]).astype(int) % t.shape[0]; x = (np.arange(w) * rep[0] / w * t.shape[1]).astype(int) % t.shape[1]; return t[y][:, x]
    for body_ in re.findall(r'<pattern[^>]*variable="(Pattern [A-D])"[^>]*>(.*?)</pattern>', s, re.S):
        z, v = body_[0], val(body_[1]); k = 'ABCD'.index(z[-1]); rep = (num(G.get(z + ' Tiling', '1,1')) + [1])[:2]
        if G.get(z + ' Enabled', 'True') == 'False' or k == 3 and not (mk and 'Pattern D' in G): continue
        background = _hue(im(v.get('Background Image')), v.get('HSVShift Bg')); c = np.array(num(v.get('Color') or v.get('Color 0') or '1,1,1,1')[:3]); T = side(background, rep)[..., :3] if background else np.ones((h, w, 3)) * c
        zones = im(v.get('rgbmask'))
        if zones:
            Q = side(zones, rep)
            for j in range(3):
                q, e = f'{j + 1}', Q[..., j:j + 1]; f = _hue(im(v.get('Channel ' + q)), v.get('HSVShift ' + q))
                if v.get('Channel ' + q + ' Enabled', 'true').lower() == 'false': continue
                if v.get('Color ' + q): T = T * (1 - e) + np.array(num(v['Color ' + q])[:3]) * e
                elif f: f = side(f, rep); e = e * f[..., 3:]; T = T * (1 - e) + f[..., :3] * e
        base = base * (1 - M[..., k:k + 1]) + T * M[..., k:k + 1]
    C = base * L[..., :3]; o = im(G.get('Overlay'))
    if o: O = arr(o); C = C * (1 - O[..., 3:]) + O[..., :3] * O[..., 3:]
    return Image.fromarray((np.dstack([C, np.ones((h, w))]).clip(0, 1) * 255).round().astype(np.uint8), 'RGBA')

def _rotate(turn, tip_over=0, roll_=0):
    a, b, c = np.radians([turn, tip_over, roll_]); ca, sa, cb, sb, cc, sc = np.cos(a), np.sin(a), np.cos(b), np.sin(b), np.cos(c), np.sin(c)
    return np.array([[ca, 0, sa], [0, 1, 0], [-sa, 0, ca]]) @ np.array([[1, 0, 0], [0, cb, -sb], [0, sb, cb]]) @ np.array([[cc, -sc, 0], [sc, cc, 0], [0, 0, 1]])
def photo(name, side=256, turn=-28, tilt=24, lighting=1.0, margin=.04):
    """Photo of the object with a transparent background, light from above and left like the interface. turn and tilt in degrees."""
    return render(meshes(name), side, turn, tilt, lighting, margin)

def on_floor(name, side=256, lighting=1.05, color=(16, 22, 46), turn=-28, tilt=24):
    """(photo with the shadow the model itself casts on the floor, mask of the object only). It is what grounds it: the shadow has the shape of its base."""
    from PIL import ImageFilter
    def walk(s, x, y): t = Image.new('L', s.size); t.paste(s, (x, y)); return t      # what leaves one side does not come back on the other
    P = meshes(name); R = _rotate(0, tilt) @ _rotate(turn); V = np.vstack([q['pos'][q['tri'].ravel()] for q in P]); floor, tall = V[:, 1].min(), np.ptp(V[:, 1]); B = V[V[:, 1] < floor + .12 * tall].copy(); B[:, 1] = floor; U = np.vstack([V, B]) @ R.T; mn, mx = U.min(0)[:2], U.max(0)[:2]; m = (mn + mx) / 2; r = (mx - mn).max() * .72;      # the floor shadow also fits in the frame
    Q = (*(m - r), *(m + r)); F = []
    for q in P:
        t = q['tri'][(q['pos'][q['tri']][:, :, 1] < floor + .12 * tall).any(1)]
        if len(t): z = dict(q); z['pos'] = q['pos'].copy(); z['pos'][:, 1] = floor; z['tri'] = t; z['tex'] = Image.new('RGBA', (4, 4), (0, 0, 0, 255)); F.append(z)
    im = render(P, side, turn, tilt, lighting, picture_frame=Q)
    if im.getchannel('A').getbbox():      # a dark object gets more light until it reads at small size
        a = np.asarray(im).astype(float); v = a[a[..., 3] > 200][:, :3] @ [.299, .587, .114]; k = float(np.percentile(v, 80)) if len(v) else 200
        if k < 105: im = render(P, side, turn, tilt, lighting * min(1.5, 105 / max(k, 1)), picture_frame=Q)
    g = im.copy()
    if F: s = render(F, side, turn, tilt, picture_frame=Q).getchannel('A'); a = sum(k * np.asarray(walk(s, round(side * d), round(side * d * 1.1)).filter(ImageFilter.GaussianBlur(side * b)), float) for k, d, b in ((.5, .006, .012), (.38, .02, .035))); g = Image.fromarray(np.dstack([np.full(a.shape, v) for v in color] + [np.clip(a, 0, 255)]).astype(np.uint8), 'RGBA'); g.alpha_composite(im)
    return g, im.getchannel('A')

def size_of(name):
    """(width, height, depth) of the object, in game metres."""
    v = np.vstack([p['pos'] for p in meshes(name)]); return v.max(0) - v.min(0)
def place(name, x=0, y=0, z=0, turn=0, tip_over=0, roll_=0, scale=1.0):
    """An object inside a scene, centred on x,y,z. Join several and pass them to render()."""
    M = meshes(name); v = np.vstack([p['pos'] for p in M]); c = (v.max(0) + v.min(0)) / 2; R = _rotate(turn, tip_over, roll_); r = []
    for p in M: q = dict(p); q['pos'] = (p['pos'] - c) * scale @ R.T + [x, y, z]; q['nrm'] = p['nrm'] @ R.T if p.get('nrm') is not None else None; r.append(q)
    return r
def block(x0, y0, z0, x1, y1, z1, tex, rep=1.0):
    """Plank or plain box with a texture (PIL) applied, to build a crate, tray, counter."""
    r = []; V = np.array([[x, y, z] for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], float); l = max(x1 - x0, y1 - y0, z1 - z0)
    for f, n, a, b in (([0, 1, 3, 2], (-1, 0, 0), 2, 1), ([4, 6, 7, 5], (1, 0, 0), 2, 1), ([0, 4, 5, 1], (0, -1, 0), 0, 2), ([2, 3, 7, 6], (0, 1, 0), 0, 2), ([0, 2, 6, 4], (0, 0, -1), 0, 1), ([1, 5, 7, 3], (0, 0, 1), 0, 1)):
        P = V[f]; r.append({'pos': P, 'tri': np.array([[0, 1, 2], [0, 2, 3]]), 'uv': np.stack([P[:, a], P[:, b]], 1) / l * rep + (x0 * 7.3 + y0 * 3.1) % 1, 'nrm': np.tile(np.array(n, float), (4, 1)), 'tex': tex})
    return r

def _smudge(a, radius):
    r = max(1, round(radius))
    for ax in (0, 1, 0, 1): c = np.cumsum(np.pad(a, [(r + 1, r) if q == ax else (0, 0) for q in (0, 1)], mode='edge'), ax, dtype=float); n = a.shape[ax]; a = (np.take(c, range(2 * r + 1, n + 2 * r + 1), ax) - np.take(c, range(n), ax)) / (2 * r + 1)
    return a

def render(P, side=256, turn=-28, tilt=24, lighting=1.0, margin=.04, shadow=.55, picture_frame=None, buffers=False):
    """Draws meshes already in place: light from above and left, own shadow and darkening where one thing touches another.
    picture_frame = (x0, y0, x1, y1) in metres, on screen, so several photos come out at the same scale."""
    S = side * 2; R = _rotate(0, tilt) @ _rotate(turn)
    U = [p['pos'] @ R.T for p in P]; J = np.vstack([u[p['tri'].ravel()] for u, p in zip(U, P)]); mn, mx = J.min(0), J.max(0)
    if picture_frame: mn[:2], mx[:2] = picture_frame[:2], picture_frame[2:]
    e = S * (1 - 2 * margin) / max(mx[0] - mn[0], mx[1] - mn[1], 1e-6); cx, cy = (mn + mx)[:2] / 2
    Z = np.full((S, S), -1e9); C = np.zeros((S, S, 3)); K = np.zeros((S, S)); G = np.zeros((S, S, 3)); I = np.full((S, S), -1); L = np.array([-.45, .72, .53]); L = L / np.linalg.norm(L)
    for u, p in zip(U, P):
        T = p['tex'] if isinstance(p['tex'], Image.Image) else texture(p['tex']); T = T.convert('RGBA'); t = max(1, max(T.size) // 1024); T = np.asarray(T if t == 1 else T.resize((T.width // t, T.height // t), 1)).astype(float); th, tw = T.shape[:2]; X = np.stack([(u[:, 0] - cx) * e + S / 2, S / 2 - (u[:, 1] - cy) * e], 1); N = p.get('nrm'); N = N @ R.T if N is not None else None
        for tri in p['tri']:
            a, b, c = X[tri]; dt = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
            if abs(dt) < 1e-9: continue
            x0, y0 = np.maximum(np.floor(np.min([a, b, c], 0)).astype(int), 0); x1, y1 = np.minimum(np.ceil(np.max([a, b, c], 0)).astype(int) + 1, S)
            if x0 >= x1 or y0 >= y1: continue
            yy, xx = np.mgrid[y0:y1, x0:x1] + .5; w1 = ((xx - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (yy - a[1])) / dt; w2 = ((b[0] - a[0]) * (yy - a[1]) - (xx - a[0]) * (b[1] - a[1])) / dt; w0 = 1 - w1 - w2; m = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
            if not m.any(): continue
            W = np.stack([w0, w1, w2], -1)[m]; z = W @ u[tri][:, 2]; sy, sx = np.nonzero(m); sy += y0; sx += x0; uv = W @ p['uv'][tri]; fx = (uv[:, 0] % 1) * tw - .5; fy = (uv[:, 1] % 1) * th - .5; ix, iy = np.floor(fx).astype(int), np.floor(fy).astype(int); q, r = (fx - ix)[:, None], (fy - iy)[:, None]
            color = (T[iy % th, ix % tw] * (1 - q) + T[iy % th, (ix + 1) % tw] * q) * (1 - r) + (T[(iy + 1) % th, ix % tw] * (1 - q) + T[(iy + 1) % th, (ix + 1) % tw] * q) * r
            ok = (z > Z[sy, sx]) & (color[:, 3] > 110)
            if not ok.any(): continue
            n = W @ N[tri] if N is not None else np.broadcast_to(np.cross(u[tri[1]] - u[tri[0]], u[tri[2]] - u[tri[0]]), (len(W), 3)); n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); n = np.where(n[:, 2:3] < 0, n * [1, 1, -1], n)
            l = (.62 + .62 * np.clip(n @ L, 0, 1) + .10 * np.clip(n[:, 1], 0, 1)) * lighting; br = np.clip(n @ (L + [0, 0, 1]) / np.linalg.norm(L + [0, 0, 1]), 0, 1) ** 34 * 26
            C[sy[ok], sx[ok]] = (color[:, :3] * l[:, None] + br[:, None])[ok]; Z[sy[ok], sx[ok]] = z[ok]; K[sy[ok], sx[ok]] = 1; G[sy[ok], sx[ok]] = n[ok]; I[sy[ok], sx[ok]] = p.get('id', 0)
    if buffers: return Z * e, G, K > 0, I      # depth in points, normal, covered, which part
    # contact darkening: what is behind or under a close neighbour gets less light
    if shadow and len(P) > 1:
        q = np.where(K > 0, Z, np.nan); f0, f1 = np.nanmin(q), np.nanmax(q); q = np.where(K > 0, (Z - f0) / max(1e-9, f1 - f0), 0); depth = f1 - f0; o = np.zeros_like(q)
        for radius, weight in ((S / 90, .5), (S / 34, .5)):
            g = lambda a: _smudge(a, radius); m = g(q * K) / np.maximum(g(K), 1e-3); o += weight * np.clip((m - q) * depth * e / (radius * 1.6), 0, 1)
        # cast shadow: the same depth shifted away from the light
        d = np.zeros_like(q)
        for k in range(1, 9): j = int(k * S / 150); h = np.pad(q * depth * e * K, ((j, 0), (int(j * .62), 0)))[:S, :S]; d = np.maximum(d, np.clip((h - q * depth * e - k * S / 150 * .75) / (S / 120), 0, 1))
        d = _smudge(d, S / 200); C = C * (1 - shadow * np.clip(o * 1.15 + d * .55, 0, 1))[..., None]
    im = np.dstack([C * K[..., None], K * 255]).reshape(side, 2, side, 2, 4).mean((1, 3)); al = im[..., 3:] / 255; im[..., :3] = np.where(al > 0, im[..., :3] / np.maximum(al, 1e-6), 0)
    return Image.fromarray(np.clip(im, 0, 255).round().astype(np.uint8), 'RGBA')

def drawing(models, side=300, lit=None, turn=-28, tilt=20):
    """The blue line drawing of the game's own diagrams, made from real models: navy outline, pale blue faces, the part being changed lit up.
    models = list of 'model' or (model, x, y, z, turn) in metres; without a position they stand side by side. lit = index, 'all' or None.
    Returns (image, mask of the faces without the lines). The mask makes a tab icon: icons.icon(mask, ...)."""
    from PIL import ImageFilter
    from sculptor import hx, ramp
    P = []; x = 0
    for k, m in enumerate(models):
        if isinstance(m, str): n, t, _ = (*pose(m)[:2], 0) if '@' in m else (m, 0, 0); s = size_of(n); w = abs(np.cos(np.radians(t))) * s[0] + abs(np.sin(np.radians(t))) * s[2]; q = (n, x + w / 2, s[1] / 2, 0, t); x += w * 1.18
        else: q = (*m, *(0,) * (5 - len(m)))
        P += [dict(r, id=k) for r in place(*q)]
    Z, N, K, I = render(P, side, turn, tilt, margin=.09, buffers=True); S = side * 2; E = ~K & False
    for ax in (0, 1):      # a line where the depth jumps, the surface folds or another part begins
        for step in (1, -1): r = lambda a: np.roll(a, step, ax); E |= K & (~r(K) | (I != r(I)) | (Z - r(Z) > S / 70) | ((N * r(N)).sum(-1) < .72) & (Z >= r(Z)))
    e = Image.fromarray((E * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)); e = np.asarray(e.filter(ImageFilter.GaussianBlur(.7)), float) / 255; e = np.clip(e * 1.25, 0, 1)
    l = np.clip(N @ (np.array([-.45, .72, .53]) / .999), 0, 1); on = K & (I == lit) if isinstance(lit, int) else K & (lit == 'all')
    face = np.where(on[..., None], ramp(l, [0, .5, 1], ['a9d8fb', 'd5f1ff', 'f4fdff']), ramp(l, [0, .5, 1], ['6f8bd6', '8fa9e8', 'b9cdf8'])); line = np.where(on[..., None], hx('0b469f'), hx('1c2f7c'))
    c = face * (1 - e[..., None]) + line * e[..., None]; im = Image.fromarray(np.dstack([c.clip(0, 255), K * 255]).astype(np.uint8), 'RGBA')
    if on.any():
        m = Image.fromarray((on * 255).astype(np.uint8)); g = Image.new('RGBA', im.size)
        for r, color, k in ((S / 34, (70, 205, 255), 1.5), (S / 110, (225, 250, 255), 1.6)): a = m.filter(ImageFilter.GaussianBlur(r)).point(lambda v, k=k: min(255, round(v * k))); h = Image.new('RGBA', im.size, color); h.putalpha(a); g.alpha_composite(h)
        g.alpha_composite(im); im = g
    # icon mask: thin legs grow until they read at 27 points, and only a line well inside a face is cut out
    k = Image.fromarray((K * 255).astype(np.uint8)); w = 2 * (S // 100) + 1; inner = np.asarray(k.filter(ImageFilter.MinFilter(w + 4)), float) / 255; cut_ = np.asarray(Image.fromarray((E * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(w)), float) / 255
    k = np.asarray(k.filter(ImageFilter.MaxFilter(w)), float) * (1 - inner * cut_); return im.resize((side, side), Image.LANCZOS), Image.fromarray(k.astype(np.uint8)).resize((side, side), Image.LANCZOS)

def scene(floor, things, side=1500, tilt=33, lighting=1.3, wall=()):
    """A whole place seen from the front (room, shop, workshop), with a contact shadow on each object.
    floor = scenery blocks: block(...) + block(...)
    things = {name: (model, x, z, turn)} on the floor; {name: (model, x, z, turn, height, scale)} on a counter or wall (list those in wall so the shadow falls on it).
    Returns (image, {name: (x, y) of the top, in image points}, function giving the image of one object only, for the selected glow).
    Metres: treadmill 0.8 x 2.3; counter 1 x 0.8. One light and the same turn for siblings; standing objects face the viewer."""
    from PIL import ImageFilter, ImageChops
    S, O = {}, {}
    for n, v in things.items(): m, x, z, g, y, e = (*v, *(0, None, 1.)[len(v) - 3:]); t = size_of(m) * e; S[n] = place(m, x, t[1] / 2 + .03 if y is None else y, z, g, scale=e); O[n] = (x, t[1] + .03 if y is None else y + t[1] / 2, z)
    R = _rotate(0, tilt) @ _rotate(0); T = [p for q in S.values() for p in q]; V = np.vstack([p['pos'] for p in list(floor) + T]) @ R.T; mn, mx = V.min(0)[:2], V.max(0)[:2]; c = (mn + mx) / 2; r = (mx - mn).max() / 2; Q = (*(c - r), *(c + r)); photo_ = lambda P, l: render(P, side, 0, tilt, l, 0, 0, picture_frame=Q); F = []
    for n, q in S.items():
        if len(things[n]) > 4 and things[n][4] is not None: continue
        y0 = min(p['pos'][:, 1].min() for p in q); al = np.ptp(np.concatenate([p['pos'][:, 1] for p in q]))
        for p in q:
            t = p['tri'][(p['pos'][p['tri']][:, :, 1] < y0 + .12 * al).any(1)]
            if len(t): F.append(dict(p, tri=t, pos=p['pos'] * [1, 0, 1] + [0, .035, 0], tex=Image.new('RGBA', (4, 4), (0, 0, 0, 255))))
    im = photo_(list(floor), lighting); al = im.getchannel('A')
    def falls(m, steps):
        for d, b, k in steps: s = ImageChops.multiply(ImageChops.offset(m, d // 2, d).filter(ImageFilter.GaussianBlur(b)), al).point(lambda v: round(v * k)); im.alpha_composite(Image.merge('RGBA', [Image.new('L', im.size, v) for v in (16, 22, 46)] + [s]))
    if F: falls(photo_(F, 1).getchannel('A'), ((4, 3, .6), (11, 9, .34)))
    if wall: falls(photo_([p for n in wall for p in S[n]], 1).getchannel('A'), ((4, 2, .5), (7, 5, .3)))
    im.alpha_composite(photo_(T, lighting)); b = im.getbbox(); e = side / (2 * r); tops = {n: (np.array(v) @ R.T)[:2] for n, v in O.items()}
    return im.crop(b), {n: (float((v[0] - Q[0]) * e - b[0]), float((Q[3] - v[1]) * e - b[1])) for n, v in tops.items()}, lambda n: photo_(S[n], lighting).crop(b)

def _view(a): return photo(a[0], a[1], a[2], a[3], 1.15)
def study(name, folder):
    """One sheet to understand a place or object before turning it into a screen: views, close-ups, colours by how much they show, materials."""
    import factory; J = [(name, 900, 0, 6), (name, 620, -35, 14), (name, 620, 145, 14)]; meshes(name)
    if __name__ == '__main__':
        with Pool(3) as p: A, B, C = p.map(_view, J)
    else: A, B, C = map(_view, J)
    if re.split('[#:^]', name)[0] in NO_COLOR: print('WARNING part of it comes out grey: its textures are not in this install. Take the shapes from it and the colours from another place')
    b = A.getbbox(); w, h = b[2] - b[0], b[3] - b[1]; cx = (b[0] + b[2]) / 2; q = min(w, h) * .5; S = Image.new('RGB', (1840, 1330), (176, 206, 238)); d = ImageDraw.Draw(S)
    S.paste(A, (0, 0), A); S.paste(B, (910, 0), B); C = C.resize((300, 300), Image.LANCZOS); S.paste(C, (1530, 20), C)
    for k, (t, y) in enumerate((('close-up: ground', b[3] - q * .72), ('close-up: middle', (b[1] + b[3] - q * .72) / 2), ('close-up: top', b[1]))): z = A.crop((int(cx - q / 2), int(y), int(cx + q / 2), int(y + q * .72))).resize((440, 317), Image.LANCZOS); S.paste(z, (910 + 0 if k == 0 else 1370 if k == 1 else 910, 640 if k < 2 else 990), z); d.text(((910, 1370, 910)[k], (626, 626, 976)[k]), t, fill=(11, 36, 110))
    v = np.concatenate([np.asarray(i).reshape(-1, 4) for i in (A, B)]); v = v[v[:, 3] > 200]; g = Image.fromarray(v[: len(v) // 400 * 400, :3].reshape(-1, 400, 3)).quantize(10, Image.MEDIANCUT); P = g.getpalette(); n = len(v); L = sorted(((c / n, tuple(P[3 * i:3 * i + 3])) for c, i in g.getcolors()), reverse=True)
    for k, (f, c) in enumerate(L): x = 10 + k * 89; d.rectangle([x, 915, x + 82, 985], fill=c); d.text((x, 988), '%02x%02x%02x  %d%%' % (*c, round(f * 100)), fill=(11, 36, 110))
    T = {}
    for m in meshes(name):
        a, b_, c = (m['pos'][m['tri'][:, i]] for i in range(3)); k = m['tex'] if isinstance(m['tex'], int) else id(m['tex']); T.setdefault(k, [0, m['tex']])[0] += np.linalg.norm(np.cross(b_ - a, c - a), axis=1).sum()
    for k, (s, t) in enumerate([q for q in sorted(T.values(), key=lambda q: -q[0]) if (q[1] if isinstance(q[1], Image.Image) else texture(q[1])).width >= 32][:4]): t = (t if isinstance(t, Image.Image) else texture(t)).convert('RGB'); t.thumbnail((210, 290)); S.paste(t, (10 + k * 222, 1020))
    p = os.path.join(folder, re.sub(r'\W', '_', name) + '_study.png'); S.save(p); t = factory.colors_of_pixels(v.astype(float)); print('saved to', p); print('size in metres:', ' x '.join(f'{q:.1f}' for q in size_of(name)), '| theme, already readable:', str(t).replace("'", '"'))
    print('now write 4 to 6 signs that make it recognisable and give each one a job on the screen (guide/2-screens.md, Creative)'); return p

def table(name, filters=()):
    """Rows of a game XML table as dictionaries."""
    b = data(ts3.XML, ts3.fnv64(name)); t = b.decode('utf-8', 'replace') if b else ''; rows = [dict(re.findall(r'<([\w.]+)>([^<]*)</', l)) for l in re.findall(r'<(\w+)>\s*(?=<\w+>[^<]*</)(.*?)</\1>', t, re.S) for l in l[1:]]
    return [l for l in rows if any(l.values()) and all(l.get(k, '').lower() == v.lower() for k, v in filters)]

def pose(n):
    """'FishTuna@-90/6' -> (name, turn, tilt)."""
    n, _, z = n.partition('@'); z = [float(v) for v in z.split('/')] if z else [-28, 24]; return n, z[0], (z + [24])[1]
def _safe(a):
    try: q = pose(a[0]); f = photo(q[0], a[1], *q[1:]); return a[0], 'comes out grey, no colour saved in the model: pick another object' if re.split('[#:^]', q[0])[0] in NO_COLOR else f
    except Exception as e: return a[0], str(e)
def sheet(names, side=160, columns=8):
    index_()
    v = [(n, side) for n in names if n]
    if __name__ == '__main__':
        with Pool(min(6, len(v))) as p: R = p.map(_safe, v)
    else: R = [_safe(q) for q in v]            # called from another script: new processes would run that script again
    S = Image.new('RGB', (min(columns, len(R)) * (side + 8), (len(R) + columns - 1) // columns * (side + 22)), (176, 206, 238)); d = ImageDraw.Draw(S)
    for i, (n, f) in enumerate(R):
        x, y = i % columns * (side + 8) + 4, i // columns * (side + 22) + 4
        if isinstance(f, str): print('no photo:', n, '-', f)
        else: S.paste(f, (x, y), f)
        d.text((x, y + side + 2), n if len(n) < 27 else n[:12] + '...' + n[-11:], fill=(11, 36, 110))
    return S

if __name__ == '__main__':
    c, a = (sys.argv + [''])[1], sys.argv[2:]; folder = os.path.join(ts3.OUTPUT, 'photos'); os.makedirs(folder, exist_ok=True); file_ = lambda n: os.path.join(folder, re.sub(r'[#:]', '_', n) + '.png')
    if c == 'index': _build_index()
    elif c == 'find' and a:
        for w in a[0].split(','): L = find(w.strip()); print('%s: %d' % (w, len(L))); print('  ' + ', '.join(L[:60]))
    elif c == 'photo' and a: q = pose(a[0]); a[0] = q[0]; photo(q[0], int(a[1]) if len(a) > 1 else 512, *q[1:]).save(file_(a[0])); print('saved to', file_(a[0]), *(['- WARNING: no colour saved in the model, comes out grey. Pick another object'] if NO_COLOR else []))
    elif c == 'sheet' and a: p = os.path.join(folder, 'sheet.png'); sheet(a[0].split(',')).save(p); print('saved to', p)
    elif c == 'study' and a: study(a[0], folder)
    elif c == 'place' and a:
        photo(a[0], 1000, 30, 14).save(file_(a[0])); print('saved to', file_(a[0])); T = {m['tex'] for m in meshes(a[0]) if isinstance(m['tex'], int)}; S = Image.new('RGB', (4 * 260, (len(T) + 3) // 4 * 280), (40, 44, 60)); d = ImageDraw.Draw(S)
        for i, t in enumerate(sorted(T)): f = texture(t).convert('RGB'); f.thumbnail((256, 256)); S.paste(f, (i % 4 * 260, i // 4 * 280)); d.text((i % 4 * 260 + 3, i // 4 * 280 + 262), index_()[0].get(t, hex(t))[-40:], fill='white')
        S.save(file_(a[0] + '_textures')); print('saved to', file_(a[0] + '_textures'))
    elif c == '--test':      # the kit's own examples depend on these; no expansion has the last one
        assert model_('apple#foodWhole')[1] and model_('lettuce')[1] and not model_('noSuchModel#x')[1]; print('objects ok')
    elif c == 'table' and a:
        if not table(a[0]): b = data(ts3.XML, ts3.fnv64(a[0])); q = a[0].lower()[:4]; sys.exit(f'"{a[0]}" ' + ('exists but has no rows' if b else 'is not a game table') + '. Similar: ' + (', '.join(n for n in sorted({index_()[0].get(k[2], '') for k in index_()[1] if k[0] == ts3.XML}) if q in n.lower() and table(n)) or 'none') + '. Also try the activity instead of the object (Fishing, not Fish)')
        show = next((f[5:].split(',') for f in a[1:] if f.startswith('show=')), None); L = table(a[0], [f.split('=', 1) for f in a[1:] if not f.startswith('show=')])
        if not show and len(L) > 3: print(f'{len(L)} rows. Columns: ' + ', '.join(dict.fromkeys(k for l in L for k in l)) + '\nEvery row, only what matters: show=Column,Column\nSample:'); L = L[:3]
        missing = [k for k in show or [] if not any(k in l for l in L)]; missing and print('no such column: ' + ', '.join(missing))
        for l in L:      # the table carries content from expansions that may not be installed
            m = [v.strip() for k, v in l.items() if k.lower().startswith('model') and v.strip() and not model_(v.strip())[1]]
            print(' | '.join('%s=%s' % (k, v.strip()[:120] or '(empty)') for k, v in l.items() if (k in show if show else v.strip())) + (f' | MODEL NOT INSTALLED: {m[0]}' if m else ''))
    else: print(__doc__)
