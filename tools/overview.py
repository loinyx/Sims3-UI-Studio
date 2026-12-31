"""The whole mod on one page, before redesigning anything: what it does, what the player sees, and where each thing belongs in the game's UI.

  python tools/overview.py MOD.package FOLDER        one package, or a folder with all the packages of the mod

Writes FOLDER/overview.png (each screen of the mod above the game screen most like it) and FOLDER/OVERVIEW.md.
The facts come from the files. The lines marked TO FILL are the design decision: the validator does not let the redesign start with one left.
It reads names inside the script, not its logic: what a button really does, ask the person or see it in the game.
"""
import glob, io, json, math, os, re, sys
from PIL import Image, ImageChops, ImageDraw
import ts3, check, adapt

STBL, OBJD, FILL = 0x220557DA, 0x319E4F1D, 'TO FILL'
# name inside the script -> (what it touches, where a screen of the mod would live next to it)
TOUCHES = [(r'CASCompositorController|CASCompositor$', 'Create a Style', 'a work panel under or beside the Create a Style panel, opening and closing with it (guide/3-build.md)'),
           (r'CASPuck|CASController|CASClothing|CASPhysical', 'Create a Sim', 'one more tab or side panel in the style of CASClothing'),
           (r'BuyController|BuildController|BuildBuy|CatalogProduct', 'Buy and Build', 'beside the catalogue, or a filter inside it; never over the object being placed'),
           (r'PhoneCell|CellPhone|PhoneSmart|^Phone$|PhoneHome', 'the phone', 'an item of the phone; its screen repeats the phone body or opens the window the phone opens for services'),
           (r'^Computer', 'the computer', 'an entry in the computer menu; a wide window, since the Sim is sitting still'),
           (r'RabbitHole', 'a building in town', 'the menu of the building; a creative screen can be the inside nobody sees (objects.py study)'),
           (r'InventoryPanel|InventoryItem|^Inventory$', 'the inventory', 'a drawer like HUDInventoryPanel, to drag from one to the other'),
           (r'HudController|HudModel|^Puck|SkewerController|SimDisplay', 'the Live Mode bar', 'a corner strip or a drawer, above the bar, without pausing'),
           (r'InteractionDefinition|ImmediateInteraction|InteractionInstance|TerrainInteraction', 'the menu that opens on clicking an object or Sim', 'keep the click as the door; one simple choice stays in the menu, with no window'),
           (r'AlarmManager|AlarmTimer|AlarmHandle', 'the game clock (acts by itself)', 'a note in the corner; never a window that pauses without being asked'),
           (r'EventTracker|EventListener', 'game events (reacts to them)', 'a note in the corner, with the way to open the details'),
           (r'StyledNotification', 'corner notes', 'already the right place for a notice')]
SKIP = re.compile(r'^(EP\d|SP\d|STORE_|AppLoading|CASLoad|Debug|[0-9A-F]{16})|Item$|Entry$|Tooltip|Cursor|Control(Instance)?$|DEBUG|Thumb|Shot|SHOT|Mac$')

def profile(xml):
    """What a screen is made of, whatever its skin: what lets two screens be compared."""
    W = [(o.get('cls'), round(w), round(h)) for o, *_, w, h in ts3.windows(xml)]; n = lambda f: sum(1 for q in W if f(*q)); B = adapt.BUTTON
    big = max(((w, h) for _, w, h in W if w < 1000 or h < 740), key=lambda s: s[0] * s[1], default=(1, 1))
    return [n(lambda c, w, h: c in B and w > 2.2 * h), n(lambda c, w, h: c in B and w <= 2.2 * h), n(lambda c, *_: c == 'Text'), n(lambda c, *_: 'Grid' in c or 'Table' in c or 'List' in c), n(lambda c, *_: 'Edit' in c), n(lambda c, *_: 'Slider' in c or 'Scroll' in c), n(lambda c, *_: 'Tab' in c), *big]
def distance(a, b): return sum(k * abs(math.log((x + 1) / (y + 1))) for k, x, y in zip((1, 1, .7, 1.6, 1.4, .6, 1.2, .9, .9), a, b))
def game_profiles():
    f = ts3.output('profiles2.json')
    if not os.path.exists(f):
        P = {}
        for n in ts3.layout_names().values():
            if SKIP.search(n): continue
            try: q = profile(ts3.game_layout(n))
            except Exception: continue      # a few names have no layout of their own
            if q[-2] >= 180 and q[-1] >= 100 and sum(q[:7]) >= 3: P[n] = q
        json.dump(P, open(f, 'w'))
    return json.load(open(f))
def closest(xml, n=3): a = profile(xml); P = game_profiles(); return sorted(P, key=lambda k: distance(a, P[k]))[:n]

def words(dll):
    """Names the script uses: identifiers and texts written in it."""
    return {w.decode() for w in re.findall(rb'(?<=\0)[A-Za-z_][\w.`]{2,80}(?=\0)', dll)} | {w.decode('utf-16-le') for w in re.findall(rb'(?:[ -~]\0){4,120}', dll)}

def overview(source, folder):
    F = [source] if os.path.isfile(source) else sorted(glob.glob(os.path.join(source, '**', '*.package'), recursive=True))
    if not F: raise SystemExit(f'no .package in {source}')
    os.makedirs(folder, exist_ok=True); rec = {}
    for f in F: rec.update(check.open_package(f))
    kind = lambda t: [k for k in rec if k[0] == t]; dll = b''.join(ts3.unwrap_dll(rec[k]) for k in kind(ts3.S3SA)); w = words(dll); L = adapt.layouts(rec); png = {k[2]: b for k, b in rec.items() if k[0] == ts3.PNG}
    get_ = lambda q: Image.open(io.BytesIO(png[int(q, 16)])).convert('RGBA') if int(q, 16) in png else ts3.texture(q)
    T = [(a, b) for r, a, b in TOUCHES if any(re.search(r, q) for q in w)]; D = [(n, p) for n, p in adapt.DIALOGS.items() if n in w]; G = [n for n in ts3.layout_names().values() if n in w and not SKIP.search(n) and n not in adapt.DIALOGS]; mine = {'%016x' % ts3.fnv64(n): n for n in w}
    texts = []
    for k in kind(STBL):
        if k[2] >> 56 == 0:
            try: texts += [v for v in ts3._phrases(rec[k]).values() if v.strip()]
            except Exception: print('one text table could not be read: look at its texts in the game')
    S, M = [], []
    for i, (n, (k, x)) in enumerate(L.items()):
        c = adapt.contract(x); near = closest(x); im = ts3.draw(x, get_, limit=(1280, 1024)); B = [v for v in c.values() if v['kind'] == 'button']; said = [v.get('text') or v.get('tip') for v in c.values() if v.get('text') or v.get('tip')]
        S.append((mine.get(n[2:].lower(), n), im, near)); M.append(f'| {S[-1][0]} | {len(B)} | {sum(v["kind"] == "text" for v in c.values())} | {sum(v["kind"] not in ("button", "text", "window") for v in c.values())} | {", ".join(near)} | {"; ".join(dict.fromkeys(said))[:160] or "set by the script"} |')
    if S:
        cw, ch, m = 460, 330, 24; Z = Image.new('RGB', (m + len(S[:6]) * (cw + m), 2 * ch + 150), (96, 84, 70)); d = ImageDraw.Draw(Z); f1, f2 = check._font(13), check._font(10)
        for i, (n, im, near) in enumerate(S[:6]):
            x = m + i * (cw + m)
            for j, (t, q) in enumerate(((n, im), ('closest in the game: ' + near[0], ts3.screen(near[0])))):
                y = 14 + j * (ch + 70); q = q.convert('RGB'); b = ImageChops.difference(q, Image.new('RGB', q.size, q.getpixel((q.width - 1, 0)))).getbbox(); q = q.crop(b) if b else q; q.thumbnail((cw, ch)); d.text((x, y), t[:60], font=f2 if j else f1, fill=(255, 255, 255)); Z.paste(q, (x, y + 32))
        Z.save(os.path.join(folder, 'overview.png'))
    names = {ts3.S3SA: 'script', ts3.LAYO: 'screen of its own', ts3.PNG: 'image', ts3.XML: 'settings or data XML', STBL: 'text table', OBJD: 'object in the catalogue'}
    row = lambda what, today: f'| {what} | {today} | {FILL} | {FILL} | {FILL} |'
    md = [f'# Overview: {os.path.splitext(os.path.basename(os.path.normpath(source)))[0]}', '', '## What is inside', '', *(f'- {n}: {len(kind(t))}' for t, n in names.items() if kind(t)), '' if dll else '- no script here: it swaps something of the game, or the script is in another package', '## What it touches in the game', '',
          *([f'- **{a}**: {b}' for a, b in T] or ['- nothing recognised in the script: ask the person where it opens']), *([f'- **game screens it names**: {", ".join(sorted(G)[:12])}'] if G else []), '', '## Screens of its own', '',
          *(['| Screen | Buttons | Texts | Filled by the game | Closest in the game | What it says |', '|---|---|---|---|---|---|', *M, '', 'Closest = same mix and size of buttons, texts and lists. It is a starting point: open it with `ts3.py path NAME` and judge by what the player does.'] if M else ['None: it speaks through menus and game dialogs. A window is only worth it if it saves steps.']), '',
          '## Game dialogs it opens', '', *([f'- {n}: {p}' for n, p in D] or ['- none found']), '']
    if texts: md += ['## Some of its texts', '', *('- ' + re.sub(r'\s+', ' ', t)[:110] for t in sorted(dict.fromkeys(texts), key=len)[:: max(1, len(set(texts)) // 12)][:12]), '']
    md += ['## The mod in four lines', '', f'- What it is for: {FILL}', f'- When the player needs it, and what they were doing one second before: {FILL}', f'- What works today and must not be lost: {FILL}', f'- What tires, confuses or looks foreign: {FILL}', '',
           '## Integration', '', 'One line for each thing the player does, not for each window. Join lines that belong to the same moment. The place comes from this order: **menu on the object** (one choice), **corner note** (a notice), **a panel the game already has open** (tweak what is there), **drawer or strip** (look without pausing), **window** (decide, compare, buy).', '',
           '| What the player does | Where it is today | Where it belongs in the game UI | Why there | What leaves the screen |', '|---|---|---|---|---|', *([row(FILL, n) for n, *_ in S] + [row(FILL, f'{n} ({p})') for n, p in D] or [row(FILL, 'menu')]), '',
           f'- Neighbour: which game panel is open at that moment, and what is copied from it (curve, height, tab side, sound): {FILL}', f'- Door: how it opens and closes, and what happens if the game closes the neighbour first: {FILL}', f'- Redesign: which screens become one, which disappear, which stay as they are: {FILL}', '']
    p = os.path.join(folder, 'OVERVIEW.md'); old = open(p, encoding='utf-8').read() if os.path.exists(p) else ''
    if old and old.count(FILL) < '\n'.join(md).count(FILL): p = os.path.join(folder, 'OVERVIEW.new.md'); print('OVERVIEW.md already has answers: it was kept, and this reading went to OVERVIEW.new.md')
    open(p, 'w', encoding='utf-8').write('\n'.join(md)); print(f'{len(F)} package(s), {len(S)} screen(s), touches: {", ".join(a for a, _ in T) or "?"}\nsaved: {p}' + (' and overview.png' if S else '') + f'\nnext: look at the image, talk to the person and fill in the {chr(10).join(md).count(FILL)} "{FILL}"')
    return p

def pending(folder):
    """What the validator asks: a redesign needs the overview, with no blank left."""
    c = [p for q in ('', '*') for p in glob.glob(os.path.join(folder, q, 'contract.json'))]; o = [p for q in ('', '*') for p in glob.glob(os.path.join(folder, q, 'OVERVIEW.md'))]
    if c and not o: return ['this is a redesign of a finished mod and there is no OVERVIEW.md: run python tools/overview.py MOD.package FOLDER first']
    return [f'{os.path.basename(p)} still has {n} "{FILL}": the redesign starts from where each thing belongs in the game' for p in o for n in [open(p, encoding='utf-8').read().count(FILL)] if n]

def self_test():
    import tempfile
    x = ts3.game_layout('Shop'); assert closest(x)[0] == 'Shop', closest(x)      # a game screen is the closest to itself
    with tempfile.TemporaryDirectory() as d:
        ts3.write_package(os.path.join(d, 'm.package'), [(ts3.LAYO, 0, 7, x.encode('utf-8'))]); json.dump({}, open(os.path.join(d, 'contract.json'), 'w')); assert 'no OVERVIEW' in pending(d)[0]
        p = overview(os.path.join(d, 'm.package'), d); assert 'still has' in pending(d)[0]; t = open(p, encoding='utf-8').read(); open(p, 'w', encoding='utf-8').write(t.replace(FILL, 'done')); assert not pending(d)
        overview(os.path.join(d, 'm.package'), d); assert open(p, encoding='utf-8').read() == t.replace(FILL, 'done')      # answers are never overwritten
    print('overview ok')

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); a = sys.argv[1:]
    if a == ['--test']: self_test()
    elif len(a) == 2: overview(*a)
    else: sys.exit(__doc__)
