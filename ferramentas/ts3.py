"""Lê e grava pacotes do The Sims 3 e busca as peças originais da interface no jogo instalado.

  python ts3.py layouts [filtro]        nomes dos layouts do jogo
  python ts3.py layout NOME             salva o XML e mostra a árvore de janelas
  python ts3.py tela NOME [tudo]        desenha a tela original (tudo = também o que começa escondido)
  python ts3.py caminho NOME            como a tela original é montada: camadas, medidas e peças. Comece por aqui
  python ts3.py folha NOME              folha com todas as texturas do layout, com id e tamanho
  python ts3.py textura ID [ID...]      salva as texturas em PNG (basta o começo do id)
  python ts3.py medir ID                tamanho, cantos e cores da textura, lidas pixel a pixel
  python ts3.py fontes                  estilos de texto do jogo e seus ids
  python ts3.py dlls                    extrai as bibliotecas do jogo, para ler e compilar
  python ts3.py api CLASSE [filtro]     membros públicos de uma classe do jogo, com os tipos (rode dlls antes)
  python ts3.py abrir ARQUIVO.package   lista os recursos de um pacote

A pasta do jogo vem da variável TS3 ou do arquivo jogo.txt ao lado deste script.
Tudo que sai do jogo vai para a pasta "jogo". É material da EA: use para medir, não redistribua.
"""
import glob, io, os, re, struct, sys, pickle
import xml.etree.ElementTree as ET
from PIL import Image, ImageDraw

AQUI = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.join(os.path.dirname(AQUI), 'jogo')
PNG, DDS, LAYO, XML, S3SA, NMAP, CSS, STBL = 0x2F7D0004, 0x00B2D882, 0x025C95B6, 0x0333406C, 0x073FAA07, 0x0166038C, 0x025C90A6, 0x220557DA

def _fnv(s, h, p, m):
    for c in s.lower().encode(): h = (h * p) & m; h ^= c
    return h
def fnv64(s): return _fnv(s, 0xCBF29CE484222325, 0x100000001B3, 2**64 - 1)
def fnv32(s): return _fnv(s, 0x811C9DC5, 0x1000193, 2**32 - 1)

# ---------- DBPF ----------
def indice(caminho):
    """[(tipo, grupo, instancia, posicao, tamanho, comprimido)]"""
    with open(caminho, 'rb') as f:
        h = f.read(96)
        if h[:4] != b'DBPF': raise ValueError('não é um pacote do TS3: ' + caminho)
        n, = struct.unpack_from('<I', h, 0x24); tam, = struct.unpack_from('<I', h, 0x2C); pos, = struct.unpack_from('<I', h, 0x40)
        f.seek(pos); b = f.read(tam)
    fl, = struct.unpack_from('<I', b, 0); o = 4; fixo = [None] * 3
    for i in range(3):
        if fl >> i & 1: fixo[i], = struct.unpack_from('<I', b, o); o += 4
    r = []
    for _ in range(n):
        v = []
        for i in range(3):
            if fixo[i] is None: v.append(struct.unpack_from('<I', b, o)[0]); o += 4
            else: v.append(fixo[i])
        lo, p, s, _m, comp = struct.unpack_from('<IIIIHxx', b, o); o += 20
        r.append((v[0], v[1], v[2] << 32 | lo, p, s & 0x7FFFFFFF, comp == 0xFFFF))
    return r

def _descomprimir(s):
    p = 6 if s[0] & 0x80 else 5; d = bytearray()
    while p < len(s):
        a = s[p]; p += 1; c = 0
        if a < 0x80: b = s[p]; p += 1; n = a & 3; de = ((a & 0x60) << 3) + b + 1; c = ((a & 0x1C) >> 2) + 3
        elif a < 0xC0: b, e = s[p:p+2]; p += 2; n = b >> 6; de = ((b & 63) << 8) + e + 1; c = (a & 63) + 4
        elif a < 0xE0: b, e, g = s[p:p+3]; p += 3; n = a & 3; de = ((a & 16) << 12) + (b << 8) + e + 1; c = ((a & 12) << 6) + g + 5
        elif a < 0xFC: n = ((a & 31) << 2) + 4
        else: n = a & 3
        d += s[p:p+n]; p += n
        for _ in range(c): d.append(d[-de])
        if a >= 0xFC: break
    return bytes(d)

def ler(caminho, e):
    with open(caminho, 'rb') as f: f.seek(e[3]); b = f.read(e[4])
    return _descomprimir(b) if e[5] else b

def gravar(caminho, recursos, nomes=()):
    """recursos: [(tipo, grupo, instancia, bytes)]. nomes: textos cujo FNV64 é a instância."""
    recursos = list(recursos)
    if nomes: recursos.append((NMAP, 0, 0, struct.pack('<II', 1, len(nomes)) + b''.join(struct.pack('<QI', fnv64(n), len(n.encode())) + n.encode() for n in nomes)))
    chaves = [r[:3] for r in recursos]
    if len(set(chaves)) != len(chaves): raise ValueError('recurso repetido no pacote')
    corpo = bytearray(); ix = bytearray(struct.pack('<I', 0))
    for t, g, i, b in recursos:
        ix += struct.pack('<IIIIIIIHH', t, g, i >> 32, i & 0xFFFFFFFF, 96 + len(corpo), len(b) | 0x80000000, len(b), 0, 1); corpo += b
    h = bytearray(96); h[:4] = b'DBPF'
    for o, v in ((4, 2), (0x24, len(recursos)), (0x2C, len(ix)), (0x3C, 3), (0x40, 96 + len(corpo))): struct.pack_into('<I', h, o, v)
    with open(caminho, 'wb') as f: f.write(bytes(h) + bytes(corpo) + bytes(ix))

def embrulhar_dll(dll):
    """DLL -> recurso S3SA (0x073FAA07)"""
    n = -(-len(dll) // 512)
    return b'\1' + struct.pack('<I', 0x2BC4F79F) + bytes(64) + struct.pack('<H', n) + bytes(8 * n) + dll.ljust(n * 512, b'\0')

def desembrulhar_dll(b):
    o = 5 + (struct.unpack_from('<i', b, 1)[0] * 2 if b[0] > 1 else 0) + (4 if b[0] > 1 else 0)
    o += 64; c, = struct.unpack_from('<H', b, o); o += 2; t = b[o:o + c * 8]; d = b[o + c * 8:]; L = len(t)
    s = sum(struct.unpack(f'<{c}Q', t)) & (L - 1); r = bytearray(c * 512); k = 0
    for i in range(c):
        if t[i * 8] & 1: continue
        for j in range(512): x = d[k + j]; r[i * 512 + j] = x ^ t[s]; s = (s + x) % L
        k += 512
    return bytes(r)

# ---------- jogo instalado ----------
def pasta_do_jogo():
    p = os.environ.get('TS3', ''); f = os.path.join(AQUI, 'jogo.txt')
    if not p and os.path.exists(f): p = open(f, encoding='utf-8-sig').read().strip()
    if not os.path.exists(os.path.join(p, 'Game', 'Bin', 'UI', 'UI.package')):
        sys.exit('Escreva em ferramentas/jogo.txt a pasta do The Sims 3 (a que tem "Game" e "GameData").')
    return p

def saida(*p):
    c = os.path.join(SAIDA, *p); os.makedirs(os.path.dirname(c), exist_ok=True); return c

_IX = None
def _indice_geral():
    global _IX
    if _IX is None:
        c = saida('indice.pkl')
        if os.path.exists(c):
            with open(c, 'rb') as f: _IX = pickle.load(f)          # arquivo criado por este script
        else:
            g = pasta_do_jogo(); _IX = {}
            for p in [os.path.join(g, 'Game', 'Bin', 'UI', 'UI.package')] + sorted(glob.glob(os.path.join(g, 'GameData', 'Shared', 'Packages', '*.package'))):
                for e in indice(p):
                    if e[0] in (PNG, DDS, LAYO, CSS): _IX.setdefault((e[0], e[2]), (p, e))
            with open(c, 'wb') as f: pickle.dump(_IX, f)
    return _IX

def _frases(b):
    """Tabela de textos (STBL): {chave: texto}."""
    n, = struct.unpack_from('<I', b, 7); o = 17; r = {}
    for _ in range(n): k, l = struct.unpack_from('<QI', b, o); r[k] = b[o + 12:o + 12 + 2 * l].decode('utf-16-le', 'replace'); o += 12 + 2 * l
    return r

IDIOMA = {'en': 0x00, 'es': 0x13, 'pt': 0x11}      # outros: o número que o jogo usa, em hexadecimal
def nomes(ingles, idioma='pt'):
    """Como o jogo chama cada coisa no idioma: {texto em inglês: [traduções oficiais]}. Nunca traduza nome de cabeça."""
    para = IDIOMA.get(idioma) if idioma in IDIOMA else int(idioma, 16); c = saida('nomes_%02x.pkl' % para)
    if os.path.exists(c):
        with open(c, 'rb') as f: T = pickle.load(f)          # arquivo criado por este script
    else:
        A, B = {}, {}; L = glob.glob(os.path.join(pasta_do_jogo(), '**', '*.package'), recursive=True)
        for p in sorted(L, key=lambda p: ('DeltaPackages' in p, 'Delta' in p, p)):      # a correção mais nova vence
            for e in indice(p):
                if e[0] == STBL and e[2] >> 56 in (0, para): (A if e[2] >> 56 == 0 else B).update(_frases(ler(p, e)))
        T = {}
        for k, v in A.items():
            if k in B and len(v) < 60 and B[k].strip() and B[k] not in T.setdefault(v.strip().lower(), []): T[v.strip().lower()].append(B[k])
        with open(c, 'wb') as f: pickle.dump(T, f)
    f = lambda n: next((T[q] for q in (n, n[:-1] if n.endswith('s') else n, n[:-2] if n.endswith('es') else n, n + 's') if q in T), [])
    return {n: f(n.strip().lower()) for n in ingles}, T

def ajuda(modulo):
    """Todas as funções de uma ferramenta, com os parâmetros e a primeira linha do que fazem, sem abrir o código."""
    import ast
    p = os.path.join(AQUI, modulo.replace('.py', '') + '.py')
    if not os.path.exists(p): sys.exit('ferramentas: ' + ', '.join(sorted(f[:-3] for f in os.listdir(AQUI) if f.endswith('.py'))))
    def linha(f, m=''): d = (ast.get_docstring(f) or '').split('\n')[0]; return f'{m}{f.name}({ast.unparse(f.args)})' + (f'  # {d[:150]}' if d else '')
    for q in ast.parse(open(p, encoding='utf-8').read()).body:
        if isinstance(q, ast.FunctionDef) and q.name[0] != '_' and q.name != 'teste': print(linha(q))
        elif isinstance(q, ast.ClassDef): print(f'class {q.name}'); [print(linha(f, '  .')) for f in q.body if isinstance(f, ast.FunctionDef) and (f.name[0] != '_' or f.name == '__init__')]

def textura(id):
    """Imagem original do jogo. Aceita o id inteiro, o começo dele ou a chave tipo:grupo:instancia."""
    id = id.split(':')[-1].lower().replace('0x', ''); ix = _indice_geral()
    achadas = [k for k in ix if k[0] in (PNG, DDS) and ('%016x' % k[1]).startswith(id)]
    if len({k[1] for k in achadas}) != 1: raise KeyError(f'{id}: {len(achadas)} texturas com esse começo')
    return Image.open(io.BytesIO(ler(*ix[max(achadas)]))).convert('RGBA')

def nomes_dos_layouts():
    g = os.path.join(pasta_do_jogo(), 'Game', 'Bin', 'UI', 'UI.package'); n = {}
    for e in indice(g):
        if e[0] == NMAP:
            b = ler(g, e); o = 8
            for _ in range(struct.unpack_from('<I', b, 4)[0]): i, l = struct.unpack_from('<QI', b, o); o += 12; n[i] = b[o:o+l].decode('latin1'); o += l
    return {i: n.get(i, '%016X' % i) for t, i in _indice_geral() if t == LAYO}

def layout_do_jogo(nome):
    ix = _indice_geral(); i = fnv64(nome) if (LAYO, fnv64(nome)) in ix else int(nome, 16)
    return ler(*ix[(LAYO, i)]).decode('utf-8-sig')

def prop(o, nome):
    for p in o.findall('prop'):
        if p.get('name') == nome: return p

def ancora(o):
    """SimpleLayout: 4 esquerda, 8 direita, 1 cima, 2 baixo, somados. Diz de qual borda a Area é contada."""
    p = prop(o, 'WinProcs')
    for q in (p.findall('object') if p is not None else []):
        if q.get('cls') == 'SimpleLayout' and prop(q, 'Anchor') is not None: return int(prop(q, 'Anchor').get('value'))
        if q.get('cls') == 'CenterInParentLayout': return 16
    return 0

def janelas(xml, tela=(1024, 768)):
    """Percorre um layout: (objeto, nivel, x, y, largura, altura), já na posição da tela e com as âncoras resolvidas."""
    def eixo(a, b, T, ini, fim):
        if ini and fim: return a, T + b
        if fim: return T + a, T + b
        return a, b
    def anda(o, n, x, y, W, H):
        a = prop(o, 'Area'); a = [float(v) for v in a.get('value').split(',')] if a is not None else [0] * 4; k = ancora(o)
        x0, x1 = eixo(a[0], a[2], W, k & 4, k & 8); y0, y1 = eixo(a[1], a[3], H, k & 1, k & 2)
        if k == 16: x0, x1, y0, y1 = (W - a[2] + a[0]) / 2, (W + a[2] - a[0]) / 2, (H - a[3] + a[1]) / 2, (H + a[3] - a[1]) / 2
        yield o, n, x + x0, y + y0, x1 - x0, y1 - y0
        f = prop(o, 'Children')
        for c in (f.findall('object') if f is not None else []): yield from anda(c, n + 1, x + x0, y + y0, x1 - x0, y1 - y0)
    for o in ET.fromstring(xml.lstrip('\ufeff')).findall('object'): yield from anda(o, 0, 0, 0, *tela)

def estica(t, w, h):
    """Como o jogo estica molduras: cantos fixos, um terço de cada lado."""
    if t.size == (w, h): return t
    a, b = min(t.width // 3, w // 2), min(t.height // 3, h // 2)
    redonda = w == h and t.width == t.height <= 80 and t.getpixel((t.width // 10,) * 2)[3] < 20
    if redonda: return t.resize((w, h), Image.LANCZOS)          # esfera e botão redondo mudam de tamanho por igual
    if a < 2 or b < 2 or w < 2 * a or h < 2 * b or max(t.size) < 20: return t.resize((max(1, w), max(1, h)), Image.BILINEAR)
    g = Image.new('RGBA', (w, h))
    for s0, s1, d0, d1 in ((0, a, 0, a), (a, t.width - a, a, w - a), (t.width - a, t.width, w - a, w)):
        for u0, u1, v0, v1 in ((0, b, 0, b), (b, t.height - b, b, h - b), (t.height - b, t.height, h - b, h)):
            if d1 > d0 and v1 > v0: g.paste(t.crop((s0, u0, s1, u1)).resize((d1 - d0, v1 - v0), Image.BILINEAR), (d0, v0))
    return g

def encolhe(t, w, h, a=(24, 60, 80, 40)):
    """Moldura feita menor que a original: cantos em tamanho real (a = esquerda, cima, direita, baixo) e o meio aperta aos poucos, para a curva não fazer bico."""
    import numpy as np
    if w >= t.width and h >= t.height: return estica(t, w, h)
    v = np.asarray(t.convert('RGBA')).astype(np.float32); v = np.dstack([v[..., :3] * v[..., 3:] / 255, v[..., 3]])
    def m(n, N, x, y): z = min(1, n * .45 / (x + y)); x, y = x * z, y * z; d = np.arange(n) + .5; q = np.clip((d - x) / (n - x - y), 0, 1); return (d + (N - n) * (q - np.sin(2 * np.pi * q) / (2 * np.pi)) - .5).astype(np.float32)
    def eixo(v, p, ax): p = np.clip(p, 0, v.shape[ax] - 1); i = np.minimum(np.floor(p).astype(int), v.shape[ax] - 2); f = (p - i).reshape([-1 if k == ax else 1 for k in range(3)]); return np.take(v, i, ax) * (1 - f) + np.take(v, i + 1, ax) * f
    g = eixo(eixo(v, m(w, t.width, a[0], a[2]), 1), m(h, t.height, a[1], a[3]), 0); return Image.fromarray(np.clip(np.dstack([g[..., :3] * 255 / np.maximum(g[..., 3:], 1e-3), g[..., 3]]), 0, 255).astype('uint8'), 'RGBA')

def desenha(xml, pega=None, tudo=False, limite=(1024, 768)):
    """Desenha um layout sem abrir o jogo. pega(id) = de onde vem a imagem. O que o script põe em tempo real não aparece."""
    im = Image.new('RGBA', limite, (92, 96, 88, 255)); d = ImageDraw.Draw(im); oculto = None
    for o, n, x, y, w, h in janelas(xml, limite):
        if oculto is not None and n > oculto: continue
        oculto = None; f = prop(o, 'WindowFlags')
        if n and not tudo and f is not None and not int(f.get('value'), 16) & 1: oculto = n; continue
        if not (0 < w < 2100 and 0 < h < 1600): continue
        for q in imagens(o)[:1]:
            try: t = estica((pega or textura)(q), round(w), round(h))
            except Exception: continue
            c = Image.new('RGBA', im.size); c.paste(t, (round(x), round(y))); im.alpha_composite(c)
        if o.get('cls') == 'Text' and w > 20: cor = prop(o, 'TextColor'); t = prop(o, 'Caption'); t = t.get('value') if t is not None else ''; d.text((x + 2, y + 1), t if t and ':' not in t else 'Texto', fill='#' + (cor.get('value')[-6:] if cor is not None else '0b246e'))
    return im.convert('RGB')

def tela(nome, tudo=False, limite=(1024, 768)):
    """A tela original, desenhada a partir do layout."""
    return desenha(layout_do_jogo(nome), None, tudo, limite)

def imagens(o):
    """Ids das imagens desta janela, sem as dos filhos."""
    r = []
    for n in ('FillDrawable', 'ButtonDrawable', 'DialogDrawable'):
        p = prop(o, n)
        if p is not None: r += re.findall(r'key="[0-9a-fA-F]{8}:[0-9a-fA-F]{8}:([0-9a-fA-F]{16})"', ET.tostring(p, 'unicode'))
    return list(dict.fromkeys(r))

def folha(nome):
    v = list(dict.fromkeys(i for j in janelas(layout_do_jogo(nome)) for i in imagens(j[0]))); f = []
    for i in v:
        try: f.append((i, textura(i)))
        except Exception as e: print('sem imagem', i, e)
    x = y = 8; alto = 0; S = Image.new('RGBA', (1600, 8000), (112, 100, 84, 255)); d = ImageDraw.Draw(S)
    for i, im in f:
        t = im.copy(); t.thumbnail((500, 400)); w = max(t.width, 110)
        if x + w > 1590: x = 8; y += alto + 26; alto = 0
        S.alpha_composite(t, (x, y)); d.text((x, y + t.height + 2), i, fill='white'); d.text((x, y + t.height + 12), '%dx%d' % im.size, fill='yellow'); x += w + 12; alto = max(alto, t.height)
    return S.crop((0, 0, 1600, y + alto + 34)).convert('RGB')

def medir(id):
    import numpy as np
    im = textura(id); a = np.asarray(im); h, w = a.shape[:2]; print(f'{id}: {w}x{h}, parte visível {im.getchannel("A").point(lambda v: 255 * (v > 8)).getbbox()}')
    def linha(v, nome):
        print(nome); n = len(v); marcas = sorted({*range(min(8, n)), *range(max(0, n - 8), n), *(round(n * k / 10) for k in range(10))})
        for k in marcas: print('  %4d  %5.1f%%  #%02x%02x%02x  alfa %3d' % (k, 100 * k / max(1, n - 1), *v[k]))
    linha(a[h // 2], 'da esquerda para a direita, no meio'); linha(a[:, w // 2], 'de cima para baixo, no meio')
    v = a[..., 3] > 128; linhas = np.where(v.any(1))[0]
    if len(linhas):
        print('contorno (primeira e última coluna visível): é daqui que sai o raio dos cantos')
        for y in sorted({*linhas[:14], *linhas[-14:], *linhas[::max(1, len(linhas) // 12)]}): c = np.where(v[y])[0]; print(f'  y {y:4d}: {c[0]} a {c[-1]}')

def pecas(nome):
    """Peças de moldura e conteúdo de uma tela original: {começo do id: [(ordem, x, y, w, h, visível)]}. Ordem maior = por cima."""
    r = {}; oculto = None
    for i, (o, n, x, y, w, h) in enumerate(janelas(layout_do_jogo(nome))):
        if oculto is not None and n <= oculto: oculto = None
        f = prop(o, 'WindowFlags')
        if n and oculto is None and f is not None and not int(f.get('value'), 16) & 1: oculto = n
        for q in imagens(o)[:1]: r.setdefault(q[:8], []).append((i, round(x), round(y), round(w), round(h), oculto is None))
    return r

def dos_botoes(nome):
    """Peças de cada botão da tela: normal, desligado, mouse, apertado e, se houver, marcado (é aqui que mora a aba ligada)."""
    r = {}
    for o, n, x, y, w, h in janelas(layout_do_jogo(nome)):
        L = [q[:8] for q in imagens(o)[:8]]
        if 'Button' in (o.get('cls') or '') and L: r.setdefault(tuple(L), []).append((prop(o, 'ControlID').get('value'), round(w), round(h)))
    return r

def caminho(nome):
    """Folha de montagem: a tela original numerada ao lado das peças dela, na ordem em que se empilham."""
    im = tela(nome); d = ImageDraw.Draw(im); P = sorted(pecas(nome).items(), key=lambda v: v[1][0][0]); print(f'{nome}: na ordem do layout (o que vem depois fica por cima, dentro da mesma janela)'); C = []
    for k, (q, v) in enumerate(P, 1):
        try: t = textura(q)
        except KeyError: continue
        print(f'{k:3} {q}  peça {t.width}x{t.height}  ' + '; '.join(f'x{x} y{y} {w}x{h}' + ('' if s else ' (só em outro estado)') for _, x, y, w, h, s in v[:5]) + (f'; mais {len(v) - 5}' if len(v) > 5 else ''))
        x, y = v[0][1:3]; d.rectangle([x, y, x + 15, y + 11], fill=(255, 250, 200)); d.text((x + 2, y), str(k), fill=(160, 20, 20)); C.append((k, t))
    print('botões, com as peças de cada estado (normal, desligado, mouse, apertado, marcado...):')
    for L, v in dos_botoes(nome).items(): print('   ', ' '.join(L), ' ', '; '.join(f'{i} {w}x{h}' for i, w, h in v[:3]) + (f'; mais {len(v) - 3}' if len(v) > 3 else ''))
    S = Image.new('RGB', (im.width + 420, max(im.height, 1100)), (150, 160, 170)); S.paste(im, (0, 0)); e = ImageDraw.Draw(S); x, y, m = im.width + 10, 10, 0
    for k, t in C:
        t = t.copy(); t.thumbnail((190, 150)); 
        if x + t.width > S.width - 8: x, y, m = im.width + 10, y + m + 20, 0
        S.paste(t, (x, y), t); e.text((x, y + t.height + 2), str(k), fill=0); x += max(t.width, 26) + 10; m = max(m, t.height)
    return S.crop((0, 0, S.width, min(S.height, max(im.height, y + m + 24))))

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); c, a = (sys.argv[1] if len(sys.argv) > 1 else ''), sys.argv[2:]
    if c == 'layouts': print('\n'.join(n for n in sorted(nomes_dos_layouts().values()) if not a or a[0].lower() in n.lower()))
    elif c == 'layout' and a:
        x = layout_do_jogo(a[0]); p = saida('layouts', a[0] + '.xml'); open(p, 'w', encoding='utf-8').write(x); print('salvo em', p)
        for o, n, px, py, w, h in janelas(x):
            v = lambda k: prop(o, k).get('value') if prop(o, k) is not None else ''
            print('  ' * n + f"{o.get('cls')} {v('ControlID')} x{px:g} y{py:g} {w:g}x{h:g} fonte={v('TextFont')} {v('Caption')} {' '.join(i[:8] for i in imagens(o)[:4])}")
    elif c == 'api' and a:
        import subprocess
        ps = r'''$d='%s'; $h=[ResolveEventHandler]{param($s,$e) $n=$e.Name.Split(',')[0]; $f=Join-Path $d ($n+'.dll'); if($n -ne 'mscorlib' -and (Test-Path $f)){[Reflection.Assembly]::ReflectionOnlyLoadFrom($f)}else{[Reflection.Assembly]::ReflectionOnlyLoad($e.Name)}}
[AppDomain]::CurrentDomain.add_ReflectionOnlyAssemblyResolve($h)
foreach($f in Get-ChildItem $d -Filter *.dll){ if($f.Name -like 'mscorlib*' -or $f.Name -like 'System*'){continue}; try{$a=[Reflection.Assembly]::ReflectionOnlyLoadFrom($f.FullName); try{$t=$a.GetTypes()}catch [Reflection.ReflectionTypeLoadException]{$t=$_.Exception.Types}; foreach($x in $t){ if($x -and $x.Name -eq '%s'){ '== '+$x.FullName+'  ('+$f.Name+')'; try{foreach($m in $x.GetMembers('Public,Instance,Static,DeclaredOnly')){$m.ToString()}}catch{$_.Exception.Message} } } }catch{} }''' % (os.path.join(SAIDA, 'dll').replace("'", "''"), re.sub(r'\W', '', a[0]))
        r = subprocess.run(['powershell', '-NoProfile', '-Command', ps], capture_output=True, text=True, encoding='utf-8', errors='replace').stdout.splitlines()
        r = [l for l in r if l.startswith('==') or len(a) < 2 or a[1].lower() in l.lower()]; print('\n'.join(r) or 'classe não encontrada (rode: ts3.py dlls)')
    elif c == 'tela' and a: p = saida('telas', a[0] + '.png'); tela(a[0], len(a) > 1).save(p); print('salvo em', p)
    elif c == 'caminho' and a: p = saida('caminhos', a[0] + '.png'); caminho(a[0]).save(p); print('salvo em', p)
    elif c == 'folha' and a: p = saida('folhas', a[0] + '.png'); folha(a[0]).save(p); print('salvo em', p)
    elif c == 'textura' and a:
        for i in a: p = saida('texturas', i.split(':')[-1] + '.png'); im = textura(i); im.save(p); print(p, im.size)
    elif c == 'medir' and a: medir(a[0])
    elif c == 'ajuda' and a: ajuda(a[0])
    elif c == 'nome' and a:
        r, T = nomes(a[0].split(','), a[1] if len(a) > 1 else 'pt')
        for n, v in r.items(): q = n.strip().lower(); print(f'{n}: ' + (' | '.join(v[:4]) if v else 'não existe com esse texto. Parecidos: ' + ('; '.join(f'{k} = {t[0]}' for k, t in sorted(T.items(), key=lambda i: len(i[0])) if q in k and len(k) < 40)[:300] or 'nenhum')))
    elif c == 'fontes':
        for (t, i), v in _indice_geral().items():
            if t == CSS and i == 0xEA0C17EFAF46548E: print(ler(*v).decode('utf-8', 'replace'))
    elif c == 'dlls':
        for p in ('gameplay', 'scripts', 'simcore'):
            f = os.path.join(pasta_do_jogo(), 'Game', 'Bin', p + '.package')
            for e in indice(f):
                if e[0] != S3SA: continue
                d = desembrulhar_dll(ler(f, e)); i = d.find(b'O\0r\0i\0g\0i\0n\0a\0l\0F\0i\0l\0e\0n\0a\0m\0e\0'); m = re.match(r'[\w.]+', d[i+34:i+200].decode('utf-16-le', 'ignore')) if i > 0 else None
                n = saida('dll', m[0] if m else f'{p}_{e[2]:016x}.dll'); open(n, 'wb').write(d); print(n, len(d))
    elif c == 'abrir' and a:
        for e in indice(a[0]): b = ler(a[0], e); print('%08X %08X %016X %9d  %s' % (*e[:3], len(b), b[:12]))
    else: print(__doc__)
