"""Icons in the game's style: turns a pictogram into a finished icon and rejects what does not read well.

  python tools/icons.py find folder,trash        looks for original icons in the layouts (shows a sheet)
  python tools/icons.py check a.png b.png ...    weight, sharpness and a side by side sheet, at real size and 6x

In the drawing script:
  i = draw(lambda d: d.rectangle([80, 80, 320, 320], fill=255))       400x400 mask, white = icon
  im = icon(i, 44, 44, 20)                       white with volume, for blue buttons and tabs
  im = icon(i, 44, 44, 20, tone='selected')      navy blue, for light backgrounds or a selected tab
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import ts3
from sculptor import hx, COLORS, Q

def draw(fn, side=400):
    m = Image.new('L', (side, side)); fn(ImageDraw.Draw(m)); return m

def icon(font_, cw, ch, side, tone='light'):
    """font_: L mask or RGBA image (uses the alpha). side = longest size of the pictogram, in layout units."""
    a = font_ if font_.mode == 'L' else font_.convert('RGBA').getchannel('A')
    if not a.getbbox(): raise ValueError('empty icon')
    a = a.crop(a.getbbox()); z = side * Q / max(a.size); a = a.resize((max(1, round(a.width * z)), max(1, round(a.height * z))), Image.LANCZOS)
    M = Image.new('L', (cw * Q, ch * Q)); M.paste(a, ((M.width - a.width) // 2, (M.height - a.height) // 2)); o = Image.new('RGBA', M.size)
    if tone == 'light':   # light from above, short shadow down and right, like the Create a Style buttons
        s = Image.new('L', M.size); s.paste(M.filter(ImageFilter.GaussianBlur(3)).point(lambda v: int(v * .75)), (2, 4)); under = Image.new('RGBA', M.size, tuple(int(v) for v in hx(COLORS['icon_shadow'])) + (0,)); under.putalpha(s); o = under
        y0 = (M.height - a.height) // 2; g = np.clip((np.arange(M.height) - y0) / max(1, a.height), 0, 1)[:, None, None]; c = np.broadcast_to(hx(COLORS['icon_light']) * (1 - g) + hx(COLORS['icon_light_base']) * g, (M.height, M.width, 3))
    else: c = np.broadcast_to(hx(COLORS['icon_selected']), (M.height, M.width, 3))
    f = Image.fromarray(np.dstack([c, np.asarray(M)]).round().astype(np.uint8), 'RGBA'); return Image.alpha_composite(o, f).resize((cw, ch), Image.BOX)

def measures(img):
    """(side, filled, half-tone): longest size in px, how much of the box the drawing fills, how much ink turned grey."""
    a = np.asarray(img.convert('RGBA')).astype(float); L = a[..., :3].max(-1); al = a[..., 3] / 255
    strong = al * (np.abs(L - np.median(L[al > .9]) if (al > .9).any() else L * 0) < 60)          # ignores the shadow
    b = Image.fromarray(((strong > .5) * 255).astype(np.uint8)).getbbox()
    if not b: return 0, 0, 1
    c = strong[b[1]:b[3], b[0]:b[2]]; return max(c.shape), float((c > .5).mean()), float(((c > .15) & (c < .85)).sum() / max(1, (c > .15).sum()))

def errors_in(ics):
    """ics: {name: image at final size}. Icons only, without the button behind."""
    r = []; m = {n: measures(i) for n, i in ics.items()}; L = [v[0] for v in m.values()]
    for n, (l, filled, middle) in m.items():
        if l < 12: r.append(f'{n}: {l} px, too small to read (minimum 12)')
        if filled < .22: r.append(f'{n}: thin stroke, only {filled:.0%} filled; the game uses solid shapes')
        if middle > .62: r.append(f'{n}: {middle:.0%} of the ink is blurry edge; drop details or thicken it')
    if L and max(L) - min(L) > 5: r.append(f'very different sizes in the same group: from {min(L)} to {max(L)} px')
    return r

def sheet(ics, output, background='5b86d6', columns=6):
    L = list(ics.items())
    if len(L) > columns:
        P = [sheet(dict(L[i:i + columns]), None, background, columns) for i in range(0, len(L), columns)]; S = Image.new('RGB', (max(p.width for p in P), sum(p.height for p in P)), P[0].getpixel((0, 0))); y = 0
        for p in P: S.paste(p, (0, y)); y += p.height
        S.save(output); return S
    w = max(i.width for i in ics.values()); h = max(i.height for i in ics.values()); S = Image.new('RGBA', (len(ics) * (w * 6 + 16) + 16, h * 6 + h + 48), tuple(int(v) for v in hx(background)) + (255,)); d = ImageDraw.Draw(S)
    for k, (n, i) in enumerate(ics.items()):
        x = 16 + k * (w * 6 + 16); i = i.convert('RGBA'); S.alpha_composite(i, (x, 8)); S.alpha_composite(i.resize((i.width * 6, i.height * 6), Image.NEAREST), (x, h + 16)); d.text((x, h * 7 + 24), n[:28], fill='white')
    S = S.convert('RGB')
    if output: S.save(output)
    return S

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    if len(sys.argv) < 3: sys.exit(__doc__)
    if sys.argv[1] == 'check':
        ics = {os.path.basename(p)[:-4]: Image.open(p) for p in sys.argv[2:]}; e = errors_in(ics); sheet(ics, 'icons.png')
        for n, i in ics.items(): print('%-24s %2d px  %3.0f%% filled' % (n, *[measures(i)[0], measures(i)[1] * 100]))
        print('sheet in icons.png'); print('\n'.join('ERROR ' + x for x in e) or 'icons approved'); sys.exit(bool(e))
    ALIASES = {'folder': 'save', 'save': 'save', 'trash': 'trash delete', 'undo': 'undo', 'redo': 'redo', 'padlock': 'lock', 'search': 'search find', 'close': 'close cancel', 'ok': 'accept ok apply', 'more': 'add plus', 'camera': 'camera', 'rotate': 'rotate', 'copy': 'copy clone duplicate', 'arrow': 'arrow next prev', 'favorite': 'favorite heart', 'filter': 'filter', 'house': 'home house', 'yes': 'yes', 'buy': 'buy purchase shop', 'sell': 'sell', 'plant': 'plant garden', 'flower': 'flower', 'tree': 'tree', 'money': 'money funds simoleon', 'cart': 'cart shopping', 'food': 'food recipe', 'minus': 'minus remove', 'help': 'help', 'options': 'options settings', 'inventory': 'inventory', 'photo': 'photo picture', 'music': 'music', 'book': 'book', 'dice': 'random dice', 'sort': 'sort', 'map': 'map', 'phone': 'phone'}
    pal = [w for t in sys.argv[2].lower().split(',') for w in ALIASES.get(t, t).split()]; ach = {}
    for name in ts3.layout_names().values():
        for o, *_ in ts3.windows(ts3.game_layout(name)):
            t = ' '.join(filter(None, [(ts3.prop(o, k).get('value') if ts3.prop(o, k) is not None else '') for k in ('TooltipText', 'Caption', 'Name')])).lower()
            if any(w in t.replace('/', ' ').replace(':', ' ').replace('_', ' ').split() or len(w) > 4 and w in t for w in pal):
                for i in ts3.images(o):
                    if i not in ach and len(ach) < 24:
                        try: im = ts3.texture(i)
                        except Exception: continue
                        if max(im.size) <= 72: ach[i] = (im, name, t)
    if not ach: sys.exit('nothing with that name; look at the sheets of similar layouts: python tools/ts3.py sheet NAME')
    p = ts3.output('sheets', 'found.png'); sheet({i.split(':')[-1][:12]: v[0] for i, v in ach.items()}, p); print('\n'.join(f'{i}  {v[1]}  {v[2][:60]}' for i, v in ach.items())); print('sheet in', p)
