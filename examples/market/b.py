"""Market, creative: you are standing inside the store. The wall, the shelves, the cold case, the cart and the receipt ARE the interface."""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..'))
from common import *; from common import _noise
W, H = 1012, 716; INK, INK2 = '2f190b', '5a3414'; X0, Y0, X1, Y1 = 8, 30, 990, 696; FLOOR = 440
c = factory.Screen('market_b', os.path.join(HERE, 'options', 'B'), W, H, 0x7E610000, {'frame': '5a3418', 'plate': 'f3e8cd', 'action': 'c9973a'}); c.t.update(lettering=INK, soft=INK2)
oak, cream = Material('wood', '9a5a2a'), Material('paper')
def store(t):
    o, i = t.box(X0, Y0, X1, Y1, 9), t.box(X0 + 13, Y0 + 13, X1 - 13, Y1 - 13, 3)
    t.paint(hx('140a04'), .5 * smooth(np.clip((t.shadow(o, 4, 6) + 9) / 16, 0, 1)) * (1 - t.cover(o)))
    w = t.box(X0 + 8, Y0 + 8, X1 - 8, FLOOR, 2); wood(t, w, 'dfe6cf', False, 5, plank=52)                                  # painted boards
    s = t.box(X0 + 8, FLOOR - 22, X1 - 8, FLOOR, 1); wood(t, s, 'f0e8d2', True, 8)
    f = t.box(X0 + 8, FLOOR, X1 - 8, Y1 - 8, 1); k = np.clip((t.Y - FLOOR) / (Y1 - FLOOR), 0, 1); z = k + .28; u = (t.X - (X0 + X1) / 2) / (z * 118); v = 1.9 / z       # checkered floor, in perspective
    a = ((np.floor(u) + np.floor(v)) % 2)[..., None]; g = _noise(f.shape, 60, 40, 4); t.paint(np.clip((hx('efe3c8') * a + hx('b9563f') * (1 - a)) * (.86 + .1 * k[..., None] + .06 * g[..., None]), 0, 255), t.cover(f)); t.paint(hx('2a1408'), .45 * np.clip(1 - (t.Y - FLOOR) / 26, 0, 1) ** 1.5 * t.cover(f))
    t.paint(hx('180c04'), .5 * smooth(np.clip(1 - np.minimum(i, t.shadow(i, 3, 5)) / 13, 0, 1)) * t.cover(i))
c.paint(0, 0, W, H, store)
# shelves: a back in shade, then a plank with a front edge
def shelf(x0, x1, y, h=88):
    def f(t):
        b = t.box(x0 + 6, y - h, x1 - 6, y, 2); t.paint(hx('4a2a12'), .30 * t.cover(b)); t.paint(hx('1c0e04'), .45 * np.clip(1 - (t.Y - y + h) / 26, 0, 1) * t.cover(b))
        p = t.box(x0, y, x1, y + 48, 2); t.paint(hx('140a04'), .5 * smooth(np.clip((t.shadow(p, 3, 7) + 8) / 14, 0, 1)) * (1 - t.cover(p))); wood(t, p, 'a8652f', True, int(y)); t.paint(hx('ffe0a8'), .5 * np.clip(1 - np.abs(t.Y - y - 1.5) / 1.5, 0, 1) * t.cover(p))
        for q in (x0, x1 - 9): s = t.box(q, y - h - 3, q + 9, y + 48, 2); wood(t, s, '8a4f26', False, int(y) + 3)
    c.paint(x0 - 14, y - h - 16, x1 - x0 + 34, h + 84, f)
SX0, SX1 = 34, 634
for y in (212, 350): shelf(SX0, SX1, y)
ROWS = [['Apple', 'Potato', 'Grapes', 'Lettuce', 'Tomato'], ['Onion', 'Watermelon', 'Garlic', 'Lime', 'Bell Pepper']]; DRAG = 'Watermelon'; CW = (SX1 - SX0 - 24) / 5
def stock(n, key, x, y, w, h):
    """Three of each, one in front, like a stocked shelf."""
    for k, (dx, dy, z) in enumerate(((-.20, -.10, .72), (.22, -.10, .72), (0, 0, .82))): put_photo(c, f'{key}.photo.{k}', MODEL[n], x + w * (dx + (1 - z) / 2), y + h * (dy + 1 - z), w * z, h * z, soft=.5, floor='front' if k == 2 else 'back')
def tag(n, key, x, y, w):
    c.comp(oak.name(w, 44, True), x, y - 1); c.write_text(key + '.name', x + 6, y + 2, w - 12, 17, n, 9, 'c'); c.write_text(key + '.price', x + 6, y + 21, w - 12, 17, f'§{PRICE[n]}', 9, 'c', INK2)
for r, (y, R) in enumerate(zip((212, 350), ROWS)):
    for i, n in enumerate(R):
        x = SX0 + 12 + i * CW; stock(n, f'shelf.{r}.{i}', x + 10, y - 69, CW - 20, 70); tag(n, f'shelf.{r}.{i}', x + 2, y + 3, CW - 5); c.zone(x, y - 86, CW - 2, 128, f'{n}, §{PRICE[n]}\nDrag it to the cart, or double-click to add one')
# cold case: brushed steel, cold light and glass
cx0, cx1, cy0, cy1 = 648, 966, 125, 405
def case(t):
    o, i = t.box(cx0, cy0, cx1, cy1, 7), t.box(cx0 + 12, cy0 + 12, cx1 - 12, cy1 - 12, 3); metal(t, o, 'aab6bf', 4); t.paint(ramp((t.Y - cy0) / (cy1 - cy0), [0, .25, 1], ['f4fcff', 'cfe6f0', '9fc3d4']), t.cover(i)); t.paint(hx('16323f'), .5 * np.clip(1 - np.minimum(i, t.shadow(i, 2, 4)) / 8, 0, 1) * t.cover(i))
    for y in (cy0 + 90,): p = t.box(cx0 + 12, y, cx1 - 12, y + 40, 1); t.paint(hx('7f97a5'), t.cover(p)); t.paint(ramp((t.Y - y) / 40, [0, .12, 1], ['ffffff', 'dfeaf0', 'a9bdc8']), t.cover(p - .8))
    p = t.box(cx0 + 12, cy1 - 52, cx1 - 12, cy1 - 12, 1); t.paint(ramp((t.Y - cy1 + 52) / 40, [0, .12, 1], ['ffffff', 'dfeaf0', 'a9bdc8']), t.cover(p))
c.paint(cx0 - 14, cy0 - 14, cx1 - cx0 + 34, cy1 - cy0 + 34, case)
COLD = [['Steak', 'Hot Dogs', 'Turkey'], ['Cheese', 'Egg', 'Burger Patty']]; KW = (cx1 - cx0 - 28) / 3
for r, R in enumerate(COLD):
    y = cy0 + 90 if r == 0 else cy1 - 52
    for i, n in enumerate(R):
        x = cx0 + 14 + i * KW; [put_photo(c, f'cold.{r}.{i}.photo.{k}', MODEL[n], *b, soft=.35, floor='back' if n == 'Egg' and k < 2 else 'front') for k, b in enumerate(((x + 14, y - 38, 34, 30), (x + 53, y - 38, 34, 30), (x + 33, y - 29, 34, 30)) if n == 'Egg' else ((x + 12, y - 57, KW - 24, 58),))]; c.write_text(f'cold.{r}.{i}.name', x + 1, y + 2, KW - 2, 17, n, 9, 'c', color='12303e'); c.write_text(f'cold.{r}.{i}.price', x + 1, y + 21, KW - 2, 17, f'§{PRICE[n]}', 9, 'c', '12303e'); c.zone(x, y - 74, KW - 2, 114, f'{n}, §{PRICE[n]}\nDrag it to the cart, or double-click to add one')
# awning and sign
def awning(t): d = t.box(20, 40, 978, 116, 4); t.paint(hx('140a04'), .45 * smooth(np.clip((t.shadow(d, 2, 9) + 10) / 18, 0, 1)) * (1 - t.cover(d)) * (t.Y > 100)); fabric(t, d, 20, 40, 978, 116, ('b23a2c', 'f6ecd6'), 21)
c.paint(8, 32, 984, 104, awning)
def frame(t):      # one piece: the corner that holds the X grows out of the frame
    o, i, q = t.box(X0, Y0, X1, Y1, 9), t.box(X0 + 13, Y0 + 13, X1 - 13, Y1 - 13, 3), t.box(928, Y0 - 30, X1 + 30, 90, 10); t.paint(hx('140a04'), .45 * smooth(np.clip((t.shadow(q, 1, 5) + 6) / 12, 0, 1)) * t.cover(i)); wood(t, np.minimum(o, np.maximum(-i, q)), '6f3b1b', True, 3)
c.paint(0, 0, W, H, frame)
sx, sw = 340, 318
def sign(t):
    d = t.box(sx, 8, sx + sw, 70, 7); t.paint(hx('140a04'), .55 * smooth(np.clip((t.shadow(d, 3, 6) + 7) / 14, 0, 1)) * (1 - t.cover(d))); wood(t, d, '2f6a4a', True, 21); q = t.box(sx + 6, 14, sx + sw - 6, 64, 4); t.paint(hx('f3d9a0'), .8 * np.clip(1.1 - np.abs(q) / 1.1, 0, 1))
c.paint(sx - 14, 0, sw + 34, 92, sign); c.text(sx + 14, 20, sw - 28, 38, 'Corner Market', 18, 'c', 'fff6dc')
c.close_x(941, 47, 'leather', tip='Leave the market')
# the shopping cart: what you put in it stays visible
bx0, bx1, by0, by1, sl = 70, 400, 468, 588, 34          # basket: top edge, bottom edge, and how much it narrows
CH, CD = 'd7dee3', '55626b'
def bar_(t, a, b, w=3.2):
    d = t.segment(a, b, w); t.paint(hx('1a1008'), .35 * t.cover(np.maximum(d, -99) + 0) * 0); t.paint(hx(CD), t.cover(d + .9)); t.paint(hx(CH), t.cover(d - .1)); q = t.segment((a[0] - .5, a[1] - .7), (b[0] - .5, b[1] - .7), max(.8, w * .35)); t.paint(hx('ffffff'), .85 * t.cover(q))
def edge(k): return bx0 + sl * k, bx1 - sl * .55 * k, by0 + (by1 - by0) * k
def back(t):
    t.paint(hx('140a04'), .25 * np.clip(1 - np.hypot((t.X - 236) / 190, (t.Y - 668) / 13), 0, 1)); [t.paint(hx('140a04'), .6 * np.clip(1.3 - np.hypot((t.X - q) / 19, (t.Y - 668) / 4), 0, 1)) for q in (113, 366)]          # contact shadow on the floor
    for x in (118, 356): bar_(t, (x, by1), (x - 4, 640), 4.4)
    bar_(t, (104, 640), (372, 640), 5); bar_(t, (bx1 - 4, by0), (446, 442), 5)
    k = np.clip((t.Y - by0) / (by1 - by0), 0, 1); b = np.minimum(np.minimum(t.X - bx0 - sl * k, bx1 - sl * .55 * k - t.X), np.minimum(t.Y - by0, by1 - t.Y)); t.paint(hx('3a4650'), .42 * t.cover(b))
    for i in range(1, 12): u = i / 12; bar_(t, (bx0 + (bx1 - bx0) * u, by0 + 4), (bx0 + sl + (bx1 - sl * .55 - bx0 - sl) * u, by1), 1.2)
    for x in (112, 364):
        d = t.circle(x, 655, 13); t.paint(hx('17191c'), t.cover(d)); t.paint(hx('4a5157'), t.cover(d - 3)); t.paint(hx('c9d2d8'), t.cover(d - 8)); t.paint(hx('ffffff'), .35 * np.clip(1 - np.abs(d - 1.6) / 1.2, 0, 1) * (t.Y < 652))
c.paint(20, 400, 470, 290, back)
CART = [('Lettuce', 2), ('Tomato', 3), ('Steak', 1), ('Egg', 1), ('Grapes', 2)]
for k, (n, x, y, s) in enumerate((('Lettuce', 108, 478, 82), ('Grapes', 252, 474, 82), ('Lettuce', 178, 484, 82), ('Grapes', 312, 484, 78), ('Steak', 214, 517, 84), ('Tomato', 116, 536, 48), ('Tomato', 164, 540, 46), ('Tomato', 296, 540, 46), ('Egg', 336, 548, 36))): put_photo(c, f'cart.photo.{k}', MODEL[n], x, y, s, s, soft=.5)
def front(t):
    for i in range(0, 15): u = i / 14; bar_(t, (bx0 + (bx1 - bx0) * u, by0), (bx0 + sl + (bx1 - sl * .55 - bx0 - sl) * u, by1), 1.9)
    for k in (.36, .7): a, b, y = edge(k); bar_(t, (a, y), (b, y), 2.1)
    bar_(t, (bx0 - 3, by0), (bx1 + 3, by0), 5.4); bar_(t, (bx0 + sl, by1), (bx1 - sl * .55, by1), 4.6)
    d = t.segment((424, 443), (462, 443), 13); t.paint(hx('3a0d08'), t.cover(d + 1)); t.paint(ramp((t.Y - 437) / 13, [0, .3, 1], ['f07a63', 'c43c2b', '7d1f15']), t.cover(d))
t = Shape(470, 290, 20, 400); front(t); c.image('cart.front', t.image(), 20, 400); c.zone(bx0, by0, bx1 - bx0, by1 - by0, 'Your cart\nDrop food here. Drag it out to put it back')
# receipt
rx, ry, rw, rh = 492, 416, 232, 262
def receipt(t):
    d = t.box(rx, ry, rx + rw, ry + rh, 1); d = np.minimum(d, ry + rh - 7 + 7 * np.abs(((t.X - rx) / 8.92) % 2 - 1) - t.Y); t.paint(hx('140a04'), .5 * smooth(np.clip((t.shadow(d, 4, 6) + 8) / 15, 0, 1)) * (1 - t.cover(d))); paper(t, d, 'fbf7ea', 9)
    for y in (ry + 38, ry + 184): t.paint(hx('8a7a5c'), .8 * np.clip(1.1 - np.abs(t.Y - y), 0, 1) * (t.X > rx + 14) * (t.X < rx + rw - 14) * ((t.X % 7) < 4))
def minus(name, x, y, n):      # one less of this food
    t = Shape(24, 24); d = t.circle(11.5, 11.5, 8); t.paint(hx('140a04'), .45 * t.cover(t.circle(13, 13.4, 8))); t.paint(hx('6d1a12'), t.cover(d)); t.paint(ramp((t.Y - 4) / 16, [0, .5, 1], ['df5f4d', 'b8392c', '96271d']), t.cover(d - 1.2)); t.paint(hx('ffffff'), .5 * np.clip(1 - np.abs(d - 2) / 1, 0, 1) * (t.Y < 9)); t.paint(hx('ffffff'), t.cover(t.box(7.5, 10.4, 15.5, 12.8, .5))); c.mark_id(name, c.button(x, y, 24, 24, None, f'One less\nPuts one {n} back on the shelf', piece=None, icon=t.image()))
c.paint(rx - 14, ry - 14, rw + 34, rh + 34, receipt); c.paint(rx + 80, ry - 14, 72, 36, lambda t: metal(t, t.box(rx + 94, ry - 7, rx + 138, ry + 7, 4), 'aab6bf', 3)); c.text(rx + 16, ry + 10, rw - 32, 24, 'In your cart', 12, 'c', INK); T_ = 0
for i, (n, q) in enumerate(CART): y = ry + 46 + i * 27; T_ += q * PRICE[n]; c.write_text(f'receipt.{i}.name', rx + 16, y, 130, 22, f'{q} x {n}', 10); minus(f'receipt.{i}.less', rx + 156, y - 1, n); c.write_text(f'receipt.{i}.total', rx + rw - 56, y, 40, 22, f'§{q * PRICE[n]}', 10, 'r')
c.write_text('receipt.total.label', rx + 16, ry + 194, 90, 28, 'Total', 13); c.write_text('receipt.total', rx + rw - 116, ry + 194, 100, 28, f'§{T_}', 13, 'r'); c.write_text('funds', rx + 16, ry + 224, rw - 32, 18, 'Family funds: §12,480', 9, color=INK2)
# checkout counter
kx, ky, kw, kh = 742, 470, 220, 208
def counter(t):
    b = t.box(kx + 8, ky + 24, kx + kw - 8, ky + kh, 2); t.paint(hx('140a04'), .5 * smooth(np.clip((t.shadow(b, 4, 5) + 8) / 15, 0, 1)) * (1 - t.cover(b))); wood(t, b, '2f6a4a', False, 14, plank=34); p = t.box(kx, ky, kx + kw, ky + 26, 3); t.paint(hx('140a04'), .5 * np.clip(1 - (t.Y - ky - 26) / 12, 0, 1) * t.cover(b) * (t.Y > ky + 26)); wood(t, p, 'c58a4c', True, 17)
c.paint(kx - 14, ky - 14, kw + 34, kh + 30, counter); c.text(kx + 10, ky + 2, kw - 20, 22, 'Checkout', 11, 'c', INK)
g = Material('wood', '2f6a4a'); c.button_of(g, kx + 26, ky + 60, kw - 52, 44, f'Pay §{T_}', f'Pay §{T_}\nThe food goes to your Sim\'s inventory', 13, True); c.button_of(g, kx + 26, ky + 128, kw - 52, 36, 'Empty cart', 'Empty cart\nPuts everything back on the shelves', 11)
# the drag
c.text(36, FLOOR - 22, 180, 20, 'Drag food into the cart', 9, 'l', INK2)
put_photo(c, 'drag.photo', MODEL[DRAG], 222, 398, 84, 70, soft=.6); c.image('drag.hand', hand(38), 278, 436)
c.save(); print('ok')
