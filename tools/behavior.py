"""Working gates: flow, motion, code and player. validate.py calls this file.

  python tools/behavior.py prototype FOLDER    creates prototype.html: the clickable screen, with states, motion and tasks
  python tools/behavior.py film FOLDER         creates motion.png: the screen opening, frame by frame

flow.json:
  {"start": "Empty",
   "clicks": {"Empty": {"0x7E570100": "One item", "0x7E570003": "close"}, "One item": {...}},
   "tasks": {"Buy an apple": "Paid"},              what to ask the player, without naming buttons: the scene that proves they managed
   "no_way_back": ["Paid"]}                        scenes with no undo, on purpose

A screen with too many combinations (shop, inventory) uses model.js instead of flow.json: the live screen, in plain JavaScript.
  var model = {
    start: function (n) { return {...}; },                       state when the screen opens; n = 0 is the usual one, 1, 2... are other players (poor, full shop, nothing for sale)
    click: function (e, id) { ...; return e; },                  id in lowercase ('0x7e570100'); null = closes the screen
    screen: function (e) { return {'0x7e570100': {visible: true, text: '', state: 'disabled', image: 'photos/x.png', tip: ''}}; },
    check: function (e) { return ''; },                          what can never be false; returns the error
    scenes: {'Empty': [], 'One item': ['0x7e570100']},           clicks that lead to each situation; {n: 2, clicks: [...]} uses another start; text = why it does not apply
    starts: 3,                                                   how many different starts there are
    tasks: [{ask: 'Buy an apple', solution: ['0x...'], done: function (e) { return e.paid; }}] };
  python tools/behavior.py scenes FOLDER        writes scenes.json from the model
"""
import base64, collections, glob, io, json, os, re, shutil, subprocess, sys, tempfile
from PIL import Image
import ts3, check

TIMES = {'Fade': (.2, .35), 'Glide': (.3, .6), 'GlowModulate': (.15, .3), 'Grow': (.15, .4)}

def buttons(rec):
    """{id: (x, y, w, h, enabled, images)} of the buttons that show, with their position on screen."""
    from validate import visible_windows
    r = {}
    for o, n, x, y, w, h in visible_windows(rec):
        if 'Button' in (o.get('cls') or ''):
            p = ts3.prop(o, 'ButtonDrawable'); v = [int(i or '0', 16) for i in re.findall(r'<value type="image" key="(?:[0-9a-fA-F]{8}:[0-9a-fA-F]{8}:)?([0-9a-fA-F]{16})?"', ts3.ET.tostring(p, 'unicode'))[:8]] if p is not None else []
            r[int(ts3.prop(o, 'ControlID').get('value'), 16)] = (x, y, w, h, bool(int(ts3.prop(o, 'WindowFlags').get('value'), 16) & 2), v)
    return r

def enabled_ids(rec, changes):
    q = check.apply(rec, changes)[0] if not any('image' in v for v in changes.values()) else check.apply(rec, {k: {a: b for a, b in v.items() if a != 'image'} for k, v in changes.items()})[0]
    des = {int(k, 0) for k, v in changes.items() if v.get('state') == 'disabled'}; return {i for i, b in buttons(q).items() if b[4] and i not in des}

def path_of(F, de, until):
    """Fewest clicks between two scenes, or None."""
    fila, check_button = collections.deque([(de, 0)]), {de}
    while fila:
        c, n = fila.popleft()
        if c == until: return n
        for d in F['clicks'].get(c, {}).values():
            if d not in check_button: check_button.add(d); fila.append((d, n + 1))

def le(folder, n):
    from validate import read_json
    return read_json(os.path.join(folder, n))

# the JavaScript shipped with Windows (cscript) is old: these two pieces are missing. With Node installed, Node is used, it is faster
POLI = r'''if(![].indexOf)Array.prototype.indexOf=function(x){for(var i=0;i<this.length;i++)if(this[i]===x)return i;return -1};
if(typeof JSON=='undefined')JSON={parse:function(s){return eval('('+s+')')},stringify:function(v){var r=[],k;if(v===null||v===undefined)return 'null';if(typeof v=='string')return '"'+v.replace(/[\\"\x00-\x1f]/g,function(c){return '\\u'+('000'+c.charCodeAt(0).toString(16)).slice(-4)})+'"';if(typeof v!='object')return String(v);if(v instanceof Array){for(k=0;k<v.length;k++)r.push(JSON.stringify(v[k]));return '['+r.join(',')+']'}for(k in v)if(typeof v[k]!='function'&&v[k]!==undefined)r.push(JSON.stringify(k)+':'+JSON.stringify(v[k]));return '{'+r.join(',')+'}'}};
'''
ROBOT = r'''
function clean(m){var r={},k;for(k in m)r[k.toLowerCase()]=m[k];return r}
function copy(e){return JSON.parse(JSON.stringify(e))}
function alive(m){var r=[],i,b,p,q,ok;for(i in B){b=B[i];ok=b.l&&!(m[i]&&m[i].state=='disabled');for(p=i;ok&&p;p=J[p].p){q=m[p]&&m[p].visible!==undefined?m[p].visible:J[p].v;if(!q)ok=false}if(ok)r.push(i)}return r}
var seed=7;function rand(n){seed=(seed*1103515245+12345)%2147483648;return Math.floor(seed/2147483648*n)}
function walk(l){var n=l.n||0,e,i;l=l.clicks||l;e=model.start(n);for(i=0;i<l.length;i++){if(alive(clean(model.screen(e))).indexOf(l[i].toLowerCase())<0)throw new Error('click '+(i+1)+' on '+l[i]+': hidden or disabled');e=model.click(e,l[i].toLowerCase());if(e===null)break}return e}
var S={scenes:{},errors:[],tasks:[],clicks:0,used:{}},k,t,e,m,v,i,a,b,x;function error(s){if(S.errors.length<25&&S.errors.indexOf(s)<0)S.errors.push(s)}
for(k in model.scenes){if(typeof model.scenes[k]=='string'){S.scenes[k]=model.scenes[k];continue}try{S.scenes[k]=clean(model.screen(walk(model.scenes[k])))}catch(x){error('scene "'+k+'": '+x.message)}}
for(i=0;i<model.tasks.length;i++){t=model.tasks[i];try{e=walk({n:t.n,clicks:t.solution});S.tasks.push({task:t.ask,clicks:t.solution.length});if(e===null||!t.done(e))error('the solution does not complete the task "'+t.ask+'"');if(t.done(model.start(t.n||0)))error('the task "'+t.ask+'" is already complete at the start')}catch(x){error('task "'+t.ask+'": '+x.message)}}
var lap=0;if(EXPLORE){e=model.start(0);for(k=0;k<EXPLORE;k++){try{m=clean(model.screen(e));for(a in m)if(!J[a])error('screen() changes '+a+', which is not in the layout');v=alive(m);if(!v.length){error('no button enabled: dead end');break}i=v[rand(v.length)];a=JSON.stringify(m);b=JSON.stringify(e);e=model.click(copy(e),i);S.used[i]=1;S.clicks++;if(e===null){e=model.start(++lap%(model.starts||1));continue}if(JSON.stringify(clean(model.screen(e)))==a)error('enabled button '+i+' changes nothing on screen, in state '+b.substr(0,160));x=model.check?model.check(e):'';if(x)error(x+', after clicking '+i);if(rand(400)==0)e=model.start(++lap%(model.starts||1))}catch(x){error('the model broke on the click on '+i+': '+x.message);break}}
for(i in B)if(!S.used[i])error('button '+i+' never showed up enabled in '+EXPLORE+' clicks')}
OUT(JSON.stringify(S));'''

def model_windows(rec):
    J, B, stack_ = {}, {}, []
    for k, b in rec.items():
        if k[0] != ts3.LAYO: continue
        for o, n, x, y, w, h in ts3.windows(b.decode('utf-8-sig')):
            i = ts3.prop(o, 'ControlID').get('value').lower(); f = int(ts3.prop(o, 'WindowFlags').get('value'), 16); stack_ = stack_[:n]; J[i] = {'p': stack_[-1] if stack_ else '', 'v': f & 1}; stack_.append(i)
            if 'Button' in (o.get('cls') or ''): B[i] = {'l': bool(f & 2)}
    return J, B

def robot(folder, rec, explore=0):
    J, B = model_windows(rec); js = open(os.path.join(folder, 'model.js'), encoding='utf-8-sig').read()
    body_ = f'{POLI}{js}\n(function(model,J,B,EXPLORE){{' + ROBOT + f'}})(model,{json.dumps(J)},{json.dumps(B)},{explore});'; asc = ''.join(c if ord(c) < 128 else '\\u%04x' % ord(c) for c in body_); node = shutil.which('node')
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, 'robot.js'); open(p, 'w', encoding='ascii').write('var OUT=function(s){s=s.replace(/[^\\x00-\\x7f]/g,function(c){return "\\\\u"+("000"+c.charCodeAt(0).toString(16)).slice(-4)});if(typeof WScript!="undefined")WScript.Echo(s);else console.log(s)};' + asc)
        q = subprocess.run([node, p] if node else ['cscript', '//nologo', p], capture_output=True, text=True, errors='replace', timeout=110)
    try: return json.loads(q.stdout)
    except ValueError: return {'errors': ['model.js does not run: ' + (q.stdout + q.stderr).strip()[-300:].replace(p, 'model.js')], 'scenes': {}, 'tasks': [], 'clicks': 0}

def tasks(folder, rec):
    """[(task, fewest clicks)]"""
    if os.path.exists(os.path.join(folder, 'model.js')): return [(t['task'], t['clicks']) for t in robot(folder, rec)['tasks']]
    F = le(folder, 'flow.json')[0]; return [(t, path_of(F, F['start'], f)) for t, f in F.get('tasks', {}).items()] if F else []

def flow(folder, rec):
    if os.path.exists(os.path.join(folder, 'model.js')):
        S = robot(folder, rec, 6000); r = list(S['errors']); C = le(folder, 'scenes.json')[0]
        if S['scenes'] and C != S['scenes']: r.append('scenes.json is not what the model shows: run python tools/behavior.py scenes FOLDER')
        if len(S['tasks']) < 3: r.append('write at least 3 player tasks: the main one, fixing a mistake and the blocked situation')
        return r + [f'task "{t["task"]}" takes {t["clicks"]} clicks; over 7 the path is too long' for t in S['tasks'] if t['clicks'] > 7]
    F, e = le(folder, 'flow.json'); C, e2 = le(folder, 'scenes.json')
    if e or e2: return [e or e2]
    r = []; K = F.get('clicks', {}); ini = F.get('start')
    if ini not in C: return [f'the start scene "{ini}" is not in scenes.json']
    for c in {ini, *K, *(d for v in K.values() for d in v.values() if d != 'close')}:
        if not isinstance(C.get(c), dict): r.append(f'scene "{c}" of the flow is not in scenes.json'); continue
        living = enabled_ids(rec, C[c]); has = {int(i, 0) for i in K.get(c, {})}
        if c in K:
            r += [f'scene "{c}": button 0x{i:08X} looks enabled and does nothing' for i in sorted(living - has)] + [f'scene "{c}": the flow clicks 0x{i:08X}, which is hidden or disabled' for i in sorted(has - living)]
        else: r.append(f'scene "{c}": the flow reaches it and does not say what each button does')
        r += [f'scene "{c}": clicking {i} changes nothing on screen' for i, d in K.get(c, {}).items() if d == c]
        if path_of(F, ini, c) is None: r.append(f'scene "{c}" is never reached')
        if path_of(F, c, 'close') is None: r.append(f'dead end: you cannot close from scene "{c}"')
        if c != ini and c not in F.get('no_way_back', []) and path_of(F, c, ini) is None: r.append(f'you cannot get back to the start from scene "{c}": add undo, or list it in "no_way_back"')
    T = F.get('tasks', {})
    if len(T) < 3: r.append('write at least 3 player tasks: the main one, fixing a mistake and the blocked situation')
    for t, f in T.items():
        n = path_of(F, ini, f)
        if n is None: r.append(f'impossible task: "{t}"')
        elif n > 7: r.append(f'task "{t}" takes {n} clicks; over 7 the path is too long')
    return r

def effects(o):
    f = next((p for p in o.findall('prop') if p.get('name') == 'WinProcs'), None); return [] if f is None else f.findall('object')

def motion(folder, rec, md):
    r = []; opens = False; times = collections.defaultdict(set); C = le(folder, 'scenes.json')[0] or {}
    vars_ = [rec] + [check.apply(rec, {k: {a: b for a, b in v.items() if a != 'image'} for k, v in m.items()})[0] for m in C.values() if isinstance(m, dict)]; seen = set()
    from validate import visible_windows
    for q in vars_:
        for o, n, x, y, w, h in visible_windows(q):
            id = ts3.prop(o, 'ControlID').get('value')
            if id in seen: continue
            seen.add(id); ef = effects(o); btn = 'Button' in (o.get('cls') or '')
            for f in ef:
                t = ts3.prop(f, 'Time')
                if t is None or f.get('cls') not in TIMES: continue
                t = float(t.get('value')); a, b = TIMES[f.get('cls')]; times[f.get('cls'), n if f.get('cls') != 'GlowModulate' else 0].add(t)
                if not a <= t <= b: r.append(f'window {id}: {f.get("cls")} of {t:g} s; in the game it is between {a:g} and {b:g}')
            opens |= any(f.get('cls') in ('Fade', 'Glide', 'Grow') for f in ef)
            if btn:
                s = ts3.prop(o, 'SoundGroup')
                if s is None or not int(s.get('value'), 0): r.append(f'button {id} is silent: no sound group')
                p = ts3.prop(o, 'ButtonDrawable'); im = re.findall(r'<value type="image" key="([^"]+)"', ts3.ET.tostring(p, 'unicode'))[:4] if p is not None else []
                if not any(f.get('cls') == 'GlowModulate' for f in ef) and len(set(im)) < 3: r.append(f'button {id}: does not react to the mouse')
    if not opens: r.append('the screen pops in all at once: use appear() on the outer window')
    r += [f'{k[0]} with different times on the same level: {sorted(v)}. One clock only' for k, v in times.items() if len(v) > 1]
    m = re.search(r'^#+\s*(?:\d+\.?\s*)?Motion.*?\n(.*?)(?=^#|\Z)', md, re.M | re.S | re.I); L = [l for l in (m[1].splitlines() if m else []) if l.count('|') >= 4 and not set(l) <= set('|-: ')][1:]
    if len(L) < 5: r.append('PROJECT.md: the "Motion" section needs the table action | what moves | time | sound, with at least 5 actions')
    for l in L:
        v = [c.strip() for c in l.strip('| \n').split('|')]
        if any(not c for c in v[:4]): r.append('incomplete motion: ' + l.strip()[:70])
        else: r += [f'motion "{v[0]}": {t} ms; go over 600 only with a reason' for t in re.findall(r'(\d+)\s*ms', v[2]) if int(t) > 600 or int(t) < 80]
    return r

def code(folder, rec):
    """Errors that crash or annoy in the game, and the logic tested outside it with random clicks."""
    cs = [p for p in glob.glob(os.path.join(folder, '*.cs'))]; L = [p for p in cs if p.endswith('Logic.cs')]; T = [p for p in cs if p.endswith('Test.cs')]; mod = [p for p in cs if p not in T]
    if not mod: return ['no code (.cs) in the folder']
    r = check.script(rec, mod); c = re.sub(r'//[^\n]*|/\*.*?\*/', '', '\n'.join(open(p, encoding='utf-8-sig').read() for p in mod), flags=re.S)
    method_ = lambda n: (re.search(r'\b' + n + r'\s*\([^)]*\)\s*\{(.*?)\n        \}', c, re.S) or [0, None])[1]
    for ev in re.findall(r'(?:OnWorldLoadFinished\w*|\.Tick)\s*\+=\s*(?:new [\w.<>]+\()?(\w+)', c):
        b = method_(ev)
        if b is not None and 'try' not in b: r.append(f'{ev}: no try; an error here freezes the game or repeats every frame')
    if 'IgnoreMouse = true' in c and 'IgnoreMouse = false' not in c: r.append('the world is blocked and never released')
    if 'IgnoreMouse' not in c and 'UICategory.Dialogs' not in c and 'ModalDialog' not in c: r.append('clicks on the panel go through to the world: use Utilities.BlockScene')
    if re.search(r'LoadLayout\s*\(', c) and 'LoadLayoutAndAddToWindow' not in c: r.append('load with LoadLayoutAndAddToWindow and UICategory, or the tooltip ends up underneath')
    if re.search(r'\$"|\basync\b|\?\.|=>\s*\{?', c) and re.search(r'\$"|\basync\b|\w\?\.\w', c): r.append('C# too new: the game uses C# 3')
    if re.search(r'catch\s*(\([^)]*\))?\s*\{\s*\}', c) and 'StyledNotification' not in c: r.append('errors swallowed without telling the player anything')
    for ev in set(re.findall(r'(\w+\.\w*(?:Changed|Tick))\s*\+=', c)):
        if ev + ' -=' not in c: r.append(f'{ev}: hooked and never unhooked; on the second opening it runs twice')
    v = {}
    for n, e in re.findall(r'\b(k\w+)\s*=\s*([\w\s+]+?)\s*[,;]', c):
        try: v[n] = sum(v[p] if p in v else int(p, 0) for p in map(str.strip, e.split('+')))
        except ValueError: pass
    used = {n: len(re.findall(r'\b' + n + r'\b', c)) > 1 for n in v}
    for k, b in rec.items():
        if k[0] != ts3.LAYO: continue
        for o, *_ in ts3.windows(b.decode('utf-8-sig')):
            if 'Button' in (o.get('cls') or ''):
                i = int(ts3.prop(o, 'ControlID').get('value'), 16); a = [(i - x, n) for n, x in v.items() if 0 <= i - x < 0x100 and x >> 16 == i >> 16]
                if not a or not used[min(a)[1]]: r.append(f'button 0x{i:08X}: the code does not handle it')
    if not L or not T: return r + ["put the mod's rules in *Logic.cs (without Sims3.UI) and write *Test.cs; see examples/panel/ExampleLogic.cs"]
    if any('Sims3.UI' in open(p, encoding='utf-8-sig').read() for p in L): return r + ['*Logic.cs cannot use Sims3.UI: that way it runs and is tested outside the game']
    csc = os.path.join(os.environ.get('WINDIR', 'C:\\Windows'), 'Microsoft.NET', 'Framework', 'v3.5', 'csc.exe')
    if not os.path.exists(csc): return r + ['.NET Framework 3.5 is missing, needed to test the logic']
    with tempfile.TemporaryDirectory() as d:
        x = os.path.join(d, 'test.exe'); q = subprocess.run([csc, '/nologo', '/out:' + x, *L, *T], capture_output=True, text=True, errors='replace')
        if q.returncode: return r + ['the logic does not compile: ' + q.stdout.strip()[:300]]
        try: q = subprocess.run([x], capture_output=True, text=True, errors='replace', timeout=60)
        except subprocess.TimeoutExpired: return r + ['the logic test did not finish in 60 s']
        m = re.search(r'clicks:\s*(\d+)', q.stdout)
        if q.returncode: r.append('logic test failed: ' + (q.stdout + q.stderr).strip()[-300:])
        elif not m or int(m[1]) < 10000: r.append('the test needs at least 10000 random clicks and must print "clicks: N"')
    return r

def player(folder, mark, rec):
    U, e = le(folder, 'player.json'); T = tasks(folder, rec)
    if e or not T: return [(e or 'no tasks') + ': give prototype.html and PLAYER.md to someone who has never seen the screen']
    r = [] if U.get('mark') == mark else ['the player test is of another version']
    if not U.get('player') or U.get('knew'): r.append('the tester must be someone who has never seen the screen')
    for t, n in T:
        v = next((x for x in U.get('tasks', []) if x.get('task') == t), None)
        if not v: r.append(f'task not tested: "{t}"'); continue
        if not v.get('managed'): r.append(f'the player could not do it: "{t}". {v.get("doubt", "")}')
        elif n is not None and v.get('clicks', 99) > n * 1.5 + 1: r.append(f'"{t}": {v["clicks"]} clicks for a path of {n}')
        if v.get('on_empty', 0) > 1: r.append(f'"{t}": {v["on_empty"]} clicks where nothing happens')
        if v.get('doubt'): r.append(f'doubt on "{t}": {v["doubt"]}')
    return r + ['broken expectation: ' + x for x in U.get('surprises', [])]

def film(folder):
    """The screen opening in 6 frames, with the effects in the layout."""
    from validate import package
    rec = check.open_package(package(folder)); C = le(folder, 'scenes.json')[0] or {}; F = le(folder, 'flow.json')[0] or {}; im = check.preview(check.apply(rec, C.get(F.get('start'), {}) or next((v for v in C.values() if isinstance(v, dict)), {}), folder)[0]); bg = Image.new('RGBA', im.size, (96, 84, 70, 255)); I = []; dx = dy = 0; tf = tg = 0
    for k, b in rec.items():
        if k[0] == ts3.LAYO:
            for o, *_ in ts3.windows(b.decode('utf-8-sig')):
                for f in effects(o):
                    t = float(ts3.prop(f, 'Time').get('value'))
                    if f.get('cls') == 'Fade' and not tf: tf = t
                    if f.get('cls') == 'Glide' and not tg: tg = t; dx, dy = map(float, ts3.prop(f, 'Offset').get('value').split(','))
    for t in (0, .06, .12, .2, .3, .5):
        a = min(1, t / tf) if tf else 1; q = 1 - (1 - min(1, t / tg)) ** 4 if tg else 1; s = Image.new('RGBA', im.size, (96, 84, 70, 255)); s.paste(im, (round(dx * (1 - q)), round(dy * (1 - q)))); I.append((f'{t * 1000:.0f} ms', Image.blend(bg, s, a)))
    check.sheet(I, 2400).convert('RGB').save(os.path.join(folder, 'motion.png')); return dx, dy, tf, tg

def css_font(pt): return round(pt * 4 / 3)
def live(folder, title_='Prototype', extra=''):
    """prototype.html driven by model.js: each layout window is an element, with the 8 states."""
    from validate import package, mark
    rec = check.open_package(package(folder)); dx, dy, tf, tg = film(folder); png = {k[2]: b for k, b in rec.items() if k[0] == ts3.PNG}; G = {}; W = []; stack_ = []
    u = lambda b, m='png': f'data:image/{m};base64,' + base64.b64encode(b).decode()
    def g(i):
        if not i: return ''
        if i not in png:
            s = io.BytesIO(); ts3.texture('%016x' % i).save(s, 'PNG'); png[i] = s.getvalue()
        s = io.BytesIO(); Image.open(io.BytesIO(png[i])).save(s, 'WEBP', quality=94, method=4); G['%016x' % i] = u(s.getvalue(), 'webp'); return '%016x' % i
    for k, b in rec.items():
        if k[0] != ts3.LAYO: continue
        for o, n, x, y, w, h in ts3.windows(b.decode('utf-8-sig')):
            v = lambda p, z='': (ts3.prop(o, p).get('value') if ts3.prop(o, p) is not None else None) or z
            id = v('ControlID').lower(); f = int(v('WindowFlags'), 16); stack_ = stack_[:n]; btn = 'Button' in (o.get('cls') or ''); j = {'i': id, 'p': stack_[-1] if stack_ else '', 'x': round(x, 1), 'y': round(y, 1), 'w': w, 'h': h, 'v': f & 1, 'l': bool(f & 2), 'd': v('TooltipText')}; stack_.append(id)
            if btn: j['b'] = [g(int(q or '0', 16)) for q in re.findall(r'<value type="image" key="(?:[0-9a-fA-F]{8}:[0-9a-fA-F]{8}:)?([0-9a-fA-F]{16})?"', ts3.ET.tostring(ts3.prop(o, 'ButtonDrawable'), 'unicode'))[:8]]
            elif o.get('cls') == 'Text': j['t'] = v('Caption'); j['f'] = css_font(check.PT.get(int(v('TextFont', '0'), 0), 12)); j['c'] = '#' + v('TextColor')[-6:]; j['a'] = v('HorizontalAlign') == '4'
            else: q = ts3.images(o)[:1]; j['g'] = g(int(q[0].split(':')[-1], 16)) if q else ''
            W.append(j)
    js = open(os.path.join(folder, 'model.js'), encoding='utf-8-sig').read(); F = {}
    for p in glob.glob(os.path.join(folder, 'photos', '*.png')): s = io.BytesIO(); Image.open(p).save(s, 'WEBP', quality=94); F['photos/' + os.path.basename(p)] = u(s.getvalue(), 'webp')
    X = [(j['x'], j['y'], j['x'] + j['w'], j['y'] + j['h']) for j in W if j.get('g') or j.get('b')]; d = json.dumps({'W': W, 'G': G, 'F': F, 'mark': mark(folder), 'x': min(a[0] for a in X), 'y': min(a[1] for a in X), 'w': max(a[2] for a in X) - min(a[0] for a in X), 'h': max(a[3] for a in X) - min(a[1] for a in X), 'dx': dx, 'dy': dy, 'tf': tf, 'tg': tg}, ensure_ascii=False).replace('</', '<\\/')
    return LIVE.replace('/*DATA*/', d).replace('/*MODEL*/', js).replace('<!--TITLE-->', title_).replace('/*EXTRA*/', extra)

def prototype(folder):
    if os.path.exists(os.path.join(folder, 'model.js')): open(os.path.join(folder, 'prototype.html'), 'w', encoding='utf-8').write(live(folder)); print('prototype.html is ready; it contains game images: do not publish it'); return
    from validate import package, mark
    rec = check.open_package(package(folder)); C, F = le(folder, 'scenes.json')[0], le(folder, 'flow.json')[0]; dx, dy, tf, tg = film(folder); png = {k[2]: b for k, b in rec.items() if k[0] == ts3.PNG}
    def b64(i, fmt='PNG'): s = io.BytesIO(); (i.convert('RGB') if fmt == 'JPEG' else i).save(s, fmt, **({'quality': 92} if fmt == 'JPEG' else {})); return f'data:image/{fmt.lower()};base64,' + base64.b64encode(s.getvalue()).decode()
    S = {}; G = {}
    def keep(i):
        k = '%016x' % i
        if k not in G and i in png: G[k] = b64(Image.open(io.BytesIO(png[i])))
        return k if k in G else ''
    for n in {F['start'], *F['clicks'], *(d for v in F['clicks'].values() for d in v.values() if d != 'close')}:
        q = check.apply(rec, C[n], folder)[0]; living = enabled_ids(rec, C[n]); dic = {}
        for k, b in q.items():
            if k[0] == ts3.LAYO:
                for o, *_ in ts3.windows(b.decode('utf-8-sig')):
                    t = ts3.prop(o, 'TooltipText')
                    if t is not None: dic[int(ts3.prop(o, 'ControlID').get('value'), 16)] = C[n].get(ts3.prop(o, 'ControlID').get('value'), {}).get('tip', t.get('value'))
        B = []
        for i, (x, y, w, h, lig, im) in buttons(q).items():
            m = im[0] == im[4] if len(im) > 4 else 0; B.append([round(x), round(y), round(w), round(h), i in living, F['clicks'].get(n, {}).get('0x%08X' % i, ''), dic.get(i, ''), keep(im[2]) if len(im) > 3 else '', keep(im[3]) if len(im) > 3 else ''])
        S[n] = {'img': b64(check.preview(q), 'JPEG'), 'b': B}
    w, h = Image.open(io.BytesIO(base64.b64decode(S[F['start']]['img'].split(',')[1]))).size
    d = json.dumps({'scenes': S, 'img': G, 'start': F['start'], 'tasks': F['tasks'], 'mark': mark(folder), 'w': w, 'h': h, 'dx': dx, 'dy': dy, 'tf': tf, 'tg': tg}, ensure_ascii=False).replace('</', '<\\/')
    open(os.path.join(folder, 'prototype.html'), 'w', encoding='utf-8').write(PAGE.replace('/*DATA*/', d)); print('prototype.html is ready; it contains game images: do not publish it')

PAGE = r'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Prototype</title><style>
body{margin:0;background:#60543f;font:15px/1.4 system-ui;color:#fff}#t{padding:10px 16px;background:#1e2846;display:flex;gap:16px;align-items:center;flex-wrap:wrap;min-height:44px}#t b{font-size:17px}button{font:inherit;padding:6px 12px}
#p{position:relative;overflow:hidden;margin:auto}#p>img{position:absolute;inset:0;transition:opacity .24s cubic-bezier(.25,1,.5,1)}.b{position:absolute;padding:0;border:0;background:none;background-size:100% 100%;cursor:pointer}.b:focus-visible{outline:2px solid #fff}.b[aria-disabled=true]{cursor:default}.b.no{animation:n .24s}@keyframes n{25%{transform:translateX(-3px)}75%{transform:translateX(3px)}}
#d{position:absolute;pointer-events:none;background:#fff;color:#0b246e;border:1px solid #36568e;border-radius:6px;padding:3px 8px;font-size:13px;opacity:0;transition:opacity .14s;white-space:nowrap;z-index:9}pre{white-space:pre-wrap;background:#111a33;margin:0;padding:12px}@media(prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}</style>
<div id="t"></div><div id="p"><div id="d"></div></div><pre id="r" hidden></pre><script>const D=/*DATA*/;
const P=document.getElementById('p'),T=document.getElementById('t'),tip=document.getElementById('d'),R=document.getElementById('r');P.style.width=D.w+'px';P.style.height=D.h+'px';
const L=Object.keys(D.tasks);let k=-1,scene,reg=[],v=null,t0=0;
function show(n,opening){scene=n;const S=D.scenes[n],i=new Image;i.src=S.img;i.style.opacity=0;P.querySelectorAll('.b').forEach(e=>e.remove());tip.style.opacity=0;const old=[...P.querySelectorAll('img')];P.insertBefore(i,tip);
 if(opening){old.forEach(e=>e.remove());i.style.opacity=1;i.animate([{opacity:0,transform:`translate(${D.dx}px,${D.dy}px)`},{opacity:1,offset:D.tg?Math.min(1,D.tf/D.tg):1},{opacity:1,transform:'none'}],{duration:(D.tg||.25)*1000,easing:'cubic-bezier(.25,1,.5,1)'})}else{requestAnimationFrame(()=>i.style.opacity=1);setTimeout(()=>old.forEach(e=>e.remove()),260)}
 S.b.forEach(([x,y,w,h,on,go,txt,a,b])=>{const e=document.createElement('button');e.className='b';e.style.cssText=`left:${x}px;top:${y}px;width:${w}px;height:${h}px`;e.setAttribute('aria-label',txt||'button');e.setAttribute('aria-disabled',!on);
  const glow=(f)=>{e.style.backdropFilter=on&&f?`brightness(${f})`:''};e.onpointerenter=()=>{glow(1.12);if(txt){tip.textContent=txt;tip.style.left=Math.max(4,Math.min(D.w-tip.offsetWidth-4,x+w/2-tip.offsetWidth/2))+'px';tip.style.top=(y>34?y-30:y+h+6)+'px';tip.style.opacity=1}};
  e.onpointerleave=()=>{glow(0);tip.style.opacity=0};e.onpointerdown=()=>glow(.85);e.onclick=ev=>{ev.stopPropagation();if(!on||!go){e.classList.remove('no');void e.offsetWidth;e.classList.add('no');if(v)v.on_empty++;return}
   if(v){v.clicks++;v.path.push(txt||'?')}if(go=='close'){P.animate([{opacity:1},{opacity:0}],{duration:250}).onfinish=()=>show(D.start,1);if(v)v.closed=(v.closed||0)+1;return}show(go);if(v&&go==D.tasks[L[k]]){v.managed=true;v.seconds=Math.round((Date.now()-t0)/1000);setTimeout(next,900)}};P.insertBefore(e,tip)})}
P.onclick=()=>{if(v)v.on_empty++};
function next(){if(v)reg.push(v);v=null;if(++k>=L.length)return finish();T.innerHTML='';const b=document.createElement('b');b.textContent=`Task ${k+1} of ${L.length}: ${L[k]}`;const s=document.createElement('button');s.textContent="I couldn't";s.onclick=next;T.append(b,s);v={task:L[k],managed:false,clicks:0,on_empty:0,path:[],doubt:''};t0=Date.now();show(D.start,1)}
function finish(){T.innerHTML='<b>Done. Copy the result into player.json and write your doubts and surprises.</b>';window.result={mark:D.mark,player:'',knew:false,tasks:reg,surprises:[]};R.hidden=false;R.textContent=JSON.stringify(result,null,1)}
(function(){T.innerHTML='';const b=document.createElement('b');b.textContent='Explore freely';const s=document.createElement('button');s.textContent='Start the tasks';s.onclick=()=>{k=-1;reg=[];next()};T.append(b,s);show(D.start,1)})()
</script></html>'''

LIVE = r'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title><!--TITULO--></title><style>
body{margin:0;background:#5c6058;font:15px/1.4 system-ui;color:#fff}#t{padding:10px 16px;background:#1e2846;display:flex;gap:16px;align-items:center;flex-wrap:wrap;min-height:36px}#t button{font:inherit;padding:6px 12px}pre{white-space:pre-wrap;background:#111a33;margin:0;padding:12px}
#cx{overflow:hidden;margin:18px auto;position:relative}#p{position:relative;transform-origin:0 0}.j{position:absolute;padding:0;border:0;margin:0;background:none center/100% 100% no-repeat;font-family:Arial,sans-serif;font-weight:700;display:flex;align-items:center;line-height:1.2;pointer-events:none;overflow:visible}.j.b{pointer-events:auto;cursor:pointer;touch-action:manipulation}.j.b:focus-visible{outline:2px solid #fff;outline-offset:1px;border-radius:6px}.j.b[aria-disabled=true]{cursor:default}.j[hidden]{display:none}
.glow{transition:filter .23s ease}@keyframes n{25%{transform:translateX(-3px)}75%{transform:translateX(3px)}}#d{position:absolute;pointer-events:none;background:#fff;color:#0b246e;border:1px solid #36568e;border-radius:6px;padding:4px 9px;font:13px Arial;opacity:0;transition:opacity .14s;white-space:nowrap;z-index:9}
@media(prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}/*EXTRA*/</style><div id="t"></div><div id="cx"><div id="p"><div id="d"></div></div></div><pre id="r" hidden></pre><script>/*MODEL*/
const D=/*DATA*/,$=i=>document.getElementById(i),P=$('p'),T=$('t'),tip=$('d'),R=$('r'),CX=$('cx'),E={},M={},CURVE='cubic-bezier(.25,1,.5,1)',calm=matchMedia('(prefers-reduced-motion:reduce)').matches;let e,mud={},tar=-1,reg=[],v=null,t0=0,sob=null;
const lower=m=>Object.fromEntries(Object.entries(m).map(([k,x])=>[k.toLowerCase(),x])),url=k=>k?`url("${D.G[k]}")`:'none';Object.values(D.G).forEach(u=>{new Image().src=u});
D.W.forEach(j=>{const b=j.b?'button':'div',x=document.createElement(b);x.className='j'+(j.b?' b':'');x.style.cssText=`left:${j.x-D.x}px;top:${j.y-D.y}px;width:${j.w}px;height:${j.h}px`;if(j.t!==undefined){x.style.fontSize=j.f+'px';x.style.color=j.c;x.style.justifyContent=j.a?'center':'flex-start';x.style.textAlign=j.a?'center':'left'}if(j.g)x.style.backgroundImage=url(j.g);E[j.i]=x;M[j.i]=j;P.insertBefore(x,tip);
 if(j.b){j.s=0;x.onpointerenter=()=>{if(sob&&sob!==j)release(sob);sob=j;j.m=1;paint(j);showTip(j)};x.onpointerleave=()=>release(j);x.onpointerdown=()=>{j.a_=1;paint(j)};x.onpointerup=()=>{j.a_=0;paint(j)};x.onfocus=()=>{if(x.matches(':focus-visible'))showTip(j)};x.onblur=()=>tip.style.opacity=0;x.onclick=ev=>{ev.stopPropagation();press(j)}}});
function release(j){j.m=j.a_=0;paint(j);if(sob===j)sob=null;tip.style.opacity=0}
function paint(j){const m=mud[j.i]||{},des=m.state?m.state=='disabled':!j.l,on=m.state=='selected'?4:0;E[j.i].style.backgroundImage=url(j.b[on+(des?1:j.a_?3:j.m?2:0)]);E[j.i].setAttribute('aria-disabled',des);if(on||j.b[0]!=j.b[4])E[j.i].setAttribute('aria-pressed',!!on);j.des=des}
function showTip(j){const t=(mud[j.i]||{}).tip||j.d,x=E[j.i];if(!t||x.hidden)return;tip.textContent=t;const l=x.offsetLeft+j.w/2-tip.offsetWidth/2;tip.style.left=Math.max(4,Math.min(D.w-tip.offsetWidth-4,l))+'px';tip.style.top=(x.offsetTop>34?x.offsetTop-30:x.offsetTop+j.h+6)+'px';tip.style.opacity=1}
function gone(j){for(let q=j;q;q=M[q.p]){const m=mud[q.i];if(!(m&&m.visible!==undefined?m.visible:q.v))return true}return false}
function redraw(de){const before={};D.W.forEach(j=>before[j.i]=[E[j.i].hidden,j.im,E[j.i].textContent]);mud=lower(model.screen(e));D.W.forEach(j=>{const x=E[j.i],m=mud[j.i]||{};x.hidden=gone(j);if(j.t!==undefined)x.textContent=m.text!==undefined?m.text:j.t;else if(j.b){paint(j);x.setAttribute('aria-label',m.tip||j.d||'button')}else if(m.image!==undefined){j.im=m.image;x.style.background=`url("${D.F[m.image]||''}") center/contain no-repeat`}else if(m.visible===false)j.im='';
  const a=before[j.i];if(calm||x.hidden||!de)return;if(j.im&&!j.b&&(a[0]||a[1]!=j.im)){const o=D.W.find(q=>q!==j&&q.im==j.im&&!E[q.i].hidden&&Math.abs(q.x+q.w/2-de.x-de.w/2)<de.w/2&&Math.abs(q.y+q.h/2-de.y-de.h/2)<de.h/2);x.animate(o?[{transform:`translate(${o.x+o.w/2-j.x-j.w/2}px,${o.y+o.h/2-j.y-j.h/2}px) scale(${o.w/j.w})`},{transform:'none'}]:[{opacity:0,transform:'translateY(-8px)'},{opacity:1,transform:'none'}],{duration:240,easing:CURVE})}else if(j.t!==undefined&&a[2]!=x.textContent)x.animate([{opacity:.2,transform:'translateY(3px)'},{opacity:1,transform:'none'}],{duration:240,easing:CURVE})});if(sob&&!E[sob.i].hidden)showTip(sob);else tip.style.opacity=0}
function press(j){if(j.des){E[j.i].style.animation='none';void E[j.i].offsetWidth;E[j.i].style.animation='n .24s';if(v)v.on_empty++;showTip(j);return}if(v){v.clicks++;v.path.push((mud[j.i]||{}).tip||j.d)}const n=model.click(JSON.parse(JSON.stringify(e)),j.i);if(n===null){if(v)v.closed=(v.closed||0)+1;P.animate([{opacity:1,transform:'none'},{opacity:0,transform:`translate(${D.dx}px,${D.dy}px)`}],{duration:D.tf*1000||1,easing:CURVE}).onfinish=()=>open_();return}e=n;redraw(j);if(v&&!v.managed&&model.tasks[tar].done(e)){v.managed=true;v.seconds=Math.round((Date.now()-t0)/1000);setTimeout(next,1100)}}
function open_(){e=model.start(tar>=0&&model.tasks[tar]?model.tasks[tar].n||0:0);redraw();if(!calm)P.animate([{opacity:0,transform:`${esc()} translate(${D.dx}px,${D.dy}px)`},{opacity:1,offset:D.tg?Math.min(1,D.tf/D.tg):1},{opacity:1,transform:esc()}],{duration:(D.tg||.25)*1000,easing:CURVE})}
let z=1;const esc=()=>`scale(${z})`;function fit(){z=Math.min(1.5,(document.documentElement.clientWidth-8)/D.w);if(z>1)z=Math.max(1,Math.min(z,(innerHeight-90)/D.h));P.style.width=D.w+'px';P.style.height=D.h+'px';P.style.transform=esc();CX.style.width=D.w*z+'px';CX.style.height=D.h*z+'px'}addEventListener('resize',fit);fit();
P.onclick=()=>{if(v)v.on_empty++};
function next(){if(v)reg.push(v);v=null;if(++tar>=model.tasks.length)return finish();T.innerHTML='';const b=document.createElement('b');b.textContent=`Task ${tar+1} of ${model.tasks.length}: ${model.tasks[tar].ask}`;const s=document.createElement('button');s.textContent="I couldn't";s.onclick=next;T.append(b,s);v={task:model.tasks[tar].ask,managed:false,clicks:0,on_empty:0,path:[],doubt:''};t0=Date.now();open_()}
function finish(){T.innerHTML='<b>Done. Copy the result into player.json and write your doubts and surprises.</b>';window.result={mark:D.mark,player:'',knew:false,tasks:reg,surprises:[]};R.hidden=false;R.textContent=JSON.stringify(result,null,1);tar=-1;reg=[]}
(function(){const b=document.createElement('b');b.textContent='Explore freely';const s=document.createElement('button');s.textContent='Start the tasks';s.onclick=()=>{tar=-1;reg=[];next()};T.append(b,s);open_()})()
</script></html>'''

def self_test():
    F = {'start': 'A', 'clicks': {'A': {'0x1': 'B'}, 'B': {'0x2': 'C', '0x3': 'A'}, 'C': {}}}; assert path_of(F, 'A', 'C') == 2 and path_of(F, 'C', 'A') is None and path_of(F, 'A', 'close') is None; print('behavior ok')

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); a = sys.argv[1:]
    if a[:1] == ['--test']: self_test()
    elif len(a) == 2 and a[0] == 'prototype': prototype(a[1])
    elif len(a) == 2 and a[0] == 'film': film(a[1])
    elif len(a) == 2 and a[0] == 'scenes':
        from validate import package
        S = robot(a[1], check.open_package(package(a[1]))); json.dump(S['scenes'], open(os.path.join(a[1], 'scenes.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('scenes:', ', '.join(S['scenes'])); print('\n'.join('ERROR ' + x
 for x in S['errors']))
    else: sys.exit(__doc__)
