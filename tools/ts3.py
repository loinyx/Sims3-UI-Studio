"""Reads and writes The Sims 3 packages and fetches the original interface pieces from the installed game.

  python tools/ts3.py layouts [filter]      names of the game's layouts
  python tools/ts3.py layout NAME           saves the XML and shows the window tree
  python tools/ts3.py screen NAME [all]     draws the original screen (all = also what starts hidden)
  python tools/ts3.py path NAME             how the original screen is built: layers, sizes and pieces. Start here
  python tools/ts3.py sheet NAME            sheet with every texture of the layout, with id and size
  python tools/ts3.py texture ID [ID...]    saves the textures as PNG (the start of the id is enough)
  python tools/ts3.py measure ID            size, corners and colours of the texture, read pixel by pixel
  python tools/ts3.py name "A,B" [lang]     official in-game names (en by default; es, pt-br or a hex code)
  python tools/ts3.py fonts                 the game's text styles and their ids
  python tools/ts3.py dlls                  extracts the game's libraries, to read and compile against
  python tools/ts3.py api CLASS [filter]    public members of a game class, with types (run dlls first)
  python tools/ts3.py open FILE.package     lists the resources of a package
  python tools/ts3.py help TOOL             every function of a tool, with its parameters

The game folder comes from the TS3 variable or from the game.txt file next to this script.
Everything that comes out of the game goes to the "game" folder. It is EA material: use it to measure, do not share it.
"""
import glob, io, os, re, struct, sys, pickle
import xml.etree.ElementTree as ET
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
OUTPUT = os.path.join(os.path.dirname(HERE), 'game')
PNG, DDS, LAYO, XML, S3SA, NMAP, CSS, STBL = 0x2F7D0004, 0x00B2D882, 0x025C95B6, 0x0333406C, 0x073FAA07, 0x0166038C, 0x025C90A6, 0x220557DA

def _fnv(s, h, p, m):
    for c in s.lower().encode(): h = (h * p) & m; h ^= c
    return h
def fnv64(s): return _fnv(s, 0xCBF29CE484222325, 0x100000001B3, 2**64 - 1)
def fnv32(s): return _fnv(s, 0x811C9DC5, 0x1000193, 2**32 - 1)

# ---------- DBPF ----------
def index_(path_of):
    """[(type, group, instance, position, size, compressed)]"""
    with open(path_of, 'rb') as f:
        h = f.read(96)
        if h[:4] != b'DBPF': raise ValueError('not a TS3 package: ' + path_of)
        n, = struct.unpack_from('<I', h, 0x24); size, = struct.unpack_from('<I', h, 0x2C); pos, = struct.unpack_from('<I', h, 0x40)
        f.seek(pos); b = f.read(size)
    fl, = struct.unpack_from('<I', b, 0); o = 4; fixed = [None] * 3
    for i in range(3):
        if fl >> i & 1: fixed[i], = struct.unpack_from('<I', b, o); o += 4
    r = []
    for _ in range(n):
        v = []
        for i in range(3):
            if fixed[i] is None: v.append(struct.unpack_from('<I', b, o)[0]); o += 4
            else: v.append(fixed[i])
        lo, p, s, _m, comp = struct.unpack_from('<IIIIHxx', b, o); o += 20
        r.append((v[0], v[1], v[2] << 32 | lo, p, s & 0x7FFFFFFF, comp == 0xFFFF))
    return r

def _decompress(s):
    p = 6 if s[0] & 0x80 else 5; d = bytearray()
    while p < len(s):
        a = s[p]; p += 1; c = 0
        if a < 0x80: b = s[p]; p += 1; n = a & 3; de = ((a & 0x60) << 3) + b + 1; c = ((a & 0x1C) >> 2) + 3
        elif a < 0xC0: b, e = s[p:p+2]; p += 2; n = b >> 6; de = ((b & 63) << 8) + e + 1; c = (a & 63) + 4
        elif a < 0xE0: b, e, g = s[p:p+3]; p += 3; n = a & 3; de = ((a & 16) << 12) + (b << 8) + e + 1; c = ((a & 12) << 6) + g + 5
        elif a < 0xFC: n = ((a & 31) << 2) + 4
        else: n = a & 3
        d += s[p:p+n]; p += n
        for _ in range(c): d.append(d[-de])
        if a >= 0xFC: break
    return bytes(d)

def read_resource(path_of, e):
    with open(path_of, 'rb') as f: f.seek(e[3]); b = f.read(e[4])
    return _decompress(b) if e[5] else b

def write_package(path_of, resources, names=()):
    """resources: [(type, group, instance, bytes)]. names: texts whose FNV64 is the instance."""
    resources = list(resources)
    if names: resources.append((NMAP, 0, 0, struct.pack('<II', 1, len(names)) + b''.join(struct.pack('<QI', fnv64(n), len(n.encode())) + n.encode() for n in names)))
    keys_ = [r[:3] for r in resources]
    if len(set(keys_)) != len(keys_): raise ValueError('repeated resource in the package')
    body_ = bytearray(); ix = bytearray(struct.pack('<I', 0))
    for t, g, i, b in resources:
        ix += struct.pack('<IIIIIIIHH', t, g, i >> 32, i & 0xFFFFFFFF, 96 + len(body_), len(b) | 0x80000000, len(b), 0, 1); body_ += b
    h = bytearray(96); h[:4] = b'DBPF'
    for o, v in ((4, 2), (0x24, len(resources)), (0x2C, len(ix)), (0x3C, 3), (0x40, 96 + len(body_))): struct.pack_into('<I', h, o, v)
    with open(path_of, 'wb') as f: f.write(bytes(h) + bytes(body_) + bytes(ix))

def wrap_dll(dll):
    """DLL -> S3SA resource (0x073FAA07)"""
    n = -(-len(dll) // 512)
    return b'\1' + struct.pack('<I', 0x2BC4F79F) + bytes(64) + struct.pack('<H', n) + bytes(8 * n) + dll.ljust(n * 512, b'\0')

def unwrap_dll(b):
    o = 5 + (struct.unpack_from('<i', b, 1)[0] * 2 if b[0] > 1 else 0) + (4 if b[0] > 1 else 0)
    o += 64; c, = struct.unpack_from('<H', b, o); o += 2; t = b[o:o + c * 8]; d = b[o + c * 8:]; L = len(t)
    s = sum(struct.unpack(f'<{c}Q', t)) & (L - 1); r = bytearray(c * 512); k = 0
    for i in range(c):
        if t[i * 8] & 1: continue
        for j in range(512): x = d[k + j]; r[i * 512 + j] = x ^ t[s]; s = (s + x) % L
        k += 512
    return bytes(r)

# ---------- installed game ----------
def game_folder():
    p = os.environ.get('TS3', ''); f = os.path.join(HERE, 'game.txt')
    if not p and os.path.exists(f): p = open(f, encoding='utf-8-sig').read().strip()
    if not os.path.exists(os.path.join(p, 'Game', 'Bin', 'UI', 'UI.package')):
        sys.exit('Write in tools/game.txt the folder of The Sims 3 (the one with "Game" and "GameData").')
    return p

def output(*p):
    c = os.path.join(OUTPUT, *p); os.makedirs(os.path.dirname(c), exist_ok=True); return c

_IX = None
def _full_index():
    global _IX
    if _IX is None:
        c = output('index.pkl')
        if os.path.exists(c):
            with open(c, 'rb') as f: _IX = pickle.load(f)          # file made by this script
        else:
            g = game_folder(); _IX = {}
            for p in [os.path.join(g, 'Game', 'Bin', 'UI', 'UI.package')] + sorted(glob.glob(os.path.join(g, 'GameData', 'Shared', 'Packages', '*.package'))):
                for e in index_(p):
                    if e[0] in (PNG, DDS, LAYO, CSS): _IX.setdefault((e[0], e[2]), (p, e))
            with open(c, 'wb') as f: pickle.dump(_IX, f)
    return _IX

def _phrases(b):
    """Text table (STBL): {key: text}."""
    n, = struct.unpack_from('<I', b, 7); o = 17; r = {}
    for _ in range(n): k, l = struct.unpack_from('<QI', b, o); r[k] = b[o + 12:o + 12 + 2 * l].decode('utf-16-le', 'replace'); o += 12 + 2 * l
    return r

LANGUAGE = {'en': 0x00, 'es': 0x13, 'pt': 0x11, 'pt-br': 0x11}      # others: the number the game uses, in hex
def names(english, language='en'):
    """What the game calls each thing: {English text: [official names in the language]}. Never guess or translate a name yourself."""
    to_ = LANGUAGE[language.lower()] if language.lower() in LANGUAGE else int(language, 16); c = output('names_%02x.pkl' % to_)
    if os.path.exists(c):
        with open(c, 'rb') as f: T = pickle.load(f)          # file made by this script
    else:
        A, B = {}, {}; L = glob.glob(os.path.join(game_folder(), '**', '*.package'), recursive=True)
        for p in sorted(L, key=lambda p: ('DeltaPackages' in p, 'Delta' in p, p)):      # the newest patch wins
            for e in index_(p):
                if e[0] == STBL and e[2] >> 56 in (0, to_): (A if e[2] >> 56 == 0 else B).update(_phrases(read_resource(p, e)))
        T = {}; B = B if to_ else A      # English is the source itself
        for k, v in A.items():
            if k in B and len(v) < 60 and B[k].strip() and B[k] not in T.setdefault(v.strip().lower(), []): T[v.strip().lower()].append(B[k])
        with open(c, 'wb') as f: pickle.dump(T, f)
    f = lambda n: next((T[q] for q in (n, n[:-1] if n.endswith('s') else n, n[:-2] if n.endswith('es') else n, n + 's') if q in T), [])
    return {n: f(n.strip().lower()) for n in english}, T

def help(module):
    """Every function of a tool, with its parameters and the first line of what it does, without opening the code."""
    import ast
    p = os.path.join(HERE, module.replace('.py', '') + '.py')
    if not os.path.exists(p): sys.exit('tools: ' + ', '.join(sorted(f[:-3] for f in os.listdir(HERE) if f.endswith('.py'))))
    def row(f, m=''): d = (ast.get_docstring(f) or '').split('\n')[0]; return f'{m}{f.name}({ast.unparse(f.args)})' + (f'  # {d[:150]}' if d else '')
    for q in ast.parse(open(p, encoding='utf-8').read()).body:
        if isinstance(q, ast.FunctionDef) and q.name[0] != '_' and q.name != 'self_test': print(row(q))
        elif isinstance(q, ast.ClassDef): print(f'class {q.name}'); [print(row(f, '  .')) for f in q.body if isinstance(f, ast.FunctionDef) and (f.name[0] != '_' or f.name == '__init__')]

def texture(id):
    """Original game image. Takes the whole id, its start or the type:group:instance key."""
    id = id.split(':')[-1].lower().replace('0x', ''); ix = _full_index()
    found_f = [k for k in ix if k[0] in (PNG, DDS) and ('%016x' % k[1]).startswith(id)]
    if len({k[1] for k in found_f}) != 1: raise KeyError(f'{id}: {len(found_f)} textures start with this')
    return Image.open(io.BytesIO(read_resource(*ix[max(found_f)]))).convert('RGBA')

def layout_names():
    g = os.path.join(game_folder(), 'Game', 'Bin', 'UI', 'UI.package'); n = {}
    for e in index_(g):
        if e[0] == NMAP:
            b = read_resource(g, e); o = 8
            for _ in range(struct.unpack_from('<I', b, 4)[0]): i, l = struct.unpack_from('<QI', b, o); o += 12; n[i] = b[o:o+l].decode('latin1'); o += l
    return {i: n.get(i, '%016X' % i) for t, i in _full_index() if t == LAYO}

def game_layout(name):
    ix = _full_index(); i = fnv64(name) if (LAYO, fnv64(name)) in ix else int(name, 16)
    return read_resource(*ix[(LAYO, i)]).decode('utf-8-sig')

def prop(o, name):
    for p in o.findall('prop'):
        if p.get('name') == name: return p

def anchor_of(o):
    """SimpleLayout: 4 left, 8 right, 1 top, 2 bottom, added up. Says which edge the Area is counted from."""
    p = prop(o, 'WinProcs')
    for q in (p.findall('object') if p is not None else []):
        if q.get('cls') == 'SimpleLayout' and prop(q, 'Anchor') is not None: return int(prop(q, 'Anchor').get('value'))
        if q.get('cls') == 'CenterInParentLayout': return 16
    return 0

def windows(xml, screen=(1024, 768)):
    """Walks a layout: (object, level, x, y, width, height), already in screen position with anchors resolved."""
    def axis_map(a, b, T, start, end):
        if start and end: return a, T + b
        if end: return T + a, T + b
        return a, b
    def walk(o, n, x, y, W, H):
        a = prop(o, 'Area'); a = [float(v) for v in a.get('value').split(',')] if a is not None else [0] * 4; k = anchor_of(o)
        x0, x1 = axis_map(a[0], a[2], W, k & 4, k & 8); y0, y1 = axis_map(a[1], a[3], H, k & 1, k & 2)
        if k == 16: x0, x1, y0, y1 = (W - a[2] + a[0]) / 2, (W + a[2] - a[0]) / 2, (H - a[3] + a[1]) / 2, (H + a[3] - a[1]) / 2
        yield o, n, x + x0, y + y0, x1 - x0, y1 - y0
        f = prop(o, 'Children')
        for c in (f.findall('object') if f is not None else []): yield from walk(c, n + 1, x + x0, y + y0, x1 - x0, y1 - y0)
    for o in ET.fromstring(xml.lstrip('\ufeff')).findall('object'): yield from walk(o, 0, 0, 0, *screen)

def stretch(t, w, h):
    """How the game stretches frames: fixed corners, one third on each side."""
    if t.size == (w, h): return t
    a, b = min(t.width // 3, w // 2), min(t.height // 3, h // 2)
    round_f = w == h and t.width == t.height <= 80 and t.getpixel((t.width // 10,) * 2)[3] < 20
    if round_f: return t.resize((w, h), Image.LANCZOS)          # orbs and round buttons scale evenly
    if a < 2 or b < 2 or w < 2 * a or h < 2 * b or max(t.size) < 20: return t.resize((max(1, w), max(1, h)), Image.BILINEAR)
    g = Image.new('RGBA', (w, h))
    for s0, s1, d0, d1 in ((0, a, 0, a), (a, t.width - a, a, w - a), (t.width - a, t.width, w - a, w)):
        for u0, u1, v0, v1 in ((0, b, 0, b), (b, t.height - b, b, h - b), (t.height - b, t.height, h - b, h)):
            if d1 > d0 and v1 > v0: g.paste(t.crop((s0, u0, s1, u1)).resize((d1 - d0, v1 - v0), Image.BILINEAR), (d0, v0))
    return g

def shrink(t, w, h, a=(24, 60, 80, 40)):
    """Frame made smaller than the original: real size corners (a = left, top, right, bottom) and the middle tightens gradually, so the curve gets no point."""
    import numpy as np
    if w >= t.width and h >= t.height: return stretch(t, w, h)
    v = np.asarray(t.convert('RGBA')).astype(np.float32); v = np.dstack([v[..., :3] * v[..., 3:] / 255, v[..., 3]])
    def m(n, N, x, y): z = min(1, n * .45 / (x + y)); x, y = x * z, y * z; d = np.arange(n) + .5; q = np.clip((d - x) / (n - x - y), 0, 1); return (d + (N - n) * (q - np.sin(2 * np.pi * q) / (2 * np.pi)) - .5).astype(np.float32)
    def axis_map(v, p, ax): p = np.clip(p, 0, v.shape[ax] - 1); i = np.minimum(np.floor(p).astype(int), v.shape[ax] - 2); f = (p - i).reshape([-1 if k == ax else 1 for k in range(3)]); return np.take(v, i, ax) * (1 - f) + np.take(v, i + 1, ax) * f
    g = axis_map(axis_map(v, m(w, t.width, a[0], a[2]), 1), m(h, t.height, a[1], a[3]), 0); return Image.fromarray(np.clip(np.dstack([g[..., :3] * 255 / np.maximum(g[..., 3:], 1e-3), g[..., 3]]), 0, 255).astype('uint8'), 'RGBA')

def draw(xml, get_=None, everything=False, limit=(1024, 768)):
    """Draws a layout without opening the game. get_(id) = where the image comes from. What the script adds at run time does not show."""
    im = Image.new('RGBA', limit, (92, 96, 88, 255)); d = ImageDraw.Draw(im); hidden = None
    for o, n, x, y, w, h in windows(xml, limit):
        if hidden is not None and n > hidden: continue
        hidden = None; f = prop(o, 'WindowFlags')
        if n and not everything and f is not None and not int(f.get('value'), 16) & 1: hidden = n; continue
        if not (0 < w < 2100 and 0 < h < 1600): continue
        for q in images(o)[:1]:
            try: t = stretch((get_ or texture)(q), round(w), round(h))
            except Exception: continue
            c = Image.new('RGBA', im.size); c.paste(t, (round(x), round(y))); im.alpha_composite(c)
        if o.get('cls') == 'Text' and w > 20: color = prop(o, 'TextColor'); t = prop(o, 'Caption'); t = t.get('value') if t is not None else ''; d.text((x + 2, y + 1), t if t and ':' not in t else 'Text', fill='#' + (color.get('value')[-6:] if color is not None else '0b246e'))
    return im.convert('RGB')

def screen(name, everything=False, limit=(1024, 768)):
    """The original screen, drawn from the layout."""
    return draw(game_layout(name), None, everything, limit)

def images(o):
    """Image ids of this window, without the children's."""
    r = []
    for n in ('FillDrawable', 'ButtonDrawable', 'DialogDrawable'):
        p = prop(o, n)
        if p is not None: r += re.findall(r'key="[0-9a-fA-F]{8}:[0-9a-fA-F]{8}:([0-9a-fA-F]{16})"', ET.tostring(p, 'unicode'))
    return list(dict.fromkeys(r))

def sheet(name):
    v = list(dict.fromkeys(i for j in windows(game_layout(name)) for i in images(j[0]))); f = []
    for i in v:
        try: f.append((i, texture(i)))
        except Exception as e: print('no image', i, e)
    x = y = 8; tall = 0; S = Image.new('RGBA', (1600, 8000), (112, 100, 84, 255)); d = ImageDraw.Draw(S)
    for i, im in f:
        t = im.copy(); t.thumbnail((500, 400)); w = max(t.width, 110)
        if x + w > 1590: x = 8; y += tall + 26; tall = 0
        S.alpha_composite(t, (x, y)); d.text((x, y + t.height + 2), i, fill='white'); d.text((x, y + t.height + 12), '%dx%d' % im.size, fill='yellow'); x += w + 12; tall = max(tall, t.height)
    return S.crop((0, 0, 1600, y + tall + 34)).convert('RGB')

def measure_texture(id):
    import numpy as np
    im = texture(id); a = np.asarray(im); h, w = a.shape[:2]; print(f'{id}: {w}x{h}, visible part {im.getchannel("A").point(lambda v: 255 * (v > 8)).getbbox()}')
    def row(v, name):
        print(name); n = len(v); marks = sorted({*range(min(8, n)), *range(max(0, n - 8), n), *(round(n * k / 10) for k in range(10))})
        for k in marks: print('  %4d  %5.1f%%  #%02x%02x%02x  alpha %3d' % (k, 100 * k / max(1, n - 1), *v[k]))
    row(a[h // 2], 'left to right, through the middle'); row(a[:, w // 2], 'top to bottom, through the middle')
    v = a[..., 3] > 128; rows = np.where(v.any(1))[0]
    if len(rows):
        print('outline (first and last visible column): the corner radius comes from here')
        for y in sorted({*rows[:14], *rows[-14:], *rows[::max(1, len(rows) // 12)]}): c = np.where(v[y])[0]; print(f'  y {y:4d}: {c[0]} to {c[-1]}')

def pieces(name):
    """Frame and content pieces of an original screen: {start of id: [(order, x, y, w, h, visible)]}. Higher order = on top."""
    r = {}; hidden = None
    for i, (o, n, x, y, w, h) in enumerate(windows(game_layout(name))):
        if hidden is not None and n <= hidden: hidden = None
        f = prop(o, 'WindowFlags')
        if n and hidden is None and f is not None and not int(f.get('value'), 16) & 1: hidden = n
        for q in images(o)[:1]: r.setdefault(q[:8], []).append((i, round(x), round(y), round(w), round(h), hidden is None))
    return r

def of_buttons(name):
    """Pieces of each button on the screen: normal, disabled, hover, pressed and, if any, selected (the active tab lives here)."""
    r = {}
    for o, n, x, y, w, h in windows(game_layout(name)):
        L = [q[:8] for q in images(o)[:8]]
        if 'Button' in (o.get('cls') or '') and L: r.setdefault(tuple(L), []).append((prop(o, 'ControlID').get('value'), round(w), round(h)))
    return r

def path_of(name):
    """Assembly sheet: the original screen, numbered, next to its pieces in stacking order."""
    im = screen(name); d = ImageDraw.Draw(im); P = sorted(pieces(name).items(), key=lambda v: v[1][0][0]); print(f'{name}: in layout order (what comes later sits on top, inside the same window)'); C = []
    for k, (q, v) in enumerate(P, 1):
        try: t = texture(q)
        except KeyError: continue
        print(f'{k:3} {q}  piece {t.width}x{t.height}  ' + '; '.join(f'x{x} y{y} {w}x{h}' + ('' if s else ' (only in another state)') for _, x, y, w, h, s in v[:5]) + (f'; {len(v) - 5} more' if len(v) > 5 else ''))
        x, y = v[0][1:3]; d.rectangle([x, y, x + 15, y + 11], fill=(255, 250, 200)); d.text((x + 2, y), str(k), fill=(160, 20, 20)); C.append((k, t))
    print('buttons, with the pieces of each state (normal, disabled, hover, pressed, selected...):')
    for L, v in of_buttons(name).items(): print('   ', ' '.join(L), ' ', '; '.join(f'{i} {w}x{h}' for i, w, h in v[:3]) + (f'; {len(v) - 3} more' if len(v) > 3 else ''))
    S = Image.new('RGB', (im.width + 420, max(im.height, 1100)), (150, 160, 170)); S.paste(im, (0, 0)); e = ImageDraw.Draw(S); x, y, m = im.width + 10, 10, 0
    for k, t in C:
        t = t.copy(); t.thumbnail((190, 150)); 
        if x + t.width > S.width - 8: x, y, m = im.width + 10, y + m + 20, 0
        S.paste(t, (x, y), t); e.text((x, y + t.height + 2), str(k), fill=0); x += max(t.width, 26) + 10; m = max(m, t.height)
    return S.crop((0, 0, S.width, min(S.height, max(im.height, y + m + 24))))

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); c, a = (sys.argv[1] if len(sys.argv) > 1 else ''), sys.argv[2:]
    if c == 'layouts': print('\n'.join(n for n in sorted(layout_names().values()) if not a or a[0].lower() in n.lower()))
    elif c == 'layout' and a:
        x = game_layout(a[0]); p = output('layouts', a[0] + '.xml'); open(p, 'w', encoding='utf-8').write(x); print('saved to', p)
        for o, n, px, py, w, h in windows(x):
            v = lambda k: prop(o, k).get('value') if prop(o, k) is not None else ''
            print('  ' * n + f"{o.get('cls')} {v('ControlID')} x{px:g} y{py:g} {w:g}x{h:g} font={v('TextFont')} {v('Caption')} {' '.join(i[:8] for i in images(o)[:4])}")
    elif c == 'api' and a:
        import subprocess
        ps = r'''$d='%s'; $h=[ResolveEventHandler]{param($s,$e) $n=$e.Name.Split(',')[0]; $f=Join-Path $d ($n+'.dll'); if($n -ne 'mscorlib' -and (Test-Path $f)){[Reflection.Assembly]::ReflectionOnlyLoadFrom($f)}else{[Reflection.Assembly]::ReflectionOnlyLoad($e.Name)}}
[AppDomain]::CurrentDomain.add_ReflectionOnlyAssemblyResolve($h)
foreach($f in Get-ChildItem $d -Filter *.dll){ if($f.Name -like 'mscorlib*' -or $f.Name -like 'System*'){continue}; try{$a=[Reflection.Assembly]::ReflectionOnlyLoadFrom($f.FullName); try{$t=$a.GetTypes()}catch [Reflection.ReflectionTypeLoadException]{$t=$_.Exception.Types}; foreach($x in $t){ if($x -and $x.Name -eq '%s'){ '== '+$x.FullName+'  ('+$f.Name+')'; try{foreach($m in $x.GetMembers('Public,Instance,Static,DeclaredOnly')){$m.ToString()}}catch{$_.Exception.Message} } } }catch{} }''' % (os.path.join(OUTPUT, 'dll').replace("'", "''"), re.sub(r'\W', '', a[0]))
        r = subprocess.run(['powershell', '-NoProfile', '-Command', ps], capture_output=True, text=True, encoding='utf-8', errors='replace').stdout.splitlines()
        r = [l for l in r if l.startswith('==') or len(a) < 2 or a[1].lower() in l.lower()]; print('\n'.join(r) or 'class not found (run: python tools/ts3.py dlls)')
    elif c == 'screen' and a: p = output('screens', a[0] + '.png'); screen(a[0], len(a) > 1).save(p); print('saved to', p)
    elif c == 'path' and a: p = output('paths', a[0] + '.png'); path_of(a[0]).save(p); print('saved to', p)
    elif c == 'sheet' and a: p = output('sheets', a[0] + '.png'); sheet(a[0]).save(p); print('saved to', p)
    elif c == 'texture' and a:
        for i in a: p = output('textures', i.split(':')[-1] + '.png'); im = texture(i); im.save(p); print(p, im.size)
    elif c == 'measure' and a: measure_texture(a[0])
    elif c == 'help' and a: help(a[0])
    elif c == 'name' and a:
        r, T = names(a[0].split(','), a[-1] if len(a) > 1 else 'en')
        for n, v in r.items(): q = n.strip().lower(); print(f'{n}: ' + (' | '.join(v[:4]) if v else 'no exact match for this text. Similar: ' + ('; '.join(f'{k} = {t[0]}' for k, t in sorted(T.items(), key=lambda i: len(i[0])) if q in k and len(k) < 40)[:300] or 'none')))
    elif c == 'fonts':
        for (t, i), v in _full_index().items():
            if t == CSS and i == 0xEA0C17EFAF46548E: print(read_resource(*v).decode('utf-8', 'replace'))
    elif c == 'dlls':
        for p in ('gameplay', 'scripts', 'simcore'):
            f = os.path.join(game_folder(), 'Game', 'Bin', p + '.package')
            for e in index_(f):
                if e[0] != S3SA: continue
                d = unwrap_dll(read_resource(f, e)); i = d.find(b'O\0r\0i\0g\0i\0n\0a\0l\0F\0i\0l\0e\0n\0a\0m\0e\0'); m = re.match(r'[\w.]+', d[i+34:i+200].decode('utf-16-le', 'ignore')) if i > 0 else None
                n = output('dll', m[0] if m else f'{p}_{e[2]:016x}.dll'); open(n, 'wb').write(d); print(n, len(d))
    elif c == 'open' and a:
        for e in index_(a[0]): b = read_resource(a[0], e); print('%08X %08X %016X %9d  %s' % (*e[:3], len(b), b[:12]))
    else: print(__doc__)
