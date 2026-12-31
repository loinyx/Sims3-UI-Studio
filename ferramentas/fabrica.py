"""Fábrica de telas: você descreve O QUE a tela tem, ela monta com as molduras originais do jogo, já com encaixe,
espaço, folga para outros idiomas, item marcado e estados certos.

  python fabrica.py tela.json PASTA      desenho.package, desenho.png, ids.json e Ids.cs (constantes para o script do mod)
  python fabrica.py molduras             folha com todas as molduras e a área útil de cada uma
  python fabrica.py tema grocery         tema tirado das cores de um prédio ou objeto do jogo, com amostra

tela.json: {"nome": "horta", "id": "0x7E570000", "tema": "jogo" | "lugar:NOME" | {"moldura": "7a3423", "placa": "faf2d8", "acao": "e6a03c"},
  "partes": [{"moldura": "dialogo", "x": 0, "y": 0, "w": 420, "h": 380, "blocos": [BLOCO, ...]}, ...]}   duas partes = janela e tira de canto, por exemplo
BLOCO ("nome" vira o id no script; "peso" divide a altura que sobra; os que não esticam medem-se sozinhos):
  {"tipo": "titulo", "texto": "Horta", "foto": "objeto:apple"}
  {"tipo": "texto", "texto": "...", "alinhar": "e|c|d", "fonte": 10}
  {"tipo": "grade" | "lista", "nome": "plantas", "itens": [ITEM, ...], "colunas": 3, "mais": 40}      mais = rolagem; o número é o total de itens, e a barra sai do tamanho certo
  {"tipo": "ficha", "nome": "escolhida", "item": ITEM, "linhas": [["Raridade", "Incomum"], ...], "total": ["Uma colheita vale", "§27 a §45"]}      o detalhe do item marcado, em folha
  {"tipo": "cartaz", "nome": "escolhida", "item": ITEM}          um item só, grande
  {"tipo": "progresso", "nome": "colheita", "valor": 0.6, "texto": "3 de 5"}
  {"tipo": "faixas", "nome": "agenda", "colunas": ["Hoje", ...], "faixas": [{"nome": "Tomate", "de": 0, "ate": 3, "foto": F}]}
  {"tipo": "botoes", "botoes": [{"nome": "plantar", "texto": "Plantar", "dica": "...", "principal": true, "ligado": true}]}
  {"tipo": "abas", "abas": ["Hoje", "Tudo"], "ativa": 0, "blocos": [...]}
  {"tipo": "espaco", "nome": "descricao", "altura": 90}          lugar vago para um controle que o jogo preenche (ver adaptar.py); sem altura, estica
  {"tipo": "linha", "pesos": [2, 1], "blocos": [...]}   lado a lado;  {"tipo": "coluna", "blocos": [...]}   um embaixo do outro
ITEM: {"foto": "objeto:MODELO[#estado]" | "arquivo.png", "nome": "...", "sub": "2 dias", "valor": "§80", "texto": "só no cartaz",
  "nota": 3, "progresso": 0.6, "marcado": true, "falta": true}      falta = ainda não conseguiu: a mesma foto em silhueta, sempre com o nome
  Pose do modelo: "objeto:FishTuna@-90/6" (giro, inclinação). Peixe, ferramenta e carro se leem melhor de lado.
Não coube? Ela para e diz o que fazer, em vez de espremer. Para cenário e gesto próprios, use Tela(...) em Python e desenhe com c.pinta antes de c.grava().
"""
import colorsys, json, os, sys
import numpy as np
from PIL import Image, ImageDraw
import ts3, conferir, layout as _l
from montador import *
from contexto import Material
from montador import Cena

# nome: (peça, tamanho natural, dá para esticar?, áreas úteis ou None = medir, X, visto, para que serve). X e visto = distância até a direita e o topo (visto: até a base), medida nas telas do jogo que usam a peça
MOLDURAS = {
 'dialogo': ('99f7748c', 420, 360, 1, None, 0, 0, 'uma decisão rápida'), 'dialogo com visto': ('85dd0fa7', 477, 457, 1, None, 0, (68, 70, 56, 93, 56, 29), 'escolher e confirmar'),
 'janela': ('5f93a2af', 503, 480, 1, None, 0, 0, 'janela alta'), 'janela com x': ('04c6a16b', 451, 560, 1, None, (51, 18), 0, 'consulta que se fecha'), 'janela larga': ('163462cf', 777, 616, 1, None, 0, (65, 65, 48), 'agenda, diagrama'),
 'lateral': ('57b55d94', 409, 564, 1, None, (55, 35), 0, 'mexer e ver o mundo'), 'gaveta': ('3111de84', 407, 177, 1, None, 0, 0, 'consultar sem parar o jogo'), 'bloco': ('231d61de', 300, 120, 1, None, 0, 0, 'tira de canto'),
 'balao': ('500bc980', 279, 180, 1, None, 0, 0, 'explicação ligada a um ponto'), 'dourada': ('8c0ee51a', 459, 459, 1, None, 0, (67, 69, 56), 'fama e festa'), 'arvore': ('75059033', 644, 540, 1, None, 0, (73, 74, 56), 'relações'),
 'papel': ('29a847fa', 300, 230, 1, None, 0, 0, 'bilhete, cartaz, carta'), 'metal': ('0fa5948c', 870, 700, 0, [(70, 70, 730, 560)], 0, 0, 'tecnologia'),
 'album': ('5ee09e8f', 1024, 763, 0, [(125, 330, 245, 240), (395, 70, 515, 500)], 0, 0, 'lembranças, coleção'), 'passaporte': ('904a2fb6', 1085, 769, 0, [(152, 90, 350, 560), (562, 90, 340, 560)], 0, 0, 'registro pessoal'),
 'livro': ('ec00968a', 961, 628, 0, [(108, 52, 340, 510), (512, 52, 345, 510)], 0, 0, 'história, feitiço, aventura'), 'quadro': ('5f57bee8', 649, 649, 0, [(122, 124, 384, 384)], 0, 0, 'algo pendurado na parede'),
}

def area_util(im, folga=6, lim=9):
    """Maior retângulo liso e opaco da moldura: é onde cabe conteúdo sem encostar em curva nem quina."""
    k = 4; a = np.asarray(im.convert('RGBA')).astype(float); L = a[..., :3] @ [.299, .587, .114]; H, W = L.shape[0] // k, L.shape[1] // k
    L = L[:H * k, :W * k].reshape(H, k, W, k); A = a[:H * k, :W * k, 3].reshape(H, k, W, k).min((1, 3)); q = L.mean((1, 3)); g = np.zeros_like(q)
    g[1:] = np.abs(q[1:] - q[:-1]); g[:, 1:] = np.maximum(g[:, 1:], np.abs(q[:, 1:] - q[:, :-1])); ok = (A > 240) & (L.max((1, 3)) - L.min((1, 3)) < 2 * lim) & (g < lim); m = (0, 0, 0, 0, 0); alt = np.zeros(W, int)
    for y in range(H):
        alt = np.where(ok[y], alt + 1, 0); P = []
        for x in range(W + 1):
            c = int(alt[x]) if x < W else 0; i = x
            while P and P[-1][1] >= c: i, b = P.pop(); m = max(m, (b * (x - i), i, y - b + 1, x - i, b))
            P.append((i, c))
    return tuple(int(v) for v in (m[1] * k + folga, m[2] * k + folga, m[3] * k - 2 * folga, m[4] * k - 2 * folga))

# ---------- tema ----------
JOGO = dict(moldura=None, folha=None, acao=None, letra=NAVY, suave='163996', numero=NAVY, vazia='a9c3e2', barra='3fd04a')
def _hls(c): return colorsys.rgb_to_hls(*(hx(c) / 255))
def _hex(h, l, s): return '%02x%02x%02x' % tuple(round(255 * v) for v in colorsys.hls_to_rgb(h, l, s))
def VISTO(l): i = ts3.textura('e89ab064'); i = i.crop(i.getbbox()); z = l * .46 / max(i.size); return i.resize((round(i.width * z), round(i.height * z)), Image.LANCZOS)
def tema_de(cores):
    """Tema completo a partir de três cores: moldura (o material pesado), placa (o fundo claro) e ação (abas e botões). Garante leitura."""
    (hm, lm, sm), (hp, lp, sp), (ha, la, sa) = (_hls(cores[k]) for k in ('moldura', 'placa', 'acao')); sm, sp, sa = min(sm, .75), min(sp, .85), min(sa, .9); sm = max(sm, .06)
    placa = [_hex(hp, l, sp) for l in (.80, .855, .90, .94, .975)]; r = [_hex(hm, l, sm) for l in (.06, .15, .27, .40)]
    return dict(moldura=([0, .16, .34, .46, .56, .66, .76, .88, 1], r + placa), folha=([0, .3, .55, .74, .86, 1], [_hex(hm, .14, sm), _hex(hp, .42, sp * .6), _hex(hp, .70, sp * .7)] + placa[2:]),
                acao=([0, .25, .45, .62, .78, .92, 1], [_hex(ha, l, sa) for l in (.10, .24, .40, .56, .70, .82, .92)]), letra=_hex(hm, .13, max(sm, .3)), suave=_hex(hm, .27, max(sm * .8, .25)), numero=_hex(hm, .13, max(sm, .3)), vazia=_hex(hp, .68, sp * .45), barra=_hex(ha, .45, sa))
def cores_do_lugar(nome):
    """Moldura, placa e ação tiradas das texturas de um prédio ou objeto."""
    import objetos
    V = [np.asarray((t if isinstance(t, Image.Image) else objetos.textura(t)).convert('RGBA').resize((48, 48), Image.BOX)).reshape(-1, 4) for t in {id(m['tex']) if isinstance(m['tex'], Image.Image) else m['tex']: m['tex'] for m in objetos.malhas(nome)}.values()]
    v = np.concatenate(V).astype(float); v = v[v[:, 3] > 200][:, :3] / 255; H = np.array([colorsys.rgb_to_hls(*c) for c in v[:: max(1, len(v) // 6000)]]); h, l, s = H.T; viva = s * (1 - np.abs(2 * l - 1))
    def pico(w, evita=None):
        w = w.copy()
        if evita is not None: w[np.abs((h - evita + .5) % 1 - .5) < .07] = 0
        if w.sum() < 1e-6: return None
        b = np.bincount((h * 24).astype(int) % 24, w, 24); b = b + .5 * (np.roll(b, 1) + np.roll(b, -1)); m = (h * 24).astype(int) % 24 == b.argmax(); m &= w > 0; return (float(np.average(h[m], weights=w[m])), float(np.average(l[m], weights=w[m])), float(np.average(s[m], weights=w[m]))) if m.any() else None
    m = pico(viva * (1 - l) ** 2) or (.08, .25, .3); a = pico(viva ** 2, m[0]) or ((m[0] + .06) % 1, .5, .7); p = pico((l > .6) * (l < .97) * (1 - s * .5)) or (a[0], .9, .4)
    return dict(moldura=_hex(m[0], .30, max(m[2], .2)), placa=_hex(p[0], .92, min(p[2], .6)), acao=_hex(a[0], .55, max(a[2], .55)))
def tema(t):
    if t in (None, 'jogo'): return dict(JOGO)
    return tema_de(cores_do_lugar(t.split(':', 1)[1]) if isinstance(t, str) else t)

# ---------- medir ----------
FOLGA = 1.3      # tradução para outro idioma cresce até 30%
def mede(s, f): return conferir._fonte(f).getlength(s)
def linhas(s, f, w): return len(conferir.quebra(s, conferir._fonte(f), w / (FOLGA if any(q.isalpha() for q in s) else 1.04)))
def cabe(s, f, w, n): F_ = w / (FOLGA if any(q.isalpha() for q in s) else 1.04); return linhas(s, f, w) <= n and all(mede(p, f) <= F_ for p in s.split())
def alt(f, n=1): return round(f * 1.6 * n + 3)
class NaoCabe(SystemExit): pass
_F = {}
def foto(q, lado, cor=(16, 22, 46)):
    """(imagem com a sombra no chão, máscara só do objeto)"""
    import hashlib, pickle; p = ts3.saida('fotos', 'cache', hashlib.md5(repr((3, q, lado, cor, os.path.getmtime(q) if os.path.exists(q) else 0)).encode()).hexdigest())      # desenhar um modelo leva segundos: fica guardado
    if (q, lado, cor) not in _F and os.path.exists(p): _F[q, lado, cor] = pickle.load(open(p, 'rb'))
    if (q, lado, cor) not in _F:
        if q.startswith('objeto:'):
            import objetos; n, _, z = q[7:].partition('@'); z = [float(v) for v in z.replace('/', ',').split(',')] if z else [-28, 24]
            try: im = objetos.no_chao(n, max(160, min(512, lado * 3)), cor=cor, giro=z[0], inclina=(z + [24])[1])
            except ValueError as e: raise SystemExit(f'{e}. Parecidos: {", ".join(objetos.achar(n.split("#")[0][:5])[:8]) or "nenhum"}')
            if n.split('#')[0].split(':')[0] in objetos.SEM_COR: print(f'AVISO {n} sai cinza: escolha outro objeto')
        else: im = Image.open(q).convert('RGBA'); im = (im, im.getchannel('A'))
        _F[q, lado, cor] = im; pickle.dump(im, open(p, 'wb'))
    return _F[q, lado, cor]

class TelaPronta(Cena):
    def __init__(s, nome, pasta, w, h, id=0x7E570000, tema_='jogo'): super().__init__(nome, pasta, w, h, id); s.t = tema(tema_); s.ids = {}; s.placa = True
    def marca_id(s, nome, id): 
        if nome in s.ids: raise SystemExit(f'nome repetido na tela: {nome}')
        s.ids[nome] = '0x%08X' % id; return id
    def imagem(s, nome, im, x, y, visivel=True, foto=False):
        """Janela com imagem própria, que o script pode trocar ou esconder."""
        import re; n = f'{s.nome}_{re.sub(chr(92) + "W", "_", nome)}_{len(s.J)}' + ('_foto' if foto else ''); p = os.path.join(s.pasta, 'tex', n + '.png'); im.save(p); s.png[n] = p; s.J.append(_l.fundo(s._novo(), _l.R(round(x), round(y), *im.size), n, flags='0x00000013' if visivel else '0x00000012')); return s.marca_id(nome, s.id)
    def escreve(s, nome, x, y, w, h, t, f, al='e', cor=None): i = s.texto(x, y, w, h, t, f, al, cor or s.t['letra']); return s.marca_id(nome, i) if nome else i
    def janela(s, nome, x, y, w=None, h=None, dica='Fechar'):
        """Moldura da tabela MOLDURAS no lugar, já com o X no recorte dela. Devolve a área lisa (x, y, w, h), onde cabe conteúdo."""
        id, w0, h0, estica, A, x_, *_ = MOLDURAS[nome]; w, h = (w or w0, h or h0) if estica else (w0, h0); s.peca(id, x, y, w, h); x_ and s.fechar(x + w - x_[0], y + x_[1], s.t['acao'], dica); a = area_util(s.arte(id, w, h)); return (x + a[0], y + a[1], a[2], a[3])
    def objeto(s, nome, q, x, y, w, h, pe=True, falta=False):
        """Foto com sombra de contato, numa janela só. Todas com o mesmo peso para o olho: a fina cresce, a cheia encolhe.
        pe=True apoia no pé da área (grade); False centra na altura (linha de lista)."""
        cor = tuple(int(v * .5) for v in hx(s.t['letra'])); g, liso = foto(q, round(max(w, h)), cor); so = liso.point(lambda v: 255 * (v > 40)); b = so.getbbox(); bw, bh = b[2] - b[0], b[3] - b[1]; cheio = (np.asarray(so) > 0).sum() / (bw * bh)
        gb = g.getchannel('A').point(lambda v: 255 * (v > 24)).getbbox(); cai = max(0, gb[3] - b[3]) if pe else 0; pe_ = max(4, h * .07); z = min((h - 6) / (bh + cai), (w - 4) / bw, (h - 4 - (pe_ if pe else 0)) / bh, .76 * (w * h) ** .5 / (bw * bh * cheio) ** .5); pe_ = max(pe_, cai * z + 2); m = 8 + round(max(w, h) * .12); L = (round(w) + 2 * m, round(h) + 2 * m)      # m = folga para a sombra acabar dentro da imagem
        im = g.resize((round(g.width * z), round(g.height * z)), Image.LANCZOS); t = Image.new('RGBA', L); cy = L[1] - m - pe_ - bh * z / 2 if pe else L[1] / 2; t.paste(im, (round(L[0] / 2 - (b[0] + b[2]) / 2 * z), round(cy - (b[1] + b[3]) / 2 * z)))
        if falta:      # silhueta cheia, sem sombra: some o detalhe, fica o convite
            a = Image.new('L', L); z_ = liso.resize(im.size, Image.LANCZOS); a.paste(z_, (round(L[0] / 2 - (b[0] + b[2]) / 2 * z), round(cy - (b[1] + b[3]) / 2 * z))); t = Image.new('RGBA', L, tuple(int(v) for v in hx(s.t['suave']) * .45 + hx(s.t['vazia']) * .55) + (255,)); t.putalpha(a)
        s.imagem(nome, t, round(x) - m, round(y) - m, foto=q.startswith('objeto:')); s.det += [dict(tipo='silhueta' if falta else 'foto', nome=nome, area=[round(x), round(y), round(w), round(h)])]
    def estrelas(s, nome, n, x, y, l=11):
        g = Image.new('RGBA', (5 * (l + 2), l)); e = ts3.textura('bea4e53f')
        for k in range(5): g.alpha_composite(silhueta(e, tuple(int(v) for v in hx(s.t['suave'] if k < n else s.t['vazia'])), l * 4, l * 4, l * 4).resize((l, l), Image.BOX), (k * (l + 2), 0))
        s.imagem(nome, g, x, y)
    def barra(s, nome, v, x, y, w, h=11):
        def f(t):
            d = t.caixa(0, 0, w, h, h / 2); t.pinta(hx(s.t['letra']), .55 * t.cob(d)); t.pinta(hx(s.t['vazia']), t.cob(d - 1))
            if v > 0: d = t.caixa(0, 0, max(h, w * v), h, h / 2); c = s.t['barra']; H_, L_, S_ = _hls(c); t.pinta(ramp(t.Y / h, [0, .25, .6, 1], [_hex(H_, min(.92, L_ + .25), S_), _hex(H_, min(.85, L_ + .12), S_), c, _hex(H_, L_ * .72, S_)]), t.cob(d - 1.2))
        t = Tela(round(w), h); f(t); s.imagem(nome, t.imagem(), x, y)

    # ---------- blocos: natural(b, w) = altura fixa ou None se estica; poe(b, x, y, w, h) ----------
    def natural(s, b, w):
        k = b['tipo']
        if k == 'titulo': return 56 if b.get('foto') else 34
        if k == 'texto': f = b.get('fonte', 10); return alt(f, linhas(b['texto'], f, w))
        if k == 'progresso': return 11 + (alt(10) + 3 if b.get('texto') else 0)
        if k == 'botoes': return 40
        if k == 'espaco': return b.get('altura')
        if k in ('linha', 'coluna'):
            N = [s.natural(q, w) for q in b['blocos']]
            return None if None in N else max(N) if k == 'linha' else sum(N) + 10 * (len(N) - 1)
    def coluna(s, B, x, y, w, h):
        N = [s.natural(b, w) for b in B]; livre = h - sum(n or 0 for n in N) - 10 * (len(B) - 1); P = sum(b.get('peso', 1) for b, n in zip(B, N) if n is None)
        if livre < (60 if P else 0): raise NaoCabe(f'faltam {60 - livre:.0f} de altura nesta parte: aumente "h", tire um bloco ou divida em abas')
        for b, n in zip(B, N): n = n if n is not None else livre * b.get('peso', 1) / P; s.poe(b, x, y, w, n); y += n + 10
    def poe(s, b, x, y, w, h):
        x, y, w, h = round(x), round(y), round(w), round(h); getattr(s, 'b_' + b['tipo'])(b, x, y, w, h)
    def b_coluna(s, b, x, y, w, h): s.coluna(b['blocos'], x, y, w, h)
    def b_linha(s, b, x, y, w, h):
        P = b.get('pesos', [1] * len(b['blocos'])); u = (w - 14 * (len(P) - 1)) / sum(P)
        for q, p in zip(b['blocos'], P): n = s.natural(q, u * p); d = 31 if not n and q['tipo'] in ('ficha', 'grade', 'lista', 'cartaz') and any(v['tipo'] == 'abas' for v in b['blocos']) else 0; s.poe({**q, 'relevo': True} if d and q['tipo'] == 'ficha' else q, x, y + d + ((h - n) / 2 if n and h > n else 0), u * p, n or h - d); x += u * p + 14      # d = altura das abas
    def b_titulo(s, b, x, y, w, h):
        if b.get('foto'): s.peca('5f5a0e99', x, y + 1, 54, 54, s.t['folha']); s.objeto(b.get('nome', 'titulo') + '.foto', b['foto'], x + 7, y + 8, 40, 40, False); s.det[-2]['dentro'] = s.det[-1]['area']; x += 64; w -= 64
        f = next((f for f in (15, 13, 12) if cabe(b['texto'], f, w, 1)), None)
        if not f: raise NaoCabe(f'título longo demais: "{b["texto"]}"')
        if b.get('sub'): s.escreve(b.get('nome', 'titulo'), x, y + 6, w, alt(f), b['texto'], f); s.escreve(b.get('nome', 'titulo') + '.sub', x, y + 6 + alt(f), w, alt(10), b['sub'], 10, cor=s.t['suave'])
        else: s.escreve(b.get('nome', 'titulo'), x, y, w, h, b['texto'], f)
    def b_texto(s, b, x, y, w, h): s.escreve(b.get('nome'), x, y, w, h, b['texto'], b.get('fonte', 10), b.get('alinhar', 'e'), s.t['suave' if b.get('suave') else 'letra'])
    def b_espaco(s, b, x, y, w, h): s.marca_id(b['nome'], 0); s.ids[b['nome']] = [x, y, w, h]
    def b_progresso(s, b, x, y, w, h):
        s.barra(b['nome'], b['valor'], x, y, w); b.get('texto') and s.escreve(b['nome'] + '.texto', x, y + 14, w, alt(10), b['texto'], 10, cor=s.t['suave'])
    def b_botoes(s, b, x, y, w, h):
        B = b['botoes']; L = [max(84, mede(q['texto'], 12 if q.get('principal') else 10) * FOLGA + 34) for q in B]
        if sum(L) + 10 * (len(L) - 1) > w: raise NaoCabe('os botões não cabem lado a lado: palavras mais curtas, ou menos botões')
        if len(B) == 1 and B[0].get('principal'): L[0] = max(L[0], min(w, 200)); x += (w - L[0]) / 2; vao = 0
        else: vao = (w - sum(L)) / max(1, len(B) - 1)
        for q, l in zip(B, L):
            p = q.get('principal'); a = 38 if p else 29; x, l, Y = round(x), round(l), round(y + (h - a) / 2); tom = s.t['acao']
            if tom:      # fora do azul: berço no material, e o secundário na mesma luz, quase sem cor
                s.comp(Material('papel').berco(l, a), x, Y)
                if not p and len(B) > 1: tom = (tom[0], ['%02x%02x%02x' % tuple(int(v) for v in hx(k) * .4 + (hx(k) @ [.299, .587, .114]) * .54) for k in tom[1]])
            s.marca_id(q['nome'], s.botao(x, Y, l, a, q['texto'], q.get('dica', q['texto']), 12 if p else 10, q.get('ligado', True), tom, s.t['letra'])); x += l + vao
    def b_abas(s, b, x, y, w, h):
        A = b['abas']; a = b.get('ativa', 0); l = round(min(150, max(max(mede(n, 10) * FOLGA for n in A) + 24, 88)))
        if l * len(A) + 10 > w: raise NaoCabe('abas demais para a largura: junte categorias ou aumente "w"')
        for i in range(len(A)): i != a and s.peca('d88f30e4', x + 10 + i * (l + 1), y, l, 43, s.t['acao'])
        s.peca('1d22a854', x, y + 31, w, h - 31, s.t['folha']); s.peca('60920c1f', x + 10 + a * (l + 1), y, l, 43, s.t['folha'])
        for i, n in enumerate(A): s.escreve(None, x + 16 + i * (l + 1), y + 2, l - 12, 28, n, 10, 'c', s.t['letra' if i == a else 'suave'] if not s.t['acao'] else s.t['letra']); s.marca_id(f'{b.get("nome", "aba")}.{i}', s.zona(x + 10 + i * (l + 1), y, l, 32, n))
        s.coluna(b['blocos'], x + 14, y + 45, w - 28, h - 59)
    def _marca(s, nome, x, y, w, h, on): s.imagem(nome, s.arte('1d22a854', round(w), round(h), s.t['folha']), x, y, bool(on))
    def _area(s, b, x, y, w, h):
        if s.placa: s.peca('766f8cac', x, y, w, h, s.t['folha'] and TONS_CLARO(s.t))
        return (w - 24) if b.get('mais') else w
    def b_grade(s, b, x, y, w, h):
        I = b['itens']; W = s._area(b, x, y, w, h); n = len(I); op = []
        for c in ([b['colunas']] if b.get('colunas') else range(1, 9)):
            r = -(-n // c); cw, ch = (W - 8) // c, (h - 8) // r; tw = cw - 24
            f = next((f for f in (11, 10, 9) if all(cabe(i.get('nome', ''), f, tw, 2) for i in I)), None)
            if not f: continue
            nl = max(linhas(i.get('nome', ''), f, tw) for i in I); tx = alt(f, nl) + (alt(10) if any(i.get('valor') or i.get('sub') for i in I) else 0) + (14 if any('nota' in i for i in I) else 0); fh = ch - tx - 18
            if fh < 34 or any(mede(i.get('sub', ''), 9) * FOLGA + mede(i.get('valor', ''), 11) + 8 > tw for i in I): continue
            op.append((abs(np.log((cw / ch))) + (r * c - n) * .06, c, r, cw, ch, f, nl, fh))
        if not op:
            C = []
            for c in ([b['colunas']] if b.get('colunas') else range(1, 9)):
                f = next((f for f in (11, 10, 9) if all(cabe(i.get('nome', ''), f, (W - 8) // c - 24, 2) for i in I)), None)
                if f: C.append((-(-n // c) * (alt(f, max(linhas(i.get('nome', ''), f, (W - 8) // c - 24) for i in I)) + (alt(10) if any(i.get('valor') or i.get('sub') for i in I) else 0) + (14 if any('nota' in i for i in I) else 0) + 53) + 8, c))
            C = [q for q in C if q[0] > h]; raise NaoCabe(f'{n} itens não cabem legíveis em {w}x{h}: ' + (f'com {min(C)[1]} colunas a grade pede {min(C)[0]} de altura (faltam {min(C)[0] - h}); aumente "h" da parte ou mostre menos itens' if C else 'nomes ou valores não cabem nesta largura: menos colunas, parte mais larga ou "lista"'))
        _, c, r, cw, ch, f, nl, fh = min(op); fh = min(fh, cw * .85); sob = (ch - 18 - fh - alt(f, nl) - (alt(10) if any(i.get('valor') or i.get('sub') for i in I) else 0) - (14 if any('nota' in i for i in I) else 0)) / 2; dx = (W - c * cw) // 2; dy = (h - r * ch) // 2; N = b['nome']
        for k, i in enumerate(I):
            X, Y = x + dx + k % c * cw, y + dy + k // c * ch; q = f'{N}.{k}'; s._marca(q + '.marca', X + 2, Y + 2, cw - 4, ch - 4, i.get('marcado')); na = max(linhas(v.get('nome', ''), f, cw - 24) for v in I[k // c * c:k // c * c + c]); T = Y + 7 + sob + (alt(f, nl) - alt(f, na)) / 2      # na = linhas do nome nesta fila: fila de nome curto não abre buraco
            if i.get('foto'): s.objeto(q + '.foto', i['foto'], X + 6, T, cw - 12, fh - 5, falta=i.get('falta'))
            T += fh
            if 'nota' in i: s.estrelas(q + '.nota', i['nota'], X + (cw - 63) / 2, T + 1); T += 14
            ni = linhas(i.get('nome', ''), f, cw - 24); ve = len(conferir.quebra(i.get('nome', ''), conferir._fonte(f), cw - 24)); s.escreve(q + '.nome', X + 12, T + alt(f, na) - alt(f, ni) + (alt(f, ni) - alt(f, ve)) / 2, cw - 24, alt(f, ni), i.get('nome', ''), f, 'c'); T += alt(f, na)
            if i.get('sub') and i.get('valor'): m = round(mede(i['sub'], 9) * FOLGA + 4); s.escreve(q + '.sub', X + 12, T, m, alt(10), i['sub'], 9, cor=s.t['suave']); s.escreve(q + '.valor', X + 12 + m, T, cw - 24 - m, alt(10), i['valor'], 11, 'd', s.t['numero'])
            elif i.get('sub') or i.get('valor'): s.escreve(q + ('.sub' if i.get('sub') else '.valor'), X + 12, T, cw - 24, alt(10), i.get('sub') or i['valor'], 11 if i.get('valor') else 9, 'c', s.t['numero'])
            s.marca_id(q, s.zona(X + 2, Y + 2, cw - 4, ch - 4, i.get('dica', i.get('nome', ''))))
        if b.get('mais'): s.rolagem(x + W + 2, y + 2, h - 4, s.t['acao'], tam=.45 if b['mais'] is True else max(.12, min(1, n / b['mais'])))
    def b_lista(s, b, x, y, w, h):
        I = b['itens']; W = s._area(b, x, y, w, h); n = len(I); rh = min(76, (h - 8) // n); vw = max([mede(i.get('valor', ''), 12) * 1.05 for i in I]) + 6; fw = min(rh - 6, 58) if any(i.get('foto') for i in I) else 0; tw = W - fw - vw - 34
        dois = any(i.get('sub') or 'nota' in i or 'progresso' in i for i in I); f = next((f for f in (12, 11, 10) if rh >= alt(f) + (28 if dois else 8) and all(cabe(i.get('nome', ''), f, tw, 1) for i in I)), None)
        if not f: raise NaoCabe(f'{n} linhas não cabem legíveis em {w}x{h}: mostre menos com "mais": true, ou encurte os nomes')
        dy = (h - n * rh) / 2; N = b['nome']
        for k, i in enumerate(I):
            Y = y + dy + k * rh; q = f'{N}.{k}'; X = x + 8; s._marca(q + '.marca', x + 3, Y + 1, W - 6, rh - 2, i.get('marcado'))
            if i.get('foto'): s.objeto(q + '.foto', i['foto'], X, Y + (rh - fw) / 2, fw, fw, False, i.get('falta'))
            X += fw + 8 if fw else 4; a = alt(f) + (17 if dois else 0); T = Y + (rh - a) / 2; s.escreve(q + '.nome', X, T, tw, alt(f), i.get('nome', ''), f); T += alt(f)
            if 'progresso' in i: s.barra(q + '.progresso', i['progresso'], X, T + 3, round(tw * (.5 if i.get('sub') else .95))); sx = X + tw * .5 + 8
            elif 'nota' in i: s.estrelas(q + '.nota', i['nota'], X, T + 3); sx = X + 73
            else: sx = X
            if i.get('sub'):
                if not cabe(i['sub'], 9, X + tw - sx, 1): raise NaoCabe(f'"{i["sub"]}" não cabe na linha: encurte')
                s.escreve(q + '.sub', sx, T, X + tw - sx, 17, i['sub'], 9, cor=s.t['suave'])
            if i.get('valor'): s.escreve(q + '.valor', x + W - vw - 12, Y, vw, rh, i['valor'], 12, 'd', s.t['numero'])
            s.marca_id(q, s.zona(x + 3, Y + 1, W - 6, rh - 2, i.get('dica', i.get('nome', ''))))
        if b.get('mais'): s.rolagem(x + W + 2, y + 2, h - 4, s.t['acao'], tam=.45 if b['mais'] is True else max(.12, min(1, n / b['mais'])))
    def b_cartaz(s, b, x, y, w, h):
        i, q = b['item'], b['nome']; deitado = w > h * 1.5; tw = w * .56 - 10 if deitado else w; f = next((f for f in (18, 15, 13, 12) if cabe(i['nome'], f, tw, 2)), 12); L = [('nome', i['nome'], f, 'letra')] + [(k, i[k], g, c) for k, g, c in (('texto', 11, 'suave'), ('sub', 11, 'suave'), ('valor', 18, 'numero')) if i.get(k)]
        A = [alt(g, linhas(t, g, tw)) for _, t, g, _ in L]; tot = sum(A) + 6 * (len(A) - 1) + (24 if 'nota' in i else 0); fh = h if deitado else h - tot - 8
        if fh < 60 or tot > h: raise NaoCabe(f'o cartaz de "{i["nome"]}" precisa de mais altura (ou texto menor)')
        fh = min(fh, 260); Y = y + (h - (max(tot, 0) if deitado else tot + 8 + fh)) / 2; X = x; al = 'c'
        if deitado: s.objeto(q + '.foto', i['foto'], x, y + (h - min(h, w * .42)) / 2, w * .42, min(h, w * .42)); X = x + w * .44; al = 'e'
        else: s.objeto(q + '.foto', i['foto'], x + (w - min(w, fh * 1.3)) / 2, Y, min(w, fh * 1.3), fh); Y += fh + 8
        for (k, t, g, c), a in zip(L, A):
            s.escreve(f'{q}.{k}', X, Y, tw, a, t, g, al, s.t[c]); Y += a + 6
            if k == 'nome' and 'nota' in i: s.estrelas(q + '.nota', i['nota'], X + (0 if deitado else (tw - 80) / 2), Y, 14); Y += 24
    def b_ficha(s, b, x, y, w, h):
        """Folha com um item: foto, nome, linhas de rótulo e valor, e o número que importa no pé."""
        i, q, L, tt = b['item'], b['nome'], b.get('linhas', []), b.get('total'); s.peca('1d22a854', x, y, w, h, s.t['folha']) if b.get('relevo') else s.peca('766f8cac', x, y, w, h, s.t['folha'] and TONS_CLARO(s.t)); X, W = x + 14, w - 28
        f = next((f for f in (15, 13, 12, 11) if cabe(i['nome'], f, W, 2)), None); fv = next((v for v in (15, 13, 12, 11) if tt and cabe(tt[1], v, W, 1)), 11)
        ruim = next((r for r in L if (mede(r[0], 10) + mede(r[1], 11)) * FOLGA + 10 > W), None)
        if not f or ruim: raise NaoCabe(f'a ficha tem {w} de largura e "{" ".join(ruim) if ruim else i["nome"]}" não cabe com folga' + (f' (precisa de {(mede(ruim[0], 10) + mede(ruim[1], 11)) * FOLGA + 39:.0f})' if ruim else '') + ': alargue a parte (ou "pesos") ou encurte')
        hn = alt(f, linhas(i['nome'], f, W)); hs = alt(10) if i.get('sub') else 0; ht = alt(10) + alt(fv) + 14 if tt else 0; rl = 30; fh = min(h - 28 - hn - hs - rl * len(L) - ht - 14, W * .85); bx = foto(i['foto'], 200, tuple(int(v * .5) for v in hx(s.t['letra'])))[1].point(lambda v: 255 * (v > 40)).getbbox(); fh = max(min(fh, 60), min(fh, W * (bx[3] - bx[1]) / (bx[2] - bx[0]) * 1.15 + 16))      # objeto deitado não deixa buraco em cima
        if fh < 60: raise NaoCabe(f'faltam {60 - fh:.0f} de altura na ficha: aumente "h" ou tire uma linha')
        sobra = h - 28 - fh - 14 - hn - hs - rl * len(L) - ht; Y = y + 14 + sobra / 3; lf = min(W, fh * 1.3); s.objeto(q + '.foto', i['foto'], X + (W - lf) / 2, Y, lf, fh, falta=i.get('falta')); Y += fh + 14
        s.escreve(q + '.nome', X, Y, W, hn, i['nome'], f, 'c'); Y += hn
        if hs: s.escreve(q + '.sub', X, Y, W, hs, i['sub'], 10, 'c', s.t['suave']); Y += hs
        Y += sobra / 3
        for k, (r, v) in enumerate(L):
            m = round(W * mede(r, 10) / (mede(r, 10) + mede(v, 11))); s.escreve(f'{q}.rotulo.{k}', X, Y, m, rl, r, 10, cor=s.t['suave']); s.escreve(f'{q}.valor.{k}', X + m, Y, W - m, rl, v, 11, 'd'); Y += rl
            s.peca('ce94bff5', X, Y - 1, W, 1, s.t['folha'])
        if tt: Y = y + h - 14 - alt(10) - alt(fv); s.escreve(q + '.total.rotulo', X, Y, W, alt(10), tt[0], 10, 'c', s.t['suave']); s.escreve(q + '.total', X, Y + alt(10), W, alt(fv), tt[1], fv, 'c', s.t['numero'])
    def b_faixas(s, b, x, y, w, h):
        C, F_ = b['colunas'], b['faixas']; s._area(b, x, y + 24, w, h - 24); cw = w / len(C); rh = min(64, (h - 32) / max(1, len(F_)))
        if rh < 34 or not all(cabe(c, 10, cw - 6, 1) for c in C): raise NaoCabe('faixas demais ou colunas estreitas: menos dias, ou uma parte maior')
        for k, c in enumerate(C): s.escreve(f'{b["nome"]}.coluna.{k}', x + k * cw + 3, y, cw - 6, 22, c, 10, 'c', s.t['suave']); k and s.peca('ce94bff5', x + k * cw, y + 26, 1, h - 28, s.t['folha'])
        for k, f in enumerate(F_):
            X, Y, W, q = x + f['de'] * cw + 4, y + 28 + k * rh, (f['ate'] - f['de']) * cw - 8, f'{b["nome"]}.{k}'; fh = rh - 6; s._marca(q + '.marca', X, Y, W, fh, True); p = min(fh - 6, 44) if f.get('foto') and W > 90 else 0
            if p: s.objeto(q + '.foto', f['foto'], X + 4, Y + (fh - p) / 2, p, p, False)
            n = 2 if fh >= alt(10, 2) else 1
            if not cabe(f['nome'], 10, W - p - 14, n): raise NaoCabe(f'"{f["nome"]}" não cabe na faixa: encurte o nome ou alargue a parte')
            s.escreve(q + '.nome', X + p + 8, Y, W - p - 14, fh, f['nome'], 10); s.marca_id(q, s.zona(X, Y, W, fh, f.get('dica', f['nome'])))

    def parte(s, p, cenario=None):
        id, w0, h0, estica, A, x_, visto, _ = MOLDURAS[p.get('moldura', 'dialogo')]
        if p.get('moldura') == 'dourada' and s.t['moldura']: raise SystemExit('a moldura dourada já tem cor própria: use o tema "jogo" nela, ou escolha "dialogo com visto" para trocar a cor')
        w, h, x, y = p.get('w', w0), p.get('h', h0), p.get('x', 0), p.get('y', 0)
        if not estica: k = min(w / w0, h / h0); w, h = round(w0 * k), round(h0 * k); im = ts3.textura(id).resize((w, h), Image.LANCZOS)
        else: q = ts3.textura(id); im = (ts3.encolhe if w < q.width or h < q.height else ts3.estica)(q, w, h)
        A = [area_util(im)] if A is None else [tuple(round(v * k) for v in a) for a in A]
        if p.get('tema', True) and s.t['moldura'] and estica and p.get('moldura') != 'papel': im = vestir(im, s.t['moldura'])
        if p.get('moldura') == 'quadro': q = A[0]; s.pinta(x + q[0] - 14, y + q[1] - 14, q[2] + 42, q[3] + 42, lambda t: t.pinta(ramp(t.Y, [y + q[1], y + q[1] + 40], ['cfd8e2', 'eef4fa'] if not s.t['folha'] else s.t['folha'][1][-3:-1]), 1.))
        s.cola(im, x, y); cenario and cenario(s); B = p['blocos']; s.placa = estica and p.get('moldura') not in ('papel', 'balao')   # papel já é o fundo claro
        if not estica and p.get('moldura') != 'quadro' and s.t['folha']: s.t['suave'] = s.t['letra']; s.t['vazia'] = _hex(_hls(s.t['vazia'])[0], .52, _hls(s.t['vazia'])[2])   # papel manchado pede tinta escura
        if len(A) > 1 and not isinstance(B[0], list): raise SystemExit(f'a moldura "{p["moldura"]}" tem {len(A)} páginas: "blocos" é uma lista por página, [[...], [...]]')
        for a, b in zip(A, B if isinstance(B[0], list) else [B]): s.coluna(b, x + a[0], y + a[1], a[2], a[3])
        if visto: n = p.get('visto', 'Pronto'); s.marca_id(p.get('nome', 'parte') + '.visto', s.botao(x + w - visto[0], y + h - visto[1], visto[2], visto[2], None, n, peca='7a91827e', tom=s.t['acao'], icone=VISTO(visto[2])))
        if visto and len(visto) > 3: i = ts3.textura('a11c98cf'); i = vestir(i, ([0, .5, 1], ['b9a27c', 'efe2c6', 'fffaf0'])) if s.t['acao'] else i; s.marca_id(p.get('nome', 'parte') + '.fechar', s.botao(x + w - visto[3], y + h - visto[4], visto[5], visto[5], None, p.get('fechar', 'Cancelar'), peca='ea7394e8', tom=s.t['acao'], icone=i))      # a bolinha menor nunca fica vazia
        if x_: s.marca_id(p.get('nome', 'parte') + '.fechar', s.fechar(x + w - x_[0], y + x_[1], s.t['acao']))
    def grava(s):
        json.dump(s.ids, open(os.path.join(s.pasta, 'ids.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False); import re
        open(os.path.join(s.pasta, 'Ids.cs'), 'w', encoding='utf-8').write('// Gerado pela fábrica. Os nomes são os da descrição da tela.\npublic static class Ids_' + re.sub(r'\W', '_', s.nome) + '\n{\n' + ''.join(f'    public const uint k_{re.sub(chr(92) + "W", "_", n)} = {i};\n' for n, i in s.ids.items() if isinstance(i, str)) + '}\n'); return super().grava()

def TONS_CLARO(t):
    """A área branca do jogo na pele do tema: a cor mais clara da placa."""
    c = t['folha'][1][-1]; return ([0, 1], [t['folha'][1][-2], c])

def monta(d, pasta, antes=None):
    """d = a descrição (dicionário). antes(c) = função sua que desenha cenário entre a moldura da primeira parte e o conteúdo."""
    P = d['partes']; tam = lambda p: (p.get('x', 0) + p.get('w', MOLDURAS[p.get('moldura', 'dialogo')][1]), p.get('y', 0) + p.get('h', MOLDURAS[p.get('moldura', 'dialogo')][2]))
    c = TelaPronta(d['nome'], pasta, max(tam(p)[0] for p in P) + 4, max(tam(p)[1] for p in P) + 4, int(str(d.get('id', '0x7E570000')), 0), d.get('tema', 'jogo'))
    for i, p in enumerate(P): c.parte(p, antes if i == 0 else None)
    c.grava(); return c

def teste():
    """Conteúdo de tamanhos variados em molduras diferentes: nada pode estourar, e o que não cabe precisa avisar."""
    import tempfile, acabamento
    I = [{'nome': n, 'sub': '3 dias', 'valor': '§120', 'nota': 3, 'marcado': k == 1} for k, n in enumerate(('Alho', 'Tomate da estação', 'Flor', 'Batata', 'Uva', 'Limão'))]
    for t in ('jogo', {'moldura': '7a3423', 'placa': 'faf2d8', 'acao': 'e6a03c'}):
        for m, B in (('janela', [{'tipo': 'titulo', 'texto': 'Horta'}, {'tipo': 'lista', 'nome': 'p', 'itens': I[:4]}, {'tipo': 'botoes', 'botoes': [{'nome': 'b', 'texto': 'Plantar', 'principal': True}]}]), ('janela', [{'tipo': 'ficha', 'nome': 'f', 'item': {'foto': 'objeto:apple#foodWhole', 'nome': 'Maçã', 'falta': True}, 'linhas': [['Raridade', 'Incomum'], ['Cada um', '§9']], 'total': ['Vale', '§27 a §45']}]), ('lateral', [{'tipo': 'grade', 'nome': 'p', 'itens': I[:4], 'mais': 40}])):
            with tempfile.TemporaryDirectory() as d:
                c = monta({'nome': 'teste', 'tema': t, 'partes': [{'moldura': m, 'blocos': B}]}, d); r = conferir.abrir(os.path.join(d, 'desenho.package')); v = conferir.erros(r) + [a for a in conferir.avisos(r) if 'paleta' not in a and 'painéis do jogo não usam' not in a] + acabamento.acabamento(r); assert not v, (m, t, v)
    import objetos; g = np.asarray(objetos.no_chao('apple#foodWhole', 256, inclina=35)[0].getchannel('A')); assert max(g[0].max(), g[-1].max()) < 24, 'sombra cortada na borda da foto'
    for w in range(300, 420, 12):      # nome no limite da largura: nunca pode virar defeito que a própria fábrica criou
        with tempfile.TemporaryDirectory() as d:
            monta({'nome': 'limite', 'partes': [{'moldura': 'janela', 'w': w + 60, 'h': 420, 'blocos': [{'tipo': 'grade', 'nome': 'p', 'colunas': 2, 'itens': [{'nome': n, 'valor': '§18 a §54'} for n in ('Fruta Flambada', 'Fruto da Vida', 'Uva', 'Alho')]}]}]}, d); r = [x for x in acabamento.espaco(conferir.abrir(os.path.join(d, 'desenho.package'))) if 'encostam' in x or 'mesma linha' in x]; assert not r, (w, r)
    try: TelaPronta('x', tempfile.gettempdir(), 90, 90).b_grade({'nome': 'p', 'itens': I}, 0, 0, 90, 90); assert 0
    except NaoCabe: pass
    print('fábrica em ordem')

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); a = sys.argv[1:]
    if a == ['--teste']: teste()
    elif a == ['molduras']:
        S = Image.new('RGB', (1500, 1260), (150, 160, 170)); d = ImageDraw.Draw(S)
        for i, (n, (id, w, h, e, A, *_, u)) in enumerate(MOLDURAS.items()):
            im = ts3.estica(ts3.textura(id), w, h); D = ImageDraw.Draw(im); [D.rectangle([q[0], q[1], q[0] + q[2], q[1] + q[3]], outline=(230, 40, 40, 255), width=4) for q in A or [area_util(im)]]; im.thumbnail((285, 270)); x, y = i % 5 * 298 + 6, i // 5 * 312 + 4; S.paste(im, (x, y + 28), im); d.text((x, y), f'{n}: {u}', fill=(11, 36, 110), font=conferir._fonte(9)); d.text((x, y + 14), f'{w}x{h}' + ('' if e else ', só amplia por igual'), fill=(40, 50, 90), font=conferir._fonte(9))
        p = ts3.saida('folhas', 'molduras.png'); S.save(p); print('salvo em', p)
    elif a[:1] == ['tema'] and len(a) > 1: print(cores_do_lugar(a[1]))
    elif len(a) == 2: c = monta(json.load(open(a[0], encoding='utf-8')), a[1]); print('pronto:', os.path.join(a[1], 'desenho.png'), f'({len(c.ids)} janelas com nome em ids.json)')
    else: sys.exit(__doc__)
