"""The titles sold by both newsstand screens. Covers are drawn here from the game's own objects; the names are ordinary text, so they can be translated."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from common import *
# name, kind, model, turn, tilt, light, cover colours, § per week, delivery day, what the reader gets
TITLES = [('Daily Llama', 'Newspaper', 'NewspaperReading', -14, 6, 1.5, ('f1ede0', 'd9d2bd'), 7, 'Every day', 'Job ads and town news'),
          ('Home Chef', 'Magazine', 'FoodBirthdayCake', -28, 26, 1.25, ('ffd98a', 'e2782f'), 12, 'Tuesday', 'Cooking tips and a recipe'),
          ('Hook & Line', 'Magazine', 'FishSalmon', -90, 8, 1.3, ('b8e6f2', '2b83b0'), 10, 'Friday', 'Fishing tips and bait news'),
          ('Green Thumb', 'Magazine', 'tomatoesWhole#tomatoWhole', -28, 24, 1.1, ('dff0b0', '5a9a3c'), 10, 'Monday', 'Gardening tips and seeds'),
          ('Full Throttle', 'Magazine', 'CarSports', -40, 16, 1.5, ('f6d5cf', 'b3322b'), 14, 'Thursday', 'Handiness tips and cars'),
          ('Gnome Digest', 'Magazine', 'MagicGnome', 0, 8, 1.35, ('e6d4f6', '7a4fae'), 8, 'Saturday', 'Mysteries and a good laugh')]

def cover(i, w, h):
    """A printed cover: coloured stock, a masthead band for the name, the object, a spine and a soft gloss. The name goes on top as text."""
    n, kind, model, turn, tilt, light, (a, b), *_ = TITLES[i]; Q = 3; t = Shape(w, h); d = t.box(0, 0, w, h, 1.5); im0 = cut_out(model, turn, tilt, light)
    band = max(17, round(h * .17))
    if kind == 'Newspaper':
        t.paint(ramp(t.Y / h, [0, 1], ['fbf8ee', 'e9e2cf']), t.cover(d)); ink = hx('4a463c')
        for y in (band + 2, band + 4.5): t.paint(ink, .8 * np.clip(1 - np.abs(t.Y - y), 0, 1) * (t.X > 5) * (t.X < w - 5))
        for k in range(3):                                   # columns of type
            x0 = 6 + k * (w - 10) / 3; x1 = x0 + (w - 10) / 3 - 4; on = (t.X > x0) * (t.X < x1) * (t.Y > (h * .62 if k else band + 9)) * (t.Y < h - 6); t.paint(ink, .5 * on * ((t.Y % 4.2) < 1.5) * ((np.floor(t.Y / 4.2) % 6) != 5))
        x0, y0, x1, y1 = 6 + (w - 10) / 3, band + 9, w - 6, h * .59; p = t.box(x0, y0, x1, y1, .5); t.paint(ramp((t.Y - y0) / (y1 - y0), [0, .6, 1], ['b9b4a4', 'd6d0be', '8e8875']), t.cover(p)); im = t.image()
        g = cut_out('CarPolice', -40, 14, 1.8).convert('RGBA'); L = g.convert('L'); g = Image.merge('RGBA', (L, L, L.point(lambda v: round(v * .92)), g.getchannel('A'))); k = min((x1 - x0) * .8 / g.width, (y1 - y0) * .92 / g.height); g = g.resize((round(g.width * k), round(g.height * k)), Image.LANCZOS); im.alpha_composite(g, (round((x0 + x1 - g.width) / 2), round(y1 - g.height))); return im
    t.paint(ramp(t.Y / h, [0, .25, 1], [a, a, b]), t.cover(d)); t.paint(hx('ffffff'), .5 * np.clip(1 - np.hypot((t.X - w * .5) / (w * .55), (t.Y - h * .55) / (h * .32)), 0, 1)); t.paint(hx(b) * .62, t.cover(d) * np.clip(band - t.Y + .5, 0, 1))
    for k, u in enumerate((.86, .92)): t.paint(hx('ffffff'), .85 * (np.abs(t.Y - h * u) < 1) * (t.X > w * .1) * (t.X < w * (.62 - .16 * k)))
    im = t.image(); k = min(w * (.84 if im0.width > 1.4 * im0.height else .68) / im0.width, h * .56 / im0.height); g = im0.resize((max(1, round(im0.width * k)), max(1, round(im0.height * k))), Image.LANCZOS); x, y = round((w - g.width) / 2), round(band + (h * .84 - band - g.height) / 2)
    s = Image.new('RGBA', im.size, (20, 16, 30, 0)); A = Image.new('L', im.size); A.paste(g.getchannel('A'), (x + 2, y + 3)); s.putalpha(A.filter(ImageFilter.GaussianBlur(2)).point(lambda v: round(v * .4))); im.alpha_composite(s); im.alpha_composite(g, (x, y))
    t = Shape(w, h); t.paint(hx('ffffff'), .16 * np.clip(1 - np.abs(t.X + t.Y * .5 - w * .5) / (w * .14), 0, 1)); t.paint(hx('000000'), .28 * np.clip(1 - np.abs(t.X - 3.5) / 1.2, 0, 1)); im.alpha_composite(t.image()); m = Shape(w, h); mk = Image.fromarray((np.asarray(Image.fromarray((np.clip(m.cover(m.box(0, 0, w, h, 1.5)), 0, 1) * 255).astype(np.uint8)).resize(im.size))).astype(np.uint8)); im.putalpha(Image.fromarray(np.minimum(np.asarray(im.getchannel('A')), np.asarray(mk)))); return im

def put_cover(c, name, i, x, y, w, h, f=9):
    """Cover with its shadow, as its own window, plus the name as text."""
    im = cover(i, w, h); m = 14; W = Image.new('RGBA', (w + 2 * m, h + 2 * m)); a = Image.new('L', W.size); a.paste(im.getchannel('A'), (m + 2, m + 4)); W.paste(Image.new('RGBA', W.size, (20, 14, 20, 255)), (0, 0), a := a.filter(ImageFilter.GaussianBlur(2.6)).point(lambda v: round(v * .5))); W.putalpha(a); W.alpha_composite(im, (m, m))
    c.image(name + '.cover', W, x - m, y - m, photo=True); band = max(17, round(h * .17)); news = TITLES[i][1] == 'Newspaper'; c.write_text(name + '.masthead', x, y + (band - 18) // 2, w, 18, TITLES[i][0], f, 'c', '2b2820' if news else 'ffffff')
