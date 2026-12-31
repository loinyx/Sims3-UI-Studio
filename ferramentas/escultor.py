"""Desenha peças novas de interface no material do The Sims 3.

Toda forma é um campo de distância: valor positivo dentro, negativo fora, em unidades do layout.
Forma -> material -> imagem. As cores vêm de medições das texturas originais (ts3.py medir).
Desenha em 4x e reduz para 1x, que é o tamanho nativo da interface.
Rascunho rápido: `import escultor; escultor.Q = 2` ANTES de `from escultor import *`. A versão final é sempre em 4.
"""
import colorsys, os
import numpy as np
from PIL import Image, ImageFilter
import ts3

Q = 4
# Cores por função, medidas no jogo. Use o nome da função, nunca um hex novo.
CORES = {
    'texto': '0b246e', 'texto_suave': '163996', 'icone_claro': 'ffffff', 'icone_claro_base': 'cfe2ff', 'icone_marcado': '1e3478', 'icone_sombra': '0a1a4e',
    'moldura': '486daf', 'moldura_escura': '34548c', 'filete': '0a2250', 'placa': '94c0f3', 'poco_cima': 'b2dcfa', 'poco_baixo': '8db0e1', 'recesso': '30539b',
    'quadro_borda': '0f73c8', 'quadro_cima': 'cbe7ff', 'quadro_baixo': 'adcff7', 'brilho': '64c8ff', 'brilho_nucleo': '9be6ff', 'fio_claro': 'a7e0ff'}
hx = lambda s: np.array([int(s[i:i+2], 16) for i in (0, 2, 4)], float)
def ramp(v, xs, cs):
    cs = np.array([hx(c) for c in cs]); return np.stack([np.interp(v, xs, cs[:, i]) for i in range(3)], -1)
def une(a, b, k):
    """União com solda arredondada de raio ~k. É o que evita a emenda 'colada'."""
    h = np.clip(k - np.abs(a - b), 0, None) / k; return np.maximum(a, b) + h * h * k / 4
def corta(a, b, k): return -une(-a, b, k)
suave = lambda t: t * t * (3 - 2 * t)

class Tela:
    def __init__(s, w, h, x0=0, y0=0):
        s.w, s.h = w, h; X, Y = np.meshgrid((np.arange(int(w * Q)) + .5) / Q, (np.arange(int(h * Q)) + .5) / Q)
        s.X, s.Y = X + x0, Y + y0; s.c = np.zeros(X.shape + (3,)); s.a = np.zeros(X.shape)

    # ---- formas ----
    def caixa(s, x0, y0, x1, y1, r=6, arco_cima=0, arco_baixo=0):
        """Retângulo de cantos r. arco_cima/arco_baixo curvam as bordas, como nos painéis do jogo:
        cima negativo = cantos mais altos que o meio; baixo positivo = cantos mais altos que o meio."""
        cx, m = (x0 + x1) / 2, (x1 - x0) / 2; t = np.clip((s.Y - y0) / (y1 - y0), 0, 1); u = ((s.X - cx) / m) ** 2
        Y = s.Y - arco_cima * u * (1 - t) + arco_baixo * u * t
        q, p = np.abs(s.X - cx) - m + r, np.abs(Y - (y0 + y1) / 2) - (y1 - y0) / 2 + r
        return r - np.hypot(np.maximum(q, 0), np.maximum(p, 0)) - np.minimum(np.maximum(q, p), 0)
    def segmento(s, a, b, larg=2):
        """Linha em qualquer ângulo, de a=(x,y) até b, com pontas redondas. O layout não gira imagem: linha inclinada se desenha."""
        dx, dy = b[0] - a[0], b[1] - a[1]; k = np.clip(((s.X - a[0]) * dx + (s.Y - a[1]) * dy) / max(1e-6, dx * dx + dy * dy), 0, 1); return larg / 2 - np.hypot(s.X - a[0] - k * dx, s.Y - a[1] - k * dy)
    def circulo(s, x, y, r): return r - np.hypot(s.X - x, s.Y - y)
    def lateral_s(s, f, x0, x1, y0, y1, abre=64):
        """Soma à forma f uma lateral que sai de x0 até x1 em S longo e volta espelhada.
        Fica totalmente aberta entre y0 e y1; cada S ocupa 'abre' unidades."""
        a, b = y0 + 13 - abre, y1 - 13 + abre
        t = np.minimum(suave(np.clip((s.Y - a) / abre, 0, 1)), suave(np.clip((b - s.Y) / abre, 0, 1)))
        R = x0 + (x1 - x0) * t; d = (R - s.X) / np.hypot(1, np.gradient(R, axis=0) * Q)
        return np.where((s.Y > a) & (s.Y < b) & (s.X > x0 - 40), np.maximum(f, d), f)

    # ---- pintura ----
    def cob(s, d): return np.clip(d * Q + .5, 0, 1)
    def sombra(s, d, dx, dy): i, j = int(dy * Q), int(dx * Q); return np.pad(d, ((i, 0), (j, 0)), mode='edge')[:d.shape[0], :d.shape[1]]
    def normal(s, d): gy, gx = np.gradient(d); m = np.hypot(gx, gy) + 1e-6; return gx / m, gy / m
    def pinta(s, cor, al):
        cor = np.broadcast_to(cor, s.c.shape); al = np.broadcast_to(al, s.a.shape); L, C = np.flatnonzero((al > 0).any(1)), np.flatnonzero((al > 0).any(0))
        if not len(L): return
        j = np.s_[L[0]:L[-1] + 1, C[0]:C[-1] + 1]; cor, al, a, c = cor[j], al[j], s.a[j], s.c[j]; o = al + a * (1 - al)   # só o pedaço tocado
        s.c[j] = np.where(o[..., None] > 0, (cor * al[..., None] + c * (a * (1 - al))[..., None]) / np.maximum(o, 1e-6)[..., None], 0); s.a[j] = o

    # ---- materiais, na ordem em que se empilham ----
    def moldura(s, d, x0, x1):
        """Azul escuro de fora (medido em 57b55d94): claro no meio, filete #0a2250, sombra para baixo e direita."""
        t = np.clip((s.sombra(d, 6, 6) + 7.5) / 15, 0, 1); s.pinta(hx('00061c'), .74 * suave(t) * (1 - s.cob(d)))
        c = ramp((s.X - x0) / (x1 - x0), [0, .13, .2, .3, .5, .7, .8, .87, 1], ['34548c', '385a93', '486daf', '5d8bdb', '89ccee', '5d8bdb', '486daf', '385a93', '34548c'])
        c = c * (1 - .15 * np.clip(1 - (d - 1) / 1.4, 0, 1))[..., None]; e = np.clip((1.15 - d) * Q + .5, 0, 1)[..., None]
        s.pinta(c * (1 - e) + hx('0a2250') * e, s.cob(d) * np.maximum(.905, e[..., 0]))
    def placa(s, d, x0, x1):
        """Azul claro de dentro."""
        b = ramp((s.X - x0) / (x1 - x0), [0, .12, .3, .5, .7, .88, 1], ['88aeea', '8bb2ed', '9bc6f3', 'addffa', '9bc6f3', '8bb2ed', '88aeea']) * .45 + hx('94c0f3') * .55
        nx, ny = s.normal(d); lt = np.clip(.5 + .75 * (nx + ny), 0, 1); t = np.clip((s.sombra(d, 2.2, 2.6) + 3.5) / 7, 0, 1)
        s.pinta(hx('10204a'), .6 * t * (1 - s.cob(d)) * (s.a > .5))
        q = np.interp(d, [1, 2.5, 4, 14], [.78, .90, .94, 1]); q = q * lt + (q - .06 * np.clip(1 - (d - 1) / 8, 0, 1)) * (1 - lt); e = np.clip((1.2 - d) * Q + .5, 0, 1)[..., None]
        s.pinta(np.clip(b * q[..., None], 0, 255) * (1 - e) + hx('2a3b7b') * e, s.cob(d))
    def poco(s, d, y0, y1):
        """Área afundada, onde ficam os itens (medido em e0ed38c3)."""
        nx, ny = s.normal(d); lt = np.clip(.5 + .8 * (nx + ny), 0, 1); f = ramp((s.Y - y0) / (y1 - y0), [0, .5, 1], ['b2dcfa', 'a2c8ef', '8db0e1'])
        s.pinta(ramp(d, [-4, -2, -1, 0], ['8bbbf2', '6b97ce', '4e77b0', '4e77b0']), np.clip((d + 4) / 3, 0, 1) * lt * (1 - s.cob(d)))
        s.pinta(hx('a7e0ff'), np.clip((d + 2.2) / 1.6, 0, 1) * (1 - lt) * (1 - s.cob(d)) * .9)
        k = np.interp(d, [0, 1, 2, 3, 4, 5.5], [.50, .62, .76, .85, .94, 1]); k = 1 - (1 - k) * lt; s.pinta(f * k[..., None], s.cob(d))
    def abas(s, x0, y0, x1, y1, abas, ativa=0, r=8):
        """Área de conteúdo com abas em cima, numa peça só. abas = [(x0, x1, y0), ...], todas dentro de x0..x1.
        A aba ativa É o conteúdo (mesma cor, sem linha entre os dois); as outras entram por trás da borda."""
        assert all(a >= x0 and b <= x1 for a, b, _ in abas), 'aba passa da borda do conteúdo'
        for i, (a, b, t) in enumerate(abas):
            if i == ativa: continue
            d = s.caixa(a, t, b, y0 + 14, r); v = np.clip((s.Y - t) / (y0 - t), 0, 1); s.pinta(hx('36568e'), s.cob(d)); s.pinta(ramp(v, [0, 1], ['a3cfff', '6f9be8']), s.cob(d - 1.2))
            s.pinta(hx('ffffff'), .5 * np.clip(1 - np.abs(d - 1.9) / .8, 0, 1) * (v < .4)); s.pinta(hx('10204a'), .30 * np.clip((s.Y - y0 + 7) / 7, 0, 1) * s.cob(d))
        a, b, t = abas[ativa]; d = s.caixa(x0, y0, x1, y1, r); q = s.caixa(a, t, b, y0 + 20, r); d = np.maximum(d, q) if a - x0 < r or x1 - b < r else une(d, q, 5)
        if a - x0 < r: d = np.maximum(d, s.caixa(x0, t, b, y0 + 30, r))
        s.poco(d, t, y1)

    def quadro(s, x, y, l=88, marcado=False):
        """Quadro de item, normal ou selecionado (medido na grade do CAS)."""
        d = s.caixa(x, y, x + l, y + l, 8); v = (s.Y - y) / l
        if marcado:
            s.pinta(hx('ffffff'), .8 * np.exp(-(np.clip(-d - 3, 0, None) / 2.6) ** 2)); s.pinta(hx('ffffff'), s.cob(d + 2.4))
            c = ramp(v, [0, .18, .5, .8, 1], ['5f84dc', '749df4', '93bdfd', 'c0eaff', 'd6faff']); s.pinta(c + (255 - c) * (.35 * np.clip(1 - d / 6, 0, 1))[..., None], s.cob(d - .4))
        else:
            s.pinta(hx('0f73c8'), s.cob(d)); s.pinta(ramp(v, [0, 1], ['cbe7ff', 'adcff7']), s.cob(d - 1.15)); s.pinta(hx('ffffff'), .45 * np.clip(1 - np.abs(d - 1.9) / .9, 0, 1) * (v < .5))
    def dialogo(s, x0, y0, x1, y1, visto=True, cancelar=False, fechar=False):
        """Janela de diálogo pronta (medida em dc8f5eac, 163462cf e 722dc7dd): topo e base abaulados para FORA,
        clarão no centro, saliência do visto embaixo à direita e recorte do X em cima à direita.
        Devolve onde pôr os botões: {'visto': (x, y, 56), 'cancelar': (x, y, 32), 'fechar': (x, y, 32)} (centro e lado)."""
        a = min(20, (x1 - x0) * .029); onde = {}; f = s.caixa(x0, y0, x1, y1, 11, arco_cima=a, arco_baixo=a); b = s.caixa(x0 + 11, y0 + 5.5, x1 - 11, y1 - 5.5, 8, arco_cima=a, arco_baixo=a * 1.35)
        for nome, usa, x, y, r in (('visto', visto, x1 - 27, y1 - 9, 27), ('cancelar', visto and cancelar, x1 - 66, y1 - 5, 16)):
            if usa: f = une(f, s.circulo(x, y, r), 6); b = corta(b, s.circulo(x, y, r + 1), 5); onde[nome] = (x, y, 56 if r > 20 else 32)
        if fechar: b = corta(b, s.caixa(x1 - 39, y0 - 40, x1 + 40, y0 + a + 24, 10), 4); onde['fechar'] = (x1 - 21, y0 + a + 7, 32)
        s.moldura(f, x0, x1); nx, ny = s.normal(b); lt = np.clip(.5 + .75 * (nx + ny), 0, 1); s.pinta(hx('10204a'), .5 * np.clip((s.sombra(b, 1.5, 2) + 3) / 6, 0, 1) * (1 - s.cob(b)) * (s.a > .5))
        q = np.hypot((s.X - (x0 + x1) / 2) / ((x1 - x0) / 2), (s.Y - (y0 + y1) / 2) / ((y1 - y0) / 2)); c = ramp(q, [0, .2, .4, .6, .8, 1, 1.4], ['b9f0ff', 'b3e7fc', 'a9daf8', '9ecbf4', '94bdf0', '8bb1ec', '86ace9'])
        k = 1 - .16 * np.clip(1 - b / 8, 0, 1) * (.45 + .55 * lt); e = np.clip((1.2 - b) * Q + .5, 0, 1)[..., None]; s.pinta(np.clip(c * k[..., None], 0, 255) * (1 - e) + hx('2a3b7b') * e, s.cob(b)); return onde
    def recesso(s, d, x0, x1):
        """Área funda e escura dentro da moldura, para fileiras de botões redondos (medido na aba do Criar um Estilo)."""
        c = ramp((s.X - x0) / (x1 - x0), [0, 1], ['30539b', '446fbf']); nx, ny = s.normal(d); s.pinta(c, s.cob(d) * .925)
        o = np.clip(1 - np.abs(d + .3), 0, 1) * np.clip(-(nx + ny), 0, 1) * .35 * (s.a > .5); s.c = s.c * (1 - o[..., None]) + hx('8fb4f0') * o[..., None]
    def trilha(s, d):
        """Sulco leve que diz 'estes itens andam juntos'. Use dentro do recesso."""
        nx, ny = s.normal(d); lt = (nx + ny) / 1.4; c = s.c * .5 + hx('3c6ada') * .5; c = c * (1 - .13 * np.clip(1 - np.abs(d - .5) / 1.3, 0, 1) * np.clip(lt, 0, 1))[..., None]
        al = s.cob(d)[..., None]; s.c = s.c * (1 - al) + c * al; o = (np.clip(1 - np.abs(d + .6) / 1.1, 0, 1) * np.clip(-lt, 0, 1) * .45 * (s.a > .5))[..., None]; s.c = s.c * (1 - o) + hx('a9dcff') * o
    def disco(s, x, y, r, marcado=False, claro=False):
        """Botão redondo do Criar um Estilo (medido em 144e813f e dde09700). Aro branco = marcado.
        claro=True clareia o miolo, para botão que liga e desliga (favorito): aí o ícone é o azul-marinho."""
        q = np.hypot(s.X - x, s.Y - y); d = r - q; g = (.55 * (s.X - x) + .85 * (s.Y - y)) / r; z = min(1, r / 25)
        s.pinta(hx('000b40'), .34 * np.clip(1 - np.abs(d) / 1.5, 0, 1))
        s.pinta(ramp(g, [-1, -.85, 0, .55, 1], ['ffffff', 'ffffff', 'c9d2da', '7d7a72', '55534f'] if marcado else ['66b3ff', '66b3ff', '5285ca', '4670b2', '3d5c99']), s.cob(d))
        s.pinta(ramp(g, [-.85, .85], ['405ea7', '223261']), s.cob(d - 2 * z)); s.pinta(ramp(g, [-1, -.85, -.55, 0, .55, .85], ['e6f8ff', 'd9f3ff', 'c3e6ff', 'b0d8ff', '9cc6f8', '8db6ee'] if claro else ['94ccff', '8ec6ff', '7dafff', '6f9be8', '577bc0', '4d6cae']), s.cob(d - 3.3 * z))
    def fio(s, x0, x1, y):
        """Linha de luz que liga um item ao que ele controla."""
        r = np.hypot(np.maximum(np.maximum(x0 - s.X, s.X - x1), 0), s.Y - y); s.pinta(hx('64c8ff'), .55 * np.exp(-(r / 2.6) ** 2)); s.pinta(hx('9be6ff'), np.clip(1.6 - r * 1.4, 0, 1))
    def original(s, id, x, y, raio, raio_na_textura):
        """Cola uma textura do próprio jogo, centrada em x,y. Orbe: ea3bde17, raio 43.5."""
        i = ts3.textura(id); k = raio / raio_na_textura * Q; x0, y0 = s.X[0, 0] - .5 / Q, s.Y[0, 0] - .5 / Q
        a = np.asarray(i.transform((s.X.shape[1], s.X.shape[0]), Image.AFFINE, (1 / k, 0, (i.width - 1) / 2 - (x - x0) * Q / k, 0, 1 / k, (i.height - 1) / 2 - (y - y0) * Q / k), Image.BICUBIC)).astype(float)
        s.pinta(a[..., :3], a[..., 3] / 255)

    def imagem(s): return Image.fromarray(np.dstack([np.clip(s.c, 0, 255), s.a * 255]).round().astype(np.uint8), 'RGBA').resize((round(s.w), round(s.h)), Image.BOX)

def familia(cor, passos=5):
    """Escala de uma cor nova com o mesmo degrau de luz do azul do jogo, do claro (cima) ao escuro (baixo).
    Para categoria, aviso ou estado que o azul não resolve. A moldura e a placa continuam azuis."""
    h, l, s = colorsys.rgb_to_hls(*(hx(cor) / 255)); r = []
    for c in ('94ccff', '7dafff', '6f9be8', '577bc0', '4d6cae')[:passos]:
        _, lb, sb = colorsys.rgb_to_hls(*(hx(c) / 255)); r.append('%02x%02x%02x' % tuple(round(v * 255) for v in colorsys.hls_to_rgb(h, lb, min(1, s * 1.6) * sb)))
    return r

def silhueta(img, cor, cw, ch, lado):
    """Pictograma de uma cor só, centrado numa imagem cw x ch, com o maior lado = lado."""
    a = img.getchannel('A'); a = a.crop(a.getbbox()); z = lado / max(a.size); a = a.resize((max(1, round(a.width * z)), max(1, round(a.height * z))), Image.LANCZOS)
    o = Image.new('RGBA', (cw, ch), cor + (0,)); m = Image.new('L', (cw, ch)); m.paste(a, ((cw - a.width) // 2, (ch - a.height) // 2)); o.putalpha(m); return o

def estados(pasta, nome, img):
    """Salva os quatro estados de um botão: normal, _h (mouse em cima: mais luz, sem lavar a cor), _p (apertado: a mesma cor, mais funda), _d (desligado: sem cor, a forma fica)."""
    os.makedirs(pasta, exist_ok=True); a = np.asarray(img).astype(float); c = a[..., :3]
    for suf, cor, al in (('', c, 1), ('_h', c * 1.17 + 14, 1), ('_p', c * .66, 1), ('_d', c * .28 + (c @ [.299, .587, .114])[..., None] * .62 + 18, .72)):
        Image.fromarray(np.dstack([np.clip(cor, 0, 255), a[..., 3] * al]).round().astype(np.uint8), 'RGBA').save(os.path.join(pasta, nome + suf + '.png'))

def tingir(img, cor):
    """A mesma peça em outra cor, como o jogo faz no diário de celebridade: muda o tom, guarda a luz e o volume.
    Branco, cinza e sombra ficam como estão."""
    import colorsys as cs
    h, _, s = cs.rgb_to_hls(*(hx(cor) / 255)); a = np.asarray(img.convert('RGBA')).astype(float); c = a[..., :3] / 255
    M, m = c.max(-1), c.min(-1); l = (M + m) / 2; S = np.where(M - m > 1e-4, (M - m) / np.maximum(1e-6, 1 - np.abs(2 * l - 1)), 0) * min(1, s * 1.25)
    quente = max(0, 1 - abs(h - .13) / .07)  # amarelo escuro vira oliva: no jogo a sombra do dourado puxa para o laranja e a face fica mais clara
    H = h - quente * .03 * np.clip((.78 - l) / .4, 0, 1); S = np.clip(S * (1 + .55 * quente), 0, 1); l = l + quente * .06 * np.clip(l * 2, 0, 1) * (1 - l)
    k = (np.array([0, 8, 4])[None, None] + H[..., None] * 12) % 12; q = S * np.minimum(l, 1 - l)
    o = l[..., None] - q[..., None] * np.clip(np.minimum(k - 3, 9 - k), -1, 1); return Image.fromarray(np.dstack([np.clip(o * 255, 0, 255), a[..., 3]]).round().astype(np.uint8), 'RGBA')

def papel(t, d, cor='f4ecd6', semente=1):
    """Folha de papel na forma d: fibra leve, borda gasta e sombra curta. Base para diário, carta, cartaz, etiqueta."""
    r = np.random.default_rng(semente); n = np.zeros(d.shape)
    for p, f in ((6, .5), (24, .3), (90, .2)):
        g = Image.fromarray((r.random((max(2, d.shape[0] // p + 2), max(2, d.shape[1] // p + 2))) * 255).astype(np.uint8)).resize(d.shape[::-1], Image.BICUBIC); n += np.asarray(g) / 255. * f
    t.pinta(hx('1a1408'), .5 * suave(np.clip((t.sombra(d, 3, 4) + 6) / 12, 0, 1)) * (1 - t.cob(d)))
    c = hx(cor) * (.955 + .09 * n)[..., None]; e = np.clip(1 - d / 9, 0, 1) ** 2; t.pinta(c * (1 - e[..., None] * .16) , t.cob(d + (n - .5) * 1.6))

def _ruido(forma, px, py, semente):
    r = np.random.default_rng(semente); g = Image.fromarray((r.random((max(2, int(forma[0] / py) + 2), max(2, int(forma[1] / px) + 2))) * 255).astype(np.uint8)); return np.asarray(g.resize(forma[::-1], Image.BICUBIC)) / 255.

# Peles: cada peça do jogo tem moldura escura e miolo claro. A rampa troca as cores e guarda luz, brilho e relevo.
TONS = {'moldura': ([0, .16, .34, .46, .56, .61, .72, .84, 1], ['1e0a05', '46180e', '7a3423', 'a9543a', 'd08a62', 'ead6a2', 'f3e6bd', 'faf2d4', 'fffbea']),
        'creme': ([0, .3, .55, .74, .86, 1], ['3a2410', '8a6636', 'd2b87c', 'efe0b4', 'faf2d8', 'fffdf4']),
        'ambar': ([0, .25, .45, .62, .78, .92, 1], ['2e1406', '6e3c12', 'b87424', 'e6a03c', 'f8c566', 'ffe3a0', 'fff4d2']),
        'couro': ([0, .25, .5, .72, .88, 1], ['1c0a04', '43190c', '71301a', '96492a', 'bd7348', 'e6b48c']),
        'areia': ([0, .25, .5, .72, .9, 1], ['3a200c', '7a5226', 'b08447', 'cfa668', 'e6c792', 'fbecc8']),
        'verde': ([0, .25, .45, .62, .8, 1], ['0c2413', '1d4a28', '2f7440', '57a563', '9bd49c', 'e6f7e2'])}
def vestir(im, tom):
    """Peça original em outra pele. tom = nome em TONS ou (pontos de luz, cores), sempre do escuro ao claro."""
    a = np.asarray(im.convert('RGBA')).astype(float); L = (a[..., :3] * [.299, .587, .114]).sum(-1) / 255
    m = (a[..., 3] > 215) & (a[..., 3] < 249); c = a[..., 3] >= 252      # nas janelas do jogo a moldura tem alfa 232 a 247 e o miolo 255: assim o brilho da moldura não vira cor de placa
    if a.shape[0] > 100 and c.mean() > .3 and m.mean() > .008: L = np.where(m, L * .68, L)
    T = TONS[tom] if isinstance(tom, str) else tom; r = ramp(L, *T)
    if a.shape[0] > 100 and c.mean() > .3 and m.mean() > .008: k = [i for i, v in enumerate(T[0]) if not .25 < v < .55]; r = np.where(m[..., None], r, ramp(L, [T[0][i] for i in k], [T[1][i] for i in k]))      # na divisa, do escuro direto para a placa: sem fio colorido
    return Image.fromarray(np.dstack([r, a[..., 3]]).round().clip(0, 255).astype(np.uint8), 'RGBA')

def madeira(t, d, cor='c99a5b', deitada=True, semente=1, tabua=0):
    """Madeira pintada na luz do jogo: veio longo, quina clara em cima e à esquerda, quina escura do outro lado.
    tabua = largura de cada tábua (0 = peça inteira). Tire a cor da textura do lugar (objetos.py lugar)."""
    n = d.shape; a, b = (520, 5) if deitada else (5, 520); eixo = t.Y if deitada else t.X; g = .55 * _ruido(n, a, b, semente) + .3 * _ruido(n, a / 3, b / 2, semente + 1) + .15 * _ruido(n, 160, 160, semente + 2)
    v = .82 + .3 * g + .035 * np.sin((eixo + 9 * _ruido(n, 400, 400, semente + 3)) * 1.7); 
    if tabua:
        k = np.floor(eixo / tabua); v = v * (.94 + .12 * ((np.sin(k * 12.9898 + semente) * 43758.5453) % 1)); u = np.abs(eixo / tabua - np.round(eixo / tabua)) * tabua; v = v * np.interp(u, [0, .5, 1.3], [.55, .8, 1])
    t.pinta(hx('180c04'), .55 * suave(np.clip((t.sombra(d, 3, 5) + 6) / 12, 0, 1)) * (1 - t.cob(d)))
    nx, ny = t.normal(d); lt = np.clip(.5 + .6 * (nx * .7 + ny), 0, 1); q = np.clip(1 - d / 3.2, 0, 1); v = v * (1 + q * (lt * .42 - (1 - lt) * .42)); e = np.clip((1 - d) * Q + .5, 0, 1)
    t.pinta(np.clip(hx(cor) * v[..., None] * (1 - e[..., None] * .5), 0, 255), t.cob(d))

def tecido(t, d, x0, y0, x1, y1, cores=('3f8a4e', 'f2f1e6'), faixas=12, ondas=True):
    """Toldo listrado: listras que abrem para baixo, dobra na frente e barra recortada em ondas. d recorta por fora."""
    cx = (x0 + x1) / 2; v = np.clip((t.Y - y0) / (y1 - y0), 0, 1); f = (x1 - x0) / faixas; X = cx + (t.X - cx) * (1.06 - .06 * v); k = np.floor((X - x0) / f); u = (X - x0) / f - k
    if ondas: d = np.minimum(d, (y1 - 7 + 7 * np.sqrt(np.clip(1 - (2 * u - 1) ** 2, 0, 1)) - t.Y) * .8)
    t.pinta(hx('0c1408'), .5 * suave(np.clip((t.sombra(d, 2, 9) + 8) / 16, 0, 1)) * (1 - t.cob(d)))
    m = np.clip(np.minimum(u, 1 - u) * f * Q + .5, 0, 1); par = (k % 2)[..., None]; c = hx(cores[0]) * (1 - par) + hx(cores[1]) * par; dobra = y0 + (y1 - y0) * .74
    l = np.interp(t.Y, [y0, y0 + (y1 - y0) * .25, dobra - 3, dobra, dobra + 4, y1], [.8, 1.05, 1.0, 1.07, .92, .8]) * (1 + .05 * np.cos((u - .4) * 6.28)) * (.97 + .06 * _ruido(d.shape, 5, 5, 3))
    t.pinta(np.clip(c * l[..., None] * (.9 + .1 * m)[..., None], 0, 255), t.cob(d))

def metal(t, d, cor='c9973a', chanfro=5, sombra=True):
    """Metal gasto: chanfro que pega luz em cima e à esquerda, escovado leve, filete escuro. Latão c9973a, aço 9aa7b4, cobre b8683c."""
    if sombra: t.pinta(hx('120b04'), .65 * suave(np.clip((t.sombra(d, 4, 5) + 6) / 12, 0, 1)) * (1 - t.cob(d)))
    nx, ny = t.normal(d); m = np.clip(1 - np.abs(d - chanfro * .55) / (chanfro * .55), 0, 1) * -(nx * .6 + ny) / 1.17; v = (t.Y - t.Y.min()) / max(1, np.ptp(t.Y))
    k = 1.06 - .22 * v + .42 * np.clip(-m, 0, 1) - .34 * np.clip(m, 0, 1) + .07 * (_ruido(d.shape, 260, 3, 5) - .5) + .1 * (_ruido(d.shape, 120, 120, 8) - .5)
    c = hx(cor) * k[..., None]; c = c + (255 - c) * (.28 * np.clip(-m, 0, 1))[..., None]; e = np.clip((1.2 - d) * Q + .5, 0, 1)[..., None]
    t.pinta(np.clip(c, 0, 255) * (1 - e) + hx(cor) * .28 * e, t.cob(d))

def pousar(t, img, x, base, lado, sombra=.5):
    """Põe a foto de um objeto apoiada na linha base, com sombra de contato. lado = maior medida. É o que tira a cara de colagem."""
    a = img.convert('RGBA'); a = a.crop(a.getbbox()); z = lado * Q / max(a.size); a = a.resize((max(1, round(a.width * z)), max(1, round(a.height * z))), Image.LANCZOS)
    w, h = a.width / Q, a.height / Q; x0, y0 = round((x - w / 2 - t.X[0, 0]) * Q), round((base - h - t.Y[0, 0]) * Q); g = Image.new('RGBA', (t.X.shape[1], t.X.shape[0])); g.paste(a, (x0, y0))
    # a sombra segue o contorno de baixo: escura onde o objeto toca o chão, some onde ele se levanta
    v = np.asarray(a.getchannel('A')) > 120; pe = v.shape[0] - 1 - v[::-1].argmax(0); f = np.where(v.any(0), np.clip(1 - (v.shape[0] - 1 - pe) / (.38 * v.shape[0]), 0, 1), 0)
    for esp, borra, k in ((max(2, h * .035), max(1.2, h * .016), 1.15), (max(4, h * .11), max(3, h * .05), .6)):
        m = np.zeros((t.X.shape[0], t.X.shape[1]), np.float32); C = np.arange(v.shape[1]) + x0 + round(w * .02 * Q); ok = (C >= 0) & (C < m.shape[1]) & (f > 0); yy = np.arange(m.shape[0])[:, None]; m[:, C[ok]] = (np.abs(yy - (pe[ok] + y0)) < esp * Q / 2) * f[ok]
        m = np.asarray(Image.fromarray((m * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(borra * Q))) / 255.; t.pinta(hx('1a0e04'), np.clip(sombra * k * 1.5 * m, 0, .8))
    g = np.asarray(g).astype(float); t.pinta(g[..., :3], g[..., 3] / 255); return w, h
