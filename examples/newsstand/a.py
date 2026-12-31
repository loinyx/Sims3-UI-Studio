"""Newspapers and magazines, faithful: the game's wide window with the check button. Choose on the left, see what you get on the right, confirm."""
import os; HERE = os.path.dirname(os.path.abspath(__file__))
from covers import *
W, H = 820, 612; c = factory.Screen('press_a', os.path.join(HERE, 'options', 'A'), W, H, 0x7E620000)
x, y, w, h = c.window('wide window', 6, 4, 800, 596); 
RADIO_ON = ts3.texture('7aedb1cd')      # the marked radio button
SEL = 1; PLAN = {0, 2}
c.text(x + 4, y + 2, 420, 34, 'Newspapers & Magazines', 18, 'l'); c.text(x + 4, y + 36, 420, 20, 'Delivered to your mailbox', 10, 'l', c.t['soft'])
# list
lx, ly, lw = x + 2, y + 66, 392; RH = 62; c.piece('766f8cac', lx, ly, lw, 6 * RH + 10)
for i, (n, kind, *_, price, day, gives) in enumerate(TITLES):
    Y = ly + 5 + i * RH; c._mark(f'title.{i}.mark', lx + 5, Y, lw - 10, RH - 2, i == SEL)
    c.piece('5f5a0e99', lx + 13, Y + 4, 52, 52); i == SEL and c.image(f'title.{i}.well', c.art('5f5a0e99', 52, 52), lx + 13, Y + 4); im = cover(i, 96, 124).crop((0, 14, 96, 110)).resize((38, 38), Image.LANCZOS); c.image(f'title.{i}.photo', im, lx + 20, Y + 11, photo=True); c.det[-1]['inside'] = [lx + 20, Y + 11, 38, 38]
    c.write_text(f'title.{i}.name', lx + 78, Y + 7, 176, 24, n, 12); c.write_text(f'title.{i}.day', lx + 78, Y + 30, 176, 20, day, 10, color=c.t['soft'])
    c.write_text(f'title.{i}.price', lx + 270, Y + 7, 104, 24, f'§{price}', 12, 'r'); c.write_text(f'title.{i}.state', lx + 246, Y + 30, 128, 20, 'Subscribed' if i in PLAN else 'per week', 9, 'r', '1f7a2e' if i in PLAN else c.t['soft']); c.zone(lx + 5, Y, lw - 10, RH - 2, f'{n}\n{gives}')
# the chosen one
n, kind, *_, price, day, gives = TITLES[SEL]; rx = lx + lw + 14; rw = x + w - rx - 2; c.piece('1d22a854', rx, ly, rw, 6 * RH + 14)
put_cover(c, 'chosen', SEL, rx + 18, ly + 18, 116, 150, 11)
c.write_text('chosen.name', rx + 148, ly + 16, rw - 162, 28, n, 13); c.write_text('chosen.gives', rx + 148, ly + 48, rw - 162, 118, 'Every issue teaches your Sim a little about cooking and brings one new recipe.', 11)
c.text(rx + 18, ly + 186, rw - 36, 22, 'Arrives on', 11, 'l')
D = ['Su', 'Mo', 'Tu', 'We', 'Th', 'Fr', 'Sa']; dw = (rw - 36) / 7
def disc(s): t = Shape(s, s); t.paint(hx('24509a'), t.cover(t.circle(s / 2, s / 2, s / 2 - 1))); return t.image()      # information, so it is flat: only buttons have relief
for k, d in enumerate(D): k == 2 and c.image(f'day.{k}.mark', disc(34), round(rx + 18 + k * dw + (dw - 4 - 34) / 2), ly + 209); c.write_text(f'day.{k}', rx + 18 + k * dw, ly + 214, dw - 4, 24, d, 10, 'c', 'ffffff' if k == 2 else c.t['soft'])
c.text(rx + 18, ly + 254, 120, 22, 'Pay', 11, 'l')
for k, (a, b, on) in enumerate((('Every week', f'§{price}', 0), ('Every month, save §5', '§43', 1))):
    Y = ly + 280 + k * 34; c.control('radio', rx + 17, Y + 1, 24, 24, f'{a}\n{b}'); on and c.image(f'plan.{k}.mark', RADIO_ON.resize((24, 24), Image.LANCZOS), rx + 17, Y + 1); c.write_text(f'plan.{k}', rx + 48, Y + 2, 206, 22, a, 11); c.write_text(f'plan.{k}.price', rx + rw - 100, Y + 2, 82, 22, b, 11, 'r')
c.text(rx + 18, ly + 349, rw - 36, 22, 'Cancel at any time, on the phone', 9, 'l', c.t['soft'])
by = ly + 6 * RH + 16; c.text(x + 4, by + 5, 380, 24, 'You subscribe to 2: §17 per week', 11, 'l')
c.write_text('subscribe.label', 556, by + 4, 172, 24, 'Subscribe: §43', 12, 'r'); c.button(440, by + 1, 116, 34, 'Not now', 'Not now\nCloses without subscribing', 11); c.mark_id('check', c.button(6 + 800 - 65, 4 + 596 - 65, 48, 48, None, 'Subscribe\nThe first issue arrives on Tuesday', piece='7a91827e', icon=factory.CHECK(48))); c.save(); print('ok')
