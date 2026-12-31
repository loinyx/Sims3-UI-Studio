"""Shared by the market, newsstand and phone examples: real prices from the game's Ingredients table, and a few drawing helpers."""
import hashlib, os, sys
ROOT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ROOT, '..', 'tools'))
from materials import *; from materials import _noise; from sculptor import *; from assembler import *
import factory, objects, ts3, numpy as np
from PIL import Image, ImageDraw, ImageFilter
MODEL = {'Apple': 'apple#foodWhole', 'Watermelon': 'watermelonSlice#foodHalf', 'Lettuce': 'lettuce#lettuce_whole', 'Tomato': 'tomatoesWhole#tomatoWhole',
         'Bell Pepper': 'bellPeppers#peppersWhole', 'Onion': 'onionsWhole#onionsWhole', 'Potato': 'potatoes#potatoesWhole', 'Garlic': 'garlic#garlicWhole',
         'Lime': 'lime#limesWhole', 'Grapes': 'grapes', 'Cheese': 'cheeseWedge#foodWhole@60/40', 'Egg': 'egg', 'Steak': 'meatSteak', 'Hot Dogs': 'foodPrepHotDogs', 'Burger Patty': 'foodCookSingleHamburger',
         'Turkey': 'foodPrepStuffedTurkey#turkeyOnly'}
PRICE = {r['Ingredient_Key']: int(r['Price']) for r in objects.table('Ingredients') if r.get('Price')}

def cut_out(model, turn=-28, tilt=24, light=1.1):
    """Photo of a model, trimmed. Kept on disk: drawing one takes seconds. The model may carry its own pose: name@turn/tilt."""
    model, _, pose = model.partition('@'); turn, tilt = map(float, pose.split('/')) if pose else (turn, tilt)
    p = ts3.output('photos', 'cache', 'ex_' + hashlib.md5(repr((model, turn, tilt, light)).encode()).hexdigest() + '.png')
    if not os.path.exists(p): im = objects.photo(model, 480, turn, tilt, light); im.crop(im.getchannel('A').point(lambda v: 255 * (v > 40)).getbbox()).save(p)
    return Image.open(p).convert('RGBA')

def put_photo(c, name, model, x, y, w, h, turn=-28, tilt=24, light=1.1, soft=.4, alpha=1.0, framed=False, floor=None):
    """A model centred in a box, with a short soft shadow, as its own window (a script can move or hide it).
    framed: it sits in the picture frame drawn just before, so the margins can be measured.
    floor: it rests on the bottom of the box instead of floating in the middle; 'front' stands on the edge of a shelf, 'back' behind it."""
    im = cut_out(model, turn, tilt, light) if isinstance(model, str) else model; k = min(w / im.width, h / im.height); im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
    m = 14; Y = y + h - im.height if floor else y + (h - im.height) / 2; W = Image.new('RGBA', (im.width + 2 * m, im.height + 2 * m)); a = Image.new('L', W.size); a.paste(im.getchannel('A'), (m + 2, m + 4)); a = a.filter(ImageFilter.GaussianBlur(2.4)).point(lambda v: round(v * soft))
    if floor == 'front': e = Image.new('L', W.size); ImageDraw.Draw(e).ellipse([m + im.width * .06, m + im.height - 6, m + im.width * .94, m + im.height + 1], fill=120); a = Image.fromarray(np.maximum(np.asarray(a), np.asarray(e.filter(ImageFilter.GaussianBlur(1.6))))); a.paste(0, (0, m + im.height, a.width, a.height))      # nothing runs down the front of the shelf
    W.paste(Image.new('RGBA', W.size, (16, 14, 30, 255)), (0, 0), a); W.putalpha(a); W.alpha_composite(im, (m, m))
    if alpha < 1: W.putalpha(W.getchannel('A').point(lambda v: round(v * alpha)))
    if framed: c.det[-1]['inside'] = [round(x + (w - im.width) / 2), round(Y), im.width, im.height]
    return c.image(name, W, round(x + (w - im.width) / 2) - m, round(Y) - m, photo=True)

def hand(size=34):
    """The pointer while something is being dragged: a closed hand, in the white glove of the game's cursors."""
    S = 8; m = Image.new('L', (size * S, size * S)); d = ImageDraw.Draw(m); u = size * S / 34
    for i, (x, y0) in enumerate(((7, 9), (12.4, 7), (17.8, 7.4), (23.2, 9.6))): d.rounded_rectangle([x * u, y0 * u, (x + 5.6) * u, 20 * u], 2.8 * u, fill=255)
    d.rounded_rectangle([7 * u, 13 * u, 28.8 * u, 27 * u], 6 * u, fill=255); d.rounded_rectangle([3.6 * u, 14 * u, 12 * u, 21 * u], 3.4 * u, fill=255); d.rectangle([11 * u, 25 * u, 25 * u, 31 * u], fill=255)
    o = m.filter(ImageFilter.MaxFilter(2 * round(.7 * u) + 1)); im = Image.new('RGBA', m.size, (20, 26, 60, 0)); im.putalpha(o); W = Image.new('RGBA', m.size, (255, 255, 255, 255)); im.paste(W, (0, 0), m); q = ImageDraw.Draw(im)
    for x in (12.5, 17.9, 23.3): q.line([x * u, 10.5 * u, x * u, 18 * u], fill=(90, 100, 140, 255), width=round(1.1 * u))
    return im.resize((size, size), Image.LANCZOS)
