"""Confere um pacote de interface e desenha a prévia a partir dele, sem abrir o jogo.

  python conferir.py MEU.package                      erros do layout e prévia
  python conferir.py MEU.package --foto print.png     prévia por cima de um print do jogo (escala da interface 100%)
  python conferir.py MEU.package --lupa x,y,w,h       recorte ampliado 4x, para olhar emendas
  python conferir.py MEU.package --estados            folha com todos os botões em todos os estados
  python conferir.py MEU.package --cenas cenas.json   a tela inteira em cada situação (vazia, cheia, texto longo...)
  python conferir.py MEU.package --script MOD.cs      compara os ids do script com os do layout
  python conferir.py MEU.package --referencia HUDScrapbook     aceita também as cores dessa tela original
  python conferir.py MEU.package --referencia lugar:grocery   aceita as cores dos materiais desse prédio ou objeto
  python conferir.py --lado MINHA.png ID              sua textura ao lado da original do jogo, em 4x

cenas.json: {"Vazio": {"0x7E570100": {"visivel": false}, "0x7E570002": {"texto": "Nada aqui"}, "0x7E570010": {"estado": "marcado"},
             "0x7E570020": {"imagem": "foto.png"}}, "Cheio": {}}   estados: normal, desligado, mouse, apertado, marcado
"""
import argparse, io, json, os, re, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import ts3

def abrir(p): return {e[:3]: ts3.ler(p, e) for e in ts3.indice(p)}

def erros(rec):
    r = []; png = {k[2]: Image.open(io.BytesIO(b)).size for k, b in rec.items() if k[0] == ts3.PNG}
    layouts = {k: b.decode('utf-8-sig') for k, b in rec.items() if k[0] == ts3.LAYO}
    if not layouts: r.append('o pacote não tem layout (0x025C95B6)')
    for k, xml in layouts.items():
        vistos = set()
        if max(map(len, xml.split('\n'))) > 1300: r.append('layout com linha longa demais: ponha um elemento por linha')
        for o, n, x, y, w, h in ts3.janelas(xml):
            id = ts3.prop(o, 'ControlID').get('value'); onde = f'janela {id}'
            if int(id, 16) in vistos: r.append(onde + ': id repetido')
            vistos.add(int(id, 16))
            for i in ts3.imagens(o):
                i = int(i, 16)
                if i in png:
                    if abs(png[i][0] - w) > .6 or abs(png[i][1] - h) > .6: r.append(f'{onde}: imagem {png[i][0]}x{png[i][1]} numa área de {w:g}x{h:g}; vai esticar')
                elif (ts3.PNG, i) not in ts3._indice_geral(): r.append(f'{onde}: imagem {i:016x} não existe no pacote nem no jogo')
            f = ts3.prop(o, 'Caption')
            if o.get('cls') == 'Text' and f is not None and h < 14: r.append(onde + ': texto numa área baixa demais (menos de 14)')
    return r

_PAL = None; REFERENCIA = []
def fora_da_paleta(im):
    """Quanto da imagem usa cor que não existe nos painéis originais (0 a 1)."""
    global _PAL
    if _PAL is None:
        c = []
        for i in ('e0ed38c3', '57b55d94', 'ea3bde17', '144e813f', 'dde09700', '416d061a', '74767973'):
            a = np.asarray(ts3.textura(i)); v = a[a[..., 3] > 200][:, :3]; c.append(np.unique(v // 12, axis=0))
        for nome in REFERENCIA:
            if nome.startswith('lugar:'):      # materiais de um prédio ou objeto do jogo, na luz e na sombra
                import objetos
                for i in {id(m['tex']): m['tex'] for m in objetos.malhas(nome[6:])}.values():
                    a = np.asarray((i if isinstance(i, Image.Image) else objetos.textura(i)).convert('RGBA').resize((64, 64))).astype(float); v = a[a[..., 3] > 200][:, :3]
                    if len(v): c += [np.unique((np.clip(v * k, 0, 255)).astype(int) // 12, axis=0) for k in (.35, .55, .75, 1, 1.15, 1.3)]
                continue
            try: J = list(ts3.janelas(ts3.layout_do_jogo(nome)))
            except Exception: sys.exit(f'referência de cor "{nome}" não é uma tela do jogo. Para um objeto ou prédio, escreva lugar:{nome}')
            for i in {i for j in J for i in ts3.imagens(j[0])}:
                try: a = np.asarray(ts3.textura(i))
                except Exception: continue
                v = a[a[..., 3] > 200][:, :3]; c += [np.unique(v // 12, axis=0)] if len(v) else []
        c.append(np.array([[255, 255, 255], [203, 231, 255], [31, 44, 98], [30, 52, 120], [214, 250, 255], [15, 115, 200], [48, 83, 155]]) // 12); c.append(np.array([[63, 208, 74], [46, 149, 54], [98, 217, 107], [163, 233, 168], [54, 180, 64], [130, 225, 137]]) // 12); _PAL = np.unique(np.concatenate(c), axis=0) * 12. + 6
    a = np.asarray(im.convert('RGBA')); v = a[a[..., 3] > 200][:, :3].astype(float)
    if len(v) < 20: return 0.
    u, n = np.unique(v // 12, axis=0, return_counts=True); u = u * 12 + 6; return float(sum(k for q, k in zip(u, n) if np.sqrt(((_PAL - q) ** 2).sum(1)).min() > 34) / n.sum())

def _luz(c): c = np.asarray(c, float) / 255; c = np.where(c <= .03928, c / 12.92, ((c + .055) / 1.055) ** 2.4); return c @ [.2126, .7152, .0722]
def _nome(rec, i):
    import acabamento; return acabamento.nomes(rec).get(i, f'{i:016x}')
def avisos(rec):
    """Coisas que o jogo aceita, mas que o olho percebe. Corrija ou explique uma por uma."""
    r = []; png = {k[2]: Image.open(io.BytesIO(b)).convert('RGBA') for k, b in rec.items() if k[0] == ts3.PNG}; tela = None; vistas = set()
    for k, b in rec.items():
        if k[0] != ts3.LAYO: continue
        js = list(ts3.janelas(b.decode('utf-8-sig'))); pilha = []; irmaos = {}
        for o, n, x, y, w, h in js:
            id = ts3.prop(o, 'ControlID').get('value'); onde = f'janela {id}'; pilha = pilha[:n]
            if pilha and pilha[-1][2] > 0 and (x < pilha[-1][0] - 1 or y < pilha[-1][1] - 1 or x + w > pilha[-1][0] + pilha[-1][2] + 1 or y + h > pilha[-1][1] + pilha[-1][3] + 1): r.append(onde + ': sai da janela de fora e pode ser cortada')
            pilha.append((x, y, w, h)); bot = 'Button' in (o.get('cls') or '')
            if bot:
                if min(w, h) < 24: r.append(f'{onde}: botão de {w:g}x{h:g}; menor que 24 é difícil de acertar')
                irmaos.setdefault((n, w, h), []).append((x, y, id)); im = [int(i, 16) for i in re.findall(r'key="[0-9a-fA-F]{8}:[0-9a-fA-F]{8}:([0-9a-fA-F]{16})"', ts3.ET.tostring(ts3.prop(o, 'ButtonDrawable'), 'unicode'))[:8]]
                if im and im[0] in png and png[im[0]].getchannel('A').getextrema()[1] < 8: continue      # zona de clique sem desenho: o realce vem de outra janela
                if len(im) >= 4 and im[0] in png and tuple(im[:4]) not in vistas:
                    vistas.add(tuple(im[:4]))
                    for q, nome in ((1, 'desligado'), (2, 'mouse em cima'), (3, 'apertado')):
                        if im[q] == im[0] or im[q] in png and png[im[q]].size == png[im[0]].size and np.abs(np.asarray(png[im[q]], float) - np.asarray(png[im[0]], float)).mean() < 1.2: r.append(f'{onde}: "{nome}" igual ao normal; o botão parece morto')
                if len(im) >= 4 and im[1] in png and im[2] in png and png[im[1]].size == png[im[2]].size:   # os dois sobre o que está atrás, claro e médio
                    dif = []
                    for bg in ((236, 228, 206), (120, 150, 200)):
                        A = [np.asarray(Image.alpha_composite(Image.new('RGBA', png[im[1]].size, bg + (255,)), png[im[u]]).convert('RGB'), float) for u in (1, 2)]; m = np.asarray(png[im[2]])[..., 3] > 60; dif.append(np.abs(A[0] - A[1])[m].mean() if m.any() else 99)
                    if min(dif) < 9: r.append(f'{onde}: "desligado" e "mouse em cima" quase iguais')
            c = ts3.prop(o, 'Caption')
            if o.get('cls') == 'Text' and c is not None and c.get('value'):
                pt = PT.get(int(ts3.prop(o, 'TextFont').get('value'), 0), 12); larg = _fonte(pt).getlength(c.get('value'))
                li, cabe = quebra(c.get('value'), _fonte(pt), w), max(1, int(h // (pt * 1.6)))
                if len(li) > cabe or max(map(_fonte(pt).getlength, li)) > w + 1: r.append(f'{onde}: texto cortado "{c.get("value")[:40]}": pede {len(li)} linha(s) e cabem {cabe} (largura {larg:.0f}, tem {w:g})')
                tela = tela or previa(rec); q = np.asarray(tela.convert('RGB').crop((max(0, round(x)), max(0, round(y)), max(1, round(x + w)), max(1, round(y + h))))).reshape(-1, 3)
                if len(q):
                    t = ts3.prop(o, 'TextColor').get('value')[-6:]; a, f = _luz([int(t[i:i+2], 16) for i in (0, 2, 4)]), _luz(np.median(q, 0)); ct = (max(a, f) + .05) / (min(a, f) + .05)
                    if ct < 4.5: r.append(f'{onde}: contraste do texto {ct:.1f}; o mínimo é 4,5')
        for g in irmaos.values():
            for e, nome in ((0, 'coluna'), (1, 'linha')):
                v = sorted({p[e] for p in g}); q = [f'botões iguais quase alinhados na {nome}: {a:g} e {b:g}' for a, b in zip(v, v[1:]) if 0 < b - a <= 3]; r += q if len(q) < 4 else [f'{len(g)} botões iguais espalhados na {nome}, {len(q)} quase alinhados: diga em PROJETO.md se é de propósito']
    nomes = {k[2]: k for k in rec}
    for i, im in png.items():
        if _nome(rec, i).endswith('_foto'): continue      # foto de objeto do jogo: a cor é a dele
        f = fora_da_paleta(im)
        if f > .12: r.append(f'imagem {_nome(rec, i)}: {f:.0%} em cores que os painéis do jogo não usam')
    return r

def script(rec, fonte=None):
    """O que impede o mod de abrir: script ausente, XML de ajuste ausente, id do script que não existe no layout."""
    r = []; t = [k[0] for k in rec]
    if ts3.S3SA not in t: return ['o pacote não tem script: é só o desenho, não um mod pronto']
    if ts3.XML not in t: r.append('falta o XML de ajuste: sem ele o jogo não carrega a classe')
    if fonte:
        c = '\n'.join(open(f, encoding='utf-8-sig').read() for f in ([fonte] if isinstance(fonte, str) else fonte)); ns = re.search(r'namespace\s+([\w.]+)', c); inst = {k[2] for k in rec if k[0] == ts3.XML}; cl = re.findall(r'class\s+(\w+)', c)
        if ns and not any(ts3.fnv64(ns[1] + '.' + q) in inst for q in cl): r.append('nenhum XML tem o nome "%s.%s"' % (ns[1], cl[0] if cl else 'Classe'))
        if 'Tunable' not in c: r.append('falta a variável [Tunable] e o [assembly: Tunable]')
        ids = {int(ts3.prop(j[0], 'ControlID').get('value'), 16) for k, b in rec.items() if k[0] == ts3.LAYO for j in ts3.janelas(b.decode('utf-8-sig'))}; v = {}
        for n, e in re.findall(r'\b(k\w+)\s*=\s*([\w\s+]+?)\s*[,;]', c):
            try: v[n] = sum(v[p] if p in v else int(p, 0) for p in map(str.strip, e.split('+')))
            except ValueError: pass
        faixa = {i >> 16 for i in ids if i}
        for n, i in v.items():
            if i >> 16 in faixa and i not in ids: r.append('%s = 0x%08X não existe no layout' % (n, i))
    return r

ESTADO = {'normal': 0, 'desligado': 1, 'mouse': 2, 'apertado': 3, 'marcado': 4}
def aplicar(rec, mud, base='.'):
    """O pacote como ficaria com estas mudanças: {id: {visivel, texto, estado, imagem}}. Devolve também os ids que não existem."""
    r = dict(rec); mud = {int(k, 0): v for k, v in mud.items() if k[:1].isdigit()}; faltam = set(mud)
    for k, b in rec.items():
        if k[0] != ts3.LAYO: continue
        raiz = ts3.ET.fromstring(b.decode('utf-8-sig'))
        for o in raiz.iter('object'):
            c = ts3.prop(o, 'ControlID'); m = mud.get(int(c.get('value'), 16)) if c is not None else None
            if m is None: continue
            faltam.discard(int(c.get('value'), 16)); f = ts3.prop(o, 'WindowFlags')
            if 'visivel' in m: f.set('value', '0x%08x' % (int(f.get('value'), 16) & ~1 | bool(m['visivel'])))
            if 'texto' in m and ts3.prop(o, 'Caption') is not None: ts3.prop(o, 'Caption').set('value', m['texto'])
            if 'estado' in m:
                v = [q for q in o.iter('value') if q.get('type') == 'image'][:8]
                if len(v) == 8 and v[ESTADO[m['estado']]].get('key'): v[0].set('key', v[ESTADO[m['estado']]].get('key'))
            if 'imagem' in m:
                i = ts3.fnv64('cena:' + m['imagem']); a = [float(q) for q in ts3.prop(o, 'Area').get('value').split(',')]; w, h = round(a[2] - a[0]), round(a[3] - a[1]); g = Image.open(os.path.join(base, m['imagem'])).convert('RGBA'); g.thumbnail((w, h), Image.LANCZOS); t = Image.new('RGBA', (w, h)); t.paste(g, ((w - g.width) // 2, (h - g.height) // 2)); s = io.BytesIO(); t.save(s, 'PNG'); r[(ts3.PNG, 0, i)] = s.getvalue()
                q = next((q for q in o.iter('prop') if q.get('name') == 'Image' and q.get('key') is not None), None)
                if q is not None: q.set('key', '2f7d0004:00000000:%016x' % i)
        r[k] = ts3.ET.tostring(raiz, 'unicode').encode()
    return r, faltam

def cenas(rec, arq, foto=None):
    """A tela inteira em cada situação descrita no JSON, uma ao lado da outra."""
    I = []
    for nome, mud in json.load(open(arq, encoding='utf-8')).items():
        if isinstance(mud, str): continue        # "não se aplica: motivo"
        r, faltam = aplicar(rec, mud, os.path.dirname(os.path.abspath(arq))); I.append((nome, previa(r, foto)))
        for q in faltam: print('AVISO cena "%s": não existe a janela 0x%08X' % (nome, q))
    return folha(I)

def folha(I, limite=2400):
    w, h = max(i.width for _, i in I), max(i.height for _, i in I); col = min(len(I), max(1, limite // w)); S = Image.new('RGBA', (col * (w + 12), -(-len(I) // col) * (h + 34)), (30, 40, 70, 255)); d = ImageDraw.Draw(S)
    for n, (nome, i) in enumerate(I): x, y = n % col * (w + 12), n // col * (h + 34); d.text((x + 8, y + 7), nome, fill='white', font=_fonte(12)); S.paste(i, (x, y + 30))
    return S

def estados(rec):
    """Uma linha por botão diferente, com os 8 estados na ordem do jogo."""
    png = {k[2]: b for k, b in rec.items() if k[0] == ts3.PNG}; L = {}
    for k, b in rec.items():
        if k[0] != ts3.LAYO: continue
        for o, *_ in ts3.janelas(b.decode('utf-8-sig')):
            p = ts3.prop(o, 'ButtonDrawable')
            if p is not None:
                v = [int(i or '0', 16) for i in re.findall(r'<value type="image" key="(?:[0-9a-fA-F]{8}:[0-9a-fA-F]{8}:)?([0-9a-fA-F]{16})?"', ts3.ET.tostring(p, 'unicode'))[:8]]
                if any(v): L.setdefault(tuple(v), ts3.prop(o, 'ControlID').get('value'))
    ab = lambda i: Image.open(io.BytesIO(png[i])).convert('RGBA') if i in png else ts3.textura('%016x' % i)
    li = [(id, [ab(i) if i else None for i in v]) for v, id in L.items()]; w = max([90] + [t.width for _, l in li for t in l if t]) + 10; S = Image.new('RGBA', (90 + 8 * w, 26 + sum(max(t.height for t in l if t) + 10 for _, l in li)), (78, 112, 184, 255)); d = ImageDraw.Draw(S)
    for i, n in enumerate(('normal', 'desligado', 'mouse', 'apertado', 'marcado', 'm. desligado', 'm. mouse', 'm. apertado')): d.text((90 + i * w, 6), n, fill='white')
    y = 26
    for id, l in li:
        d.text((4, y + 4), id, fill='white')
        for i, t in enumerate(l):
            if t: S.alpha_composite(t, (90 + i * w, y))
        y += max(t.height for t in l if t) + 10
    return S

PT = {0x062eae0b: 8, 0x062eae02: 9, 0x062eae06: 10, 0x062eae08: 11, 0x062eae00: 12, 0x062eae07: 13, 0x062eae0d: 15, 0x062eae0e: 18}
def _fonte(pt):
    try: return ImageFont.truetype('arialbd.ttf', round(pt * 4 / 3))     # aproximada: o jogo usa a HelveticaRounded dele
    except OSError: return ImageFont.load_default()

def quebra(s, f, w):
    """O texto em linhas, como cabe na largura."""
    li = ['']
    for p in s.split(): li = li[:-1] + [(li[-1] + ' ' + p).strip()] if f.getlength((li[-1] + ' ' + p).strip()) <= w or not li[-1] else li + [p]
    return li

def previa(rec, foto=None):
    im = Image.open(foto).convert('RGBA') if foto else None; png = {k[2]: b for k, b in rec.items() if k[0] == ts3.PNG}
    js = [(o, n, x, y, w, h) for k, b in rec.items() if k[0] == ts3.LAYO for o, n, x, y, w, h in ts3.janelas(b.decode('utf-8-sig'), im.size if im else (1024, 768))]
    if im is None: im = Image.new('RGBA', (int(max(j[2] + j[4] for j in js)) + 20, int(max(j[3] + j[5] for j in js)) + 20), (96, 84, 70, 255))
    d = ImageDraw.Draw(im); oculto = None
    for o, n, x, y, w, h in js:
        if oculto is not None and n > oculto: continue
        oculto = None
        if not int(ts3.prop(o, 'WindowFlags').get('value'), 16) & 1: oculto = n; continue
        pega = lambda q: Image.open(io.BytesIO(png[int(q, 16)])).convert('RGBA') if int(q, 16) in png else ts3.textura(q)
        import controles; t = controles.desenho(o, w, h, pega)
        if t: im.alpha_composite(t, (max(0, round(x)), max(0, round(y))))
        if o.get('cls') in ('TextEdit', 'ComboBox', 'Sims3ComboBox') and ts3.prop(o, 'Comment') is not None: d.text((x + 9, y + h / 2), ts3.prop(o, 'Comment').get('value'), font=_fonte(10), fill='#' + (ts3.prop(o, 'Text Colors') if o.get('cls') == 'TextEdit' else ts3.prop(o, 'Colors'))[0].text[-6:], anchor='lm')
        for q in ts3.imagens(o)[:1]:
            i = int(q, 16); t = Image.open(io.BytesIO(png[i])).convert('RGBA') if i in png else ts3.textura(q)
            if t.size != (round(w), round(h)): t = t.resize((max(1, round(w)), max(1, round(h))), Image.BILINEAR)
            im.alpha_composite(t, (max(0, round(x)), max(0, round(y))))
        for q in [m for m in o.iter('object') if m.get('cls') == 'IconDrawable'][:1] if o.get('cls') != 'Window' else []:
            k = ts3.prop(q, 'Image'); i = int(k.get('key').split(':')[-1] or '0', 16) if k is not None else 0
            if i in png: t = Image.open(io.BytesIO(png[i])).convert('RGBA'); im.alpha_composite(t, (round(x + (w - t.width) / 2), round(y + (h - t.height) / 2)))
        c = ts3.prop(o, 'Caption')
        if o.get('cls') == 'Text' and c is not None and c.get('value'):
            pt = PT.get(int(ts3.prop(o, 'TextFont').get('value'), 0), 12)
            al_ = ts3.prop(o, 'HorizontalAlign').get('value'); fx, an = {'4': (.5, 'mm'), '2': (1, 'rm')}.get(al_, (0, 'lm')); cor = ts3.prop(o, 'TextColor').get('value')
            f = _fonte(pt); li = quebra(c.get('value'), f, w)
            li = li[:max(1, int(h // (pt * 1.6)))]; al = pt * 1.6
            for n_, t in enumerate(li): d.text((x + w * fx, y + h / 2 + (n_ - (len(li) - 1) / 2) * al), t, font=f, fill='#' + cor[-6:], anchor=an)
    return im

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('pacote', nargs='?'); a.add_argument('--foto'); a.add_argument('--lupa'); a.add_argument('--lado', nargs=2); a.add_argument('--estados', action='store_true'); a.add_argument('--referencia', nargs='*', default=[]); a.add_argument('--cenas'); a.add_argument('--script'); a.add_argument('--saida'); a = a.parse_args(); a.saida = a.saida or ('lado' if a.lado else 'estados' if a.estados else 'cenas' if a.cenas else 'lupa' if a.lupa else 'previa') + '.png'
    if a.lado:
        m, o = Image.open(a.lado[0]).convert('RGBA'), ts3.textura(a.lado[1]); S = Image.new('RGBA', ((m.width + o.width) * 4 + 60, max(m.height, o.height) * 4 + 40), (112, 100, 84, 255))
        for t, x in ((m, 20), (o, m.width * 4 + 40)): S.alpha_composite(t.resize((t.width * 4, t.height * 4), Image.NEAREST), (x, 20))
        S.convert('RGB').save(a.saida); print('à esquerda a sua, à direita a do jogo:', a.saida); sys.exit()
    if not a.pacote: sys.exit(__doc__)
    REFERENCIA[:] = a.referencia
    rec = abrir(a.pacote); e = erros(rec); v = avisos(rec); v += script(rec, a.script); im = estados(rec) if a.estados else cenas(rec, a.cenas, a.foto) if a.cenas else previa(rec, a.foto)
    if a.lupa: x, y, w, h = map(int, a.lupa.split(',')); im = im.crop((x, y, x + w, y + h)).resize((w * 4, h * 4), Image.NEAREST)
    im.convert('RGB').save(a.saida); print('prévia em', a.saida); print('\n'.join(['ERRO ' + x for x in e] + ['AVISO ' + x for x in v]) or 'aprovado: nenhum erro, nenhum aviso (desenho e pacote; o comportamento só o jogo confirma)'); sys.exit(2 if e else 1 if v else 0)
