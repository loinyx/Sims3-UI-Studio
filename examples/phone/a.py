"""Phone, faithful: the game's own smartphone (layout "SmartPhoneApp_Template") with a home screen it never had. Services you already know, plus the market and the newsstand."""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'newsstand'))
from covers import *
OX, OY = -21, -26; W, H = 416, 718; c = factory.Screen('phone_a', os.path.join(HERE, 'options', 'A'), W, H, 0x7E640000)
c.piece('ab03a96f8f06824a', OX, OY); c.piece('2f46ca6d', 50 + OX, 122 + OY); sx, sy, sw = 50 + OX, 122 + OY, 350
def wall(t): d = t.box(sx, sy, sx + sw, sy + 525, 0); t.paint(ramp((t.Y - sy) / 525, [0, .55, 1], ['e3f1fd', 'c4e0f8', '9cc8f0']), .97 * t.cover(d)); t.paint(hx('ffffff'), .10 * np.clip(1 - np.hypot((t.X - sx - 270) / 240, (t.Y - sy - 120) / 200), 0, 1) * t.cover(d))
c.paint(sx, sy, sw, 525, wall); c.paint(sx, sy, sw, 34, lambda t: t.paint(hx('14161a'), .72 * t.cover(t.box(sx, sy - 4, sx + sw, sy + 30, 0))))
c.write_text('clock', sx + 14, sy + 4, 200, 22, 'Tuesday, 6:45 PM', 10, 'l', 'ffffff')
def signal(t):
    for k in range(4): t.paint(hx('ffffff'), t.cover(t.box(sx + 312 + k * 6, sy + 21 - 3.6 * (k + 1), sx + 316 + k * 6, sy + 22, .6)))
c.paint(sx + 306, sy, 40, 30, signal)
bar = ts3.texture('f9d07d71').crop((19, 13, 238, 58))      # the white button of the phone's own apps, without the empty margin
def tile(w, h): return ts3.stretch(bar, w, h)
def key(name, im, x, y, tip, hot=None):
    """A key of the phone. It rests a little grey, so its plate can light up under the mouse (hot) without washing out the photo. Pressed, it sinks: down 2 and without its raised lip."""
    q = light_up(im); tone = lambda f: Image.merge('RGBA', (*[v.point(lambda k: round(f(k))) for v in im.split()[:3]], im.getchannel('A'))); p = Image.new('RGBA', im.size); p.paste(im.crop((0, 0, im.width, im.height - 5)), (0, 2)); p = Image.merge('RGBA', (*[v.point(lambda k: round(k * .9)) for v in p.split()[:3]], p.getchannel('A')))
    return c.mark_id(name, c.button(x, y, im.width, im.height, None, tip, piece=None, states_=q if not hot else [tone(lambda k: k * .92), q[1], hot, p]))
# what the household needs now
ny = sy + 42; c.paste_on(tile(sw - 24, 72), sx + 12, ny); put_photo(c, 'note.photo', MODEL['Tomato'], sx + 22, ny + 10, 46, 46, soft=.3)
c.write_text('note.title', sx + 78, ny + 10, 160, 22, 'Market', 12, 'l', '23262b'); c.write_text('note.text', sx + 78, ny + 34, 160, 20, 'The fridge is empty', 9, 'l', '474c55')
c.button(sx + sw - 104, ny + 16, 80, 34, 'Shop', 'Shop\nOpens the market', 11)
APPS = [('Contacts', 'TelescopeNotebook', -28, 34, 1.4), ('Taxi', 'CarTaxi', -40, 14, 1.7), ('Pizza', 'FoodPizza', -28, 40, 1.15), ('Repair', 'Wrench', -28, 50, .85), ('Maid', 'accessorybucket', -28, 20, 1.3), ('School', 'CarBusSchool', -40, 14, 1.8),
        ('Police', 'CarPolice', -40, 14, 1.6), ('Fire', 'CarServiceFiretruck', -40, 14, 1.4), ('Market', MODEL['Tomato'], -28, 24, 1.1), ('News', None, 0, 0, 1), ('Adoption', 'TeddyBear', -20, 8, 1.3), ('Mail', 'MailboxColonial', -52, 8, 1.6)]
T, CWD = 62, sw / 4; lit = tile(T, T + 2).getchannel('A').point(lambda v: 255 * (v > 250)); lit.paste(0, (0, T - 4, T, T + 2))      # the face of a plate, without its lip
for i, (n, m, turn, tilt, li) in enumerate(APPS):
    x, y = round(sx + (i % 4) * CWD + (CWD - T) / 2), sy + 134 + i // 4 * 112; im = tile(T, T + 2)
    g = cover(1, 60, 78) if m is None else cut_out(m, turn, tilt, li); g = g.crop((0, 0, g.width, round(g.height * .42))) if n == 'Mail' else g; k = min(50 / g.width, 44 / g.height); g = g.resize((round(g.width * k), round(g.height * k)), Image.LANCZOS); at = (round((T - g.width) / 2), round((T - 4 - g.height) / 2) + 1); hot = im.copy(); hot.paste(Image.new('RGBA', im.size, (240, 243, 248, 255)), (0, 0), lit); im = im.copy(); im.alpha_composite(g, at); hot.alpha_composite(Image.merge('RGBA', (*[v.point(lambda k: round(k * .92)) for v in g.split()[:3]], g.getchannel('A'))), at)
    key(f'app.{i}', im, x, y, n, hot); c.write_text(f'app.{i}.name', x - 11, y + T + 4, T + 22, 20, n, 10, 'c', NAVY)
    if n in ('Market', 'News'):
        def dot(t): d = t.circle(x + T - 4, y + 3, 9); t.paint(hx('1a1d22'), .35 * t.cover(t.circle(x + T - 3, y + 5, 10))); t.paint(hx('ffffff'), t.cover(d + 1.6)); t.paint(ramp((t.Y - y + 6) / 18, [0, 1], ['cf3a2a', '9a1a12']), t.cover(d))
        q = Shape(28, 28, x + T - 18, y - 11); dot(q); c.image(f'app.{i}.badge', q.image(), x + T - 18, y - 11); c.write_text(f'app.{i}.count', x + T - 13, y - 6, 18, 18, '1', 9, 'c', 'ffffff')
c.paste_on(tile(sw - 24, 40), sx + 12, sy + 474); c.write_text('hint', sx + 14, sy + 481, sw - 28, 22, 'News: Home Chef arrived today', 10, 'c', NAVY)
x = ts3.texture('7ece6688'); key('close', x, 344 + OX, 55 + OY, 'Put the phone away')
c.save(); print('ok')
