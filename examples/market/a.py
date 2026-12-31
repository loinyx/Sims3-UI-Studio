"""Market, faithful: the game's own Shop window (layout "Shop"), same pieces in the same places. New: you drag food into the cart."""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..'))
from common import *
OX, OY = -22, -58
c = factory.Screen('market_a', os.path.join(HERE, 'options', 'A'), 946, 664, 0x7E600000)
P = lambda id, x, y, w=None, h=None: c.piece(id, x + OX, y + OY, w, h)
P('87d63845', 32, 65, 432, 643); P('cf3582e8', 445, 80, 508, 627); P('54c62bb0', 55, 83, 355, 52); P('54c62bb0', 499, 86, 387, 54)
c.text(66 + OX, 90 + OY, 330, 30, 'Corner Market', 18, 'l'); c.text(490 + OX, 97 + OY, 330, 28, 'Shopping Cart', 18, 'l')
def tabs(x, y, names, w, on=0):
    for i in range(len(names)): i != on and P('d88f30e4', x + i * (w + 1), y, w, 43)
    return lambda: [P('60920c1f', x + on * (w + 1), y, w, 43)] + [(c.text(x + OX + 6 + i * (w + 1), y + OY + 5, w - 12, 24, n, 10, 'c'), c.zone(x + OX + i * (w + 1), y + OY, w, 31, t)) for i, (n, t) in enumerate(names)]
L = tabs(62, 142, [('All', 'All\nEverything in the store'), ('Produce', 'Produce\nFruit and vegetables'), ('Meat', 'Meat\nMeat, eggs and cheese')], 121); R = tabs(483, 142, [('Cart', 'Cart\nWhat you are buying now'), ('Fridge', 'Fridge\nWhat you already have at home')], 194)
P('1d22a854', 52, 173, 386, 506); P('1d22a854', 472, 173, 455, 505); L(); R()
P('766f8cac', 64, 186, 340, 440); P('766f8cac', 484, 186, 431, 330)
# shelves: 3 x 4, the size of the game's item slots
FOOD = ['Apple', 'Grapes', 'Lettuce', 'Tomato', 'Onion', 'Potato', 'Garlic', 'Bell Pepper', 'Watermelon', 'Lime', 'Cheese', 'Egg']; DRAG = 'Watermelon'
for i, n in enumerate(FOOD):
    x, y = 71 + i % 3 * 110 + OX, 192 + i // 3 * 108 + OY; s = 62
    c.piece('5f5a0e99', x + 22, y, s, s); put_photo(c, f'food.{i}.photo', MODEL[n], x + 31, y + 9, s - 18, s - 18, soft=.3, alpha=.35 if n == DRAG else 1, framed=True)
    c.write_text(f'food.{i}.name', x, y + s + 1, 106, 18, n, 10, 'c'); c.write_text(f'food.{i}.price', x, y + s + 20, 106, 18, f'§{PRICE[n]}', 10, 'c', c.t['soft']); c.zone(x + 2, y, 102, 100, f'{n}\nDrag it to the cart, or double-click to add one')
c.scrollbar(408 + OX, 188 + OY, 436, tam=.72)
c.text(70 + OX, 638 + OY, 350, 22, 'Drag food into the cart', 10, 'c')
# cart
CART = [('Lettuce', 2), ('Tomato', 3), ('Steak', 1), ('Egg', 1), ('Grapes', 2)]; RH = 53
for i, (n, q) in enumerate(CART):
    x, y = 490 + OX, 191 + i * RH + OY
    put_photo(c, f'cart.{i}.photo', MODEL[n], x + 6, y + 6, 40, 40, soft=.3); c.write_text(f'cart.{i}.name', x + 58, y + 6, 140, 22, n, 11); c.write_text(f'cart.{i}.each', x + 58, y + 27, 140, 18, f'§{PRICE[n]} each', 9, color=c.t['soft'])
    for k, (dx, id, tip) in enumerate(((210, '-', 'One less'), (276, '+', 'One more'))):
        t = Shape(26, 26); d = np.maximum(t.box(7, 11, 19, 15, 1.5), t.box(11, 7, 15, 19, 1.5)) if id == '+' else t.box(7, 11, 19, 15, 1.5); t.paint(hx(NAVY), t.cover(d)); c.button(x + dx, y + 13, 28, 28, None, tip, piece='efcc8e0b', icon=t.image())
    c.write_text(f'cart.{i}.amount', x + 240, y + 14, 34, 24, str(q), 12, 'c'); c.write_text(f'cart.{i}.total', x + 318, y + 14, 76, 24, f'§{q * PRICE[n]}', 12, 'r')
    if i: c.paste_on(Image.new('RGBA', (388, 1), (120, 160, 205, 150)), x + 6, y)
c.scrollbar(872, 190 + OY, 322, tam=.8)
# where the dragged food will land
def slot(t):
    d = t.box(X, Y, X + 392, Y + 48, 6); t.paint(hx('fff6c8'), .75 * t.cover(d)); u = np.where(np.abs(t.normal(d)[1]) > .7, t.X, t.Y) % 12; t.paint(hx('2a62b8'), np.clip(1.6 - np.abs(d - 2) * 1.3, 0, 1) * np.clip((7.5 - u) * 2, 0, 1) * (d > -1))
X, Y = 492 + OX, 191 + 5 * RH + OY + 3; c.paint(X - 4, Y - 4, 420, 58, slot); c.text(496, Y + 12, 380, 24, 'Drop it here to add §9', 11, 'c')
T = sum(q * PRICE[n] for n, q in CART)
c.text(496 + OX, 528 + OY, 200, 24, 'Family funds', 11, 'l', c.t['soft']); c.text(702 + OX, 528 + OY, 200, 24, '§12,480', 11, 'r', c.t['soft'])
c.text(496 + OX, 556 + OY, 200, 30, 'Total', 13, 'l'); c.text(702 + OX, 556 + OY, 200, 30, f'§{T}', 13, 'r')
BLUE = c.art('efcc8e0b', 178, 39)      # "Empty cart" keeps the rim of the game's button and a paler face, so only the main action is fully blue
def pale(color, k): m = Image.new('L', BLUE.size); ImageDraw.Draw(m).rounded_rectangle([6, 5, BLUE.width - 8, BLUE.height - 8], 2, fill=round(255 * k)); return Image.composite(Image.new('RGBA', BLUE.size, color), BLUE, m.filter(ImageFilter.GaussianBlur(.8)))
c.button(495 + OX, 612 + OY, 178, 39, 'Empty cart', 'Empty cart\nPuts everything back on the shelves', 12, piece=None, states_=[pale('#e2e6f6', .72), c.art('7e688206', 178, 39), pale('#f2fbff', 1), pale('#a9c3e6', .7)]); c.button(727 + OX, 612 + OY, 178, 39, f'Pay §{T}', f'Pay §{T}\nThe food goes to your Sim\'s inventory', 12)
c.close_x(907 + OX, 91 + OY, tip='Close')
# the drag itself
put_photo(c, 'drag.photo', MODEL[DRAG], 424, 386, 64, 60, soft=.55); c.image('drag.hand', hand(36), 462, 424)
c.save(); print('ok')
