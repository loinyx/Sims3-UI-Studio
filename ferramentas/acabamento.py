"""Portão de acabamento: sombra, forma, espaçamento e cor, medidos na imagem pronta. O validar.py chama este arquivo.

  python acabamento.py MOD.package          só este portão
  python acabamento.py --original TELA...   as mesmas medidas numa tela do jogo, para comparar
"""
import io, re, struct, sys
import numpy as np
from PIL import Image
import ts3, conferir

def pngs(rec): return {k[2]: Image.open(io.BytesIO(b)).convert('RGBA') for k, b in rec.items() if k[0] == ts3.PNG}

def nomes(rec):
    """Nome de cada imagem, pela lista de nomes do pacote."""
    b = next((b for k, b in rec.items() if k[0] == ts3.NMAP), None); r = {}; o = 8
    for _ in range(struct.unpack_from('<I', b, 4)[0] if b else 0): i, l = struct.unpack_from('<QI', b, o); r[i] = b[o + 12:o + 12 + l].decode('utf-8', 'replace'); o += 12 + l
    return r

def silhueta_igual(a, b):
    """0 a 1: quanto dois desenhos têm o mesmo contorno, sem olhar cor nem conteúdo. a, b = imagens com fundo liso."""
    def m(i):
        v = np.asarray(i.convert('RGB')).astype(int); q = np.abs(v - v[-1, -1]).max(-1) > 24; y, x = np.where(q)
        if not len(x): return np.zeros((96, 96), bool), 1.
        q = q[y.min():y.max() + 1, x.min():x.max() + 1]; return np.asarray(Image.fromarray((q * 255).astype(np.uint8)).resize((96, 96), Image.BOX)) > 127, q.shape[1] / q.shape[0]
    (p, u), (q, v) = m(a), m(b); return float((p & q).sum() / max(1, (p | q).sum()) * min(u, v) / max(u, v))

def contornos(I, md=''):
    """Pares de alternativas que de longe são a mesma tela. I = {letra: imagem}; md = PROJETO.md, para saber quais são cena de tela cheia."""
    k = sorted(I); r = []; cena = {l: bool(re.search(rf'^[-*\s]*{l}\s*:.*forma\s+`?cena', md, re.M | re.I)) for l in k}
    for i, a in enumerate(k):
        for b in k[i + 1:]:
            if cena[a] == cena[b] and (q := silhueta_igual(I[a], I[b])) > .9: r.append(f'{a} e {b} têm o mesmo contorno ({q:.0%} igual): de longe é a mesma tela. Mude a estrutura de uma delas, não a cor')
    return r

def sombra(nome, im):
    """Sombra ou brilho que morre na borda da imagem vira um corte reto; sombra para cima ou para a esquerda contradiz a luz do jogo."""
    r = []; a = np.asarray(im).astype(float); A = a[..., 3]; h, w = A.shape
    if h < 12 or w < 12: return r
    for lado, b, v, d in (('cima', A[0], A[1], A[min(4, h - 1)]), ('baixo', A[-1], A[-2], A[-5]), ('esquerda', A[:, 0], A[:, 1], A[:, min(4, w - 1)]), ('direita', A[:, -1], A[:, -2], A[:, -5])):
        q = (b > 24) & (b < 200) & (d < 225) & (v - b < 80)      # d opaco, ou salto grande no segundo ponto: é a borda da peça, não sombra
        if q.sum() > max(5, .12 * len(b)): r.append(f'{nome}: sombra ou brilho cortado reto em {lado} (transparência de {b[q].max():.0f} na borda, precisa chegar a 0): aumente a imagem ou encurte a sombra')
    L = a[..., :3].max(-1); s = (A > 8) & (A < 190) & (L < 70); c = A > 230
    if max(h, w) > 64 and s.sum() > .06 * A.size and c.sum() > .45 * A.size:
        ys, xs = np.nonzero(s); yc, xc = np.nonzero(c); p = A[s]; dy = (ys * p).sum() / p.sum() - yc.mean(); dx = (xs * p).sum() / p.sum() - xc.mean()
        if dy < -3 or dx < -4: r.append(f'{nome}: sombra para o lado errado ({dx:+.0f}, {dy:+.0f}); no jogo ela cai para baixo e para a direita')
    return r

def serrilha(nome, im):
    """Contorno curvo sem pixel de transição parece recortado com tesoura."""
    A = np.asarray(im)[..., 3].astype(int); c = A > 127
    if c.all() or not c.any(): return []
    dv, dh = c[1:] != c[:-1], c[:, 1:] != c[:, :-1]; deg = int((dv[:, 1:] & dh[1:]).sum() + (dv[:, :-1] & dh[1:]).sum()); meio = int(((A > 25) & (A < 230)).sum())
    return [f'{nome}: contorno serrilhado; desenhe em 4x e reduza'] if deg > 12 and meio < deg * .8 else []

def tinta(im, fundo, x, y, w, h):
    """Caixa do que foi realmente desenhado dentro da área."""
    a, b = [np.asarray(i.convert('RGB').crop((round(x), round(y), round(x + w), round(y + h)))).astype(int) for i in (im, fundo)]; ys, xs = np.nonzero(np.abs(a - b).max(-1) > 40)
    return (x + xs.min(), y + ys.min(), x + xs.max() + 1, y + ys.max() + 1) if len(xs) else None

def _forca(im):
    a = np.asarray(im.convert('L')).astype(int); g = np.zeros(a.shape, int); g[1:] = np.abs(a[1:] - a[:-1]); g[:, 1:] = np.maximum(g[:, 1:], np.abs(a[:, 1:] - a[:, :-1])); return g

def respiro(fundo, caixas, k=1, minimo=6):
    """Texto precisa de ar: nenhuma borda, moldura ou outro texto a menos de 'minimo' dele. fundo = tela SEM os textos.
    caixas = [(x0, y0, x1, y1, texto)] já no tamanho da imagem; k = pontos da imagem por unidade."""
    g = _forca(fundo); r = []; m = round(minimo * k)
    for x0, y0, x1, y1, s in caixas:
        x0, y0, x1, y1 = map(round, (x0, y0, x1, y1)); minimo = 2 if re.fullmatch(r'\+?\d{1,2}', s) else 6      # número dentro de selo redondo
        for lado, q in (('cima', g[max(0, y0 - m):y0, x0:x1].max(1)[::-1]), ('baixo', g[y1:y1 + m, x0:x1].max(1)), ('esquerda', g[y0:y1, max(0, x0 - m):x0].max(0)[::-1]), ('direita', g[y0:y1, x1:x1 + m].max(0))) if x1 > x0 and y1 > y0 else ():
            n = np.flatnonzero(q > 34)
            if len(n) and (n[0] + 1) / k < (minimo if lado in ('esquerda', 'direita') else min(minimo, 4)): r.append(f'"{s}": borda a {n[0] / k:.0f} em {lado}; o mínimo é {minimo if lado in ("esquerda", "direita") else min(minimo, 4)}')
    for i, a in enumerate(caixas):
        for b in caixas[i + 1:]:
            if min(a[3], b[3]) - max(a[1], b[1]) > 3 * k and (d := max(a[0], b[0]) - min(a[2], b[2])) < 6 * k: r.append(f'"{a[4]}" e "{b[4]}" se encostam ({d / k:.0f}; o mínimo é 6), em {a[0] / k:.0f},{a[1] / k:.0f} e {b[0] / k:.0f},{b[1] / k:.0f}')
    return r

def _visto(rec, o, x, y, w, h):
    """O retângulo que se enxerga do botão: a janela pode ter folga transparente para a sombra e o berço."""
    i = [(q.get('key') or '').split(':')[-1] for q in o.iter('value') if q.get('type') == 'image' and q.get('key')]; p = pngs(rec).get(int(i[0], 16)) if i and i[0] else None
    b = p.getchannel('A').point(lambda v: 255 * (v > 150)).getbbox() if p else None
    return (x + b[0], y + b[1], b[2] - b[0], b[3] - b[1]) if b else (x, y, w, h)

def abas_soltas(im, botoes, k=1):
    """Fila de abas em cima de um conteúdo: exatamente uma precisa continuar nele, sem linha no meio. botoes = [(x, y, w, h)]."""
    a = np.asarray(im.convert('L')).astype(int); r = []; F = {}
    for x, y, w, h in botoes: F.setdefault((round(y), round(h)), []).append((x, w))
    for (y, h), v in F.items():
        v.sort()
        if len(v) < 2 or not 28 <= h <= 60 or min(q[1] for q in v) < 56 or max(q[1] for q in v) > 1.6 * min(q[1] for q in v) or any(v[i + 1][0] - v[i][0] - v[i][1] > 12 for i in range(len(v) - 1)): continue
        y0, y1 = round((y + h - 5) * k), round((y + h + 12) * k); D = []
        for x, w in v: q = np.median(a[y0:y1, round((x + w * .12) * k):round((x + w * .2) * k)], 1); D.append(np.abs(q[2:] - q[:-2]).max() if len(q) > 3 else 0)
        if max(D) > 24 and sum(d <= 12 for d in D) != 1: r.append(f'abas em y={y}: {sum(d <= 12 for d in D)} ligada(s) ao conteúdo; precisa ser exatamente 1, a ativa (use Tela.abas)')
    return r

def espaco(rec):
    from validar import visiveis
    r = []; J = [(o, n, x, y, w, h, ts3.prop(o, 'ControlID').get('value')) for o, n, x, y, w, h in visiveis(rec)]; B = [j for j in J if 'Button' in (j[0].get('cls') or '')]
    g = {}
    for o, n, x, y, w, h, id in B: g.setdefault((n, round(w), round(h)), []).append((x, y, id))
    for (n, w, h), v in g.items():      # iguais em fila: todos os vãos iguais
        for e, nome in ((0, 'fila'), (1, 'coluna')):
            L = {}
            for p in v: L.setdefault(round(p[1 - e]), []).append(p[e])
            for pos, c in L.items():
                c = sorted(c); d = [round(b - a, 1) for a, b in zip(c, c[1:])]
                if len(d) > 1 and max(d) - min(d) > 1 and max(d) < 2.2 * min(d): r.append(f'botões de {w}x{h} na {nome} {pos}: vãos diferentes {sorted(set(d))}')
    T = [j for j in J if j[0].get('cls') == 'Text' and ts3.prop(j[0], 'Caption') is not None and ts3.prop(j[0], 'Caption').get('value')]
    if T:
        im = conferir.previa(rec); sem = conferir.previa({k: (re.sub(rb'(name="Caption"[^>]*value=")[^"]*"', rb'\1"', b) if k[0] == ts3.LAYO else b) for k, b in rec.items()}); K = []
        for o, n, x, y, w, h, id in T:
            s = ts3.prop(o, 'Caption').get('value'); pt = conferir.PT.get(int(ts3.prop(o, 'TextFont').get('value'), 0), 12); l = conferir._fonte(pt).getlength(s) + 8; a = ts3.prop(o, 'HorizontalAlign').get('value')
            X, W = (x - 2, w + 4) if l > w or a not in ('1', '2', '4') else ({'1': x - 2, '2': x + w - l + 2, '4': x + (w - l) / 2}[a], l)      # só a própria linha: a caixa folgada pode cobrir a letra do vizinho
            H = min(h + 4, len(conferir.quebra(s, conferir._fonte(pt), w)) * pt * 1.6 + 6); q = tinta(im, sem, X, y + h / 2 - H / 2, W, H); s = s[:18]      # nem a linha de cima ou de baixo
            if not q: continue
            K.append((q, s, h, ts3.prop(o, 'TextFont').get('value')))
            for bo, _, bx, by, bw, bh, bid in B:      # texto dentro de botão: respiro e centro
                if bx <= q[0] and by <= q[1] and bx + bw >= q[2] and by + bh >= q[3] and bh < 70 and bw < 400:
                    f = min(q[0] - bx, bx + bw - q[2])
                    if f < 5: r.append(f'"{s}" a {f:.0f} da borda do botão {bid}; o mínimo é 5')
        r += respiro(sem, [(*q, s) for q, s, *_ in K]) + abas_soltas(im, [_visto(rec, o, x, y, w, h) for o, _, x, y, w, h, _ in B])
        for a, sa, ha, fa in K:      # mesma linha visual: mesmo centro
            for b, sb, hb, fb in K:
                if a is not b and a[0] < b[0] and b[0] - a[2] < 140 and fa == fb:
                    d = abs((a[1] + a[3]) / 2 - (b[1] + b[3]) / 2)
                    if 2.5 < d < 6 and not re.search('[gjpqyçQ,;]', sa + sb): r.append(f'"{sa}" e "{sb}" quase na mesma linha: {d:.0f} de diferença, em {a[0]:.0f},{a[1]:.0f} e {b[0]:.0f},{b[1]:.0f}')
    return r

def cor(im, margem=(96, 84, 70)):
    """Peso da tela inteira. As faixas vêm de telas originais: ver --original."""
    a = np.asarray(im.convert('RGB').resize((im.width // 3, im.height // 3), Image.BOX)).astype(float); m = np.abs(a - margem).max(-1) > 14
    if m.sum() < 200: return {}
    c = a[m] / 255; M, n = c.max(1), c.min(1); L = conferir._luz(c * 255) ** (1 / 2.2); S = np.where(M > 0, (M - n) / np.maximum(M, 1e-6), 0); d = np.maximum(M - n, 1e-6); H = np.select([M == c[:, 0], M == c[:, 1]], [((c[:, 1] - c[:, 2]) / d) % 6, (c[:, 2] - c[:, 0]) / d + 2], (c[:, 0] - c[:, 1]) / d + 4) * 60
    marrom = (H > 12) & (H < 48) & (S > .35) & (L < .62); viva = (S > .62) & (M > .5)
    return {'luz': float(L.mean()), 'escuro': float((L < .33).mean()), 'marrom': float(marrom.mean()), 'viva': float(viva.mean()), 'contraste': float(np.percentile(L, 95) - np.percentile(L, 5))}

def peso(im):
    m = cor(im); r = []
    if not m: return r
    if m['luz'] < .47: r.append(f'tela pesada: luz média {m["luz"]:.2f}; as telas do jogo ficam entre 0,55 e 0,85. Clareie o material de fundo, não o conteúdo')
    if m['escuro'] > .30: r.append(f'{m["escuro"]:.0%} da tela é escura; no jogo a parte escura é só moldura e filete')
    if m['marrom'] > .32: r.append(f'{m["marrom"]:.0%} de marrom médio: madeira demais achata tudo. Madeira é apoio, até 32%')
    if m['viva'] > .45: r.append(f'{m["viva"]:.0%} de cor viva: nada se destaca. Deixe a cor viva para o conteúdo')
    if m['contraste'] < .3: r.append(f'tela lavada: contraste {m["contraste"]:.2f} entre claros e escuros')
    return r

def acabamento(rec, cena=None):
    r = []
    N = nomes(rec)
    for i, im in pngs(rec).items(): n = f'imagem {N.get(i, format(i, "016x"))}'; r += [] if n.endswith('_d') and n[7:-2] in N.values() else  sombra(n, im) + serrilha(n, im)
    q = cena or rec; return r + [a for a in conferir.avisos(q) if 'cortado' in a] + espaco(q) + peso(conferir.previa(q))

def teste():
    from PIL import ImageDraw, ImageFilter
    c = Image.new('RGBA', (40, 40)); ImageDraw.Draw(c).ellipse([6, 6, 38, 38], fill=(0, 0, 0, 150)); c = c.filter(ImageFilter.GaussianBlur(3)); assert sombra('x', c), 'sombra cortada'
    b = Image.new('RGBA', (60, 60)); b.paste(c, (6, 6)); assert not sombra('x', b), 'sombra inteira'
    s = Image.new('RGBA', (60, 60)); ImageDraw.Draw(s).ellipse([5, 5, 55, 55], fill=(90, 120, 200, 255)); assert serrilha('x', s) and not serrilha('x', s.resize((240, 240), 0).resize((60, 60), Image.BOX).filter(ImageFilter.GaussianBlur(.6)))
    assert peso(Image.new('RGB', (300, 300), (110, 70, 40)))
    from layout import fundo, texto, R, FONTE, layout, VISIVEL
    t = lambda i, x, w, l: texto(i, R(x, 40, w, 18), FONTE[9], 4, '0xff0b246e', l); P = lambda d: {(ts3.LAYO, 0, 1): layout(fundo(1, R(0, 0, 400, 100), None, [t(2, 20, 112, 'Peixe-anjo'), t(3, 20 + d, 112, 'Anchova')], VISIVEL)).encode()}
    assert not [x for x in espaco(P(88)) if 'encostam' in x], 'caixa folgada sobre o vizinho não é defeito'; assert [x for x in espaco(P(60)) if 'encostam' in x], 'letra perto da letra é defeito'
    I = {l: Image.new('RGB', (400, 300), (96, 84, 70)) for l in 'ABC'}; [ImageDraw.Draw(I[l]).rectangle((10, 10, x, y), fill=(120, 160, 230)) for l, x, y in (('A', 300, 200), ('B', 305, 205), ('C', 380, 90))]; r = contornos(I); assert len(r) == 1 and r[0].startswith('A e B') and not contornos(I, 'A: livre; tela CAF; forma cena; aposta'), r
    print('acabamento em ordem')

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); a = sys.argv[1:]
    if a[:1] == ['--teste']: teste()
    elif a[:1] == ['--original']:
        for n in a[1:]: print(n, {k: round(v, 2) for k, v in cor(ts3.tela(n), (92, 96, 88)).items()})
    elif a: print('\n'.join(acabamento(conferir.abrir(a[0]))) or 'acabamento aprovado')
    else: sys.exit(__doc__)
