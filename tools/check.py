"""Checks a UI package and draws its preview from it, without opening the game.

  python tools/check.py MY.package                        layout errors and preview
  python tools/check.py MY.package --photo screenshot.png   preview over a game screenshot (UI scale 100%)
  python tools/check.py MY.package --zoom x,y,w,h         crop magnified 4x, to look at seams
  python tools/check.py MY.package --states               sheet with every button in every state
  python tools/check.py MY.package --scenes scenes.json   the whole screen in each situation (empty, full, long text...)
  python tools/check.py MY.package --script MOD.cs        compares the script ids with the layout ids
  python tools/check.py MY.package --reference HUDScrapbook       also accept the colors of this original screen
  python tools/check.py MY.package --reference place:grocery      accept the material colors of this building or object
  python tools/check.py --side MINE.png ID                your texture next to the game original, at 4x

scenes.json: {"Empty": {"0x7E570100": {"visible": false}, "0x7E570002": {"text": "Nothing here"}, "0x7E570010": {"state": "selected"},
             "0x7E570020": {"image": "photo.png"}}, "Full": {}}   states: normal, disabled, hover, pressed, selected
"""
import argparse, io, json, os, re, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import ts3

def open_package(p): return {e[:3]: ts3.read_resource(p, e) for e in ts3.index_(p)}

def errors_in(rec):
    r = []; png = {k[2]: Image.open(io.BytesIO(b)).size for k, b in rec.items() if k[0] == ts3.PNG}
    layouts = {k: b.decode('utf-8-sig') for k, b in rec.items() if k[0] == ts3.LAYO}
    if not layouts: r.append('the package has no layout (0x025C95B6)')
    for k, xml in layouts.items():
        seen = set()
        if max(map(len, xml.split('\n'))) > 1300: r.append('layout has a line that is too long: put one element per line')
        for o, n, x, y, w, h in ts3.windows(xml):
            id = ts3.prop(o, 'ControlID').get('value'); onde = f'window {id}'
            if int(id, 16) in seen: r.append(onde + ': repeated id')
            seen.add(int(id, 16))
            for i in ts3.images(o):
                i = int(i, 16)
                if i in png:
                    if abs(png[i][0] - w) > .6 or abs(png[i][1] - h) > .6: r.append(f'{onde}: image {png[i][0]}x{png[i][1]} in a {w:g}x{h:g} area; it will stretch')
                elif (ts3.PNG, i) not in ts3._full_index(): r.append(f'{onde}: image {i:016x} is not in the package or the game')
            f = ts3.prop(o, 'Caption')
            if o.get('cls') == 'Text' and f is not None and h < 14: r.append(onde + ': text in an area that is too short (under 14)')
    return r

_PAL = None; REFERENCE = []
def off_palette(im):
    """How much of the image uses colors that the original panels do not have (0 to 1)."""
    global _PAL
    if _PAL is None:
        c = []
        for i in ('e0ed38c3', '57b55d94', 'ea3bde17', '144e813f', 'dde09700', '416d061a', '74767973'):
            a = np.asarray(ts3.texture(i)); v = a[a[..., 3] > 200][:, :3]; c.append(np.unique(v // 12, axis=0))
        for name in REFERENCE:
            if name.startswith('place:'):      # materials of a game building or object, in light and shade
                import objects
                for i in {id(m['tex']): m['tex'] for m in objects.meshes(name[6:])}.values():
                    a = np.asarray((i if isinstance(i, Image.Image) else objects.texture(i)).convert('RGBA').resize((64, 64))).astype(float); v = a[a[..., 3] > 200][:, :3]
                    if len(v): c += [np.unique((np.clip(v * k, 0, 255)).astype(int) // 12, axis=0) for k in (.35, .55, .75, 1, 1.15, 1.3)]
                continue
            try: J = list(ts3.windows(ts3.game_layout(name)))
            except Exception: sys.exit(f'color reference "{name}" is not a game screen. For an object or building, write place:{name}')
            for i in {i for j in J for i in ts3.images(j[0])}:
                try: a = np.asarray(ts3.texture(i))
                except Exception: continue
                v = a[a[..., 3] > 200][:, :3]; c += [np.unique(v // 12, axis=0)] if len(v) else []
        c.append(np.array([[255, 255, 255], [203, 231, 255], [31, 44, 98], [30, 52, 120], [214, 250, 255], [15, 115, 200], [48, 83, 155]]) // 12); c.append(np.array([[63, 208, 74], [46, 149, 54], [98, 217, 107], [163, 233, 168], [54, 180, 64], [130, 225, 137]]) // 12); _PAL = np.unique(np.concatenate(c), axis=0) * 12. + 6
    a = np.asarray(im.convert('RGBA')); v = a[a[..., 3] > 200][:, :3].astype(float)
    if len(v) < 20: return 0.
    u, n = np.unique(v // 12, axis=0, return_counts=True); u = u * 12 + 6; return float(sum(k for q, k in zip(u, n) if np.sqrt(((_PAL - q) ** 2).sum(1)).min() > 34) / n.sum())

def _luma(c): c = np.asarray(c, float) / 255; c = np.where(c <= .03928, c / 12.92, ((c + .055) / 1.055) ** 2.4); return c @ [.2126, .7152, .0722]
def _name(rec, i):
    import finish; return finish.names(rec).get(i, f'{i:016x}')
def warnings(rec):
    """Things the game accepts but the eye notices. Fix or explain each one."""
    r = []; png = {k[2]: Image.open(io.BytesIO(b)).convert('RGBA') for k, b in rec.items() if k[0] == ts3.PNG}; screen = None; seen_f = set()
    for k, b in rec.items():
        if k[0] != ts3.LAYO: continue
        js = list(ts3.windows(b.decode('utf-8-sig'))); stack_ = []; siblings = {}
        for o, n, x, y, w, h in js:
            id = ts3.prop(o, 'ControlID').get('value'); onde = f'window {id}'; stack_ = stack_[:n]
            if stack_ and stack_[-1][2] > 0 and (x < stack_[-1][0] - 1 or y < stack_[-1][1] - 1 or x + w > stack_[-1][0] + stack_[-1][2] + 1 or y + h > stack_[-1][1] + stack_[-1][3] + 1): r.append(onde + ': goes outside its parent window and may be clipped')
            stack_.append((x, y, w, h)); btn = 'Button' in (o.get('cls') or '')
            if btn:
                if min(w, h) < 24: r.append(f'{onde}: button of {w:g}x{h:g}; under 24 is hard to hit')
                siblings.setdefault((n, w, h), []).append((x, y, id)); im = [int(i, 16) for i in re.findall(r'key="[0-9a-fA-F]{8}:[0-9a-fA-F]{8}:([0-9a-fA-F]{16})"', ts3.ET.tostring(ts3.prop(o, 'ButtonDrawable'), 'unicode'))[:8]]
                if im and im[0] in png and png[im[0]].getchannel('A').getextrema()[1] < 8: continue      # click zone with no art: the highlight comes from another window
                if len(im) >= 4 and im[0] in png and tuple(im[:4]) not in seen_f:
                    seen_f.add(tuple(im[:4]))
                    for q, name in ((1, 'disabled'), (2, 'hover'), (3, 'pressed')):
                        if im[q] == im[0] or im[q] in png and png[im[q]].size == png[im[0]].size and np.abs(np.asarray(png[im[q]], float) - np.asarray(png[im[0]], float)).mean() < 1.2: r.append(f'{onde}: "{name}" same as normal; the button looks dead')
                if len(im) >= 4 and im[1] in png and im[2] in png and png[im[1]].size == png[im[2]].size:   # both over what is behind, light and medium
                    dif = []
                    for bg in ((236, 228, 206), (120, 150, 200)):
                        A = [np.asarray(Image.alpha_composite(Image.new('RGBA', png[im[1]].size, bg + (255,)), png[im[u]]).convert('RGB'), float) for u in (1, 2)]; m = np.asarray(png[im[2]])[..., 3] > 60; dif.append(np.abs(A[0] - A[1])[m].mean() if m.any() else 99)
                    if min(dif) < 9: r.append(f'{onde}: "disabled" and "hover" almost the same')
            c = ts3.prop(o, 'Caption')
            if o.get('cls') == 'Text' and c is not None and c.get('value'):
                pt = PT.get(int(ts3.prop(o, 'TextFont').get('value'), 0), 12); width_ = _font(pt).getlength(c.get('value'))
                li, fits = breaks(c.get('value'), _font(pt), w), max(1, int(h // (pt * 1.6)))
                if len(li) > fits or max(map(_font(pt).getlength, li)) > w + 1: r.append(f'{onde}: text cut off "{c.get("value")[:40]}": needs {len(li)} line(s) and {fits} fit (width {width_:.0f}, has {w:g})')
                screen = screen or preview(rec); q = np.asarray(screen.convert('RGB').crop((max(0, round(x)), max(0, round(y)), max(1, round(x + w)), max(1, round(y + h))))).reshape(-1, 3)
                if len(q):
                    t = ts3.prop(o, 'TextColor').get('value')[-6:]; a, f = _luma([int(t[i:i+2], 16) for i in (0, 2, 4)]), _luma(np.median(q, 0)); ct = (max(a, f) + .05) / (min(a, f) + .05)
                    if ct < 4.5: r.append(f'{onde}: text contrast {ct:.1f}; the minimum is 4.5')
        for g in siblings.values():
            for e, name in ((0, 'column'), (1, 'row')):
                v = sorted({p[e] for p in g}); q = [f'identical buttons almost aligned in the {name}: {a:g} and {b:g}' for a, b in zip(v, v[1:]) if 0 < b - a <= 3]; r += q if len(q) < 4 else [f'{len(g)} identical buttons spread in the {name}, {len(q)} almost aligned: say in PROJECT.md if it is on purpose']
    names = {k[2]: k for k in rec}
    for i, im in png.items():
        if _name(rec, i).endswith('_photo'): continue      # photo of a game object: its own color
        f = off_palette(im)
        if f > .12: r.append(f'image {_name(rec, i)}: {f:.0%} in colors the game panels do not use')
    return r

def script(rec, font_=None):
    """What keeps the mod from opening: missing script, missing tuning XML, script id that is not in the layout."""
    r = []; t = [k[0] for k in rec]
    if ts3.S3SA not in t: return ['the package has no script: it is only the drawing, not a finished mod']
    if ts3.XML not in t: r.append('the tuning XML is missing: without it the game does not load the class')
    if font_:
        c = '\n'.join(open(f, encoding='utf-8-sig').read() for f in ([font_] if isinstance(font_, str) else font_)); ns = re.search(r'namespace\s+([\w.]+)', c); inst = {k[2] for k in rec if k[0] == ts3.XML}; cl = re.findall(r'class\s+(\w+)', c)
        if ns and not any(ts3.fnv64(ns[1] + '.' + q) in inst for q in cl): r.append('no XML is named "%s.%s"' % (ns[1], cl[0] if cl else 'Class'))
        if 'Tunable' not in c: r.append('missing the [Tunable] variable and [assembly: Tunable]')
        ids = {int(ts3.prop(j[0], 'ControlID').get('value'), 16) for k, b in rec.items() if k[0] == ts3.LAYO for j in ts3.windows(b.decode('utf-8-sig'))}; v = {}
        for n, e in re.findall(r'\b(k\w+)\s*=\s*([\w\s+]+?)\s*[,;]', c):
            try: v[n] = sum(v[p] if p in v else int(p, 0) for p in map(str.strip, e.split('+')))
            except ValueError: pass
        band = {i >> 16 for i in ids if i}
        for n, i in v.items():
            if i >> 16 in band and i not in ids: r.append('%s = 0x%08X is not in the layout' % (n, i))
    return r

STATE = {'normal': 0, 'disabled': 1, 'hover': 2, 'pressed': 3, 'selected': 4}
def apply(rec, changes, base='.'):
    """The package as it would look with these changes: {id: {visible, text, state, image}}. Also returns the ids that do not exist."""
    r = dict(rec); changes = {int(k, 0): v for k, v in changes.items() if k[:1].isdigit()}; missing_ids = set(changes)
    for k, b in rec.items():
        if k[0] != ts3.LAYO: continue
        raiz = ts3.ET.fromstring(b.decode('utf-8-sig'))
        for o in raiz.iter('object'):
            c = ts3.prop(o, 'ControlID'); m = changes.get(int(c.get('value'), 16)) if c is not None else None
            if m is None: continue
            missing_ids.discard(int(c.get('value'), 16)); f = ts3.prop(o, 'WindowFlags')
            if 'visible' in m: f.set('value', '0x%08x' % (int(f.get('value'), 16) & ~1 | bool(m['visible'])))
            if 'text' in m and ts3.prop(o, 'Caption') is not None: ts3.prop(o, 'Caption').set('value', m['text'])
            if 'state' in m:
                v = [q for q in o.iter('value') if q.get('type') == 'image'][:8]
                if len(v) == 8 and v[STATE[m['state']]].get('key'): v[0].set('key', v[STATE[m['state']]].get('key'))
            if 'image' in m:
                i = ts3.fnv64('scene:' + m['image']); a = [float(q) for q in ts3.prop(o, 'Area').get('value').split(',')]; w, h = round(a[2] - a[0]), round(a[3] - a[1]); g = Image.open(os.path.join(base, m['image'])).convert('RGBA'); g.thumbnail((w, h), Image.LANCZOS); t = Image.new('RGBA', (w, h)); t.paste(g, ((w - g.width) // 2, (h - g.height) // 2)); s = io.BytesIO(); t.save(s, 'PNG'); r[(ts3.PNG, 0, i)] = s.getvalue()
                q = next((q for q in o.iter('prop') if q.get('name') == 'Image' and q.get('key') is not None), None)
                if q is not None: q.set('key', '2f7d0004:00000000:%016x' % i)
        r[k] = ts3.ET.tostring(raiz, 'unicode').encode()
    return r, missing_ids

def scenes(rec, arq, photo=None):
    """The whole screen in each situation described in the JSON, side by side."""
    I = []
    for name, changes in json.load(open(arq, encoding='utf-8')).items():
        if isinstance(changes, str): continue        # "does not apply: reason"
        r, missing_ids = apply(rec, changes, os.path.dirname(os.path.abspath(arq))); I.append((name, preview(r, photo)))
        for q in missing_ids: print('WARNING scene "%s": window 0x%08X does not exist' % (name, q))
    return sheet(I)

def sheet(I, limit=2400):
    w, h = max(i.width for _, i in I), max(i.height for _, i in I); col = min(len(I), max(1, limit // w)); S = Image.new('RGBA', (col * (w + 12), -(-len(I) // col) * (h + 34)), (30, 40, 70, 255)); d = ImageDraw.Draw(S)
    for n, (name, i) in enumerate(I): x, y = n % col * (w + 12), n // col * (h + 34); d.text((x + 8, y + 7), name, fill='white', font=_font(12)); S.paste(i, (x, y + 30))
    return S

def states(rec):
    """One row per different button, with the 8 states in game order."""
    png = {k[2]: b for k, b in rec.items() if k[0] == ts3.PNG}; L = {}
    for k, b in rec.items():
        if k[0] != ts3.LAYO: continue
        for o, *_ in ts3.windows(b.decode('utf-8-sig')):
            p = ts3.prop(o, 'ButtonDrawable')
            if p is not None:
                v = [int(i or '0', 16) for i in re.findall(r'<value type="image" key="(?:[0-9a-fA-F]{8}:[0-9a-fA-F]{8}:)?([0-9a-fA-F]{16})?"', ts3.ET.tostring(p, 'unicode'))[:8]]
                if any(v): L.setdefault(tuple(v), ts3.prop(o, 'ControlID').get('value'))
    ab = lambda i: Image.open(io.BytesIO(png[i])).convert('RGBA') if i in png else ts3.texture('%016x' % i)
    li = [(id, [ab(i) if i else None for i in v]) for v, id in L.items()]; w = max([90] + [t.width for _, l in li for t in l if t]) + 10; S = Image.new('RGBA', (90 + 8 * w, 26 + sum(max(t.height for t in l if t) + 10 for _, l in li)), (78, 112, 184, 255)); d = ImageDraw.Draw(S)
    for i, n in enumerate(('normal', 'disabled', 'hover', 'pressed', 'selected', 'sel. disabled', 'sel. hover', 'sel. pressed')): d.text((90 + i * w, 6), n, fill='white')
    y = 26
    for id, l in li:
        d.text((4, y + 4), id, fill='white')
        for i, t in enumerate(l):
            if t: S.alpha_composite(t, (90 + i * w, y))
        y += max(t.height for t in l if t) + 10
    return S

PT = {0x062eae0b: 8, 0x062eae02: 9, 0x062eae06: 10, 0x062eae08: 11, 0x062eae00: 12, 0x062eae07: 13, 0x062eae0d: 15, 0x062eae0e: 18}
def _font(pt):
    try: return ImageFont.truetype('arialbd.ttf', round(pt * 4 / 3))     # approximate: the game uses its own HelveticaRounded
    except OSError: return ImageFont.load_default()

def breaks(s, f, w):
    """The text split into lines, as it fits the width."""
    li = ['']
    for p in s.split(): li = li[:-1] + [(li[-1] + ' ' + p).strip()] if f.getlength((li[-1] + ' ' + p).strip()) <= w or not li[-1] else li + [p]
    return li

def preview(rec, photo=None):
    im = Image.open(photo).convert('RGBA') if photo else None; png = {k[2]: b for k, b in rec.items() if k[0] == ts3.PNG}
    js = [(o, n, x, y, w, h) for k, b in rec.items() if k[0] == ts3.LAYO for o, n, x, y, w, h in ts3.windows(b.decode('utf-8-sig'), im.size if im else (1024, 768))]
    if im is None: im = Image.new('RGBA', (int(max(j[2] + j[4] for j in js)) + 20, int(max(j[3] + j[5] for j in js)) + 20), (96, 84, 70, 255))
    d = ImageDraw.Draw(im); hidden = None
    for o, n, x, y, w, h in js:
        if hidden is not None and n > hidden: continue
        hidden = None
        if not int(ts3.prop(o, 'WindowFlags').get('value'), 16) & 1: hidden = n; continue
        get_ = lambda q: Image.open(io.BytesIO(png[int(q, 16)])).convert('RGBA') if int(q, 16) in png else ts3.texture(q)
        import controls; t = controls.drawing(o, w, h, get_)
        if t: im.alpha_composite(t, (max(0, round(x)), max(0, round(y))))
        if o.get('cls') in ('TextEdit', 'ComboBox', 'Sims3ComboBox') and ts3.prop(o, 'Comment') is not None: d.text((x + 9, y + h / 2), ts3.prop(o, 'Comment').get('value'), font=_font(10), fill='#' + (ts3.prop(o, 'Text Colors') if o.get('cls') == 'TextEdit' else ts3.prop(o, 'Colors'))[0].text[-6:], anchor='lm')
        for q in ts3.images(o)[:1]:
            i = int(q, 16); t = Image.open(io.BytesIO(png[i])).convert('RGBA') if i in png else ts3.texture(q)
            if t.size != (round(w), round(h)): t = t.resize((max(1, round(w)), max(1, round(h))), Image.BILINEAR)
            im.alpha_composite(t, (max(0, round(x)), max(0, round(y))))
        for q in [m for m in o.iter('object') if m.get('cls') == 'IconDrawable'][:1] if o.get('cls') != 'Window' else []:
            k = ts3.prop(q, 'Image'); i = int(k.get('key').split(':')[-1] or '0', 16) if k is not None else 0
            if i in png: t = Image.open(io.BytesIO(png[i])).convert('RGBA'); im.alpha_composite(t, (round(x + (w - t.width) / 2), round(y + (h - t.height) / 2)))
        c = ts3.prop(o, 'Caption')
        if o.get('cls') == 'Text' and c is not None and c.get('value'):
            pt = PT.get(int(ts3.prop(o, 'TextFont').get('value'), 0), 12)
            al_ = ts3.prop(o, 'HorizontalAlign').get('value'); fx, an = {'4': (.5, 'mm'), '2': (1, 'rm')}.get(al_, (0, 'lm')); color = ts3.prop(o, 'TextColor').get('value')
            f = _font(pt); li = breaks(c.get('value'), f, w)
            li = li[:max(1, int(h // (pt * 1.6)))]; al = pt * 1.6
            for n_, t in enumerate(li): d.text((x + w * fx, y + h / 2 + (n_ - (len(li) - 1) / 2) * al), t, font=f, fill='#' + color[-6:], anchor=an)
    return im

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('package', nargs='?'); a.add_argument('--photo'); a.add_argument('--zoom'); a.add_argument('--side', nargs=2); a.add_argument('--states', action='store_true'); a.add_argument('--reference', nargs='*', default=[]); a.add_argument('--scenes'); a.add_argument('--script'); a.add_argument('--output'); a = a.parse_args(); a.output = a.output or ('side' if a.side else 'states' if a.states else 'scenes' if a.scenes else 'zoom' if a.zoom else 'preview') + '.png'
    if a.side:
        m, o = Image.open(a.side[0]).convert('RGBA'), ts3.texture(a.side[1]); S = Image.new('RGBA', ((m.width + o.width) * 4 + 60, max(m.height, o.height) * 4 + 40), (112, 100, 84, 255))
        for t, x in ((m, 20), (o, m.width * 4 + 40)): S.alpha_composite(t.resize((t.width * 4, t.height * 4), Image.NEAREST), (x, 20))
        S.convert('RGB').save(a.output); print('yours on the left, the game one on the right:', a.output); sys.exit()
    if not a.package: sys.exit(__doc__)
    REFERENCE[:] = a.reference
    rec = open_package(a.package); e = errors_in(rec); v = warnings(rec); v += script(rec, a.script); im = states(rec) if a.states else scenes(rec, a.scenes, a.photo) if a.scenes else preview(rec, a.photo)
    if a.zoom: x, y, w, h = map(int, a.zoom.split(',')); im = im.crop((x, y, x + w, y + h)).resize((w * 4, h * 4), Image.NEAREST)
    im.convert('RGB').save(a.output); print('preview in', a.output); print('\n'.join(['ERROR ' + x for x in e] + ['WARNING ' + x for x in v]) or 'approved: no errors, no warnings (drawing and package; only the game confirms behavior)'); sys.exit(2 if e else 1 if v else 0)
