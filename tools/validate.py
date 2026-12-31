"""The gates of the recipe. Only a project that passes all of them can be delivered.

  python tools/validate.py FOLDER            runs the gates and writes VALIDATION.md and validation.png in the folder
  python tools/validate.py FOLDER --ideas    the options gate: each one in options/A, options/B..., with a drawing .package
  python tools/validate.py FOLDER --jury SCREEN [SCREEN...]     prepares the judge's test: jury.png (original screens and yours, shuffled)
  python tools/validate.py --test            checks the validator itself

The project FOLDER has: PROJECT.md, references.png, ideas.png, MOD.package, MOD.cs, scenes.json, flow.json or model.js, *Logic.cs, *Test.cs, player.json, judge.json and, at the end, game.json.
Exit: 0 = delivered; 1 = in-game test missing; 2 = failed.
"""
import glob, hashlib, json, os, random, re, sys, shutil
import numpy as np
from PIL import Image, ImageFilter
import ts3, check, behavior, finish
import details, objects, overview

SHAPES = ('double window', 'single window', 'side panel', 'drawer', 'corner', 'object', 'scene', 'map', 'diagram', 'one at a time', 'in the world')
SECTIONS = ('Use scene', 'Product', 'Verb', 'Family', 'Path', 'Degree', 'References', 'Options', 'Choice', 'Actions', 'Coherence')
SCENES = {'empty': 'nothing to show', 'full': 'everything that fits, with real content', 'long text': 'the longest texts possible', 'limit': 'the main action blocked (no money, nothing selected)', 'hover': 'the mouse over the main item', 'hidden': 'the panel folded away'}
RATINGS = ('Kinship', 'Shape', 'Clarity', 'Hierarchy', 'Idea', 'Behavior', 'Finish', 'Color', 'Icons', 'Ergonomics')
GAME = ('opens', 'tooltips on top', 'every button', 'fast double click', 'hide and show again', 'undo', 'cancel', 'confirm', 'click does not go through', 'save, quit and load', 'enlarged interface', '1280x720', 'matches the approved image')

def mark(folder, everything=False):
    """Fingerprint of what was judged: images, layout, scenes and flow. If the drawing changed, the old judgement no longer counts.
    everything=True includes the script: that one is for the in-game test."""
    h = hashlib.sha256(); rec = check.open_package(package(folder))
    for k in sorted(rec):
        if everything or k[0] in (ts3.LAYO, ts3.PNG): h.update(repr(k).encode() + rec[k])
    for n in ('scenes.json', 'flow.json', 'model.js'):
        p = os.path.join(folder, n)
        if os.path.exists(p): h.update(open(p, 'rb').read())
    return h.hexdigest()[:12]

def read_json(p):
    try: return json.load(open(p, encoding='utf-8-sig')), None
    except FileNotFoundError: return None, os.path.basename(p) + ' does not exist'
    except ValueError as e: return None, f'{os.path.basename(p)} has an error: {e}'

def asked(md):
    """How many options the person asked for, and in which style: game, creative or both. (None, 'both') = nobody said, so the full set."""
    m = re.search(r'^[-*\s]*asked:\s*([1-8])\b\s*,?\s*(game|creative|both)?', md, re.M | re.I); return (int(m[1]), (m[2] or 'both').lower()) if m else (None, 'both')

def idea(folder, md):
    r = []; parts = {m[1].strip().lower(): m[2].strip() for m in re.finditer(r'^#+\s*(?:\d+\.?\s*)?(.+?)\s*$\n(.*?)(?=^#|\Z)', md, re.M | re.S)}
    for s in SECTIONS:
        t = next((v for k, v in parts.items() if k.startswith(s.lower())), None)
        if t is None: r.append(f'PROJECT.md has no "{s}" section')
        elif len(t) < 25: r.append(f'section "{s}" has no content')
    # Path: the original screen this one comes from, and what happens to each of its pieces
    c = next((v for k, v in parts.items() if k.startswith('path')), ''); m = re.search(r'screen:\s*(\w+)', c, re.I)
    if not m: r.append('Path has no "screen: NAME" line (the closest original screen; see python tools/ts3.py path NAME)')
    else:
        try: missing = [q for q, v in ts3.pieces(m[1]).items() if any(w * h > 900 and s for *_, w, h, s in v) and q not in c.lower()]
        except Exception: missing = []; r.append(f'Path points to a screen that does not exist in the game: {m[1]}')
        if missing: r.append('Path does not say what happens to these pieces of ' + m[1] + ' (used, adapted or removed, and why): ' + ', '.join(missing))
    # Product: when the player needs this, and what gets done without a new window
    d = next((v for k, v in parts.items() if k.startswith('product')), '')
    for w, q in (('before', 'what happens before opening it'), ('during', 'the decision taken in it'), ('after', 'where the player follows along when the screen is closed'), ('no screen', 'what the game already does without a new window')):
        if not re.search(rf'^[-*|\s]*{w}\s*[:|]\s*\S.{{24,}}', d, re.M | re.I): r.append(f'Product has no "{w}: ..." line ({q})')
    # Options: how many and which style is the person's answer to an opening question ("asked: 2, both"); without that line, 5 (3 for a small request)
    t = next((v for k, v in parts.items() if k.startswith('options')), ''); rows = re.findall(r'^[-*\s]*([A-H])[).:\s-]+\(?(faithful|rethought|free|immersive)\b(.*)$', t, re.M | re.I); T = [x[1].lower() for x in rows]
    n, style = asked(md); r += overview.pending(folder)
    if n and n < 2: r.append('Options: at least 2, so the person chooses by comparing (the kit suggests 3)')
    if n and style != 'game':      # a creative screen is born from a place or object that exists in the game
        b = re.search(r'^[-*\s]*based on:\s*(.+)$', md, re.M | re.I); K = re.findall(r'[A-Za-z]\w+', b[1]) if b else []
        if not K: r.append('Options has no "based on: MODEL" line: which place or object of the game the creative options come from (objects.py find, then study)')
        elif not any(objects.model_(k)[1] for k in K): r.append(f'"based on: {b[1].strip()}" has no model of this install: use the name objects.py find shows')
    if n:
        if len(T) != n or style != 'creative' and 'faithful' not in T or style != 'game' and set(T) <= {'faithful'} and n > 1: r.append(f'Options: the person asked for {n} ({style}). Found {T}')
    elif not 3 <= len(T) <= 8 or T.count('faithful') < 1 or T.count('rethought') < min(2, len(T) - 1) or len(T) > 3 and not (T.count('free') and T.count('immersive')): r.append(f'Options: I need 5 lines like "A: faithful, ..."; one faithful, two rethought, one free and one immersive (3 for a small request: faithful and two rethought). Found {T}')
    F, O = {}, {}
    for l, _, rest in rows:
        f = re.search(r'shape:?\s*(' + '|'.join(SHAPES) + r')\b', rest, re.I); o = re.search(r'screen:?\s*(\w+)', rest, re.I)
        if not f: r.append(f'option {l} has no "shape ..." (one of these: {", ".join(SHAPES)})')
        else: F.setdefault(f[1].lower(), []).append(l)
        if not o: r.append(f'option {l} has no "screen NAME" (the original it comes from)')
        else: O.setdefault(o[1].lower(), []).append(l)
        if not re.search(r'bet:?\s*\S.{20,}', rest, re.I): r.append(f'option {l} has no "bet ..." (what it changes for the player, and what it loses)')
    r += [f'{" and ".join(v)} have the same shape ({k}): it is the same screen dressed differently. Change the structure of one' for k, v in F.items() if len(v) > 1] + [f'{" and ".join(v)} come from the same original screen ({k})' for k, v in O.items() if len(v) > 1]
    for n in ('references.png',) + (() if os.path.isdir(os.path.join(folder, 'options')) else ('ideas.png',)):
        p = os.path.join(folder, n)
        if not os.path.exists(p): r.append(n + ' does not exist')
        elif min(Image.open(p).size) < 300: r.append(n + ' is too small to compare')
    return r

def visible_windows(rec):
    """Windows that really show, in layout order."""
    for k, b in rec.items():
        if k[0] != ts3.LAYO: continue
        hidden = None
        for o, n, x, y, w, h in ts3.windows(b.decode('utf-8-sig')):
            if hidden is not None and n > hidden: continue
            hidden = None
            if not int(ts3.prop(o, 'WindowFlags').get('value'), 16) & 1: hidden = n; continue
            yield o, n, x, y, w, h

def ergonomics(rec):
    r = []; J = list(visible_windows(rec)); ch = lambda o: ts3.prop(o, 'ControlID').get('value')
    B = [(x, y, w, h, ch(o), o) for o, n, x, y, w, h in J if 'Button' in (o.get('cls') or '')]
    D = [j for j in J if ts3.images(j[0])]
    if D:
        x0, y0, x1, y1 = min(j[2] for j in D), min(j[3] for j in D), max(j[2] + j[4] for j in D), max(j[3] + j[5] for j in D)
        if x1 - x0 > 1024 or y1 - y0 > 720: r.append(f'the screen is {x1-x0:g}x{y1-y0:g}; it does not fit at 1280x720 (maximum 1024x720)')
    for i, a in enumerate(B):
        t = ts3.prop(a[5], 'TooltipText'); cap = ts3.prop(a[5], 'Caption')
        if (t is None or not t.get('value')) and (cap is None or not cap.get('value')): r.append(f'button {a[4]} has no tooltip')
        for b in B[i + 1:]:
            ix, iy = min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0]), min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1])
            if ix > 0 and iy > 0 and ix * iy > .25 * min(a[2] * a[3], b[2] * b[3]): r.append(f'buttons {a[4]} and {b[4]} fight for the same click')
    T = [(x, y, w, h, ts3.prop(o, 'Caption').get('value'), ch(o), o) for o, n, x, y, w, h in J if o.get('cls') == 'Text' and ts3.prop(o, 'Caption') is not None and ts3.prop(o, 'Caption').get('value')]
    cx = []
    for x, y, w, h, s, id, o in T:
        pt = check.PT.get(int(ts3.prop(o, 'TextFont').get('value'), 0), 12); l = check._font(pt).getlength(s); li = max(1, int(h // (pt * 1.6))); m = ts3.prop(o, 'HorizontalAlign').get('value') == '4'
        lw = min(l, w); cx.append((x + ((w - lw) / 2 if m else 0), y + h / 2 - min(li, -(-l // max(w, 1))) * pt * .8, lw, min(li, -(-l // max(w, 1))) * pt * 1.6, s, id))
        if re.search('[A-Za-zÀ-ú]{3}', s) and l * 1.3 > w * li: r.append(f'text {id} "{s[:22]}" lacks 30% slack for other languages: needs {l * 1.3 / li:.0f} of width and has {w:g}')
    for i, a in enumerate(cx):
        for b in cx[i + 1:]:
            if min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0]) > 2 and min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1]) > 3: r.append(f'texts overlap: "{a[4][:18]}" ({a[5]}) and "{b[4][:18]}" ({b[5]})')
    return r

def without_color(rec):
    """Selected must look different from normal even to someone who can't see color: in grayscale."""
    r = []; png = {k[2]: b for k, b in rec.items() if k[0] == ts3.PNG}; seen = set()
    for o, *_ in visible_windows(rec):
        p = ts3.prop(o, 'ButtonDrawable')
        if p is None: continue
        v = [int(i, 16) for i in re.findall(r'key="[0-9a-fA-F]{8}:[0-9a-fA-F]{8}:([0-9a-fA-F]{16})"', ts3.ET.tostring(p, 'unicode'))[:8]]
        if len(v) < 5 or v[0] == v[4] or (v[0], v[4]) in seen or v[0] not in png or v[4] not in png: continue
        seen.add((v[0], v[4])); a, b = [np.asarray(Image.alpha_composite(Image.new('RGBA', i.size, (150, 170, 200, 255)), i).convert('L'), float) for i in (Image.open(__import__('io').BytesIO(png[q])).convert('RGBA') for q in (v[0], v[4]))]
        if a.shape == b.shape and np.sort(np.abs(a - b).ravel())[-max(1, a.size // 12):].mean() < 28: r.append(f"button {ts3.prop(o, 'ControlID')
.get('value')}: selected shows only by color")
    return r

def situations(folder, rec):
    C, e = read_json(os.path.join(folder, 'scenes.json')); r = []; I = []
    if e: return [e], I
    names = {k.lower(): v for k, v in C.items()}
    for n, q in SCENES.items():
        v = next((v for k, v in names.items() if k.startswith(n)), None)
        if v is None: r.append(f'scene "{n}" is missing: {q}')
        elif isinstance(v, str) and len(v) < 30: r.append(f'scene "{n}": explain why it does not apply')
    for name, changes in C.items():
        if isinstance(changes, str): continue
        q, missing_ids = check.apply(rec, changes, folder); I.append((name, check.preview(q))); r += [f'scene "{name}": window 0x{f:08X} does not exist' for f in missing_ids]
        r += [f'scene "{name}": {x}' for x in ergonomics(q) + [a for a in check.warnings(q) if 'text' in a or 'contrast' in a]]
    f = [np.asarray(i.convert('L').resize((64, 48)), float) for _, i in I]
    for a in range(len(f)):
        for b in range(a + 1, len(f)):
            if np.abs(f[a] - f[b]).max() < 3: r.append(f'scenes "{I[a][0]}" and "{I[b][0]}" are the same image')
    return list(dict.fromkeys(r)), I

def judge(folder):
    J, e = read_json(os.path.join(folder, 'judge.json'))
    if e: return [e + ': whoever drew it does not approve it. Follow the judge section in guide/6-prove.md']
    r = []
    if J.get('mark') != mark(folder): r.append(f'the judgement is of another version of the drawing (the current one is {mark(folder)}): judge again')
    if not J.get('judge'): r.append('judge.json does not say who judged')
    if J.get('drew_it'): r.append('whoever judged also drew it')
    N = J.get('ratings') or {}
    for n in RATINGS:
        v = N.get(n) or {}; v = v if isinstance(v, dict) else {'rating': v}
        if v.get('rating') != 2: r.append(f'{n} rating: {v.get("rating")}. {v.get("why", "")}')
        elif len(v.get('why', '')) < 25: r.append(f'{n} rating does not say what was seen')
    if J.get('looks_foreign'): r.append('in the jury, the screen looked foreign: ' + str(J.get('reason', '')))
    return r + [f'{d.get("severity")} defect: {d.get("what")} at {d.get("where")}' for d in J.get('defects', []) if d.get('severity') != 'low']

def game(folder):
    J, e = read_json(os.path.join(folder, 'game.json'))
    if e: return [e + ': someone still has to test it in the game']
    r = [] if J.get('mark') == mark(folder, True) else ['the in-game test is of another version (the current one is ' + mark(folder, True) + ')']
    if not any(os.path.exists(os.path.join(folder, p)) for p in J.get('screenshots', [])): r.append('no in-game screenshot')
    return r + [f'in game, "{n}": {J.get(n, "not tested")}' for n in GAME if J.get(n) != 'ok']

def jury(folder, screens):
    """Original screens and yours, same background and scale, shuffled. The answer goes to jury-answer.txt."""
    rec = check.open_package(package(folder)); C, e = read_json(os.path.join(folder, 'scenes.json')); filled = next((v for k, v in (C or {}).items() if k.lower().startswith('full')), {})
    mine_ = check.preview(check.apply(rec, filled, folder)[0]); background = (92, 96, 88); T = []
    for n, i in [('MOD', mine_)] + [(t, ts3.screen(t)) for t in screens]:
        a = np.asarray(i.convert('RGB')).astype(int); m = np.abs(a - a[-1, -1]).max(-1) > 6; y, x = np.where(m); i = i.convert('RGB').crop((max(0, x.min() - 12), max(0, y.min() - 12), x.max() + 12, y.max() + 12)); q = np.asarray(i).copy(); q[(np.abs(q.astype(int) - a[-1, -1]).max(-1) <= 6)] = background; T.append((n, Image.fromarray(q)))
    random.shuffle(T); check.sheet([('ABCDEFGH'[k], i.convert('RGBA')) for k, (_, i) in enumerate(T)], 2000).convert('RGB').save(os.path.join(folder, 'jury.png'))
    open(os.path.join(folder, 'jury-answer.txt'), 'w', encoding='utf-8').write('\n'.join('ABCDEFGH'[k] + ' = ' + n for k, (n, _) in enumerate(T))); print('jury.png is ready. Give the judge: jury.png, validation.png, JUDGE.md and the mark', mark(folder), '- never jury-answer.txt')

def package(folder):
    p = glob.glob(os.path.join(folder, '*.package'))
    if len(p) != 1: sys.exit(f'the folder must have exactly one .package; it has {len(p)}')
    return p[0]

def ideas(folder):
    """The options, before the choice: truly different structures, all of them finished."""
    md = open(os.path.join(folder, 'PROJECT.md'), encoding='utf-8').read() if os.path.exists(os.path.join(folder, 'PROJECT.md')) else ''
    m = re.search(r'^[-*\s]*color reference:\s*(.+)$', md, re.M | re.I); check.REFERENCE[:] = m[1].replace(',', ' ').split() if m else []
    G = [('1. Idea', [x for x in idea(folder, md) if '"Choice"' not in x])]; I = {}; good = []
    for d in sorted(glob.glob(os.path.join(folder, 'options', '[A-H]'))):
        rec = check.open_package(package(d)); l = os.path.basename(d); I[l] = check.preview(rec); v = ['ERROR ' + x for x in check.errors_in(rec)] + check.warnings(rec) + finish.finish(rec) + [x for x in ergonomics(rec) if '30%' not in x]
        ok = accepted(md); v = [x for x in dict.fromkeys(v) if x.startswith('ERROR') or not any(a in x.lower() for a, _ in ok)] + details.gate(d); G.append((f'Option {l}', v)); good += [] if v else [(l, d)]      # a detail defect is never accepted, it gets fixed
    k = sorted(I); n, _ = asked(md); v = [] if len(k) == n or not n and len(k) >= 3 else [f'found {len(k)} option(s) in options/A, B...; I need {n or "5 (3 for a small request)"}']
    v += finish.outlines(I, md)
    for l in k:
        q = [x for x in ergonomics(check.open_package(package(os.path.join(folder, 'options', l)))) if '30%' in x]; q and print(f'{l}: {len(q)} texts without slack for other languages; fix it in the chosen letter')
    G.append(('Difference', v))
    for n, v in G: print(f'{n}: {"passed" if not v else "FAILED"}'); [print('  -', x) for x in v]
    if I: check.sheet([(l, i) for l, i in I.items()], 2600).convert('RGB').save(os.path.join(folder, 'ideas.png')); print('ideas.png: the options side by side, at the same scale')
    e = os.path.join(folder, 'approved'); shutil.rmtree(e, ignore_errors=True)
    if any(v for _, v in G): print('\nNOTHING TO SHOW YET. Fix it and run again; the approved/ folder only exists when everything passes.'); return 2
    os.makedirs(e); [shutil.copy(os.path.join(d, 'drawing.png'), os.path.join(e, l + '.png')) for l, d in good]; print('approved/: these images can be shown'); return 0

def accepted(md):
    """Lines "accepted: part of the warning | reason". Only drawing warnings can be accepted; a reason under 25 letters does not count."""
    return [(a.strip().lower(), m.strip()) for a, m in re.findall(r'^[-*\s]*accepted:\s*(.+?)\s*\|\s*(.+)$', md, re.M | re.I) if len(m.strip()) >= 25 and len(a.strip()) >= 8]

def validate(folder):
    md = open(os.path.join(folder, 'PROJECT.md'), encoding='utf-8').read() if os.path.exists(os.path.join(folder, 'PROJECT.md')) else ''; ok = accepted(md); rec = check.open_package(package(folder))
    m = re.search(r'^[-*\s]*color reference:\s*(.+)$', md, re.M | re.I); check.REFERENCE[:] = m[1].replace(',', ' ').split() if m else []
    scenes, I = situations(folder, rec); est = check.states(rec)
    G = [('1. Idea', idea(folder, md), 0), ('2. Drawing', [('ERROR ' + x) for x in check.errors_in(rec)] + check.warnings(rec) + finish.finish(rec) + [f'{n}: {x}' for n, im in I if n.lower().startswith('full') for x in finish.weight(im)], 1), ('3. Use', ergonomics(rec) + without_color(rec), 1), ('4. Situations', scenes, 1),
         ('5. Flow', behavior.flow(folder, rec), 0), ('6. Motion', behavior.motion(folder, rec, md), 1), ('7. Player', behavior.player(folder, mark(folder), rec), 0), ('8. Judge', judge(folder), 0),
         ('9. Code', behavior.code(folder, rec), 0), ('10. Game', game(folder), 0)]
    L = ['# Validation', '', f'Drawing version: `{mark(folder)}`. Package version: `{mark(folder, True)}`', '']; failed = []
    for name, v, pode in G:
        ac = [(x, m) for x in v for a, m in ok if pode and not x.startswith('ERROR') and a in x.lower()]; v = [x for x in v if x not in [q for q, _ in ac]]
        L += [f'## {name}: {"passed" if not v else "FAILED"}', ''] + ['- ' + x for x in v] + [f'- accepted: {x} ({m})' for x, m in ac] + ['']; failed += [name] if v else []
    r = 0 if not failed else 1 if failed == ['10. Game'] else 2
    L += ['**' + ('Ready to deliver.', 'Drawing approved. In-game test missing: say so when you deliver.', 'Do not deliver: go back to the failed step.')[r] + '**']
    open(os.path.join(folder, 'VALIDATION.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    if I:   # the same normal screen, blurred (what is left is the highlight) and without color
        b = I[next((k for k, (n, _) in enumerate(I) if n.lower().startswith('full')), 0)][1].convert('RGB'); F = check.sheet(I + [('blurred: what is left is the highlight', b.filter(ImageFilter.GaussianBlur(7)).convert('RGBA')), ('no color', b.convert('L').convert('RGBA'))])
        S = Image.new('RGB', (max(F.width, est.width), F.height + est.height + 12), (30, 40, 70)); S.paste(F.convert('RGB'), (0, 0)); S.paste(est.convert('RGB'), (0, F.height + 12)); S.save(os.path.join(folder, 'validation.png'))
    if I:   # after the choice: the situations that can be shown, held to the same bar as the options
        e = os.path.join(folder, 'approved'); bads = [f for f in failed if f[:2] in ('1.', '2.', '3.', '4.')]; missing = details.gate(folder) if os.path.exists(os.path.join(folder, 'drawing.png')) else ['drawing.png is missing from the project folder']
        shutil.rmtree(e, ignore_errors=True)
        if bads or missing: L += ['', 'approved/ was not created: ' + '; '.join(bads + missing[:4])]
        else: os.makedirs(e); [im.convert('RGB').save(os.path.join(e, f'{k:02d} {re.sub(chr(91) + "^" + chr(92) + "w -]", "", n)}.png')) for k, (n, im) in enumerate(I, 1)]; L += ['', 'approved/: one image per situation, they can be shown']
    short = [l for l in L[4:] if l and not l.startswith('- accepted')]; n = 0
    for l in short:      # on screen, up to 6 lines per gate; everything is in VALIDATION.md
        n = n + 1 if l.startswith('- ') else 0
        if n <= 6: print(l[:220])
        elif n == 7: print('  ... more in VALIDATION.md')
    return r

def self_test():
    from layout import background, button, text, R, FONT, layout, VISIBLE
    f = lambda children: {(ts3.LAYO, 0, 1): layout(background(1, R(0, 0, 300, 200), None, children, VISIBLE)).encode()}
    a = ergonomics(f([button(2, R(0, 0, 40, 40), 'x'), button(3, R(10, 0, 40, 40), 'x', tip='Ok')])); assert any('no tooltip' in x for x in a) and any('same click' in x for x in a), a
    a = ergonomics(f([text(4, R(0, 0, 60, 16), FONT[10], 1, caption='Ingredients'), text(5, R(0, 6, 60, 16), FONT[10], 1, caption='Price list')])); assert any('overlap' in x for x in a) and any('30%' in x for x in a), a
    assert not ergonomics(f([button(2, R(0, 0, 40, 40), 'x', tip='Ok'), text(4, R(60, 0, 200, 16), FONT[10], 1, caption='All good')]))
    assert accepted('accepted: identical buttons | they are stars, placed like the real sky') and not accepted('accepted: identical buttons | ok')
    L = '# Options\nA: faithful; screen Shop; shape double window; bet: nobody notices it is a mod, but it takes all the room\nB: rethought; screen Buy; shape corner; bet: stays open while you play, but holds very little\nC: rethought; screen Shop; shape double window; bet: the same list with another question in the title\n'
    a = idea('.', L); assert any('A and C have the same shape' in x for x in a) and any('A and C come from' in x for x in a) and not any('option B' in x for x in a), a
    P = '# Options\nasked: 2, %s\nbased on: apple\nA: faithful; screen Shop; shape double window; bet: nobody can tell it is a mod, but it covers everything\nB: %s; screen Buy; shape scene; bet: you shop from the shelves, but it takes the whole screen\n'
    assert not any('the person asked' in x for x in idea('.', P % ('both', 'free'))) and any('the person asked' in x for x in idea('.', P % ('creative, 3'[:8], 'free') + 'C: free; screen CAF; shape map; bet: one more than what was asked for, so it fails\n')) and any('the person asked' in x for x in idea('.', P % ('both', 'faithful')))
    print('validator ok')

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    if a[0] == '--test': self_test()
    elif not os.path.isdir(a[0]): sys.exit(f'folder "{a[0]}" does not exist. The folder comes first: python tools/validate.py FOLDER --ideas'
)
    elif '--ideas' in a: sys.exit(ideas(a[0]))
    elif '--jury' in a: jury(a[0], a[a.index('--jury') + 1:])
    else: sys.exit(validate(a[0]))
