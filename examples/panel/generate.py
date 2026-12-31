"""Full example: panel with side tab, well, frames and orb. Builds ExamplePanel.package.
Copy it, change names and ids, and adapt.

  python examples/panel/generate.py              textures, layout and script (needs: python tools/ts3.py dlls)
  python examples/panel/generate.py --drawing    textures and layout only"""
import glob, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
import ts3; from sculptor import *; from layout import *; from icons import icon
TEX = os.path.join(HERE, 'tex'); P = 'example_'                 # your own prefix, so it does not clash with another mod
W, H = 412, 380
os.makedirs(TEX, exist_ok=True)

# background: one shape (frame + side + orb base welded), then plate, well and orb
t = Shape(W, H); XL, XR = 11, 346; BY = 323; ox, oy = 289, BY - 11
f = t.box(XL, 18, XR, BY, 11, arc_top=-8.3, arc_bottom=8.3); f = t.side_curve(f, XR, 380, 78, 176)
f = join_shapes(f, t.circle(ox, oy, 29.5), 7); t.frame(f, XL, XR)
b = t.box(22, 25.5, 335, BY - 6.5, 9, arc_top=-8.3, arc_bottom=15); b = cut(b, t.circle(ox, oy, 29.5), 6); t.plate(b, 22, 335)
t.well(t.box(26, 60, 330, 60 + 202, 8), 60, 262); t.original('ea3bde17', ox, oy, 25.3, 43.5)
t.image().save(os.path.join(TEX, P + 'background.png'))
for name, m in (('frame', False), ('frame_on', True)): q = Shape(104, 104); q.picture_frame(8, 8, 88, m); states(TEX, P + name, q.image())
# tabs and icons: original game texture, read from the install of whoever builds the mod
states(TEX, P + 'tab', ts3.texture('416d061a').transpose(Image.FLIP_LEFT_RIGHT)); states(TEX, P + 'tab_on', ts3.texture('74767973').transpose(Image.FLIP_LEFT_RIGHT))
states(TEX, P + 'ok', icon(ts3.texture('0de16a4e'), 44, 44, 25))

B = 0x7E570000                                                 # your own id range
fil = [background(B + 1, R(0, 0, W, H), P + 'background'), text(B + 2, R(50, 32, 257, 24), FONT[12], 4, caption='Example panel')]
fil += [button(B + 0x10 + i, R(330, 78 + 48 * i, 50, 50), P + 'tab', P + 'tab_on', tip='Category %d' % (i + 1)) for i in range(2)]
fil += [button(B + 0x100 + k, R(30 + 96 * (k % 3), 60 + 96 * (k // 3) - 1, 104, 104), P + 'frame', P + 'frame_on', tip='Item %d' % (k + 1)) for k in range(6)]
fil += [button(B + 3, R(ox - 22, oy - 22, 44, 44), P + 'ok', tip='Accept')]
xml = layout(background(B, R(0, 200, W, H), None, fil, VISIBLE, appear(-75, 0)))

if '--drawing' in sys.argv:                                    # textures and layout only, to approve the image before the C#
    N = ['ExamplePanelLayout'] + [os.path.basename(p)[:-4] for p in sorted(glob.glob(os.path.join(TEX, '*.png')))]
    ts3.write_package(os.path.join(HERE, 'ExamplePanel.package'), [(ts3.LAYO, 0, ts3.fnv64(N[0]), xml.encode('utf-8'))] + [(ts3.PNG, 0, ts3.fnv64(n), open(os.path.join(TEX, n + '.png'), 'rb').read()) for n in N[1:]], N); sys.exit('drawing ready: examples/panel/ExamplePanel.package')

# script: compiled with the Windows csc against your game libraries
dll = os.path.join(ts3.OUTPUT, 'dll'); csc = os.path.join(os.environ.get('WINDIR', 'C:\\Windows'), 'Microsoft.NET', 'Framework', 'v3.5', 'csc.exe')
if not os.path.exists(os.path.join(dll, 'UI.dll')): sys.exit('Run first: python tools/ts3.py dlls')
if not os.path.exists(csc): sys.exit('.NET Framework 3.5 is missing (Turn Windows features on or off).')
r = subprocess.run([csc, '/nologo', '/noconfig', '/nostdlib+', '/target:library', '/optimize+', '/out:' + os.path.join(HERE, 'ExamplePanel.dll')] + ['/r:' + os.path.join(dll, n + '.dll') for n in ('mscorlib', 'System', 'System.Xml', 'ScriptCore', 'SimIFace', 'UI', 'Sims3GameplaySystems')] + [os.path.join(HERE, n) for n in ('ExamplePanel.cs', 'Utilities.cs')])
if r.returncode: sys.exit('the script did not compile')

names = ['ExamplePanel', 'Example.Panel.Startup', 'ExamplePanelLayout'] + [os.path.basename(p)[:-4] for p in sorted(glob.glob(os.path.join(TEX, '*.png')))]
le = lambda p: open(p, 'rb').read()
rec = [(ts3.S3SA, 0, ts3.fnv64(names[0]), ts3.wrap_dll(le(os.path.join(HERE, 'ExamplePanel.dll')))),
       (ts3.XML, 0, ts3.fnv64(names[1]), b'<?xml version="1.0" encoding="utf-8"?><base><Current_Tuning><kEnabled value="True" /></Current_Tuning></base>'),
       (ts3.LAYO, 0, ts3.fnv64(names[2]), xml.encode('utf-8'))] + [(ts3.PNG, 0, ts3.fnv64(n), le(os.path.join(TEX, n + '.png'))) for n in names[3:]]
ts3.write_package(os.path.join(HERE, 'ExamplePanel.package'), rec, names); print('done:', os.path.join(HERE, 'ExamplePanel.package'))
