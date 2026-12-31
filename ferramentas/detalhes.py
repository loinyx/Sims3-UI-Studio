"""Portão de detalhes: mede encaixe, ícone torto, foto apagada e peça de outro mundo, e recorta tudo ampliado para olhar.

  python detalhes.py PASTA [PASTA...]      TODAS as medidas (encaixe, acabamento, avisos, folga de texto), as folhas lupa_N.png e detalhes.json para preencher
Depois da primeira revisão, as folhas trazem só a tela inteira e os recortes que MUDARAM; o que ficou igual, ponto por ponto, guarda o comentário.
A pasta é a de uma alternativa (desenho.package, desenho.png e montagem.json, gravados pelo montador ou pela fábrica).
"""
import hashlib, io, json, os, re, sys
import numpy as np
from PIL import Image, ImageDraw
import ts3, conferir

def _luz(a): return a[..., :3].astype(float) @ [.299, .587, .114]
def _tela(rec):
    js = [j for k, b in rec.items() if k[0] == ts3.LAYO for j in ts3.janelas(b.decode('utf-8-sig'))]; png = {k[2]: b for k, b in rec.items() if k[0] == ts3.PNG}
    return js, lambda q: Image.open(io.BytesIO(png[int(q, 16)])).convert('RGBA') if int(q, 16) in png else ts3.textura(q)
def _fundo(rec):
    """Só o que está atrás dos botões e textos."""
    js, pega = _tela(rec); q = next((ts3.imagens(j[0])[0], j) for j in js if ts3.imagens(j[0]) and j[0].get('cls') == 'Window'); return pega(q[0]), q[1]

def encaixe(fundo, icone, x, y):
    """0 a 1: quanto do contorno do botão pousa numa superfície só. Filete da moldura passando por baixo derruba a nota."""
    a = np.asarray(icone.getchannel('A')) > 150; H, W = a.shape; p = 7; A = np.pad(a, p); d = A.copy(); D = []
    for k in range(6):
        d = d | np.roll(d, 1, 0) | np.roll(d, -1, 0) | np.roll(d, 1, 1) | np.roll(d, -1, 1); D.append(d)
    g = Image.new('RGBA', (W + 2 * p, H + 2 * p), (96, 84, 70, 255)); g.alpha_composite(fundo.crop((round(x) - p, round(y) - p, round(x) + W + p, round(y) + H + p))); L = _luz(np.asarray(g))
    n = 24; yy, xx = np.nonzero(D[4] & ~D[1]); t = ((np.arctan2(yy - H / 2 - p, xx - W / 2 - p) / (2 * np.pi) % 1) * n).astype(int); m = np.array([np.median(L[yy[t == i], xx[t == i]]) if (t == i).any() else np.nan for i in range(n)]); m = m[~np.isnan(m)]
    return float((np.abs(m - np.median(m)) < 26).mean()) if len(m) else 1.

def _dist(a, b):
    """Distância de cor como o olho vê (luz pesa mais que tom)."""
    a, b = np.asarray(a, float), np.asarray(b, float); L = lambda v: v @ [.299, .587, .114]; c = lambda v: v - L(v); return float((L(a) - L(b)) ** 2 * 2 + ((c(a) - c(b)) ** 2).sum() / 2) ** .5
def _contornado(im, b):
    """O botão tem um fio bem mais escuro que a superfície em volta da face, como os do jogo?"""
    a = np.asarray(im).astype(float); h, w = a.shape[:2]; c = [t[t[:, 3] > 200][:, :3] @ [.299, .587, .114] for t in (a[h // 2, :w // 4], a[h // 2, -(w // 4):][::-1], a[:h // 2, w // 2])]; l = np.asarray(b) @ [.299, .587, .114]
    return all(len(v) and v.min() < l - 45 for v in c)
def _face(im): a = np.asarray(im).astype(float); m = a[..., 3] > 235; return (np.median(a[m][:, :3], 0), m) if m.sum() > 60 else (None, m)
def _tom(c):
    import colorsys; h, l, s = colorsys.rgb_to_hls(*(np.asarray(c) / 255)); return h, (max(c) - min(c)) / 255
def em_volta(fundo, x, y, w, h, k=9):
    """Cor da superfície em que o botão está, medida fora do berço."""
    X, Y = round(x), round(y); a = np.asarray(fundo.crop((X - k - 5, Y - k - 5, X + round(w) + k + 5, Y + round(h) + k + 5))).astype(float); m = a[..., 3] > 200; m[5:-5, 5:-5] = False; return np.median(a[m][:, :3], 0) if m.sum() > 40 else None
def estados_ruins(E):
    """E = normal, desligado, mouse, apertado. Diz o que está errado na reação do botão."""
    N, m = _face(E[0]); r = []
    if N is None or any(e.size != E[0].size for e in E): return r
    F = [np.median(np.asarray(e).astype(float)[m][:, :3], 0) for e in E]; L = [float(f @ [.299, .587, .114]) for f in F]; A = [np.asarray(e).astype(float) for e in E]; soma = lambda i: float(np.abs(A[i] - A[0]).max(-1).mean())
    if _dist(F[2], F[0]) < 7 and soma(2) < 9: r.append('mouse em cima quase não se nota')
    if L[2] < L[0] - 6: r.append('mouse em cima escurece; no jogo ele acende')
    if L[0] < 150 and L[2] > L[0] + 62: r.append('mouse em cima lava a cor; o texto claro some')
    if L[3] > L[0] - 5 and soma(3) < 14: r.append('apertado não afunda: tem de ficar mais escuro que o normal')
    h0, s0 = _tom(F[0]); h1, s1 = _tom(F[3]); d = abs(h0 - h1); d = min(d, 1 - d)
    if min(s0, s1) > .16 and d > .13: r.append('apertado muda de cor; é a mesma cor, mais funda')
    if _dist(F[1], F[0]) < 12 and np.asarray(E[1])[..., 3][m].mean() > 225: r.append('desligado parece ligado: tire a cor e baixe o contraste')
    return r

def beira(fundo, icone, x, y, w, h, k=2):
    """Quanto da volta do botão, a 2 de distância, já caiu para fora da janela. Nas telas do jogo vai de 0 a 6%: há moldura em toda a volta."""
    a = np.asarray(icone.getchannel('A')) > 150; yy, xx = np.nonzero(a); cx, cy, r = x + (xx.min() + xx.max() + 1) / 2, y + (yy.min() + yy.max() + 1) / 2, ((xx.max() - xx.min() + 1) / 2 + k, (yy.max() - yy.min() + 1) / 2 + k); A = np.asarray(fundo.getchannel('A')); t = np.linspace(0, 2 * np.pi, 72, endpoint=False)
    X, Y = np.round(cx + r[0] * np.cos(t)).astype(int), np.round(cy + r[1] * np.sin(t)).astype(int); d = (X >= 0) & (Y >= 0) & (X < A.shape[1]) & (Y < A.shape[0]); return 1 - float((A[Y[d], X[d]] > 200).sum()) / 72

def quadro_torto(fundo, area, dentro=None):
    """Margens do desenho dentro do quadro de retrato: (esquerda, cima, direita, baixo)."""
    x, y, w, h = area
    if dentro: a, b, c, d = dentro; return a - x, b - y, x + w - a - c, y + h - b - d
    v = np.asarray(fundo.crop((x, y, x + w, y + h)).convert('RGB')).astype(int); q = np.abs(v - np.median(v.reshape(-1, 3), 0)).max(-1) > 70; q[:3] = q[-3:] = False; q[:, :3] = q[:, -3:] = False; yy, xx = np.nonzero(q)
    return (int(xx.min()), int(yy.min()), int(w - 1 - xx.max()), int(h - 1 - yy.max())) if len(xx) else None

def estrangeira(im):
    """Peça azul do jogo pendurada numa cena de outro material. Devolve a área dela, ou None."""
    v = np.asarray(im.convert('RGB')).astype(int); fora = np.abs(v - v[-1, -1]).max(-1) < 14; r, g, b = v[..., 0], v[..., 1], v[..., 2]; azul = (b > r + 30) & (b > 70) & ~fora; tot = max(1, (~fora).sum())
    if azul.sum() / tot > .45 or azul.sum() / tot < .035: return None
    k = 6; H, W = azul.shape[0] // k, azul.shape[1] // k; q = azul[:H * k, :W * k].reshape(H, k, W, k).mean((1, 3)) > .5; vis = np.zeros_like(q); m = (0,)
    for y, x in zip(*np.nonzero(q)):
        if vis[y, x]: continue
        P, C = [(y, x)], []; vis[y, x] = True
        while P:
            a, c = P.pop(); C.append((a, c))
            for i, j in ((a + 1, c), (a - 1, c), (a, c + 1), (a, c - 1)):
                if 0 <= i < H and 0 <= j < W and q[i, j] and not vis[i, j]: vis[i, j] = True; P.append((i, j))
        m = max(m, (len(C), min(c for _, c in C) * k, min(a for a, _ in C) * k, max(c for _, c in C) * k + k, max(a for a, _ in C) * k + k))
    return m[1:] if m[0] * k * k > .035 * tot and m[3] - m[1] > 120 and (m[3] - m[1]) * (m[4] - m[2]) < .45 * tot else None

def alvos(rec, montagem):
    """Tudo o que merece lupa: [(tipo, área)]."""
    js, pega = _tela(rec); r = []; vistos = set()
    for o, n, x, y, w, h in js:
        if o.get('cls') not in ('Window', 'Text') and ts3.imagens(o) and w < 420:
            i = pega(ts3.imagens(o)[0]); 
            if np.asarray(i.getchannel('A')).max() < 40: continue
            r.append(('botão', (x, y, w, h)))
    r += [(d['tipo'], tuple(d['area'])) for d in montagem]; s = []
    for t, a in r:
        k = tuple(round(v / 6) for v in a)
        if k not in vistos: vistos.add(k); s.append((t, a))
    return s

def medidas(rec, montagem, im):
    r = []; js, pega = _tela(rec); fundo, _ = _fundo(rec); visto = set(); largos = []; nota = lambda t, a, s: r.append(f'{t} em {round(a[0])},{round(a[1])}: {s}')
    for o, n, x, y, w, h in js:
        if 'Button' in o.get('cls') and w < 420:
            K = [(v.get('key') or '').split(':')[-1] for v in o.iter('value') if v.get('type') == 'image'][:4]
            if len(K) == 4 and all(K):
                E = [pega(k) for k in K]; f, m = _face(E[0])
                for z in [z for z in estados_ruins(E) if K[2] != K[0] or 'mouse' not in z] if K[0] not in visto else (): nota('botão', (x, y), z)
                visto.add(K[0])
                if f is not None and w >= 24:
                    yy, xx = np.nonzero(m); X, Y = x + xx.min(), y + yy.min(); W, H = xx.max() - xx.min() + 1, yy.max() - yy.min() + 1; b = em_volta(fundo, X, Y, W, H)      # a partir do desenho, não da janela, que tem folga
                    q = _dist(f, b) if b is not None else 99
                    if q < 24 and w <= 2.2 * h: c = np.asarray(E[0]).astype(float)[m][:, :3]; q = float(np.percentile([_dist(v, b) for v in c[::max(1, len(c) // 300)]], 85))      # bolinha: quem destaca é o ícone e o brilho
                    azul = b is not None and min(f[2] - f[0], b[2] - b[0]) > 25 and _contornado(E[0], b)      # o par azul do jogo: quem separa é o contorno escuro
                    if q < (12 if azul else 24): nota('botão', (x, y), f'da mesma cor da superfície em que está (diferença {q:.0f}, mínimo 24): some. Use c.botao_de com o Material da cena (Material("jogo") na janela azul)')
                    if w > 2.2 * h: largos.append((x, y, w, h, f, K[0]))
        if o.get('cls') in ('Window', 'Text') or not ts3.imagens(o) or max(w, h) > 80: continue
        i = pega(ts3.imagens(o)[0]); a = np.asarray(i.getchannel('A'))
        if a.max() < 150: continue
        z = beira(fundo, i, x, y, w, h)
        if z > .1: nota('botão', (x, y), f'{z:.0%} da volta cai para fora da janela: está pendurado na beira. No jogo o X e o visto têm moldura em toda a volta; use a posição medida (fabrica.MOLDURAS) ou ponha para dentro')
        q = encaixe(fundo, i, x, y)
        if q < .4: nota('botão', (x, y), f'só {q:.0%} do contorno pousa numa superfície só; o filete da moldura passa por baixo. Faça um berço para ele (Material.encaixe, recorte da moldura original) ou afaste da borda')
    for i, p in enumerate(largos):       # numa cena, a ação principal não pode ter a mesma cara da secundária
        for q in largos[i + 1:]:
            if abs(p[1] - q[1]) <= 6 and _dist(p[4], q[4]) < 14 and not (p[4][2] > p[4][0] + 25) and abs(p[2] - q[2]) > 1: nota('botões', p, f'iguais ao de {q[0]:.0f},{q[1]:.0f}: a ação principal precisa de outro tom (principal=True)')
    F = []
    for d in montagem:
        a = d['area']
        if d['tipo'] == 'quadro':
            m = quadro_torto(fundo, a, d.get('dentro'))
            if m and (abs(m[0] - m[2]) > 5 or abs(m[1] - m[3]) > 6): nota('ícone no quadro', a, f'torto: margens {m} (esquerda, cima, direita, baixo). Use c.quadro()')
            if m and min(m) < 5: nota('ícone no quadro', a, f'encosta na borda: margens {m}; o mínimo é 5')
        if d['tipo'] == 'foto':
            x, y, w, h = map(round, a); c = np.asarray(im.crop((x, y, x + w, y + h)).convert('RGB')).astype(int); b = np.median(np.concatenate([c[0], c[-1], c[:, 0], c[:, -1]]), 0); q = np.abs(c - b).max(-1) > 34
            if q.sum() < 30: nota('foto', a, 'quase não se vê contra o fundo'); continue
            yy, xx = np.nonzero(q); cw, ch = np.percentile(xx, 98) - np.percentile(xx, 2), np.percentile(yy, 98) - np.percentile(yy, 2); v = c[q]; F.append((q.sum() ** .5, a)); L = _luz(v)
            if max(cw, ch) < 26: nota('foto', a, f'o objeto tem {cw:.0f}x{ch:.0f}; abaixo de 26 vira borrão')
            if np.percentile(L, 80) < 62: nota('foto', a, 'escura demais: os detalhes somem. Outra pose, mais luz (objetos.foto(..., luz=1.4)) ou outro objeto')
            if v.std(0).mean() < 9 and q.sum() > 400: nota('foto', a, 'mancha de uma cor só: ninguém reconhece. Mostre o objeto, ou uma plaquinha vazia com o nome')
    if len(F) > 2:
        t = np.median([f for f, _ in F])
        for f, a in F:
            g = [q for q, b in F if abs(b[2] - a[2]) <= 8 and abs(b[3] - a[3]) <= 8]
            if len(g) > 2 and f < .62 * np.median(g): nota('foto', a, f'pequena ao lado das vizinhas ({f / np.median(g):.0%} do tamanho): mude a pose do modelo (objeto:NOME@giro/inclinação, por exemplo @-28/60), que quase sempre resolve; fora da fábrica, use c.objeto. Se ela já é grande, é falta de contraste: troque o objeto ou o fundo')
    r += [x for x in conferir.avisos(rec) if 'texto cortado' in x]
    e = estrangeira(im); e and r.append(f'peça azul do jogo em {e} pendurada numa cena de outro material: refaça com contexto.Material no material da cena, ou ponha a cena inteira dentro da janela do jogo')
    return r

def estados(rec):
    """Cada botão diferente nos quatro estados, sobre a superfície em que ele está."""
    js, pega = _tela(rec); fundo, _ = _fundo(rec); L = []; v = set()
    for o, n, x, y, w, h in js:
        K = [(q.get('key') or '').split(':')[-1] for q in o.iter('value') if q.get('type') == 'image'][:4] if 'Button' in o.get('cls') else []
        if len(K) < 4 or not all(K) or w > 420: continue
        E = [pega(k) for k in K]; c = (_face(E[0])[0], round(w), round(h))
        if c[0] is None or (k := (tuple(c[0].astype(int) // 8), c[1] // 12, c[2])) in v: continue
        v.add(k); g = Image.new('RGBA', (c[1] + 24, c[2] + 24), (96, 84, 70, 255)); g.alpha_composite(fundo.crop((round(x) - 12, round(y) - 12, round(x) + c[1] + 12, round(y) + c[2] + 12))); l = Image.new('RGBA', (g.width * 4 + 18, g.height), (34, 38, 54, 255))
        for i, e in enumerate((E[0], E[2], E[3], E[1])): q = g.copy(); q.alpha_composite(e if e.size == (c[1], c[2]) else e.resize((c[1], c[2])), (12, 12)); l.paste(q, (i * (g.width + 6), 0))
        L.append(l)
    if not L: return Image.new('RGB', (300, 30), (34, 38, 54))
    S = Image.new('RGB', (max(l.width for l in L), sum(l.height + 6 for l in L)), (34, 38, 54)); y = 0
    for l in L: S.paste(l.convert('RGB'), (0, y)); y += l.height + 6
    return S

def lupa(im, A, z=3, larg=1500, est=None, so=None):
    """Recortes ampliados e numerados, com folga em volta para ver o encaixe. O número 1 é a tela inteira."""
    F = [('tela inteira', im, 1)]
    for t, (x, y, w, h) in A: F.append((t, im.crop((max(0, round(x) - 14), max(0, round(y) - 14), min(im.width, round(x + w) + 14), min(im.height, round(y + h) + 14))), z if max(w, h) < 90 else 2))
    W, H = im.size
    for n, c in (('canto de cima à esquerda', (0, 0)), ('canto de cima à direita', (W - 130, 0)), ('canto de baixo à esquerda', (0, H - 130)), ('canto de baixo à direita', (W - 130, H - 130))): F.append((n, im.crop((*c, c[0] + 130, c[1] + 130)), z))
    if est: F.append(('estados de cada botão: normal, mouse em cima, apertado, desligado', est, max(1, min(2, 1400 // est.width, 1400 // est.height))))
    S = []; g = None; x = y = 8; alto = 0; H = [hashlib.sha1(repr((n, c.size)).encode() + c.convert('RGB').tobytes()).hexdigest()[:12] for n, c, _ in F]
    for i, (n, c, k) in enumerate(F, 1):
        if so is not None and not so(i, H[i - 1]): continue
        c = c.resize((c.width * k, c.height * k), Image.LANCZOS)
        if c.width > larg - 16: c = c.resize((larg - 16, round(c.height * (larg - 16) / c.width)), Image.LANCZOS)
        if x + c.width > larg - 8: x = 8; y += alto + 26; alto = 0
        if g is None or y + c.height > 1480 and y > 8: g = Image.new('RGB', (larg, 1500), (34, 38, 54)); S.append(g); x = y = 8; alto = 0
        g.paste(c.convert('RGB'), (x, y + 18)); ImageDraw.Draw(g).text((x, y + 1), f'{i}. {n}', fill='white', font=conferir._fonte(9)); x += c.width + 10; alto = max(alto, c.height)
    return S, H

def resume(R, n=3):
    """Defeitos do mesmo tipo têm quase sempre a mesma causa: mostra n de cada e conta o resto."""
    g = {}; r = []
    for x in R: g.setdefault(re.sub(r'"[^"]*"|imagem \S+|0x\w+|[-\d.,]+', '#', x), []).append(x)
    for v in g.values(): r += v[:n] + ([f'... e mais {len(v) - n} como estes: a causa costuma ser uma só'] if len(v) > n else [])
    return r
def irmas(pasta):
    """O contorno contra as outras letras, desde a primeira versão: descobrir depois da revisão custa a letra inteira."""
    import acabamento
    d, l = os.path.split(os.path.abspath(pasta))
    if os.path.basename(d) != 'alternativas': return []
    f = os.path.join(d, '..', 'PROJETO.md'); I = {n: Image.open(os.path.join(d, n, 'desenho.png')).convert('RGB') for n in sorted(os.listdir(d)) if re.fullmatch('[A-H]', n) and os.path.exists(os.path.join(d, n, 'desenho.png'))}
    return [x for x in acabamento.contornos(I, open(f, encoding='utf-8').read() if os.path.exists(f) else '') if re.match(rf'{l} e |\w e {l} ', x)]
def marca(pasta): return hashlib.sha1(np.asarray(Image.open(os.path.join(pasta, 'desenho.png')).convert('RGB')).tobytes()).hexdigest()[:12]
def _le(pasta, n, p): f = os.path.join(pasta, n); return json.load(open(f, encoding='utf-8')) if os.path.exists(f) else p
AREAS = {'ui': 'as peças são do mesmo mundo e os estados aparecem', 'ux': 'dá para entender, agir, voltar atrás e fechar', 'hierarquia': 'o que o olho vê primeiro, segundo e terceiro', 'espacamento': 'margens e vãos iguais entre irmãos, ar em volta do texto',
         'diagramacao': 'colunas, linhas de base e bordas que se alinham, nenhum vazio sem função', 'profundidade': 'o que é rebaixo, o que é plano e o que está na frente, com uma luz só', 'integracao': 'nada parece pousado por cima; cabe junto das telas do jogo que ficam abertas'}
CONSERTO = {'ui': 'trocar a peça pelo componente do material da cena', 'ux': 'palavra mais clara, tirar uma escolha, mostrar o resultado antes de confirmar', 'hierarquia': 'aumentar o 1º, baixar o contraste do 3º; nunca aumentar tudo', 'espacamento': '4 a 8 dentro do grupo, 12 a 20 entre grupos, a mesma margem dos quatro lados',
            'diagramacao': 'puxar tudo para as mesmas 2 ou 3 linhas verticais', 'profundidade': 'botão no berço, foto com a sombra do modelo, item marcado mais alto', 'integracao': 'seguir a curva e a borda do vizinho, repetir o material, a letra e o X dele'}
def hierarquia(rec):
    """Poucos tamanhos de letra, um maior que manda, e bordas que quase se alinham."""
    from validar import visiveis
    T = [(x, y, w, h, conferir.PT.get(int(ts3.prop(o, 'TextFont').get('value'), 0), 12), ts3.prop(o, 'Caption').get('value'), ts3.prop(o, 'HorizontalAlign').get('value')) for o, n, x, y, w, h in visiveis(rec) if o.get('cls') == 'Text' and ts3.prop(o, 'Caption') is not None and ts3.prop(o, 'Caption').get('value')]
    r = []; F = sorted({t[4] for t in T}, reverse=True)
    if len(T) > 5 and F[0] < 1.25 * F[-1]: r.append(f'hierarquia: letras quase do mesmo tamanho ({F[0]} a {F[-1]}); o título precisa mandar')
    if len(F) > 6: r.append(f'hierarquia: {len(F)} tamanhos de letra; use até 6, cada um com uma função')
    for i, a in enumerate(T):
        for b in T[i + 1:]:
            if a[6] == b[6] == '1' and 2 <= abs(a[0] - b[0]) <= 4 and min(abs(a[1] + a[3] - b[1]), abs(b[1] + b[3] - a[1])) < 24: r.append(f'diagramação: "{a[5][:20]}" e "{b[5][:20]}" quase alinhados (diferença de {abs(a[0] - b[0]):.0f}); alinhe ou afaste de propósito')
    return r
def rodada(pasta):
    """Guarda cada versão da imagem em rodadas/N.png, para a rodada de ajustes ter antes e depois."""
    d = os.path.join(pasta, 'rodadas'); os.makedirs(d, exist_ok=True); L = sorted(os.listdir(d), key=lambda f: int(f[:-4])); im = Image.open(os.path.join(pasta, 'desenho.png')).convert('RGB'); [os.remove(os.path.join(d, f)) for f in L[1:-7]]      # a primeira e as últimas bastam
    if not L or np.asarray(Image.open(os.path.join(d, L[-1]))).tobytes() != np.asarray(im).tobytes(): im.save(os.path.join(d, f'{int(L[-1][:-4]) + 1 if L else 1}.png'))
def ajustes(pasta):
    """A primeira versão nunca é a final: cada área é revista e a imagem precisa ter mudado de verdade."""
    d = os.path.join(pasta, 'rodadas'); L = sorted(os.listdir(d), key=lambda f: int(f[:-4])) if os.path.isdir(d) else []; r = []; j = _le(pasta, 'ajustes.json', {}); a, b = (Image.open(os.path.join(d, L[0])), Image.open(os.path.join(pasta, 'desenho.png')).convert('RGB')) if L else (None, None)
    if not L or a.size == b.size and (np.abs(np.asarray(a).astype(int) - np.asarray(b)).max(2) > 12).mean() < .003: r.append('falta a rodada de ajustes: esta ainda é a primeira versão. Rode detalhes.py, reveja as 7 áreas, corrija e rode de novo')
    for k, q in AREAS.items():
        v = j.get(k) if isinstance(j.get(k), dict) else {}
        if len(str(v.get('vi', ''))) < 25 or len(str(v.get('mudei', ''))) < 15: r.append(f'ajustes.json sem "{k}" ({q}): escreva "vi" e "mudei"')
    if not r and len({str(j[k]['vi']) for k in AREAS}) < 7: r.append('ajustes.json com a mesma frase em áreas diferentes: reveja uma por uma')
    return r
def portao(pasta):
    """O que impede de mostrar esta letra: defeito medido, recorte sem comentário, defeito visto e não corrigido, imagem trocada depois da revisão."""
    import glob; rec = conferir.abrir(next(iter(glob.glob(os.path.join(pasta, '*.package'))))); m = _le(pasta, 'montagem.json', None); im = Image.open(os.path.join(pasta, 'desenho.png')).convert('RGB')
    if m is None: return ['falta montagem.json: monte com o montador ou a fábrica, para os ícones e fotos colados no fundo também serem conferidos']
    r = medidas(rec, m, im) + hierarquia(rec) + ajustes(pasta); j = _le(pasta, 'detalhes.json', None); n = 6 + len(alvos(rec, m))
    if j is None: return r + ['falta detalhes.json: rode detalhes.py e olhe os recortes']
    if j.get('imagem') != marca(pasta): return r + ['a imagem mudou depois da revisão: rode detalhes.py e revise de novo']
    V = [str(j.get('recortes', {}).get(str(i), '')).strip() for i in range(1, n + 1)]; vazios = [i + 1 for i, v in enumerate(V) if len(v) < 25]
    if vazios: r.append(f'recortes sem comentário (o que se vê, com 25 letras ou mais): {vazios[:12]}')
    elif len(set(V)) < .8 * len(V): r.append('comentários repetidos: olhe cada recorte e escreva o que há nele')
    if not str(j.get('quem', '')).strip(): r.append('falta "quem" revisou: tem de ser outro agente, ou uma leitura nova depois de fechar o desenho')
    return r + [f'defeito visto e não corrigido: {d}' for d in j.get('defeitos', [])]

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); a = sys.argv[1:]
    if a == ['--teste']:
        o = Image.new('RGBA', (32, 32)); ImageDraw.Draw(o).ellipse((1, 1, 30, 30), fill=(200, 160, 60, 255)); liso = Image.new('RGBA', (120, 120), (60, 90, 160, 255)); cruza = liso.copy(); D = ImageDraw.Draw(cruza); D.rectangle((56, 0, 120, 120), fill=(230, 240, 255, 255))
        assert encaixe(liso, o, 40, 40) > .95 and encaixe(cruza, o, 40, 40) < .6
        S = lambda *c: [Image.new('RGBA', (90, 30), v + (255,)) for v in c]; assert not estados_ruins(S((200, 150, 60), (150, 150, 150), (240, 200, 120), (140, 95, 30)))
        assert len(estados_ruins(S((200, 150, 60), (200, 150, 60), (200, 150, 60), (60, 90, 190)))) == 3 and _dist((124, 67, 32), (138, 74, 32)) < 24 < _dist((124, 67, 32), (240, 220, 180))
        q = Image.new('RGBA', (54, 54), (240, 240, 240, 255)); ImageDraw.Draw(q).rectangle((12, 4, 40, 30), fill=(20, 20, 60, 255)); assert quadro_torto(q, (0, 0, 54, 54)) == (12, 4, 13, 23), quadro_torto(q, (0, 0, 54, 54))
        J = Image.new('RGBA', (120, 120)); ImageDraw.Draw(J).rectangle((0, 20, 90, 119), fill=(60, 90, 160, 255)); assert beira(J, o, 30, 50, 32, 32) == 0 and beira(J, o, 66, 12, 32, 32) > .2
        c = Image.new('RGB', (600, 400), (120, 70, 30)); assert estrangeira(c) is None; ImageDraw.Draw(c).rectangle((150, 330, 450, 390), fill=(30, 70, 150)); c.putpixel((599, 399), (0, 0, 0)); assert estrangeira(c)
        r = resume([f'texto 0x{i:X} "a{i}" cortado' for i in range(9)] + ['outro']); assert len(r) == 5 and 'mais 6' in r[3], r
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            c.save(os.path.join(d, 'desenho.png')); rodada(d); rodada(d); assert os.listdir(os.path.join(d, 'rodadas')) == ['1.png'] and len(ajustes(d)) == 8
            Image.new('RGB', (600, 400)).save(os.path.join(d, 'desenho.png')); rodada(d); json.dump({k: {'vi': k + ' com um defeito descrito aqui', 'mudei': 'corrigi a medida dele'} for k in AREAS}, open(os.path.join(d, 'ajustes.json'), 'w')); assert not ajustes(d), ajustes(d)
        print('detalhes em ordem'); sys.exit()
    if not a: sys.exit(__doc__)
    import glob, subprocess
    if len(a) > 1:      # várias letras ao mesmo tempo
        P = [(p, subprocess.Popen([sys.executable, __file__, p], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8')) for p in a]; [print(f'== {p}\n{q.communicate()[0].strip()}') for p, q in P]; sys.exit(max(q.returncode for _, q in P))
    p = a[0]
    if not glob.glob(os.path.join(p, '*.package')): sys.exit(f'{p} não tem desenho.package: gere a tela antes (fábrica ou montador)')
    rec = conferir.abrir(next(iter(glob.glob(os.path.join(p, '*.package'))))); m = _le(p, 'montagem.json', []); im = Image.open(os.path.join(p, 'desenho.png')).convert('RGB'); velho = _le(p, 'detalhes.json', {}); C = velho.get('recortes', {}); V = velho.get('feitio', {}); sumir = velho.get('defeitos', []) if str(velho.get('quem', '')).strip() else list(dict.fromkeys(velho.get('conferir se sumiram', []) + velho.get('defeitos', []))); achados = {q for d in velho.get('defeitos', []) for q in re.findall(r'\d+', str(d))}
    dito = {**velho.get('memoria', {}), **{h: C[i] for i, h in V.items() if i != '1' and i not in achados and len(str(C.get(i, '')).strip()) >= 25}}; igual = lambda i, h: i > 1 and h in dito      # a tela inteira e tudo o que teve defeito são sempre olhados de novo
    if velho.get('imagem') == marca(p) and (V or any(map(str.strip, map(str, C.values())))):      # a mesma imagem: a revisão que já existe não se toca
        S, N = [], []; f = sum(len(str(v).strip()) < 25 for v in C.values()); print(f'imagem igual à da última vez; {f} recortes ainda sem comentário')
        if not V: velho['feitio'] = {str(i): h for i, h in enumerate(lupa(im, alvos(rec, m), est=estados(rec), so=lambda i, h: False)[1], 1)}; json.dump(velho, open(os.path.join(p, 'detalhes.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    else:
        S, N = lupa(im, alvos(rec, m), est=estados(rec), so=lambda i, h: not igual(i, h)); novos = [i for i, h in enumerate(N, 1) if not igual(i, h)]
        json.dump({'imagem': marca(p), 'quem': '', 'rever': novos, 'conferir se sumiram': sumir, 'recortes': {str(i): dito[h] if i not in novos else '' for i, h in enumerate(N, 1)}, 'defeitos': [], 'feitio': {str(i): h for i, h in enumerate(N, 1)}, 'memoria': dito}, open(os.path.join(p, 'detalhes.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
        [os.remove(f) for f in glob.glob(os.path.join(p, 'lupa_*.png'))]; [s.save(os.path.join(p, f'lupa_{i}.png')) for i, s in enumerate(S, 1)]; print(f'{len(S)} folhas lupa_N.png com {len(novos)} de {len(N)} recortes para rever')
    rodada(p); os.path.exists(os.path.join(p, 'ajustes.json')) or json.dump({k: {'pergunta': q, 'conserto comum': CONSERTO[k], 'vi': '', 'mudei': ''} for k, q in AREAS.items()}, open(os.path.join(p, 'ajustes.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    import acabamento, validar
    md = next((open(q, encoding='utf-8').read() for q in (os.path.join(p, *k, 'PROJETO.md') for k in ((), ('..', '..'))) if os.path.exists(q)), ''); q = re.search(r'^[-*\s]*referência de cor:\s*(.+)$', md, re.M | re.I); conferir.REFERENCIA[:] = q[1].replace(',', ' ').split() if q else []; ok = validar.aceitos(md)
    R = list(dict.fromkeys(['ERRO ' + x for x in conferir.erros(rec)] + medidas(rec, m, im) + hierarquia(rec) + acabamento.acabamento(rec) + conferir.avisos(rec) + validar.ergonomia(rec))); R = [x for x in R if x.startswith('ERRO') or not any(a in x.lower() for a, _ in ok)]
    cor = [x for x in R if 'cores que os painéis' in x]; R = [x for x in R if x not in cor] + ([f'{len(cor)} imagens com cores fora do azul do jogo ({cor[0]}...). De propósito? Escreva em PROJETO.md, na pasta do projeto: referência de cor: TELA ou lugar:MODELO'] if cor else [])
    R = irmas(p) + R; falta = [x for x in ajustes(p) if 'ajustes.json' in x]
    print('\n'.join('DEFEITO ' + x for x in resume(R)) or 'nenhum defeito medido; agora olhe os recortes')
    if not R and falta: print('antes do revisor, ainda falta em ajustes.json ("vi" com 25 letras, "mudei" com 15): ' + (', '.join(k for k in AREAS if any(f'"{k}"' in x for x in falta)) or falta[0]))
    sys.exit(1 if R else 0)
