"""Newspapers and magazines, creative: a street newsstand. The stand is the list, the order slip is the form, and the mailbox is the confirm button."""
import os; HERE = os.path.dirname(os.path.abspath(__file__))
from covers import *; from common import _noise
W, H = 1000, 706; INK, INK2 = '2a1a0c', '5a3a1c'; c = factory.Screen('press_b', os.path.join(HERE, 'options', 'B'), W, H, 0x7E630000, {'frame': '2b4a3a', 'plate': 'f3e8cd', 'action': 'c9973a'}); c.t.update(lettering=INK, soft=INK2)
kx0, kx1, ky0, ky1 = 38, 640, 96, 678; SEL = 1
def kiosk(t):
    b = t.box(kx0, ky0, kx1, ky1, 5); t.paint(hx('0c140e'), .5 * smooth(np.clip((t.shadow(b, 5, 7) + 10) / 18, 0, 1)) * (1 - t.cover(b))); wood(t, b, '2f6a4a', False, 4, plank=0)
    i = t.box(kx0 + 20, 150, kx1 - 20, 556, 3); wood(t, i, '7a4a26', False, 9, plank=46); t.paint(hx('140a04'), .62 * np.clip(1 - np.minimum(i, t.shadow(i, 4, 10)) / 30, 0, 1) * t.cover(i))
    for y in (346, 540):                                     # ledges that hold the covers
        p = t.box(kx0 + 20, y, kx1 - 20, y + 16, 2); t.paint(hx('140a04'), .5 * np.clip(1 - (t.Y - y - 16) / 12, 0, 1) * (t.Y > y + 16) * t.cover(i)); wood(t, p, 'c58a4c', True, y)
    q = t.box(kx0 - 10, 572, kx1 + 10, 600, 3); t.paint(hx('0c0a04'), .5 * smooth(np.clip((t.shadow(q, 3, 8) + 8) / 15, 0, 1)) * (1 - t.cover(q))); wood(t, q, 'c58a4c', True, 33)
    for a in range(3): p = t.box(kx0 + 24 + a * 188, 616, kx0 + 200 + a * 188, 664, 3); t.paint(hx('0f2a1c'), .75 * np.clip(1.2 - np.abs(p) / 1.3, 0, 1)); t.paint(hx('9fd0b0'), .4 * np.clip(1.1 - np.abs(p - 2) / 1.1, 0, 1))
c.paint(20, 80, 660, 626, kiosk)
def awning(t): d = t.box(10, 62, 668, 152, 5); s = 24 * (1 - np.clip((t.Y - 62) / 90, 0, 1)); d = np.minimum(d, np.minimum(t.X - 10 - s, 668 - s - t.X)); t.paint(hx('0c0a04'), .5 * smooth(np.clip((t.shadow(d, 2, 11) + 10) / 19, 0, 1)) * (1 - t.cover(d)) * np.clip((t.Y - 80) / 60, 0, 1)); fabric(t, d, 10, 62, 668, 152, ('2f6a4a', 'f6ecd6'), 17)
c.paint(0, 52, 690, 124, awning)
sx, sw = 172, 334
def sign(t): d = t.box(sx, 12, sx + sw, 74, 7); t.paint(hx('0c0a04'), .55 * smooth(np.clip((t.shadow(d, 3, 6) + 7) / 14, 0, 1)) * (1 - t.cover(d))); wood(t, d, '9c3326', True, 21); q = t.box(sx + 6, 18, sx + sw - 6, 68, 4); t.paint(hx('f3d9a0'), .85 * np.clip(1.1 - np.abs(q) / 1.1, 0, 1))
c.paint(sx - 14, 0, sw + 34, 96, sign); c.text(sx + 14, 24, sw - 28, 38, 'The Newsstand', 18, 'c', 'fff6dc')
def ticket(x, y, mine):
    def f(t): d = t.box(x, y, x + 52, y + 28, 3); t.paint(hx('140a04'), .5 * smooth(np.clip((t.shadow(d, 2, 3) + 4) / 8, 0, 1)) * (1 - t.cover(d))); wood(t, d, '2f6a4a', True, 5) if mine else paper(t, d, 'fbf3dc', 5)
    c.paint(x - 8, y - 8, 70, 46, f)
CW = (kx1 - kx0 - 52) / 3
for i, (n, kind, *_, price, day, gives) in enumerate(TITLES):
    x = round(kx0 + 26 + i % 3 * CW); base = (346, 540)[i // 3]; w, h = 116, 146; X = round(x + (CW - w) / 2) - 31; Y = base - h + 3
    if i == SEL:                                             # the chosen one stands forward, with a gold clip
        c.paint(X - 30, Y - 30, w + 60, h + 60, lambda t: t.paint(hx('ffe9a0'), .9 * smooth(np.clip(1 + t.box(X, Y, X + w, Y + h, 6) / 11, 0, 1))))
    put_cover(c, f'title.{i}', i, X, Y, w, h, 10)
    mine = i in (0, 2); ticket(X + w + 3, base - 40, mine); c.write_text(f'title.{i}.price', X + w + 3, base - 36, 52, 20, 'Yours' if mine else f'§{price}', 9, 'c', 'fff6dc' if mine else INK); c.zone(X, Y, w + 60, h, f'{n}, §{price} per week\n{gives}')
# what already arrives, on the counter
c.text(kx0 + 20, 576, 560, 22, 'You already get: Daily Llama, Hook & Line', 11, 'c', INK)
# order slip
fx, fy, fw, fh = 696, 58, 270, 372
def slip(t):
    d = t.box(fx, fy, fx + fw, fy + fh, 2); t.paint(hx('0c0a04'), .45 * smooth(np.clip((t.shadow(d, 4, 6) + 9) / 16, 0, 1)) * (1 - t.cover(d))); paper(t, d, 'fbf3dc', 12)
    for y in (fy + 58, fy + 306): t.paint(hx('8a6a3c'), .7 * np.clip(1.1 - np.abs(t.Y - y), 0, 1) * (t.X > fx + 18) * (t.X < fx + fw - 18))
c.paint(fx - 14, fy - 14, fw + 34, fh + 34, slip); n, kind, *_, price, day, gives = TITLES[SEL]
def clip_(t): q = t.circle(fx + 135, fy + 12, 7); t.paint(hx('1a0c04'), .4 * t.cover(t.circle(fx + 138, fy + 16, 7))); t.paint(hx('c43c2b'), t.cover(q)); t.paint(hx('ffffff'), .7 * t.cover(t.circle(fx + 133, fy + 9.5, 2.1)))
c.paint(fx + 80, fy - 30, 120, 54, clip_)
c.text(fx + 18, fy + 24, fw - 36, 28, 'Subscription', 15, 'c', INK); c.write_text('slip.name', fx + 18, fy + 72, fw - 36, 26, n, 13); c.write_text('slip.gives', fx + 18, fy + 100, fw - 36, 24, gives, 10, color=INK2)
c.text(fx + 18, fy + 133, fw - 36, 22, 'Arrives on', 10, 'l', INK2)
for k, d in enumerate(('Su', 'Mo', 'Tu', 'We', 'Th', 'Fr', 'Sa')):
    X = fx + 17 + k * 34; on = k == 2
    on and c.paint(X - 2, fy + 158, 36, 36, lambda t: t.paint(hx('a8322a'), .95 * t.cover(t.box(X, fy + 159, X + 32, fy + 191, 16)))); c.write_text(f'day.{k}', X, fy + 164, 32, 22, d, 9, 'c', 'fffaf0' if on else INK2)
c.text(fx + 18, fy + 206, fw - 36, 22, 'Pay', 10, 'l', INK2)
for k, (a, b, on) in enumerate((('Every week', f'§{price}', 0), ('Every month', '§43', 1))):
    Y = fy + 230 + k * 32
    def box_(t, on=on, Y=Y):
        d = t.box(fx + 20, Y, fx + 40, Y + 20, 2); t.paint(hx('5a3a1c'), np.clip(1.6 - np.abs(d - 1), 0, 1)); 
        if on: t.paint(hx('a8322a'), t.cover(np.maximum(t.segment((fx + 23, Y + 9), (fx + 29, Y + 16), 3.4), t.segment((fx + 29, Y + 16), (fx + 42, Y - 3), 3.4))))
    c.paint(fx + 14, Y - 8, 36, 34, box_); c.write_text(f'plan.{k}', fx + 52, Y - 1, 130, 22, a, 11); c.write_text(f'plan.{k}.price', fx + fw - 88, Y - 1, 70, 22, b, 11, 'r'); c.zone(fx + 8, Y - 6, fw - 16, 32, f'{a}, {b}\nCancel at any time, on the phone')
c.write_text('slip.total', fx + 18, fy + 320, fw - 36, 28, 'Pay today: §43', 13, 'c')
# mailbox: sending the slip is the confirmation
c.paint(690, 640, 300, 60, lambda t: t.paint(hx('0c0a04'), .35 * np.clip(1 - np.hypot((t.X - 772) / 70, (t.Y - 676) / 9), 0, 1)))
c.standing('MailboxColonial', 706, 452, 120, 222, turn=-52, lighting=1.9)
g = Material('wood', '2f6a4a')
def desk(t): d = t.box(812, 496, 966, 634, 5); t.paint(hx('0c0a04'), .5 * smooth(np.clip((t.shadow(d, 4, 6) + 9) / 16, 0, 1)) * (1 - t.cover(d))); wood(t, d, '2f6a4a', True, 27)
c.paint(796, 480, 194, 178, desk); c.button_of(g, 823, 512, 132, 46, 'Mail it', 'Mail it\nThe first issue arrives on Tuesday', 13, True); c.button_of(g, 823, 580, 132, 36, 'Not now', 'Not now\nCloses the newsstand', 11)
c.save(); print('ok')
