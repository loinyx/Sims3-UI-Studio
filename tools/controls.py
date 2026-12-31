"""Ready-made game controls, copied whole from an original screen: the game already knows how to drag, check, type and open the list.
You only say where it goes and, if the scene is not blue, which tone to dress it in.

  c.control('checkbox', x, y, tip='...')                 check box                  30x30    Click event, Selected property
  c.control('radio', x, y)                               dot: one of several        22x22 (24x24 with tone)    Click, Selected
  c.control('slider', x, y, 200)                         sliding crystal            height 37   SliderValueChange, Value
  c.control('list', x, y, 217, text='All')               drop-down list             height 30   SelectionChange, ValueList
  c.control('counter', x, y)                             up and down arrows         25x44    SpinnerValueChange, Value
  c.control('field', x, y, 220, text='Name')             typing field, one line     height 36   TextChange, Caption
  c.control(('ItemGrid', 'ShopDialog'), x, y, w, h)      any other: class and the game screen to copy it from
All accept tone='cream', 'amber', 'green' or (lights, colors).

  python tools/controls.py            sheet with all of them, blue and dressed
  python tools/controls.py CLASS      which game screens use the class, and with which images
"""
import copy, io, re, sys
import xml.etree.ElementTree as ET
import numpy as np
from PIL import Image
import ts3
MODEL = {'checkbox': ('Sims3Checkbox', 'FriendSearchDialog', 30, 30), 'radio': ('Sims3RadioButton', 'PartyPicker', 22, 22), 'slider': ('Slider', 'CASBodySlider', 198, 37),
          'list': ('ComboBox', 'PartyPicker', 217, 30), 'counter': ('Spinner', 'OptionsDialog', 25, 44), 'field': ('TextEdit', 'FriendSearchDialog', 220, 24)}
KEY_RE = re.compile(r'2f7d0004:00000000:([0-9a-f]{16})', re.I)

def clone(which, id, x, y, w=None, h=None, tip='', text=''):
    cls, screen, w0, h0 = MODEL[which] if isinstance(which, str) else (*which, w, h)
    o = next((j[0] for j in ts3.windows(ts3.game_layout(screen)) if j[0].get('cls') == cls), None)
    if o is None: raise SystemExit(f'{screen} has no {cls}. See who has it: python tools/controls.py {cls}')
    o = copy.deepcopy(o); o.attrib.pop('id', None); w, h = w or w0, h or h0; p = lambda n: ts3.prop(o, n)
    p('ControlID').set('value', '0x%08X' % id); p('Area').set('value', '%g,%g,%g,%g' % (x, y, x + w, y + h)); f = p('WindowFlags'); f.set('value', '0x%08x' % (int(f.get('value'), 16) | 3))
    v = p('WinProcs')
    if v is not None: o.remove(v)            # the source screen's anchor does not apply here
    v = p('TooltipText')
    if v is not None: v.attrib.pop('key', None); v.set('value', tip)
    elif tip: o.insert(list(o).index(p('SoundGroup')), ET.Element('prop', name='TooltipText', propid='0xeec1b00f', type='string', value=tip))
    v = p('Comment')
    if v is None: v = ET.Element('prop', name='Comment', propid='Comment', type='string'); o.insert(list(o).index(p('SoundGroup')) + 1, v)
    v.set('value', text)  # only for the preview; the real text comes from the script
    return o

def _loosen(im):
    """The list's scroll track: the shadow touching the edge fades over 2 units, or it turns into a straight cut."""
    a = np.asarray(im).copy(); h, w = a.shape[:2]; y, x = np.mgrid[0:h, 0:w]; e = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)); a[..., 3] = a[..., 3] * np.clip(e / 2, 0, 1); return Image.fromarray(a)

def dress(o, tone, name):
    """Swaps the control's images for dressed copies. Returns {texture name: image}."""
    from sculptor import reskin
    r = {}
    for e in o.iter():
        m = KEY_RE.fullmatch(e.get('key') or '')
        if not m or e.get('type') == 'hitmask' or e.get('name') in ('GlowMask', 'HitMask'): continue
        n = f'{name}_{m[1][:8]}'
        if n not in r:
            try: r[n] = reskin(ts3.texture(m[1]), tone)
            except BaseException: continue
            if 'Combo' in o.get('cls') and r[n].width < 24 and r[n].height > 3 * r[n].width: r[n] = _loosen(r[n])
            if o.get('cls') == 'Sims3RadioButton': g = Image.new('RGBA', (r[n].width + 2, r[n].height + 2)); g.paste(r[n], (1, 1)); r[n] = g      # 24 is the smallest click target
        e.set('key', '2f7d0004:00000000:%016x' % ts3.fnv64(n))
    if o.get('cls') == 'Sims3RadioButton':      # in the game, disabled looks like hover; when dressed it loses colour
        a = [float(v) for v in ts3.prop(o, 'Area').get('value').split(',')]; ts3.prop(o, 'Area').set('value', '%g,%g,%g,%g' % (a[0], a[1], a[0] + 24, a[1] + 24))
        for d in o.iter('prop'):
            V = [v for v in d if v.get('type') == 'image']
            for i in (1, 5):
                q = next((n for n in r if len(V) == 8 and V[i].get('key', '').endswith('%016x' % ts3.fnv64(n))), None)
                if q: c = np.asarray(r[q]).astype(float); l = (c[..., :3] @ [.299, .587, .114])[..., None]; c[..., :3] = l * .85 + c[..., :3] * .15; c[..., 3] *= .6; r[q + '_d'] = Image.fromarray(c.astype('uint8'), 'RGBA'); V[i].set('key', '2f7d0004:00000000:%016x' % ts3.fnv64(q + '_d'))
    return r

def _std(o): return [(d, [(v.get('key') or '').split(':')[-1] for v in ts3.prop(d, 'Image')]) for d in o.iter('object') if d.get('cls') == 'StdDrawable']
def _nine(t, w, h, b):
    """Stretches by the borders the control itself declares (left, top, right, bottom, as fractions)."""
    l, c, r, k = round(b[0] * t.width), round(b[1] * t.height), round(b[2] * t.width), round(b[3] * t.height); g = Image.new('RGBA', (w, h))
    for s0, s1, d0, d1 in ((0, l, 0, l), (l, t.width - r, l, w - r), (t.width - r, t.width, w - r, w)):
        for u0, u1, v0, v1 in ((0, c, 0, c), (c, t.height - k, c, h - k), (t.height - k, t.height, h - k, h)):
            if d1 > d0 and v1 > v0 and s1 > s0 and u1 > u0: g.paste(t.crop((s0, u0, s1, u1)).resize((d1 - d0, v1 - v0), Image.BILINEAR), (d0, v0))
    return g
def drawing(o, w, h, get_):
    """How the control looks at rest, for the preview. None = plain class, drawn the usual way."""
    c = o.get('cls')
    if c not in ('Slider', 'ComboBox', 'Sims3ComboBox', 'Spinner'): return None
    w, h = round(w), round(h); g = Image.new('RGBA', (w, h)); S = _std(o)
    if c == 'Slider':
        a, t = get_(S[0][1][0]), ts3.stretch(get_(S[1][1][0]), w - 16, get_(S[1][1][0]).height); v = [float(ts3.prop(o, n).get('value')) for n in ('Value', 'MinValue', 'MaxValue')]; k = min(1, max(0, (v[0] - v[1]) / ((v[2] - v[1]) or 1))) or .5
        g.alpha_composite(t, (8, (h - t.height) // 2)); z = min(1, h / a.height); a = a.resize((round(a.width * z), round(a.height * z)), Image.LANCZOS); g.alpha_composite(a, (round(8 + (w - 16) * k - a.width / 2), (h - a.height) // 2))
    elif c == 'Spinner':
        for i, y in ((0, 0), (1, h // 2)): g.alpha_composite(get_(S[i][1][0]).resize((w, h // 2)), (0, y))
    else: g = _nine(get_(S[0][1][0]), w, h, [float(p.get('value')) for p in ts3.prop(S[0][0], 'ScaleArea').iter('prop') if p.get('type') == 'float'])
    return g

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    if len(sys.argv) > 1:
        for n in ts3.layout_names().values():
            try: J = [j for j in ts3.windows(ts3.game_layout(n)) if j[0].get('cls') == sys.argv[1]]
            except Exception: continue
            if J: print(f'{n}: {len(J)}, {J[0][4]:.0f}x{J[0][5]:.0f}', ' '.join(dict.fromkeys(m[:8] for m in KEY_RE.findall(ET.tostring(J[0][0], 'unicode')))))
        sys.exit()
    from assembler import *; import shutil, os
    c = Scene('controls', ts3.output('sheets', 'controls'), 1000, 330, 0x7E5F0000)
    for i, (f, tone, color) in enumerate((('4a76bd', None, 'ffffff'), ('7c4320', 'cream', 'fff3d6'), ('e9dcb8', 'leather', '2f190b'), ('5b5a57', 'amber', 'ffffff'))):
        x = 8 + i * 248; c.paint(x, 8, 240, 314, lambda t: t.paint(hx(f), t.cover(t.box(x, 8, x + 240, 322, 8))))
        for j, (q, w) in enumerate((('field', 200), ('list', 200), ('slider', 200))): c.control(q, x + 20, 24 + j * 50, w, text="Sim's name" if q == 'field' else 'All missions', tone=tone)
        for j, (q, t) in enumerate((('checkbox', 'Only new ones'), ('radio', 'Only easy ones'))): c.control(q, x + 24 - 4 * (q == 'checkbox'), 180 + j * 40, tone=tone); c.text(x + 58, 180 + j * 40 - 4 * j, 160, 30, t, 11, 'e', color)
        c.control('counter', x + 22, 264, tone=tone); c.text(x + 58, 264, 100, 44, '3 days', 13, 'e', color)
    c.save(); p = os.path.join(c.folder, 'drawing.png'); print('saved to', p)
