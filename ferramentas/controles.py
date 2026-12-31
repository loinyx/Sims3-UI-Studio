"""Controles prontos do jogo, copiados inteiros de uma tela original: o jogo já sabe arrastar, marcar, digitar e abrir a lista.
Você só diz onde fica e, se a cena não for azul, em que tom vestir.

  c.controle('marcar', x, y, dica='...')                 caixa de marcar            30x30    evento Click, propriedade Selected
  c.controle('opcao', x, y)                              bolinha: uma entre várias  22x22 (24x24 com tom)    Click, Selected
  c.controle('deslizante', x, y, 200)                    cristal que desliza        altura 37   SliderValueChange, Value
  c.controle('lista', x, y, 217, texto='Todos')          lista que abre             altura 30   SelectionChange, ValueList
  c.controle('contador', x, y)                           setas para cima e baixo    25x44    SpinnerValueChange, Value
  c.controle('campo', x, y, 220, texto='Nome')           campo de digitar, uma linha   altura 36   TextChange, Caption
  c.controle(('ItemGrid', 'ShopDialog'), x, y, w, h)     qualquer outro: classe e a tela do jogo de onde copiar
Todos aceitam tom='creme', 'ambar', 'verde' ou (luzes, cores).

  python controles.py                 folha com todos, no azul e vestidos
  python controles.py CLASSE          em que telas do jogo a classe aparece e com que imagens
"""
import copy, io, re, sys
import xml.etree.ElementTree as ET
import numpy as np
from PIL import Image
import ts3
MODELO = {'marcar': ('Sims3Checkbox', 'FriendSearchDialog', 30, 30), 'opcao': ('Sims3RadioButton', 'PartyPicker', 22, 22), 'deslizante': ('Slider', 'CASBodySlider', 198, 37),
          'lista': ('ComboBox', 'PartyPicker', 217, 30), 'contador': ('Spinner', 'OptionsDialog', 25, 44), 'campo': ('TextEdit', 'FriendSearchDialog', 220, 24)}
CHAVE = re.compile(r'2f7d0004:00000000:([0-9a-f]{16})', re.I)

def clona(qual, id, x, y, w=None, h=None, dica='', texto=''):
    cls, tela, w0, h0 = MODELO[qual] if isinstance(qual, str) else (*qual, w, h)
    o = next((j[0] for j in ts3.janelas(ts3.layout_do_jogo(tela)) if j[0].get('cls') == cls), None)
    if o is None: raise SystemExit(f'{tela} não tem {cls}. Veja quem tem: python controles.py {cls}')
    o = copy.deepcopy(o); o.attrib.pop('id', None); w, h = w or w0, h or h0; p = lambda n: ts3.prop(o, n)
    p('ControlID').set('value', '0x%08X' % id); p('Area').set('value', '%g,%g,%g,%g' % (x, y, x + w, y + h)); f = p('WindowFlags'); f.set('value', '0x%08x' % (int(f.get('value'), 16) | 3))
    v = p('WinProcs')
    if v is not None: o.remove(v)            # a âncora da tela de origem não vale aqui
    v = p('TooltipText')
    if v is not None: v.attrib.pop('key', None); v.set('value', dica)
    elif dica: o.insert(list(o).index(p('SoundGroup')), ET.Element('prop', name='TooltipText', propid='0xeec1b00f', type='string', value=dica))
    v = p('Comment')
    if v is None: v = ET.Element('prop', name='Comment', propid='Comment', type='string'); o.insert(list(o).index(p('SoundGroup')) + 1, v)
    v.set('value', texto)  # só para a prévia; o texto de verdade vem do script
    return o

def _solta(im):
    """Trilho de rolagem da lista: a sombra que ele encosta na borda some em 2 pontos, senão vira corte reto."""
    a = np.asarray(im).copy(); h, w = a.shape[:2]; y, x = np.mgrid[0:h, 0:w]; e = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)); a[..., 3] = a[..., 3] * np.clip(e / 2, 0, 1); return Image.fromarray(a)

def veste(o, tom, nome):
    """Troca as imagens do controle por cópias vestidas. Devolve {nome da textura: imagem}."""
    from escultor import vestir
    r = {}
    for e in o.iter():
        m = CHAVE.fullmatch(e.get('key') or '')
        if not m or e.get('type') == 'hitmask' or e.get('name') in ('GlowMask', 'HitMask'): continue
        n = f'{nome}_{m[1][:8]}'
        if n not in r:
            try: r[n] = vestir(ts3.textura(m[1]), tom)
            except BaseException: continue
            if 'Combo' in o.get('cls') and r[n].width < 24 and r[n].height > 3 * r[n].width: r[n] = _solta(r[n])
            if o.get('cls') == 'Sims3RadioButton': g = Image.new('RGBA', (r[n].width + 2, r[n].height + 2)); g.paste(r[n], (1, 1)); r[n] = g      # 24 é o menor alvo de clique
        e.set('key', '2f7d0004:00000000:%016x' % ts3.fnv64(n))
    if o.get('cls') == 'Sims3RadioButton':      # no jogo o desligado é igual ao do mouse em cima; vestido, perde a cor
        a = [float(v) for v in ts3.prop(o, 'Area').get('value').split(',')]; ts3.prop(o, 'Area').set('value', '%g,%g,%g,%g' % (a[0], a[1], a[0] + 24, a[1] + 24))
        for d in o.iter('prop'):
            V = [v for v in d if v.get('type') == 'image']
            for i in (1, 5):
                q = next((n for n in r if len(V) == 8 and V[i].get('key', '').endswith('%016x' % ts3.fnv64(n))), None)
                if q: c = np.asarray(r[q]).astype(float); l = (c[..., :3] @ [.299, .587, .114])[..., None]; c[..., :3] = l * .85 + c[..., :3] * .15; c[..., 3] *= .6; r[q + '_d'] = Image.fromarray(c.astype('uint8'), 'RGBA'); V[i].set('key', '2f7d0004:00000000:%016x' % ts3.fnv64(q + '_d'))
    return r

def _std(o): return [(d, [(v.get('key') or '').split(':')[-1] for v in ts3.prop(d, 'Image')]) for d in o.iter('object') if d.get('cls') == 'StdDrawable']
def _nove(t, w, h, b):
    """Estica pelas bordas que o próprio controle declara (esquerda, cima, direita, baixo, em fração)."""
    l, c, r, k = round(b[0] * t.width), round(b[1] * t.height), round(b[2] * t.width), round(b[3] * t.height); g = Image.new('RGBA', (w, h))
    for s0, s1, d0, d1 in ((0, l, 0, l), (l, t.width - r, l, w - r), (t.width - r, t.width, w - r, w)):
        for u0, u1, v0, v1 in ((0, c, 0, c), (c, t.height - k, c, h - k), (t.height - k, t.height, h - k, h)):
            if d1 > d0 and v1 > v0 and s1 > s0 and u1 > u0: g.paste(t.crop((s0, u0, s1, u1)).resize((d1 - d0, v1 - v0), Image.BILINEAR), (d0, v0))
    return g
def desenho(o, w, h, pega):
    """Como o controle aparece parado, para a prévia. None = classe comum, desenhada do jeito de sempre."""
    c = o.get('cls')
    if c not in ('Slider', 'ComboBox', 'Sims3ComboBox', 'Spinner'): return None
    w, h = round(w), round(h); g = Image.new('RGBA', (w, h)); S = _std(o)
    if c == 'Slider':
        a, t = pega(S[0][1][0]), ts3.estica(pega(S[1][1][0]), w - 16, pega(S[1][1][0]).height); v = [float(ts3.prop(o, n).get('value')) for n in ('Value', 'MinValue', 'MaxValue')]; k = min(1, max(0, (v[0] - v[1]) / ((v[2] - v[1]) or 1))) or .5
        g.alpha_composite(t, (8, (h - t.height) // 2)); z = min(1, h / a.height); a = a.resize((round(a.width * z), round(a.height * z)), Image.LANCZOS); g.alpha_composite(a, (round(8 + (w - 16) * k - a.width / 2), (h - a.height) // 2))
    elif c == 'Spinner':
        for i, y in ((0, 0), (1, h // 2)): g.alpha_composite(pega(S[i][1][0]).resize((w, h // 2)), (0, y))
    else: g = _nove(pega(S[0][1][0]), w, h, [float(p.get('value')) for p in ts3.prop(S[0][0], 'ScaleArea').iter('prop') if p.get('type') == 'float'])
    return g

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    if len(sys.argv) > 1:
        for n in ts3.nomes_dos_layouts().values():
            try: J = [j for j in ts3.janelas(ts3.layout_do_jogo(n)) if j[0].get('cls') == sys.argv[1]]
            except Exception: continue
            if J: print(f'{n}: {len(J)}, {J[0][4]:.0f}x{J[0][5]:.0f}', ' '.join(dict.fromkeys(m[:8] for m in CHAVE.findall(ET.tostring(J[0][0], 'unicode')))))
        sys.exit()
    from montador import *; import shutil, os
    c = Cena('controles', ts3.saida('folhas', 'controles'), 1000, 330, 0x7E5F0000)
    for i, (f, tom, cor) in enumerate((('4a76bd', None, 'ffffff'), ('7c4320', 'creme', 'fff3d6'), ('e9dcb8', 'couro', '2f190b'), ('5b5a57', 'ambar', 'ffffff'))):
        x = 8 + i * 248; c.pinta(x, 8, 240, 314, lambda t: t.pinta(hx(f), t.cob(t.caixa(x, 8, x + 240, 322, 8))))
        for j, (q, w) in enumerate((('campo', 200), ('lista', 200), ('deslizante', 200))): c.controle(q, x + 20, 24 + j * 50, w, texto='Nome do Sim' if q == 'campo' else 'Todas as missões', tom=tom)
        for j, (q, t) in enumerate((('marcar', 'Só as novas'), ('opcao', 'Só as fáceis'))): c.controle(q, x + 24 - 4 * (q == 'marcar'), 180 + j * 40, tom=tom); c.texto(x + 58, 180 + j * 40 - 4 * j, 160, 30, t, 11, 'e', cor)
        c.controle('contador', x + 22, 264, tom=tom); c.texto(x + 58, 264, 100, 44, '3 dias', 13, 'e', cor)
    c.grava(); p = os.path.join(c.pasta, 'desenho.png'); print('salvo em', p)
