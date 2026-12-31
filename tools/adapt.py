"""Swaps the screen of an existing mod for a new one, without touching its script.

  python tools/adapt.py mod.package FOLDER                                 1. x-ray: before_1.png, what is off-standard and the contract
  python tools/adapt.py mod.package map.json drawing.package OUTPUT        2. puts the new screen in place of the old one and checks the contract

The contract (FOLDER/contract.json) is the list of windows the script looks up by number. The new screen may have another shape,
order and skin, but every number must still exist, with the same type.
map.json: {"layout": "0x...",                                        which mod screen (it is in the contract)
  "windows": {"factory name": "0xOLD", ...},                         name from ids.json, next to drawing.package
  "living": {"0xOLD": "space name", ...},                            controls the game fills (grid, text field, bar): they go to
                                                                      a factory "space" block, or [x, y, w, h]. Several in the same space
                                                                      keep the old arrangement, from the left
  "hide": ["0xOLD", ...]}                                            the script looks them up, but the player no longer needs to see them
The original file is never changed: the output is another package. To publish someone else's mod, ask their permission.
"""
import copy, io, json, os, re, sys
import xml.etree.ElementTree as ET
from PIL import Image
import ts3, check, layout as _l

BUTTON = {'Button', 'Sims3IconButton', 'IconButton'}; SIMPLE = BUTTON | {'Window', 'Text'}
DIALOGS = {'ObjectPickerDialog': 'picker list', 'TwoButtonDialog': 'yes or no question', 'ThreeButtonDialog': 'question with three answers', 'SimpleMessageDialog': 'message', 'StringInputDialog': 'text field', 'ComboSelectionDialog': 'option box', 'StyledNotification': 'note in the corner'}
def kind(c): return 'button' if c in BUTTON else {'Text': 'text', 'Window': 'window'}.get(c, c)
def val(o, n, p=''): q = ts3.prop(o, n); return q.get('value') if q is not None and q.get('value') is not None else p
def num(o): return int(val(o, 'ControlID', '0'), 0)
def layouts(rec): return {'0x%016X' % k[2]: (k, b.decode('utf-8-sig')) for k, b in rec.items() if k[0] == ts3.LAYO}
def everything(o): return [q for q in o.iter('object') if ts3.prop(q, 'ControlID') is not None]

def contract(xml):
    """{id: type, position, text, whether it starts visible} of the numbered windows, in layer order."""
    r = {}
    for o, n, x, y, w, h in ts3.windows(xml):
        if num(o): r['0x%08X' % num(o)] = dict(kind=kind(o.get('cls')), area=[round(v) for v in (x, y, w, h)], visible=bool(int(val(o, 'WindowFlags', '1'), 0) & 1), **({'text': val(o, 'Caption')} if val(o, 'Caption') else {}), **({'tip': val(o, 'TooltipText')} if val(o, 'TooltipText') else {}))
    return r

def xray(rec, folder):
    import finish
    os.makedirs(folder, exist_ok=True); L = layouts(rec); A = []; C = {}; png = {k[2]: b for k, b in rec.items() if k[0] == ts3.PNG}
    dll = b''.join(ts3.unwrap_dll(b) for k, b in rec.items() if k[0] == ts3.S3SA); uses = [f'{n} ({p})' for n, p in DIALOGS.items() if n.encode() in dll]
    if uses: print("uses the game's own dialogs, already on standard:", ', '.join(uses))
    if not dll: print('no script in the package: either it swaps a game screen, or the script is in another file')
    if not L: print('the mod has no screen of its own. ' + ('Giving it one means changing the script: that is a new UI mod, follow the normal path.' if dll else '')); return
    get_ = lambda q: Image.open(io.BytesIO(png[int(q, 16)])).convert('RGBA') if int(q, 16) in png else ts3.texture(q)
    for i, (n, (k, x)) in enumerate(L.items()):
        c = contract(x); C[n] = dict(windows=c); raiz = ET.fromstring(x.lstrip('\ufeff')).findall('object'); im = {q for o, *_ in ts3.windows(x) for q in ts3.images(o)}; mine = [q for q in im if int(q, 16) in png]
        t = ts3.draw(x, get_); arq = f'before_{i + 1}.png'; t.save(os.path.join(folder, arq)); C[n]['image'] = arq; living = [q for q, v in c.items() if v['kind'] not in ('button', 'text', 'window')]
        print(f'\n{n}: {arq}, {len(c)} numbered windows, {len(im) - len(mine)} game pieces and {len(mine)} mod images')
        if living: print('  controls the game fills, they go in "living":', ', '.join(f'{q} {c[q]["kind"]}' for q in living))
        if len(raiz) > 1: print(f'  {len(raiz)} roots: only the first is swapped; the others are row templates the script copies')
        so = {q: b for q, b in rec.items() if q[0] == ts3.PNG or q == k}; outside = {'%016x' % q: check.off_palette(get_('%016x' % q)) for q in (int(q, 16) for q in mine)}
        v = [f'{len([f for f in outside.values() if f > .12])} images with colors the game panels do not use'] if any(f > .12 for f in outside.values()) else []
        f = {val(o, 'TextFont') for o, *_ in ts3.windows(x) if o.get('cls') == 'Text'} - {'0', ''}; f = {int(q, 0) for q in f} - set(check.PT); v += [f'{len(f)} fonts outside the panel sizes'] if f else []
        for fn in (check.errors_in, check.warnings, finish.finish):
            try: v += [q for q in fn(so) if 'colors the game panels' not in q]
            except Exception as e: v.append(f'could not check everything ({type(e).__name__}): look at {arq}')
        G = {}
        for q in dict.fromkeys(v): G.setdefault(re.sub(r'0x[0-9A-Fa-f]+|[0-9a-f]{16}|"[^"]*"|[\d.,]+', '#', q), []).append(q)
        for q in sorted(G.values(), key=len, reverse=True): print('  OFF STANDARD', q[0] + (f'   (and {len(q) - 1} more like it)' if len(q) > 1 else ''))
    json.dump(C, open(os.path.join(folder, 'contract.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)

def apply_map(rec, mapping, new_, names):
    """(package with the new screen, errors, warnings)."""
    L = layouts(rec); n = mapping.get('layout') or next(iter(L)); n = '0x%016X' % int(n, 0)
    if n not in L: raise SystemExit(f'the mod has no layout {n}. It has: {", ".join(L)}')
    k, x = L[n]; old = ET.fromstring(x.lstrip('\ufeff')); raiz = old.findall('object')[0]; before = {num(o): o for o in everything(raiz) if num(o)}; des = ET.fromstring(next(iter(layouts(new_).values()))[1].lstrip('\ufeff')).findall('object')[0]
    E, A = [], []; swap = {}
    for q, v in mapping.get('windows', {}).items():
        if not re.match(r'0[xX]', q) and q not in names: E.append(f'"{q}" is not in ids.json'); continue
        i = names.get(q, q)
        if isinstance(i, list): E.append(f'"{q}" is a space: use "living"'); continue
        swap[int(i, 0)] = int(v, 0)
    pos = {num(o): (px, py, w, h) for o, _, px, py, w, h in ts3.windows(x) if num(o)}; group_ = {}; living = {}
    for q, a in mapping.get('living', {}).items():
        if isinstance(a, str):
            if not isinstance(names.get(a), list): E.append(f'there is no "space" block named "{a}" on the new screen'); continue
            if int(q, 0) not in pos: E.append(f'{q} is not on the old screen'); continue
            group_.setdefault(a, []).append(int(q, 0))
        else: living[int(q, 0)] = a
    for a, G in group_.items():
        X, Y, W, H = names[a]; bx0, by0, bx1, by1 = min(pos[i][0] for i in G), min(pos[i][1] for i in G), max(pos[i][0] + pos[i][2] for i in G), max(pos[i][1] + pos[i][3] for i in G)
        if len(G) == 1: living[G[0]] = [X, Y, W, H]; continue
        if bx1 - bx0 > W or by1 - by0 > H: E.append(f'space "{a}" is {W}x{H} and the old group needs {bx1 - bx0:.0f}x{by1 - by0:.0f}')
        for i in G: living[i] = [round(X + pos[i][0] - bx0), round(Y + (H - by1 + by0) / 2 + pos[i][1] - by0), round(pos[i][2]), round(pos[i][3])]
    some = {int(q, 0) for q in mapping.get('hide', [])}; used_ = set()
    for o in everything(des):
        i = num(o)
        if i in swap:
            v = swap[i]; used_.add(v)
            if v not in before: E.append(f'0x{v:08X} is not on the old screen'); continue
            a, b = kind(before[v].get('cls')), kind(o.get('cls'))
            if a != b: E.append(f'0x{v:08X}: was {a} and became {b}; the script will fail to find it')
            if a == 'button' and val(before[v], 'Caption'): A.append(f'0x{v:08X}: the text was inside the button. If the script changes it, the new word will not update by itself')
            ts3.prop(o, 'ControlID').set('value', '0x%08X' % v)
        elif i in before: ts3.prop(o, 'ControlID').set('value', '0')          # new number that happens to be an old one
    children = ts3.prop(des, 'Children'); leftover = [i for i in before if i not in used_ and i != num(raiz)]; W, H = [float(v) for v in val(des, 'Area').split(',')][2:]
    neto = {num(q) for i in set(living) | some if i in before for q in everything(before[i])[1:]}; living = {i: v for i, v in living.items() if i not in neto}; some -= neto      # windows inside another already go with it
    inside = {num(q) for i in set(living) | some if i in before for q in everything(before[i])}
    ink = next((val(o, 'TextColor') for o in everything(des) if o.get('cls') == 'Text'), None)
    for i, a in living.items():
        if i not in before: E.append(f'0x{i:08X} is not on the old screen'); continue
        o = copy.deepcopy(before[i]); p = ts3.prop(o, 'WinProcs')
        if p is not None: [p.remove(q) for q in list(p) if 'Layout' in q.get('cls')]; p.set('count', str(len(p)))      # the anchor belonged to the old screen
        for t in everything(o):            # game blue text takes the new screen's ink color; meaningful colors (red, green) stay
            c = ts3.prop(t, 'TextColor'); v = c is not None and int(c.get('value'), 0); ink and v is not False and (v & 255) > max(v >> 16 & 255, v >> 8 & 255) * 1.3 and c.set('value', ink)
        ts3.prop(o, 'Area').set('value', '%g,%g,%g,%g' % (a[0], a[1], a[0] + a[2], a[1] + a[3])); children.append(o)
        if a[0] < 0 or a[1] < 0 or a[0] + a[2] > W or a[1] + a[3] > H: E.append(f'0x{i:08X}: the position goes outside the new screen')
    for i in some:
        if i in before: o = copy.deepcopy(before[i]); f = ts3.prop(o, 'WindowFlags'); f.set('value', '0x%08x' % (int(f.get('value'), 0) & ~1)); children.append(o); A.append(f'0x{i:08X} stays hidden: if the script shows this window while in use, it appears at the old spot')
    seen = set()
    for o in list(children):                     # what came with a living control must not repeat a mapped number
        for q in everything(o):
            if num(q) and num(q) in seen: E.append(f'0x{num(q):08X} appears twice: it is in "windows" and inside a "living" or "hide" control')
            seen.add(num(q))
    for i in leftover:
        if i not in living and i not in some and i not in inside: E.append(f'0x{i:08X} ({kind(before[i].get("cls"))}{" " + repr(val(before[i], "Caption")) if val(before[i], "Caption") else ""}) is gone: put it in "windows", "living" or "hide"')
    children.set('count', str(len(children)))
    for q in ('Children', 'FillDrawable', 'DialogDrawable'):
        p = ts3.prop(raiz, q); p is not None and raiz.remove(p)
    raiz.append(children); a = [float(v) for v in val(raiz, 'Area').split(',')]; k_ = ts3.anchor_of(raiz)          # anchored right or bottom, it grows inward
    x0 = a[2] - W if k_ & 8 and not k_ & 4 else a[0]; y0 = a[3] - H if k_ & 2 and not k_ & 1 else a[1]
    if (k_ & 12) == 12 or (k_ & 3) == 3: A.append('the old screen stretches with the game window; check the new one at the three resolutions')
    ts3.prop(raiz, 'Area').set('value', '%g,%g,%g,%g' % (x0, y0, x0 + W, y0 + H)); s = dict(rec); s[k] = _l.wrap_xml(ET.tostring(old, 'unicode')).encode(); s.update({q: b for q, b in new_.items() if q[0] == ts3.PNG})
    c0, c1 = contract(x), contract(s[k].decode('utf-8-sig')); E += [f'{q} is gone from the final package' for q in c0 if q not in c1 and not any(q[2:].lower() in e.lower() for e in E)]; return s, list(dict.fromkeys(E)), A

def self_test():
    """A game screen plays the mod: swap for another shape without losing any window, and every break must be reported."""
    import tempfile, factory
    x = ts3.game_layout('HUDRewardTraitsShopDialog'); rec = {(ts3.LAYO, 0, 7): x.encode()}; c = contract(x); bt = [q for q, v in c.items() if v['kind'] == 'button']; tx = [q for q, v in c.items() if v['kind'] == 'text']; vv = [q for q, v in c.items() if v['kind'] not in ('button', 'text', 'window')]; assert bt and vv, c
    with tempfile.TemporaryDirectory() as d:
        t = factory.build({'name': 'new', 'parts': [{'frame': 'side', 'h': 300, 'blocks': [{'kind': 'title', 'name': 't', 'text': 'Rewards'}, {'kind': 'space', 'name': 'grid'}, {'kind': 'buttons', 'buttons': [{'name': 'ok', 'text': 'Buy', 'primary': True}]}]}]}, d)
        new_ = check.open_package(os.path.join(d, 'drawing.package')); m = {'windows': {'ok': bt[0]}, 'living': {vv[0]: 'grid'}}
        _, E, _ = apply_map(rec, m, new_, t.ids); assert any('gone' in e for e in E), E
        ja = {'0x%08X' % num(q) for o in ts3.windows(x) if num(o[0]) == int(vv[0], 0) for q in everything(o[0])}; m['hide'] = []
        for o in everything(ET.fromstring(x.lstrip('\ufeff'))):         # hide the rest, without repeating what comes inside another
            q = '0x%08X' % num(o); f = {'0x%08X' % num(z) for z in everything(o) if num(z)}
            if num(o) and q not in ja and bt[0] not in f and not f & ja and o.get('cls') != 'Dialog': m['hide'].append(q); ja |= f
        s, E, _ = apply_map(rec, m, new_, t.ids); assert not E, E; assert set(c) <= set(contract(s[(ts3.LAYO, 0, 7)].decode('utf-8-sig')))
        _, E, _ = apply_map(rec, dict(m, windows={'t': bt[0]}), new_, t.ids); assert any('was button and became text' in e for e in E), E
    print('adapter ok')

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); a = sys.argv[1:]
    if a == ['--test']: self_test()
    elif len(a) == 2: xray(check.open_package(a[0]), a[1])
    elif len(a) == 4:
        if os.path.exists(a[3]) and os.path.samefile(a[0], a[3]): sys.exit('the output cannot be the mod itself: pick another name')
        q = os.path.join(os.path.dirname(a[2]), 'ids.json'); s, E, A = apply_map(check.open_package(a[0]), json.load(open(a[1], encoding='utf-8')), check.open_package(a[2]), json.load(open(q, encoding='utf-8')) if os.path.exists(q) else {})
        for v in A: print('WARNING', v)
        if E: print('\n'.join('ERROR ' + e for e in E)); sys.exit('nothing was written')
        ts3.write_package(a[3], [(*k, b) for k, b in s.items()]); print('written to', a[3], '- every contract window is there. Check with tools/check.py and open it in the game.')
    else: sys.exit(__doc__)
