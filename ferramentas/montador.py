"""Monta uma tela com as peças originais do jogo e grava o pacote de desenho e a imagem.

  from montador import *
  c = Cena('ideia_a', 'alternativas/A', 700, 520, 0x7E570000)      nome, pasta, tamanho, primeiro id (único em cada tela)
  c.peca('id', x, y, w, h, tom=None)     peça original, esticada como o jogo estica; tom = pele de vestir()
  c.pinta(x, y, w, h, fn)                desenho seu: fn recebe uma Tela do escultor já nessa posição
  c.foto(imagem, cx, base, lado)         objeto apoiado em y=base, com sombra de contato
  c.texto(x, y, w, h, 'nome', 10, 'e')   e esquerda, c centro, d direita
  c.botao(x, y, w, h, 'Aceitar', 'dica') botão largo do jogo; peca= troca a peça, icone= põe um desenho
  c.quadro(x, y, 54, imagem)             ícone centrado no quadro de retrato do jogo
  c.comp(im, x, y)                       peça de contexto.py;  c.botao_de(material, x, y, w, h, 'Aceitar', 'dica', 11, principal)
  c.redondo_de(material, x, y, lado, 'dica', icone)
  c.zona(x, y, w, h, 'dica')             área clicável sem desenho próprio
  c.rolagem(x, y, h)                     setas, trilho e barra originais
  c.fechar(x, y)                         o X de 32x32 (numa janela da fábrica use c.janela, que já põe no recorte)
  c.apoiado(objeto, x, y, w, h)          modelo de pés finos ou base irregular, com a sombra presa a cada pé
  c.grava()                              desenho.package e desenho.png na pasta

A ordem das chamadas é a ordem das camadas. As funções não escolhem posições: a montagem é sua, a partir de "ts3.py caminho".
"""
import json, os
import numpy as np
from PIL import Image
import ts3, conferir, layout as _l
from escultor import *
from contexto import acende
NAVY = '0b246e'

class Cena:
    def __init__(s, nome, pasta, w, h, id):
        s.nome, s.pasta, s.w, s.h, s.id, s.id0, s.im, s.J, s.png = nome, pasta, w, h, id, id, Image.new('RGBA', (w, h)), [], {}; s.det = []      # det = peças coladas no fundo, para o portão de detalhes achar
        os.makedirs(os.path.join(pasta, 'tex'), exist_ok=True)
    def _novo(s): s.id += 1; return s.id
    def cola(s, im, x, y): g = Image.new('RGBA', s.im.size); g.paste(im, (round(x), round(y))); s.im = Image.alpha_composite(s.im, g)
    def arte(s, id, w=None, h=None, tom=None): i = ts3.textura(id); w, h = round(w or i.width), round(h or i.height); i = (ts3.encolhe if min(i.size) >= 250 and (w < i.width or h < i.height) else ts3.estica)(i, w, h); return vestir(i, tom) if tom else i
    def peca(s, id, x, y, w=None, h=None, tom=None):
        i = s.arte(id, w, h, tom); s.cola(i, x, y)
        if id == '5f5a0e99': s.det += [dict(tipo='quadro', area=[round(x), round(y), *i.size])]
    def pinta(s, x, y, w, h, fn): t = Tela(w, h, x, y); fn(t); s.cola(t.imagem(), x, y)
    def foto(s, im, cx, base, lado, sombra=.5):
        im = im.crop(im.getbbox()); x, y = round(cx - lado / 2 - 14), round(base - lado - 4); z = lado / max(im.size); s.det += [dict(tipo='foto', area=[round(cx - im.width * z / 2), round(base - im.height * z), round(im.width * z), round(im.height * z)])]; s.pinta(x, y, round(lado) + 28, round(lado) + 22, lambda t: pousar(t, im, cx, base, lado, sombra))
    def apoiado(s, q, x, y, w, h, **k3):
        """Modelo do jogo com a sombra presa ao último ponto de cada pé. k3 = giro, inclina, luz de objetos.foto."""
        import objetos; from PIL import ImageFilter
        g = objetos.foto(q, 400, **{'luz': 1.25, **k3}); g = g.crop(g.getchannel('A').point(lambda v: 255 * (v > 60)).getbbox()); k = min(w / g.width, h / g.height); g = g.resize((round(g.width * k), round(g.height * k)), Image.LANCZOS); a = np.asarray(g.getchannel('A')) > 120; H, L = a.shape; m = np.zeros((H + 24, L + 24))
        for i in range(L):
            v = np.nonzero(a[:, i])[0]
            if len(v) and v[-1] > H * .62: m[v[-1] + 10:v[-1] + 15, i + 13] = 255 * (.55 + .45 * (v[-1] > H * .8))
        b = Image.fromarray(m.astype('uint8')).filter(ImageFilter.GaussianBlur(1.8)).point(lambda v: round(min(255, v * 1.1) * .6)); im = Image.new('RGBA', b.size, (16, 22, 46, 0)); im.putalpha(b); im.alpha_composite(g, (12, 10)); X, Y = round(x + (w - L) / 2), round(y + h - H); s.cola(im, X - 12, Y - 10); s.det += [dict(tipo='foto', area=[X, Y, L, H])]
    def comp(s, im, x, y): s.cola(im, x - 10, y - 10)       # componente de contexto.py: sai com 10 livres em volta
    def quadro(s, x, y, l, im, tom=None, encher=.7):
        """Quadro de retrato do jogo com um ícone ou foto no centro ótico, sem encostar na borda."""
        s.peca('5f5a0e99', x, y, l, l, tom); i = im.crop(im.getchannel('A').point(lambda v: 255 * (v > 40)).getbbox()); z = l * encher / max(i.size); i = i.resize((max(1, round(i.width * z)), max(1, round(i.height * z))), Image.LANCZOS)
        a = np.asarray(i.getchannel('A')).astype(float); cx = (a.sum(0) * (np.arange(i.width) + .5)).sum() / a.sum(); cy = (a.sum(1) * (np.arange(i.height) + .5)).sum() / a.sum(); m = lambda c, t: (c + t / 2) / 2      # meio entre o peso e a caixa
        X, Y = round(x + l / 2 - m(cx, i.width)), round(y + l / 2 - m(cy, i.height)); s.cola(i, X, Y); s.det[-1]['dentro'] = [X, Y, i.width, i.height]
    def botao_de(s, mat, x, y, w, h, rotulo, dica, f=11, principal=False):
        """Botão do jogo no tom que se destaca neste material, assentado num berço entalhado nele."""
        id = s.botao(x - 10, y - 10, w + 20, h + 20, None, dica, peca=None, estados_=mat.estados(w, h, principal)); s.texto(x + 6, y, w - 14, h, rotulo, f, 'c', mat.letra_botao(principal)); return id
    def redondo_de(s, mat, x, y, lado, dica, icone, cor=None): s.comp(mat.berco(lado, lado, lado / 2), x, y) if mat.tipo not in ('fita', 'papel') else None; return s.botao(x - 10, y - 10, lado + 20, lado + 20, None, dica, peca=None, estados_=acende(mat.redondo(lado, icone, cor)))
    def texto(s, x, y, w, h, t, f=10, al='e', cor=NAVY): s.J.append(_l.texto(s._novo(), _l.R(round(x), round(y), round(w), round(h)), _l.FONTE[f], {'e': 1, 'd': 2, 'c': 4}[al], '0xff' + cor, t)); return s.id
    def botao(s, x, y, w, h, rotulo, dica, f=11, ligado=True, tom=None, cor=NAVY, peca='efcc8e0b', icone=None, estados_=None):
        im = s.arte(peca if ligado else '7e688206', w, h, tom) if peca else Image.new('RGBA', (round(w), round(h)))
        if icone: im.alpha_composite(icone, ((im.width - icone.width) // 2, (im.height - icone.height) // 2))
        n = f'{s.nome}_{len(s.J)}'; d = os.path.join(s.pasta, 'tex'); estados(d, n, im)
        if estados_: im = estados_[0]; [e.save(os.path.join(d, n + q + '.png')) for q, e in zip(('', '_d', '_h', '_p'), estados_)]
        for q in ('', '_d', '_h', '_p'): s.png[n + q] = os.path.join(d, n + q + '.png')
        s.J.append(_l.botao(s._novo(), _l.R(round(x), round(y), *im.size), n, dica=dica, ligado=ligado)); id = s.id
        if rotulo: s.texto(x + 6, y, w - (14 if peca in ('efcc8e0b', 'a4943adf') else 12), h, rotulo, f, 'c', cor)      # a face do botão largo acaba 3 antes da borda da textura
        return id
    def controle(s, qual, x, y, w=None, h=None, dica='', tom=None, texto=''):
        """Controle do jogo, inteiro (controles.py): marcar, opcao, deslizante, lista, contador, campo ou (classe, tela)."""
        import controles
        if qual == 'campo': s.peca('8abe699c', x, y, w or 220, 36, tom); x, y, w = x + 8, y + 6, (w or 220) - 16
        o = controles.clona(qual, s._novo(), x, y, w, h, dica, texto); n = f'{s.nome}_c{s.id - s.id0}'
        if tom:
            for k, im in controles.veste(o, tom, n).items(): s.png[k] = os.path.join(s.pasta, 'tex', k + '.png'); im.save(s.png[k])
            for q in ('Text Colors', 'Colors'):
                p = ts3.prop(o, q)
                if p is not None: p[0].text = '0xfffff3d6' if tom == 'couro' else '0xff2f190b'
        s.J.append(ts3.ET.tostring(o, 'unicode')); return s.id
    def zona(s, x, y, w, h, dica): return s.botao(x, y, w, h, None, dica, peca=None)
    def rolagem(s, x, y, h, tom=None, pos=0, tam=.45):
        for id, a, b, w, z in (('8af6409d', x, y + 18, 20, h - 36), ('07670b7c', x + 1, y + 20 + (h - 40) * pos, 17, round((h - 40) * tam)), ('af9e7e2a', x - 2, y - 1, None, None), ('27873013', x - 2, y + h - 20, None, None)): s.peca(id, a, b, w, z, tom)
    def fechar(s, x, y, tom=None, dica='Fechar'): i = ts3.textura('0051e730'); i = vestir(i, tom) if tom else i; return s.botao(x, y, 32, 32, None, dica, peca='3ed2a546', tom=tom, icone=i.resize((32, 32), Image.LANCZOS))
    def grava(s):
        f = s.nome + '_fundo'; s.png[f] = os.path.join(s.pasta, 'tex', f + '.png'); s.im.save(s.png[f])
        json.dump(s.det, open(os.path.join(s.pasta, 'montagem.json'), 'w'))
        x = _l.layout(_l.fundo(s.id0, _l.R(0, 0, s.w, s.h), None, [_l.fundo(s._novo(), _l.R(0, 0, s.w, s.h), f)] + s.J, _l.VISIVEL)); N = [s.nome + '_layout'] + sorted(s.png); p = os.path.join(s.pasta, 'desenho.package')
        ts3.gravar(p, [(ts3.LAYO, 0, ts3.fnv64(N[0]), x.encode())] + [(ts3.PNG, 0, ts3.fnv64(k), open(s.png[k], 'rb').read()) for k in N[1:]], N)
        conferir.previa(conferir.abrir(p)).convert('RGB').save(os.path.join(s.pasta, 'desenho.png')); return p

if __name__ == '__main__': import sys; sys.stdout.reconfigure(encoding='utf-8'); print(__doc__, f'\nTodas as funções e parâmetros: python ferramentas/ts3.py ajuda montador')
