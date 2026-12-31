"""Pesquisa o mundo do jogo: acha objetos e lugares pelo nome e fotografa o modelo 3D, com a textura original.

  python objetos.py achar apple,grocery           nomes de modelos que contêm a palavra (em inglês)
  python objetos.py foto apple#foodWhole [lado]   foto em PNG com fundo transparente (#estado e :material são opcionais)
  python objetos.py folha apple,garlic,...        várias fotos numa folha só, com o nome embaixo
  python objetos.py lugar groceryGreekRevival     foto e texturas de um prédio, para tirar cores e materiais
  python objetos.py tabela Ingredients            nomes das colunas e 3 linhas de amostra
  python objetos.py tabela Ingredients ver=Name,Price [Campo=v]   todas as linhas, só essas colunas
  Pose: apple@-90/6 (giro/inclinação), em foto e folha

Na primeira vez lê todos os pacotes e guarda um índice na pasta "jogo" (cerca de um minuto).
Serve para prévia e referência. Dentro do jogo, use UIManager.GetThumbnailImage: ele faz a foto sozinho.
"""
import glob, io, os, pickle, re, struct, subprocess, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw
import ts3
MODL, MLOD, MATD, MTST = 0x01661233, 0x01D10F34, 0x01D0E75D, 0x02019972
VPXY, RIG, FTPT, OBJK, OBJD = 0x736884F1, 0x8EAF13DE, 0xD382BF57, 0x02DC343F, 0x319E4F1D  # VPXY e OBJK ligam o nome do objeto ao modelo
TIPOS = {MODL, MLOD, MATD, MTST, ts3.DDS, ts3.XML}
_IX = None

def _um(p):
    n, k, m, c = {}, {}, {}, {}
    for e in ts3.indice(p):
        if e[0] == VPXY:
            b = ts3.ler(p, e); o = b.find(b'VPXY'); T = []
            if o > 0: o += 12 + struct.unpack_from('<I', b, o + 8)[0]; T = [struct.unpack_from('<IIQ', b, o + 4 + 16 * q) for q in range((len(b) - o - 4) // 16)]
            M = [t[2] for t in T if t[0] == MODL]
            for t in T:
                if M and t[0] in (RIG, FTPT): m.setdefault(t[2], M[0])
        elif e[0] in (OBJD, OBJK):
            b = ts3.ler(p, e); T = (OBJK if e[0] == OBJD else VPXY).to_bytes(4, 'little'); o = b.rfind(T)
            if o >= 0 and len(b) >= o + 16: c.setdefault((e[0], e[2]), struct.unpack_from('<Q', b, o + 8)[0])
        elif e[0] in TIPOS: k[e[:3]] = (p,) + e
        elif e[0] == ts3.NMAP:
            try: b = ts3.ler(p, e); q, = struct.unpack_from('<I', b, 4); o = 8
            except Exception: continue
            for _ in range(q):
                i, l = struct.unpack_from('<QI', b, o); n[i] = b[o + 12:o + 12 + l].decode('utf-8', 'replace'); o += 12 + l
    return n, k, m, c

ARQ = os.path.join(ts3.SAIDA, 'objetos.pkl')
def _indexa():
    raiz = ts3.pasta_do_jogo(); L = [p for d in ('Game', 'GameData', 'EP*', 'SP*') for p in glob.glob(os.path.join(raiz, d, '**', '*.package'), recursive=True)]
    L.sort(key=lambda p: (0 if 'FullBuild' in p else 1 if 'DeltaBuild' in p and 'DeltaPackages' not in p else 2, p)); n, k, m, C = {}, {}, {}, {}
    with Pool(min(6, os.cpu_count() or 2)) as q:
        for a, b, c, d in q.imap(_um, L): n.update(a); k.update(b); m.update(c); C.update(d)
    for (t, i), j in C.items():  # objeto do catálogo -> OBJK -> modelo
        if t == OBJD: m.setdefault(i, C.get((OBJK, j), j))
    os.makedirs(ts3.SAIDA, exist_ok=True); pickle.dump((n, k, m), open(ARQ + '.tmp', 'wb')); os.replace(ARQ + '.tmp', ARQ)

def indice():
    """(nomes, recursos, modelos). Os pacotes de atualização valem mais que os originais."""
    global _IX
    if not _IX:
        # em processo próprio: assim dá para chamar de qualquer script, com ou sem a guarda __main__
        if not os.path.exists(ARQ): subprocess.run([sys.executable, os.path.abspath(__file__), 'indice'], check=True)
        _IX = pickle.load(open(ARQ, 'rb'))
    return _IX

_POR = {}
def _porid():
    if not _POR:
        for q in indice()[1]: _POR.setdefault((q[0], q[2]), []).append(q)
    return _POR
def dados(t, i, g=None):
    k = indice()[1]
    for c in ([(t, g, i)] if g is not None else []) + [(t, 0, i), (t, 1, i)] + _porid().get((t, i), []):
        if c in k: e = k[c]; return ts3.ler(e[0], e[1:])
def achar(palavra):
    """Só modelos que abrem nesta instalação: o jogo base também traz nomes de expansões que você pode não ter."""
    n, _, m = indice(); w = palavra.lower(); return sorted({n[i] for i in m if i in n and w and w in n[i].lower() and _porid().get((MODL, m[i])) and not n[i].endswith('_ftp_autoGen') and '_ftp_' not in n[i]}, key=lambda s: (len(s), s))

# ---------- modelo ----------
def _rcol(b):
    v, pub, _, ne, ni = struct.unpack_from('<5I', b, 0); o = 20; le = lambda m, o: [struct.unpack_from('<QII', b, o + 16 * i) for i in range(m)]
    it = le(ni, o); ex = le(ne, o + 16 * ni); o += 16 * (ni + ne); return pub, [b[p:p + s] for p, s in (struct.unpack_from('<II', b, o + 8 * i) for i in range(ni))], ex, it
class _R:
    def __init__(s, b): s.pub, s.ch, s.ex, s.it = _rcol(b)
    def pega(s, r):
        """Segue uma referência: devolve (bytes do bloco, dono) ou a chave externa."""
        if not r: return None
        i, t = (r & 0x0FFFFFFF) - 1, r >> 28
        if t == 3: x = s.ex[i]; b = dados(x[1], x[0], x[2]); return (_R(b).ch[0], _R(b)) if b and x[1] in (MODL, MLOD, MATD, MTST) else ('chave', x)
        return s.ch[i + (s.pub if t == 1 else 0)], s
_F = {0: ('<f4', 1, 1), 1: ('<f4', 2, 1), 2: ('<f4', 3, 1), 3: ('<f4', 4, 1), 4: ('u1', 4, 1), 5: ('u1', 4, 255), 6: ('<i2', 2, 1), 7: ('<i2', 4, 1), 8: ('u1', 4, 255), 9: ('<i2', 2, 32767), 10: ('<i2', 4, 32767), 11: ('<u2', 2, 65535), 12: ('<u2', 4, 1), 15: ('<f2', 2, 1), 16: ('<f2', 4, 1)}
DIFUSA, ESCALA_UV, COR = 0x6CC0FD85, 0x420520E9, 0x637DAA05

def _material(par, estado):
    b, d = par
    if b[:4] == b'MTST':
        v, nome, r, q = struct.unpack_from('<4I', b, 4); L = [struct.unpack_from('<2I', b, 20 + 8 * i) for i in range(q)] if v < 0x300 else [struct.unpack_from('<2I', b, 20 + 12 * i) for i in range(q)]
        L = {e: m for m, e in L}; r = L.get(estado) or L.get(0x2EA8FB98) or (list(L.values()) or [r])[0]; p = d.pega(r)
        if not p or p[0] == 'chave': return {}
        b, d = p
    if b[:4] != b'MATD': return {}
    o = b.find(b'MTNF'); o = o if o > 0 else b.find(b'MTRL')
    if o < 0: return {}
    n, = struct.unpack_from('<I', b, o + 12); r = {'sombreador': struct.unpack_from('<I', b, 12)[0]}
    for i in range(n):
        h, t, c, of = struct.unpack_from('<4I', b, o + 16 + 16 * i)
        if t == 1: r[h] = struct.unpack_from('<%df' % c, b, o + of)
        elif t == 4:
            if c == 4:
                p = d.pega(struct.unpack_from('<I', b, o + of)[0]); r[h] = p[1] if p and p[0] == 'chave' else None
            else: i_, t_, g_ = struct.unpack_from('<QII', b, o + of); r[h] = (i_, t_, g_)
    return r

def malhas(nome):
    """Partes de um modelo: vértices, uv, triângulos e textura. nome = modelo[#estado][:material]"""
    m = re.match(r'([^#:]+)(?:#([^:]+))?(?::(.+))?$', nome); modelo, geo, mat = m.groups(); n, _, L = indice(); dono, b = next(((q, x) for q in [ts3.fnv64(modelo)] + [q for q, w in n.items() if w.lower() == modelo.lower()] for x in [dados(MODL, L.get(q, q))] if x), (0, None))
    if not b: raise ValueError('modelo não encontrado: ' + modelo + '. Ou o nome está errado (procure com "achar") ou é de uma expansão que não está instalada')
    R = _R(b); lods = []
    for c in R.ch:
        if c[:4] == b'MLOD': lods.append((c, R))
        elif c[:4] == b'MODL':
            v, q = struct.unpack_from('<II', c, 4); o = 12 + 24 + (0 if v < 258 else 4 + 24 * struct.unpack_from('<I', c, 36)[0] + 8)
            for i in range(q):
                r, fl, lid, sombra = struct.unpack_from('<IIHH', c, o + 20 * i)
                if lid == 0 and not sombra:
                    p = R.pega(r)
                    if p and p[0] != 'chave' and p[0][:4] == b'MLOD': lods.insert(0, p)
    if not lods: raise ValueError('modelo sem malha: ' + modelo)
    pr = [0]; c, d = lods[0]; ver, n = struct.unpack_from('<II', c, 4); o = 12; saida = []
    for _ in range(n):
        s = o + 4; o = s + struct.unpack_from('<I', c, o)[0]; _nm, mt, vf, vb, ib, pt, so, sv, si, mv, vc, pc = struct.unpack_from('<7I5i', c, s)
        if not (vf and vb and ib) or pt & 0xFF != 3: continue
        q = s + 48 + 24; sk, nj = struct.unpack_from('<II', c, q); q += 8 + 4 * nj; ms, ng = struct.unpack_from('<II', c, q); q += 8
        E = {struct.unpack_from('<I', c, q + 20 * i)[0]: struct.unpack_from('<4i', c, q + 20 * i + 4) for i in range(ng)} if ng < 200 else {}
        if geo and E:
            if ts3.fnv32(geo) not in E: continue
            si, mv, vc, pc = E[ts3.fnv32(geo)]
        F = d.pega(vf)[0]; passo, q = struct.unpack_from('<ii', F, 8); V = d.pega(vb)[0][16:]; I = d.pega(ib)[0]; fl, = struct.unpack_from('<I', I, 8); I = I[16:]; t = '<i4' if fl & 2 else '<i2'
        ix = np.frombuffer(I[:len(I) // np.dtype(t).itemsize * np.dtype(t).itemsize], t).astype(np.int64); ix = (np.cumsum(ix) if fl & 1 else ix) & (0xFFFFFFFF if fl & 2 else 0xFFFF)
        tri = ix[si:si + pc * 3]; tri = tri[:len(tri) // 3 * 3].reshape(-1, 3)
        if not len(tri): continue
        a = np.frombuffer(V[so:so + (len(V) - so) // passo * passo], np.uint8).reshape(-1, passo); k = int(tri.max()) + 1
        if k > len(a): continue
        a = a[:k]; x = dict(tri=tri)
        for u, ui, f, of in (struct.unpack_from('<4B', F, 20 + 4 * i) for i in range(q)):
            if f not in _F or (u, ui) not in ((0, 0), (1, 0), (2, 0)): continue
            t, w, dv = _F[f]; z = a[:, of:of + np.dtype(t).itemsize * w].copy().view(t).astype(float) / dv
            if u == 0:
                if f in (7, 12): e = z[:, 3:4].copy(); e[e == 0] = 511 if f == 12 else 512; z = z[:, :3] / e
                x['pos'] = z[:, :3]
            elif u == 1: x['nrm'] = z[:, [2, 1, 0]] * 2 - 1 if f in (4, 5, 8) else z[:, :3]
            else: x['uv'] = z[:, :2]; x['curto'] = f in (6, 7)
        p = d.pega(mt); M = _material(p, ts3.fnv32(mat) if mat else 0) if p and p[0] != 'chave' else {}; k = M.get(DIFUSA)
        if k and not dados(ts3.DDS, k[0]) or not k:      # sem textura pronta: é recolorível, e a cor está no preset do modelo
            if pr[0] == 0: pr[0] = _preset(L.get(dono, dono))
            k = (pr[0],) if pr[0] else k
            if not pr[0]: SEM_COR.add(modelo)
        if 'pos' not in x or x['pos'].shape[1] < 3 or 'uv' not in x or not k: continue
        esc = M.get(ESCALA_UV); x['uv'] = x["uv"] * (esc[0] if esc else 1 / 32767. if x['curto'] else 1); x['tex'] = k[0]; x['cor'] = M.get(COR); saida.append(x)
    if not saida: raise ValueError('nada para desenhar em ' + nome)
    return saida

SEM_COR = set()      # modelos que saíram cinza: o jogo só dá a cor deles na hora
_T = {}
def textura(i):
    if i not in _T:
        b = dados(ts3.DDS, i); _T[i] = Image.open(io.BytesIO(b)).convert('RGBA') if b else Image.new('RGBA', (4, 4), (150, 150, 150, 255))
    return _T[i]

def _matiz(t, d):
    """O ajuste de cor que o padrão guarda: soma em matiz, saturação e brilho."""
    if not t or not d: return t
    a = np.asarray(t.convert('RGB').convert('HSV')).astype(float) / 255 + [float(q) for q in d.split(',')]; a[..., 0] %= 1
    q = Image.fromarray((a.clip(0, 1) * 255).round().astype(np.uint8), 'HSV').convert('RGB'); q.putalpha(t.getchannel('A')); return q
def _preset(i):
    """Textura de objeto recolorível, montada como o jogo faz: a cor de cada zona da máscara, vezes a luz do modelo, com os detalhes fixos por cima."""
    b = dados(ts3.XML, i, 1); s = b.decode('utf-8', 'replace') if b else ''
    if 'Multiplier' not in s: return None
    val = lambda t: dict(re.findall(r'<value key="([^"]+)" value="([^"]*)"', t)); im = lambda v: (lambda b: Image.open(io.BytesIO(b)).convert('RGBA') if b else None)(dados(ts3.DDS, int(v.split(':')[-1], 16)) if v and v.count(':') == 3 else None); num = lambda v: [float(q) for q in v.split(',')]
    G = val(s.split('<pattern')[0]); luz = im(G.get('Multiplier'))
    if not luz: return None
    w, h = luz.size; arr = lambda q: np.asarray(q.resize((w, h), Image.BILINEAR)).astype(float) / 255; L = arr(luz); mk = im(G.get('Mask')); M = arr(mk) if mk else np.dstack([np.ones((h, w)), np.zeros((h, w, 3))]); base = np.ones((h, w, 3)) * .8
    def lado(t, rep):
        t = np.asarray(t).astype(float) / 255; y = (np.arange(h) * rep[1] / h * t.shape[0]).astype(int) % t.shape[0]; x = (np.arange(w) * rep[0] / w * t.shape[1]).astype(int) % t.shape[1]; return t[y][:, x]
    for corpo in re.findall(r'<pattern[^>]*variable="(Pattern [A-D])"[^>]*>(.*?)</pattern>', s, re.S):
        z, v = corpo[0], val(corpo[1]); k = 'ABCD'.index(z[-1]); rep = (num(G.get(z + ' Tiling', '1,1')) + [1])[:2]
        if G.get(z + ' Enabled', 'True') == 'False' or k == 3 and not (mk and 'Pattern D' in G): continue
        fundo = _matiz(im(v.get('Background Image')), v.get('HSVShift Bg')); c = np.array(num(v.get('Color') or v.get('Color 0') or '1,1,1,1')[:3]); T = lado(fundo, rep)[..., :3] if fundo else np.ones((h, w, 3)) * c
        zonas = im(v.get('rgbmask'))
        if zonas:
            Q = lado(zonas, rep)
            for j in range(3):
                q, e = f'{j + 1}', Q[..., j:j + 1]; f = _matiz(im(v.get('Channel ' + q)), v.get('HSVShift ' + q))
                if v.get('Channel ' + q + ' Enabled', 'true').lower() == 'false': continue
                if v.get('Color ' + q): T = T * (1 - e) + np.array(num(v['Color ' + q])[:3]) * e
                elif f: f = lado(f, rep); e = e * f[..., 3:]; T = T * (1 - e) + f[..., :3] * e
        base = base * (1 - M[..., k:k + 1]) + T * M[..., k:k + 1]
    C = base * L[..., :3]; o = im(G.get('Overlay'))
    if o: O = arr(o); C = C * (1 - O[..., 3:]) + O[..., :3] * O[..., 3:]
    return Image.fromarray((np.dstack([C, np.ones((h, w))]).clip(0, 1) * 255).round().astype(np.uint8), 'RGBA')

def _gira(giro, tomba=0, rola=0):
    a, b, c = np.radians([giro, tomba, rola]); ca, sa, cb, sb, cc, sc = np.cos(a), np.sin(a), np.cos(b), np.sin(b), np.cos(c), np.sin(c)
    return np.array([[ca, 0, sa], [0, 1, 0], [-sa, 0, ca]]) @ np.array([[1, 0, 0], [0, cb, -sb], [0, sb, cb]]) @ np.array([[cc, -sc, 0], [sc, cc, 0], [0, 0, 1]])
def foto(nome, lado=256, giro=-28, inclina=24, luz=1.0, margem=.04):
    """Foto do objeto com fundo transparente, luz de cima e da esquerda como na interface. giro e inclina em graus."""
    return retrato(malhas(nome), lado, giro, inclina, luz, margem)

def no_chao(nome, lado=256, luz=1.05, cor=(16, 22, 46), giro=-28, inclina=24):
    """(foto com a sombra que o próprio modelo faz no chão, máscara só do objeto). É o que assenta: a sombra tem a forma da base dele."""
    from PIL import ImageFilter
    def anda(s, x, y): t = Image.new('L', s.size); t.paste(s, (x, y)); return t      # o que sai de um lado não volta pelo outro
    P = malhas(nome); R = _gira(0, inclina) @ _gira(giro); V = np.vstack([q['pos'][q['tri'].ravel()] for q in P]); chao, alto = V[:, 1].min(), np.ptp(V[:, 1]); B = V[V[:, 1] < chao + .12 * alto].copy(); B[:, 1] = chao; U = np.vstack([V, B]) @ R.T; mn, mx = U.min(0)[:2], U.max(0)[:2]; m = (mn + mx) / 2; r = (mx - mn).max() * .72;      # a sombra no chão também entra no quadro
    Q = (*(m - r), *(m + r)); F = []
    for q in P:
        t = q['tri'][(q['pos'][q['tri']][:, :, 1] < chao + .12 * alto).any(1)]
        if len(t): z = dict(q); z['pos'] = q['pos'].copy(); z['pos'][:, 1] = chao; z['tri'] = t; z['tex'] = Image.new('RGBA', (4, 4), (0, 0, 0, 255)); F.append(z)
    im = retrato(P, lado, giro, inclina, luz, quadro=Q)
    if im.getchannel('A').getbbox():      # objeto escuro ganha luz até se ler no tamanho pequeno
        a = np.asarray(im).astype(float); v = a[a[..., 3] > 200][:, :3] @ [.299, .587, .114]; k = float(np.percentile(v, 80)) if len(v) else 200
        if k < 105: im = retrato(P, lado, giro, inclina, luz * min(1.5, 105 / max(k, 1)), quadro=Q)
    g = im.copy()
    if F: s = retrato(F, lado, giro, inclina, quadro=Q).getchannel('A'); a = sum(k * np.asarray(anda(s, round(lado * d), round(lado * d * 1.1)).filter(ImageFilter.GaussianBlur(lado * b)), float) for k, d, b in ((.5, .006, .012), (.38, .02, .035))); g = Image.fromarray(np.dstack([np.full(a.shape, v) for v in cor] + [np.clip(a, 0, 255)]).astype(np.uint8), 'RGBA'); g.alpha_composite(im)
    return g, im.getchannel('A')

def tamanho(nome):
    """(largura, altura, fundo) do objeto, em metros do jogo."""
    v = np.vstack([p['pos'] for p in malhas(nome)]); return v.max(0) - v.min(0)
def coloca(nome, x=0, y=0, z=0, giro=0, tomba=0, rola=0, escala=1.0):
    """Um objeto dentro de uma cena, com o centro em x,y,z. Junte vários e passe para retrato()."""
    M = malhas(nome); v = np.vstack([p['pos'] for p in M]); c = (v.max(0) + v.min(0)) / 2; R = _gira(giro, tomba, rola); r = []
    for p in M: q = dict(p); q['pos'] = (p['pos'] - c) * escala @ R.T + [x, y, z]; q['nrm'] = p['nrm'] @ R.T if p.get('nrm') is not None else None; r.append(q)
    return r
def bloco(x0, y0, z0, x1, y1, z1, tex, rep=1.0):
    """Tábua ou caixa simples com uma textura (PIL) aplicada, para montar caixote, bandeja, balcão."""
    r = []; V = np.array([[x, y, z] for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], float); l = max(x1 - x0, y1 - y0, z1 - z0)
    for f, n, a, b in (([0, 1, 3, 2], (-1, 0, 0), 2, 1), ([4, 6, 7, 5], (1, 0, 0), 2, 1), ([0, 4, 5, 1], (0, -1, 0), 0, 2), ([2, 3, 7, 6], (0, 1, 0), 0, 2), ([0, 2, 6, 4], (0, 0, -1), 0, 1), ([1, 5, 7, 3], (0, 0, 1), 0, 1)):
        P = V[f]; r.append({'pos': P, 'tri': np.array([[0, 1, 2], [0, 2, 3]]), 'uv': np.stack([P[:, a], P[:, b]], 1) / l * rep + (x0 * 7.3 + y0 * 3.1) % 1, 'nrm': np.tile(np.array(n, float), (4, 1)), 'tex': tex})
    return r

def _borra(a, raio):
    r = max(1, round(raio))
    for ax in (0, 1, 0, 1): c = np.cumsum(np.pad(a, [(r + 1, r) if q == ax else (0, 0) for q in (0, 1)], mode='edge'), ax, dtype=float); n = a.shape[ax]; a = (np.take(c, range(2 * r + 1, n + 2 * r + 1), ax) - np.take(c, range(n), ax)) / (2 * r + 1)
    return a

def retrato(P, lado=256, giro=-28, inclina=24, luz=1.0, margem=.04, sombra=.55, quadro=None):
    """Desenha malhas já no lugar: luz de cima e da esquerda, sombra própria e escurecido onde uma coisa encosta na outra.
    quadro = (x0, y0, x1, y1) em metros, na tela, para várias fotos saírem na mesma escala."""
    S = lado * 2; R = _gira(0, inclina) @ _gira(giro)
    U = [p['pos'] @ R.T for p in P]; J = np.vstack([u[p['tri'].ravel()] for u, p in zip(U, P)]); mn, mx = J.min(0), J.max(0)
    if quadro: mn[:2], mx[:2] = quadro[:2], quadro[2:]
    e = S * (1 - 2 * margem) / max(mx[0] - mn[0], mx[1] - mn[1], 1e-6); cx, cy = (mn + mx)[:2] / 2
    Z = np.full((S, S), -1e9); C = np.zeros((S, S, 3)); K = np.zeros((S, S)); L = np.array([-.45, .72, .53]); L = L / np.linalg.norm(L)
    for u, p in zip(U, P):
        T = p['tex'] if isinstance(p['tex'], Image.Image) else textura(p['tex']); T = T.convert('RGBA'); t = max(1, max(T.size) // 1024); T = np.asarray(T if t == 1 else T.resize((T.width // t, T.height // t), 1)).astype(float); th, tw = T.shape[:2]; X = np.stack([(u[:, 0] - cx) * e + S / 2, S / 2 - (u[:, 1] - cy) * e], 1); N = p.get('nrm'); N = N @ R.T if N is not None else None
        for tri in p['tri']:
            a, b, c = X[tri]; dt = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
            if abs(dt) < 1e-9: continue
            x0, y0 = np.maximum(np.floor(np.min([a, b, c], 0)).astype(int), 0); x1, y1 = np.minimum(np.ceil(np.max([a, b, c], 0)).astype(int) + 1, S)
            if x0 >= x1 or y0 >= y1: continue
            yy, xx = np.mgrid[y0:y1, x0:x1] + .5; w1 = ((xx - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (yy - a[1])) / dt; w2 = ((b[0] - a[0]) * (yy - a[1]) - (xx - a[0]) * (b[1] - a[1])) / dt; w0 = 1 - w1 - w2; m = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
            if not m.any(): continue
            W = np.stack([w0, w1, w2], -1)[m]; z = W @ u[tri][:, 2]; sy, sx = np.nonzero(m); sy += y0; sx += x0; uv = W @ p['uv'][tri]; fx = (uv[:, 0] % 1) * tw - .5; fy = (uv[:, 1] % 1) * th - .5; ix, iy = np.floor(fx).astype(int), np.floor(fy).astype(int); q, r = (fx - ix)[:, None], (fy - iy)[:, None]
            cor = (T[iy % th, ix % tw] * (1 - q) + T[iy % th, (ix + 1) % tw] * q) * (1 - r) + (T[(iy + 1) % th, ix % tw] * (1 - q) + T[(iy + 1) % th, (ix + 1) % tw] * q) * r
            ok = (z > Z[sy, sx]) & (cor[:, 3] > 110)
            if not ok.any(): continue
            n = W @ N[tri] if N is not None else np.broadcast_to(np.cross(u[tri[1]] - u[tri[0]], u[tri[2]] - u[tri[0]]), (len(W), 3)); n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); n = np.where(n[:, 2:3] < 0, n * [1, 1, -1], n)
            l = (.62 + .62 * np.clip(n @ L, 0, 1) + .10 * np.clip(n[:, 1], 0, 1)) * luz; br = np.clip(n @ (L + [0, 0, 1]) / np.linalg.norm(L + [0, 0, 1]), 0, 1) ** 34 * 26
            C[sy[ok], sx[ok]] = (cor[:, :3] * l[:, None] + br[:, None])[ok]; Z[sy[ok], sx[ok]] = z[ok]; K[sy[ok], sx[ok]] = 1
    # escurecido de contato: quem está atrás ou embaixo de um vizinho próximo recebe menos luz
    if sombra and len(P) > 1:
        q = np.where(K > 0, Z, np.nan); f0, f1 = np.nanmin(q), np.nanmax(q); q = np.where(K > 0, (Z - f0) / max(1e-9, f1 - f0), 0); esc = f1 - f0; o = np.zeros_like(q)
        for raio, peso in ((S / 90, .5), (S / 34, .5)):
            g = lambda a: _borra(a, raio); m = g(q * K) / np.maximum(g(K), 1e-3); o += peso * np.clip((m - q) * esc * e / (raio * 1.6), 0, 1)
        # sombra projetada: a mesma profundidade deslocada na direção contrária à luz
        d = np.zeros_like(q)
        for k in range(1, 9): j = int(k * S / 150); h = np.pad(q * esc * e * K, ((j, 0), (int(j * .62), 0)))[:S, :S]; d = np.maximum(d, np.clip((h - q * esc * e - k * S / 150 * .75) / (S / 120), 0, 1))
        d = _borra(d, S / 200); C = C * (1 - sombra * np.clip(o * 1.15 + d * .55, 0, 1))[..., None]
    im = np.dstack([C * K[..., None], K * 255]).reshape(lado, 2, lado, 2, 4).mean((1, 3)); al = im[..., 3:] / 255; im[..., :3] = np.where(al > 0, im[..., :3] / np.maximum(al, 1e-6), 0)
    return Image.fromarray(np.clip(im, 0, 255).round().astype(np.uint8), 'RGBA')

def cena(chao, coisas, lado=1500, inclina=33, luz=1.3, parede=()):
    """Um lugar inteiro visto de frente (sala, loja, oficina), com sombra de contato em cada objeto.
    chao = blocos do cenário: bloco(...) + bloco(...)
    coisas = {nome: (modelo, x, z, giro)} no piso; {nome: (modelo, x, z, giro, altura, escala)} sobre um balcão ou na parede (esses, liste em parede para a sombra cair nela).
    Devolve (imagem, {nome: (x, y) do topo, em pontos da imagem}, função que dá a imagem só de um objeto, para o brilho de marcado).
    Metros: esteira 0,8 x 2,3; balcão 1 x 0,8. Uma luz só e o mesmo giro para irmãos; objeto em pé com a frente para quem olha."""
    from PIL import ImageFilter, ImageChops
    S, O = {}, {}
    for n, v in coisas.items(): m, x, z, g, y, e = (*v, *(0, None, 1.)[len(v) - 3:]); t = tamanho(m) * e; S[n] = coloca(m, x, t[1] / 2 + .03 if y is None else y, z, g, escala=e); O[n] = (x, t[1] + .03 if y is None else y + t[1] / 2, z)
    R = _gira(0, inclina) @ _gira(0); T = [p for q in S.values() for p in q]; V = np.vstack([p['pos'] for p in list(chao) + T]) @ R.T; mn, mx = V.min(0)[:2], V.max(0)[:2]; c = (mn + mx) / 2; r = (mx - mn).max() / 2; Q = (*(c - r), *(c + r)); foto_ = lambda P, l: retrato(P, lado, 0, inclina, l, 0, 0, quadro=Q); F = []
    for n, q in S.items():
        if len(coisas[n]) > 4 and coisas[n][4] is not None: continue
        y0 = min(p['pos'][:, 1].min() for p in q); al = np.ptp(np.concatenate([p['pos'][:, 1] for p in q]))
        for p in q:
            t = p['tri'][(p['pos'][p['tri']][:, :, 1] < y0 + .12 * al).any(1)]
            if len(t): F.append(dict(p, tri=t, pos=p['pos'] * [1, 0, 1] + [0, .035, 0], tex=Image.new('RGBA', (4, 4), (0, 0, 0, 255))))
    im = foto_(list(chao), luz); al = im.getchannel('A')
    def cai(m, passos):
        for d, b, k in passos: s = ImageChops.multiply(ImageChops.offset(m, d // 2, d).filter(ImageFilter.GaussianBlur(b)), al).point(lambda v: round(v * k)); im.alpha_composite(Image.merge('RGBA', [Image.new('L', im.size, v) for v in (16, 22, 46)] + [s]))
    if F: cai(foto_(F, 1).getchannel('A'), ((4, 3, .6), (11, 9, .34)))
    if parede: cai(foto_([p for n in parede for p in S[n]], 1).getchannel('A'), ((4, 2, .5), (7, 5, .3)))
    im.alpha_composite(foto_(T, luz)); b = im.getbbox(); e = lado / (2 * r); pt = {n: (np.array(v) @ R.T)[:2] for n, v in O.items()}
    return im.crop(b), {n: (float((v[0] - Q[0]) * e - b[0]), float((Q[3] - v[1]) * e - b[1])) for n, v in pt.items()}, lambda n: foto_(S[n], luz).crop(b)

def tabela(nome, filtros=()):
    """Linhas de uma tabela XML do jogo como dicionários."""
    b = dados(ts3.XML, ts3.fnv64(nome)); t = b.decode('utf-8', 'replace') if b else ''; linhas = [dict(re.findall(r'<([\w.]+)>([^<]*)</', l)) for l in re.findall(r'<(\w+)>\s*(?=<\w+>[^<]*</)(.*?)</\1>', t, re.S) for l in l[1:]]
    return [l for l in linhas if any(l.values()) and all(l.get(k, '').lower() == v.lower() for k, v in filtros)]

def pose(n):
    """'FishTuna@-90/6' -> (nome, giro, inclinação)."""
    n, _, z = n.partition('@'); z = [float(v) for v in z.split('/')] if z else [-28, 24]; return n, z[0], (z + [24])[1]
def _segura(a):
    try: q = pose(a[0]); f = foto(q[0], a[1], *q[1:]); return a[0], 'sai cinza, sem cor gravada no modelo: escolha outro objeto' if q[0].split('#')[0].split(':')[0] in SEM_COR else f
    except Exception as e: return a[0], str(e)
def folha(nomes, lado=160, colunas=8):
    indice()
    v = [(n, lado) for n in nomes if n]
    if __name__ == '__main__':
        with Pool(min(6, len(v))) as p: R = p.map(_segura, v)
    else: R = [_segura(q) for q in v]            # chamada de outro script: processos novos repetiriam esse script
    S = Image.new('RGB', (min(colunas, len(R)) * (lado + 8), (len(R) + colunas - 1) // colunas * (lado + 22)), (176, 206, 238)); d = ImageDraw.Draw(S)
    for i, (n, f) in enumerate(R):
        x, y = i % colunas * (lado + 8) + 4, i // colunas * (lado + 22) + 4
        if isinstance(f, str): print('sem foto:', n, '-', f)
        else: S.paste(f, (x, y), f)
        d.text((x, y + lado + 2), n[:26], fill=(11, 36, 110))
    return S

if __name__ == '__main__':
    c, a = (sys.argv + [''])[1], sys.argv[2:]; pasta = os.path.join(ts3.SAIDA, 'fotos'); os.makedirs(pasta, exist_ok=True); arq = lambda n: os.path.join(pasta, re.sub(r'[#:]', '_', n) + '.png')
    if c == 'indice': _indexa()
    elif c == 'achar' and a:
        for w in a[0].split(','): L = achar(w.strip()); print('%s: %d' % (w, len(L))); print('  ' + ', '.join(L[:60]))
    elif c == 'foto' and a: q = pose(a[0]); a[0] = q[0]; foto(q[0], int(a[1]) if len(a) > 1 else 512, *q[1:]).save(arq(a[0])); print('salvo em', arq(a[0]), *(['- AVISO: sem cor gravada no modelo, sai cinza. Escolha outro objeto'] if SEM_COR else []))
    elif c == 'folha' and a: p = os.path.join(pasta, 'folha.png'); folha(a[0].split(',')).save(p); print('salvo em', p)
    elif c == 'lugar' and a:
        foto(a[0], 1000, 30, 14).save(arq(a[0])); print('salvo em', arq(a[0])); T = {m['tex'] for m in malhas(a[0]) if isinstance(m['tex'], int)}; S = Image.new('RGB', (4 * 260, (len(T) + 3) // 4 * 280), (40, 44, 60)); d = ImageDraw.Draw(S)
        for i, t in enumerate(sorted(T)): f = textura(t).convert('RGB'); f.thumbnail((256, 256)); S.paste(f, (i % 4 * 260, i // 4 * 280)); d.text((i % 4 * 260 + 3, i // 4 * 280 + 262), indice()[0].get(t, hex(t))[-40:], fill='white')
        S.save(arq(a[0] + '_texturas')); print('salvo em', arq(a[0] + '_texturas'))
    elif c == 'tabela' and a:
        if not tabela(a[0]): b = dados(ts3.XML, ts3.fnv64(a[0])); q = a[0].lower()[:4]; sys.exit(f'"{a[0]}" ' + ('existe, mas não tem linhas' if b else 'não é uma tabela do jogo') + '. Parecidas: ' + (', '.join(n for n in sorted({indice()[0].get(k[2], '') for k in indice()[1] if k[0] == ts3.XML}) if q in n.lower() and tabela(n)) or 'nenhuma') + '. Tente também a atividade em vez do objeto (Fishing, não Fish)')
        ver = next((f[4:].split(',') for f in a[1:] if f.startswith('ver=')), None); L = tabela(a[0], [f.split('=', 1) for f in a[1:] if not f.startswith('ver=')])
        if not ver and len(L) > 3: print(f'{len(L)} linhas. Colunas: ' + ', '.join(dict.fromkeys(k for l in L for k in l)) + '\nTodas as linhas, só o que interessa: ver=Coluna,Coluna\nAmostra:'); L = L[:3]
        falta = [k for k in ver or [] if not any(k in l for l in L)]; falta and print('coluna que não existe: ' + ', '.join(falta)); tem = {indice()[0][i].lower() for i in indice()[2] if i in indice()[0]}
        for l in L:      # a tabela traz conteúdo de expansões que podem não estar instaladas
            m = [v.strip() for k, v in l.items() if k.lower().startswith('model') and v.strip() and v.strip().split('#')[0].lower() not in tem]
            print(' | '.join('%s=%s' % (k, v.strip()[:120] or '(vazio)') for k, v in l.items() if (k in ver if ver else v.strip())) + (f' | SEM MODELO INSTALADO: {m[0]}' if m else ''))
    else: print(__doc__)
