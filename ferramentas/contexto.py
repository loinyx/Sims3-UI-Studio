"""Componentes no material da cena: botão, aba, item marcado, barra e encaixe que parecem feitos junto com o resto.
Numa estante de madeira o botão é placa de latão ou de madeira; num livro a aba é fita; num mural o preço é etiqueta.

  m = Material('madeira')            madeira, papel, couro, latao, fita, pedra, jogo (o azul de sempre). cor='8a4a20' troca o tom
  m.botao(w, h, principal=True)      m.redondo(lado, icone)      m.aba(w, h, ativa)      m.marca(w, h)
  m.barra(w, h, 0.6)                 m.placa(w, h)               m.encaixe(lado)         m.etiqueta(w, h)
  m.nome(w, h, cheia)                m.berco(w, h)               m.estados(w, h, principal): normal, desligado, mouse, apertado
  m.letra, m.suave                   cores de texto que se leem em cima dele

Toda imagem sai com M unidades livres em volta, para a sombra não ser cortada: c.cola(im, x - M, y - M), c.botao_de(...).
  python contexto.py                 folha com todos os materiais
"""
import sys
import numpy as np
from PIL import Image
import ts3
from escultor import *
from escultor import _ruido
M = 10
COR = {'madeira': '8a4a20', 'papel': 'f3e8cd', 'couro': '6b2f1c', 'latao': 'c9973a', 'fita': 'a8322a', 'pedra': '9a968c', 'jogo': '8fb6ec'}

def couro(t, d, cor='6b2f1c', costura=True, sombra=True):
    """Couro curtido: grão fino, borda virada e costura clara a 4,5 da borda."""
    if sombra: t.pinta(hx('120804'), .55 * suave(np.clip((t.sombra(d, 3, 4) + 6) / 12, 0, 1)) * (1 - t.cob(d)))
    nx, ny = t.normal(d); n = .55 * _ruido(d.shape, 9, 9, 3) + .45 * _ruido(d.shape, 260, 200, 4); lt = -(nx * .6 + ny) / 1.17; q = np.clip(1 - d / 3.5, 0, 1); k = .86 + .28 * n - .26 * q * lt
    t.pinta(np.clip(hx(cor) * k[..., None], 0, 255), t.cob(d))
    if costura:
        u = np.where(np.abs(ny) > .7, t.X, t.Y) % 7; f = np.clip((4.6 - u) * 2, 0, 1) * np.clip(u * 2, 0, 1)
        for o, c, a in ((.9, '120804', .45), (0, 'e2bf86', .9)): t.pinta(hx(c), a * f * np.clip(1.25 - np.abs(d - 4.5 - o) * 1.6, 0, 1) * (d > 0))
def pedra(t, d, cor='9a968c'):
    t.pinta(hx('0c0c10'), .55 * suave(np.clip((t.sombra(d, 3, 4) + 6) / 12, 0, 1)) * (1 - t.cob(d))); n = .5 * _ruido(d.shape, 7, 7, 5) + .3 * _ruido(d.shape, 40, 40, 6) + .2 * _ruido(d.shape, 160, 160, 7)
    d = d + (_ruido(d.shape, 26, 26, 9) - .5) * 1.6; nx, ny = t.normal(d); q = np.clip(1 - d / 4.5, 0, 1); k = .8 + .4 * n - .38 * q * (nx * .6 + ny) / 1.17; t.pinta(np.clip(hx(cor) * k[..., None], 0, 255), t.cob(d))
def fita(t, d, cor='a8322a'):
    """Fita de gorgorão: trama de través, brilho suave no meio, beira mais escura."""
    t.pinta(hx('120804'), .45 * suave(np.clip((t.sombra(d, 2, 3) + 5) / 10, 0, 1)) * (1 - t.cob(d))); v = (t.Y - t.Y.min()) / max(1, np.ptp(t.Y))
    k = (1.0 + .07 * np.sin(t.Y * 3.1)) * (1.1 - .2 * np.abs((t.X - t.X.mean()) / max(1, np.ptp(t.X)) * 2) ** 2) * np.interp(v, [0, .2, .3, .75, 1], [.92, 1.18, 1.04, .95, .6]) * (1 - .3 * np.clip(1.6 - d, 0, 1)); t.pinta(np.clip(hx(cor) * k[..., None], 0, 255), t.cob(d))
def sulco(t, d, fundo='2a1406', forca=.75):
    """Rebaixo: escuro em cima e à esquerda por dentro, fio de luz embaixo por fora. É o que encaixa uma coisa na outra."""
    o = t.cob(d + 1.2) * (1 - t.cob(d)); nx, ny = t.normal(d); t.pinta(hx('fff0d0'), .4 * o * np.clip(-(nx * .5 + ny), 0, 1)); t.pinta(hx(fundo), forca * t.cob(d)); s = np.clip(1 - np.minimum(d, t.sombra(d, 1.5, 2.5)) / 5, 0, 1); t.pinta(hx('0a0502'), .5 * s ** 1.5 * t.cob(d))
def prego(t, x, y, r=2.6): d = t.circulo(x, y, r); t.pinta(hx('120804'), .55 * t.cob(t.circulo(x + .8, y + 1.2, r + .4))); t.pinta(ramp(np.hypot(t.X - x + r * .35, t.Y - y + r * .4) / r, [0, .5, 1.4], ['fff3c4', 'd9a83e', '6b4310']), t.cob(d))

def _contorno(w, h):
    """O retângulo que o olho vê do botão largo: a textura do jogo tem 1 ou 2 de sobra transparente."""
    return ts3.estica(ts3.textura('efcc8e0b'), round(w), round(h)).getchannel('A').point(lambda v: 255 * (v > 200)).getbbox()
def _borda(im, m): g = Image.new('RGBA', (im.width + 2 * m, im.height + 2 * m)); g.paste(im, (m, m)); return g

def acende(im):
    """Estados de uma peça redonda na própria cor: normal, desligado (sem cor, a forma fica), mouse em cima (acende), apertado (mais fundo)."""
    v = np.asarray(im).astype(float); g = (v[..., :3] @ [.299, .587, .114])[..., None]; f = lambda c, a=1: Image.fromarray(np.dstack([np.clip(c, 0, 255), v[..., 3] * a]).astype(np.uint8), 'RGBA')
    return [im, f(v[..., :3] * .25 + g * .675 + 18, .75), f(v[..., :3] * 1.22 + 14), f(v[..., :3] * .72)]
class Material:
    def __init__(s, nome, cor=None):
        s.tipo, s.cor = nome, cor or COR[nome]; l = hx(s.cor) @ [.299, .587, .114]; s.escuro = l < 135; s.letra, s.suave = ('fff3d6', 'ecd3a4') if s.escuro else ('2f190b', '4a2a12')
        if nome == 'jogo': s.letra, s.suave = '0b246e', '163996'
        if nome == 'latao': s.letra, s.suave = '2f190b', '3f240f'
    def cobre(s, t, d, k=1.0):
        c = '%02x%02x%02x' % tuple(int(v) for v in np.clip(hx(s.cor) * k, 0, 255)); {'madeira': lambda: madeira(t, d, c, True, 5), 'papel': lambda: papel(t, d, c, 4), 'couro': lambda: couro(t, d, c), 'latao': lambda: metal(t, d, c, 3.5), 'fita': lambda: fita(t, d, c), 'pedra': lambda: pedra(t, d, c), 'jogo': lambda: t.pinta(hx(c), t.cob(d))}[s.tipo]()
    def _t(s, w, h): return Tela(round(w) + 2 * M, round(h) + 2 * M, -M, -M)
    def placa(s, w, h, r=4): t = s._t(w, h); s.cobre(t, t.caixa(0, 0, w, h, r)); return t.imagem()
    PAR = {'papel': ('couro', 'areia'), 'latao': ('couro', 'creme'), 'jogo': (None, None)}      # (principal, secundário): os dois se destacam do material e um do outro
    def par(s, principal): return s.PAR.get(s.tipo, ('ambar', 'creme') if s.escuro or s.tipo in ('fita', 'pedra') else ('couro', 'creme'))[0 if principal else 1]
    def letra_botao(s, principal): return '0b246e' if s.tipo == 'jogo' else 'fffcf2' if s.par(principal) == 'couro' else '2f190b'
    def estados(s, w, h, principal=False):
        """Os quatro estados originais do botão do jogo, no tom certo para este material: normal, desligado, mouse em cima, apertado."""
        tom = s.par(principal); jogo = s.tipo == 'jogo'; w, h = round(w), round(h); B = s.berco(w, h)
        def L(im): g = B.copy(); g.alpha_composite(im, (M, M)); return g      # o berço vai junto em todos os estados: nunca muda, e aparece até em cima de um item marcado
        P = [ts3.estica(ts3.textura(i), w, h) for i in (('efcc8e0b' if principal else 'a4943adf') if jogo else 'efcc8e0b', '7e688206', '3bae25dd')]; P = P if jogo else [vestir(p, tom) for p in P]
        if tom == 'couro': a = np.asarray(P[0]).astype(float); a[..., :3] *= .88; P[0] = Image.fromarray(a.astype('uint8'), 'RGBA')      # letra clara precisa de 4,5 de contraste também com o mouse em cima
        d = np.asarray(P[1]).astype(float); g = (d[..., :3] @ [.299, .587, .114])[..., None]; d[..., :3] = d[..., :3] * .3 + g * .7; d[..., 3] *= .8; d = Image.fromarray(d.astype('uint8'), 'RGBA')
        n = np.asarray(P[0]).astype(float); c = n[..., :3]; X0, Y0, X1, Y1 = _contorno(w, h); yy, xx = np.mgrid[0:h, 0:w]; e = np.minimum(np.minimum(xx - X0, X1 - 1 - xx), np.minimum(yy - Y0, Y1 - 1 - yy)); fio = np.clip(1 - np.abs(e - 1) / 1.6, 0, 1)[..., None] * .7
        c = np.clip(c * (1.09 if tom == 'couro' else 1.1) + (2 if tom == 'couro' else 5), 0, 255); n[..., :3] = c + (255 - c) * fio      # acende a face e a beirada na mesma cor
        if jogo and principal: a = np.asarray(P[0]).astype(float); a[..., :3] *= np.linspace(.66, .9, h)[:, None, None]; P[2] = Image.fromarray(a.astype('uint8'), 'RGBA')      # apertado na própria cor, com a luz embaixo
        return [L(P[0]), L(d), L(Image.fromarray(n.astype('uint8'), 'RGBA')), L(P[2])]
    def botao(s, w, h, principal=False): return s.estados(w, h, principal)[0]
    def berco(s, w, h, r=4):
        """Rebaixo do mesmo formato do botão, 3 maior de cada lado (2 em material claro): escuro em cima, fio de luz embaixo. É pintado no fundo."""
        t = s._t(w, h); k = 3 if s.escuro or s.tipo in ('latao', 'jogo') else 2; b = _contorno(w, h) if r == 4 else (0, 0, w, h); d = t.caixa(b[0] - k, b[1] - k, b[2] + k, b[3] + k, r + k); sulco(t, d, '1c3568' if s.tipo == 'jogo' else '1c0d05' if k == 3 else 'a88e63', .8 if k == 3 else .6); return t.imagem()
    def etiqueta(s, w, h, forte=False):
        """Etiqueta de papelão com ilhó, para preço e nome. Não é botão."""
        s._so_cena('etiqueta de papelão', 'escreva o preço com c.texto'); t = s._t(w, h); d = t.caixa(0, 0, w, h, 5); e = np.minimum(d, (t.X + np.minimum(t.Y, h - t.Y) * 1.0 - 9) / 1.41); papel(t, e, 'e2c48c' if forte else 'ecdcb4', 6); t.pinta(hx('8a5a26'), .55 * np.clip(1.1 - np.abs(e - 3.2) * 1.5, 0, 1) * (e > 0)); sulco(t, t.circulo(12, h / 2, 2.6), '3a2210', 1); t.pinta(hx('b98a3c'), np.clip(1.2 - np.abs(t.circulo(12, h / 2, 3.7)) * 1.4, 0, 1)); return t.imagem()
    def _so_cena(s, que, uso):
        if s.tipo == 'jogo': raise SystemExit(f'na janela azul do jogo não se usa {que}: {uso}')
    def nome(s, w, h, cheia=True):
        """Porta-etiqueta: papel escrito dentro de um rebaixo rente à madeira, com dois rebites. Vazia, sobra só o rebaixo. Não projeta sombra, por isso não parece botão."""
        s._so_cena('plaquinha', 'escreva o nome com c.texto'); t = s._t(w, h); sulco(t, t.caixa(0, 0, w, h, 3), '1c0d05' if s.escuro else '8a6e42', .6)
        if cheia: d = t.caixa(2, 2, w - 2, h - 2, 1.5); t.pinta(hx('cfae72') * (1 + .05 * (_ruido(d.shape, 40, 9, 4) - .5))[..., None], t.cob(d)); t.pinta(hx('3a1c08'), .28 * t.cob(d) * np.clip(1 - (t.Y - 2) / 4, 0, 1))
        for x in (7, w - 7): prego(t, x, h / 2, 1.7)
        return t.imagem()
    def redondo(s, lado, icone=None, cor=None):
        """Botão redondo do material. fita = lacre de cera."""
        s._so_cena('botão de latão ou cera', 'use a esfera do jogo, peça 7a91827e'); t = s._t(lado, lado); r = lado / 2; q = np.hypot(t.X - r, t.Y - r)
        if s.tipo in ('fita', 'papel'):
            a = np.arctan2(t.Y - r, t.X - r); c = cor or 'b3281f'; metal(t, r - 1.5 + r * .045 * np.sin(a * 5 + .6) + r * .03 * np.sin(a * 9 + 2) - q, c, r * .17); e = r * .7 - q; t.pinta(hx('4e0d0a'), .55 * np.clip(1 - np.abs(e) / 1.5, 0, 1)); g = (.5 * (t.X - r) + .85 * (t.Y - r)) / r; t.pinta(hx(c) * (.86 + .2 * g)[..., None], t.cob(e - .8))
        else:
            metal(t, r - q, 'c9973a', 2.6); sulco(t, r - 3.4 - q, '2a1406', 1); g = (.5 * (t.X - r) + .85 * (t.Y - r)) / r; b = hx(cor or (s.cor if s.tipo != 'latao' else 'd8ab52')); t.pinta(np.clip(b * (1.18 - .32 * g)[..., None], 0, 255), t.cob(r - 5 - q)); t.pinta(hx('ffffff'), .28 * np.clip((r - 6 - q) * 2, 0, 1) * np.clip(-.15 - g, 0, 1) ** .8)
        im = t.imagem()
        if icone is not None and s.tipo in ('latao', 'pedra'): icone = silhueta(icone, tuple(int(v) for v in hx('3a220c')), *icone.size, max(icone.size))      # branco some em cima de claro
        if icone is not None: i = icone.crop(icone.getbbox()); z = lado * .44 / max(i.size); i = i.resize((max(1, round(i.width * z)), max(1, round(i.height * z))), Image.LANCZOS); im.alpha_composite(i, ((im.width - i.width) // 2, (im.height - i.height) // 2))
        return im
    def encaixe(s, lado):
        """Berço redondo para um botão do jogo: aro de latão rente e sombra por dentro. Cole antes, com 4 de folga em volta do botão."""
        t = s._t(lado, lado); r = lado / 2; d = r - np.hypot(t.X - r, t.Y - r); metal(t, d, 'c9973a' if s.tipo != 'pedra' else '9aa7b4', 2.4, False); sulco(t, d - 2.6, '1a0c04', 1); return t.imagem()
    def aba(s, w, h, ativa=False):
        """Sobe por trás da página: o terço de baixo escurece e some embaixo dela. Cole ANTES da página, com 12 escondidos."""
        s._so_cena('aba de material', 'use as abas do jogo, peças d88f30e4 e 60920c1f'); t = s._t(w, h); d = t.caixa(0, 0, w, h + 20, 5); s.cobre(t, d, 1.0 if ativa else .84); v = np.clip((t.Y - h * .55) / (h * .45), 0, 1); t.c = t.c * (1 - (.12 if ativa else .4) * v)[..., None]; return t.imagem()
    def marca(s, w, h):
        """Item marcado: a mesma folha, mais clara e levantada, com um fio dourado inteiro em volta."""
        s._so_cena('folha de papel', 'use a marca do jogo, peça 1d22a854'); t = s._t(w, h); d = t.caixa(0, 0, w, h, 4); t.pinta(hx('1a0e04'), .5 * suave(np.clip((t.sombra(d, 2.5, 4) + 8) / 15, 0, 1)) * (1 - t.cob(d))); c = 'fff8e2' if not s.escuro else s.cor
        if s.escuro: s.cobre(t, d, 1.35)
        else: papel(t, d, c, 9)
        for o, k, a in ((1.6, 'b07a24', .95), (2.7, 'ffe9ae', .75)): t.pinta(hx(k), a * np.clip(1.15 - np.abs(d - o) * 1.3, 0, 1))
        return t.imagem()
    def barra(s, w, h, v, cor=None):
        s._so_cena('barra de latão', 'use c.barra'); t = s._t(w, h); d = t.caixa(0, 0, w, h, h / 2)
        if s.escuro or s.tipo == 'latao': metal(t, t.caixa(-2.5, -2.5, w + 2.5, h + 2.5, h / 2 + 2.5), 'c9973a', 2.2)
        sulco(t, d, '2a1406' if s.escuro or s.tipo == 'latao' else 'a88a5c', .92)
        if v > 0:
            e = t.caixa(1, 1, max(h, w * v) - 1, h - 1, h / 2 - 1); g = t.Y / h; b = hx(cor or 'c8802a'); t.pinta(np.clip(b * np.interp(g, [0, .22, .5, 1], [1.25, 1.42, 1.0, .68])[..., None], 0, 255), t.cob(e)); t.pinta(hx('ffffff'), .38 * t.cob(t.caixa(h * .45, h * .2, max(h, w * v) - h * .45, h * .4, h * .1)))
        return t.imagem()

if __name__ == '__main__':
    from PIL import ImageDraw
    import conferir; S = Image.new('RGBA', (1240, len(COR) * 150)); D = ImageDraw.Draw(S); ic = ts3.textura('e89ab064')
    for j, n in enumerate(COR):
        m = Material(n); y = j * 150; k = Tela(1240, 150, 0, y); m.cobre(k, k.caixa(-9, y, 1249, y + 149, 0)); S.alpha_composite(k.imagem(), (0, y)); D.text((8, y + 4), n, fill='#' + m.letra)
        def poe(im, x, dy, tx='', cor=None): S.alpha_composite(im, (x, y + dy)); tx and D.text((x + im.width / 2, y + dy + im.height / 2), tx, font=conferir._fonte(11), anchor='mm', fill='#' + (cor or m.letra))
        for p in (0, 1):
            for i, e in enumerate(m.estados(130, 36, p)): poe(e, 10 + i * 150, 18 + p * 62, ('Aceitar' if p else 'Voltar') if i != 1 else 'Desligado', m.letra_botao(p))
        if n == 'jogo': continue      # o resto da janela azul são as peças do jogo
        poe(m.nome(124, 22), 620, 18, 'Nome', '2f190b'); poe(m.nome(124, 22, False), 620, 50); poe(m.etiqueta(110, 30), 620, 84, '  §250', '2f190b')
        poe(m.redondo(52, ic), 770, 30); poe(m.aba(92, 40, True), 850, 18, 'Hoje'); poe(m.aba(92, 40), 850, 78, 'Tudo'); poe(m.marca(170, 50), 970, 14, 'Marcado', None if m.escuro else '2f190b'); poe(m.barra(170, 12, .6), 970, 90)
    p = ts3.saida('folhas', 'materiais.png'); S.convert('RGB').save(p); print('salvo em', p)
