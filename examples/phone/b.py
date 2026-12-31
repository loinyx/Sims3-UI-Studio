"""Phone, creative: the phone table under the kitchen corkboard. Every service is a card pinned there, and what the house needs today is stuck on top."""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'newsstand'))
from covers import *; from common import _noise
W, H = 1008, 716; INK, INK2 = '2a1a0c', '5a3a1c'; c = factory.Screen('phone_b', os.path.join(HERE, 'options', 'B'), W, H, 0x7E650000, {'frame': '5a3418', 'plate': 'f3e8cd', 'action': 'c9973a'}); c.t.update(lettering=INK, soft=INK2)
bx0, by0, bx1, by1 = 284, 12, 988, 694
def board(t):
    o, i = t.box(bx0, by0, bx1, by1, 6), t.box(bx0 + 18, by0 + 18, bx1 - 18, by1 - 18, 2); t.paint(hx('0c0a04'), .5 * smooth(np.clip((t.shadow(o, 4, 6) + 9) / 16, 0, 1)) * (1 - t.cover(o)))
    g = .5 * _noise(o.shape, 5, 5, 3) + .3 * _noise(o.shape, 11, 9, 5) + .2 * _noise(o.shape, 130, 130, 8); t.paint(np.clip(hx('dcb988') * (.80 + .42 * g)[..., None], 0, 255), t.cover(i)); t.paint(hx('5a3410'), .55 * np.clip((.34 - _noise(o.shape, 6, 5, 12)) * 6, 0, 1) * t.cover(i))
    t.paint(hx('1a0c04'), .55 * smooth(np.clip(1 - np.minimum(i, t.shadow(i, 3, 5)) / 13, 0, 1)) * t.cover(i)); wood(t, np.minimum(o, -i), '8a4f26', True, 3)
c.paint(bx0 - 14, by0 - 12, bx1 - bx0 + 34, by1 - by0 + 34, board)
def pin_(t, x, y, color='c43c2b'): t.paint(hx('1a0c04'), .4 * t.cover(t.circle(x + 3, y + 4, 6))); t.paint(hx(color), t.cover(t.circle(x, y, 6))); t.paint(hx('ffffff'), .7 * t.cover(t.circle(x - 2, y - 2.4, 1.9)))
def card(x, y, w, h, color, seed_, on=False, pin='c43c2b', at=None):
    def f(t):
        d = t.box(x, y, x + w, y + h, 2); k = 1.6 if on else 1
        if on: t.paint(hx('fff6bf'), smooth(np.clip(1.25 + d / 13, 0, 1)))
        else: t.paint(hx('1a0c04'), .5 * smooth(np.clip((t.shadow(d, 3 * k, 5 * k) + 7 * k) / (13 * k), 0, 1)) * (1 - t.cover(d)))
        paper(t, d, color, seed_)
        if not pin: return      # a sticky note covers it
        pin_(t, x + (at or w / 2 + 2), y + (h / 2 if at else 12), pin)
    c.paint(x - 20, y - 16, w + 48, h + 48, f)
def note(x, y, w, h, t_, name):
    def f(t):
        d = t.box(x, y, x + w, y + h, 1)
        t.paint(hx('1a0c04'), .4 * smooth(np.clip((t.shadow(d, 2, 4) + 5) / 10, 0, 1)) * (1 - t.cover(d))); t.paint(ramp((t.Y - y) / h, [0, 1], ['fff7bd', 'fdeb8f']), t.cover(d)); pin_(t, x + 12, y + h / 2)
    c.paint(x - 12, y - 10, w + 28, h + 28, f); c.write_text(name, x + 22, y + (h - 20) // 2, w - 28, 20, t_, 9, 'c', '3a2a06')
card(bx0 + 28, by0 + 26, 322, 38, 'fbf3dc', 61, at=304); c.text(bx0 + 42, by0 + 28, 276, 34, 'Who do you want to call?', 13, 'l', INK)
CARDS = [('Taxi', '§10 a ride', 'CarTaxi', -40, 14, 1.8, 'fff3c9'), ('Repair', '§50 a visit', 'Wrench', -28, 50, 1.0, 'fbf3dc'), ('Pizza', '§40, in one hour', 'FoodPizza', -28, 40, 1.15, 'fbe3d6'),
         ('Maid', '§75 a day', 'accessorybucket', -28, 20, 1.3, 'e6efdc'), ('Fire', 'Free, any time', 'CarServiceFiretruck', -40, 14, 1.4, 'fbe3d6'), ('Police', 'Free, any time', 'CarPolice', -40, 14, 1.7, 'dfe9f3'),
         ('Corner Market', 'Home delivery', None, 0, 0, 1, 'e6efdc'), ('The Newsstand', 'Your subscriptions', None, 0, 0, 1, 'fbf3dc'), ('Address Book', 'Friends and family', 'TelescopeNotebook', -28, 34, 1.4, 'dfe9f3')]
SEL = 1; cw, ch, gx, gy = 200, 172, 24, 22; x0, y0 = bx0 + 28, by0 + 86
for i, (n, sub, m, turn, tilt, li, col) in enumerate(CARDS):
    x, y = x0 + i % 3 * (cw + gx), y0 + i // 3 * (ch + gy); card(x, y, cw, ch, col, 30 + i, i == SEL, None if i in (1, 6) else 'c43c2b')
    if m: put_photo(c, f'card.{i}.photo', m, x + 30, y + 24, cw - 60, 90, turn, tilt, li, soft=.35)
    elif n == 'Corner Market': [put_photo(c, f'card.{i}.photo.{k}', MODEL[a], x + dx, y + dy, s, s, soft=.35) for k, (a, dx, dy, s) in enumerate((('Lettuce', 38, 34, 70), ('Bell Pepper', 100, 34, 66), ('Tomato', 76, 62, 52)))]
    else: [put_photo(c, f'card.{i}.photo.{k}', cover(q, 62, 82), x + dx, y + dy, 62, 82, soft=.35) for k, (q, dx, dy) in enumerate(((2, 40, 26), (3, 100, 26), (1, 70, 32)))]
    c.write_text(f'card.{i}.name', x + 10, y + ch - 52, cw - 20, 24, n, 12, 'c'); c.write_text(f'card.{i}.sub', x + 10, y + ch - 29, cw - 20, 20, sub, 10, 'c', INK2); c.zone(x, y, cw, ch, f'{n}\n{sub}')
for i, t_ in ((1, 'Shower broken'), (6, 'Fridge empty')): x, y = x0 + i % 3 * (cw + gx), y0 + i // 3 * (ch + gy); note(x + 28, y - 12, 144, 28, t_, f'card.{i}.need')
# the phone table: the phone in its niche, the slip of who you are calling, and the buttons
px, py, pw, ph = 20, 12, 242, 682
def table(t):
    d = t.box(px, py, px + pw, py + ph, 6); t.paint(hx('0c0a04'), .5 * smooth(np.clip((t.shadow(d, 4, 6) + 9) / 16, 0, 1)) * (1 - t.cover(d))); wood(t, d, '8a4f26', True, 14)
    n = t.box(px + 14, py + 14, px + pw - 14, py + 234, 3); wood(t, n, 'd9b98c', False, 6); t.paint(hx('1a0c04'), .6 * smooth(np.clip(1 - np.minimum(n, t.shadow(n, 3, 6)) / 16, 0, 1)) * t.cover(n)); f = np.minimum(n, t.Y - py - 174); wood(t, f, 'c58a4c', False, 22)
    p = t.box(px + 14, py + 250, px + pw - 14, py + 530, 2); t.paint(hx('1a0c04'), .4 * np.clip(1.4 - np.abs(p + 1) / 2, 0, 1)); paper(t, p, 'fbf3dc', 19)
c.paint(px - 14, py - 12, pw + 34, ph + 34, table); c.standing('PhoneTableModern', px + 30, py + 36, pw - 60, 180, turn=-30, tilt=25, lighting=1.5)
n, sub, m, turn, tilt, li, _ = CARDS[SEL]; put_photo(c, 'call.photo', m, px + 40, py + 266, pw - 80, 96, turn, tilt, li, soft=.35)
c.write_text('call.name', px + 24, py + 374, pw - 48, 28, n, 15, 'c'); c.write_text('call.need', px + 24, py + 408, pw - 48, 22, 'The shower is broken', 10, 'c', INK2); c.write_text('call.price', px + 24, py + 438, pw - 48, 24, sub, 12, 'c'); c.write_text('call.when', px + 24, py + 478, pw - 48, 22, 'Arrives today', 10, 'c', INK2)
g = Material('wood', '8a4f26'); c.button_of(g, px + 16, py + 552, pw - 30, 46, 'Call', 'Call\nThe repair technician comes today', 13, True); c.button_of(g, px + 16, py + 618, pw - 30, 36, 'Hang up', 'Hang up\nBack to the game', 11)
c.save(); print('ok')
