"""Ícones no estilo do jogo: transforma um pictograma em ícone pronto e reprova o que não lê bem.

  python icones.py achar pasta,lixeira         procura ícones originais nos layouts (mostra uma folha)
  python icones.py conferir a.png b.png ...    peso, nitidez e folha lado a lado, em tamanho real e 6x

No script de desenho:
  i = desenha(lambda d: d.rectangle([80, 80, 320, 320], fill=255))     máscara 400x400, branco = ícone
  im = icone(i, 44, 44, 20)                      branco com volume, para botão azul e aba
  im = icone(i, 44, 44, 20, tom='marcado')       azul-marinho, para fundo claro ou aba marcada
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import ts3
from escultor import hx, CORES, Q

def desenha(fn, lado=400):
    m = Image.new('L', (lado, lado)); fn(ImageDraw.Draw(m)); return m

def icone(fonte, cw, ch, lado, tom='claro'):
    """fonte: máscara L ou imagem RGBA (usa o alfa). lado = maior medida do pictograma, em unidades do layout."""
    a = fonte if fonte.mode == 'L' else fonte.convert('RGBA').getchannel('A')
    if not a.getbbox(): raise ValueError('ícone vazio')
    a = a.crop(a.getbbox()); z = lado * Q / max(a.size); a = a.resize((max(1, round(a.width * z)), max(1, round(a.height * z))), Image.LANCZOS)
    M = Image.new('L', (cw * Q, ch * Q)); M.paste(a, ((M.width - a.width) // 2, (M.height - a.height) // 2)); o = Image.new('RGBA', M.size)
    if tom == 'claro':   # luz de cima, sombra curta para baixo e à direita, como nos botões do Criar um Estilo
        s = Image.new('L', M.size); s.paste(M.filter(ImageFilter.GaussianBlur(3)).point(lambda v: int(v * .75)), (2, 4)); som = Image.new('RGBA', M.size, tuple(int(v) for v in hx(CORES['icone_sombra'])) + (0,)); som.putalpha(s); o = som
        y0 = (M.height - a.height) // 2; g = np.clip((np.arange(M.height) - y0) / max(1, a.height), 0, 1)[:, None, None]; c = np.broadcast_to(hx(CORES['icone_claro']) * (1 - g) + hx(CORES['icone_claro_base']) * g, (M.height, M.width, 3))
    else: c = np.broadcast_to(hx(CORES['icone_marcado']), (M.height, M.width, 3))
    f = Image.fromarray(np.dstack([c, np.asarray(M)]).round().astype(np.uint8), 'RGBA'); return Image.alpha_composite(o, f).resize((cw, ch), Image.BOX)

def medidas(img):
    """(lado, cheio, meio-tom): maior medida em px, quanto do quadro o desenho ocupa, quanto da tinta virou cinza."""
    a = np.asarray(img.convert('RGBA')).astype(float); L = a[..., :3].max(-1); al = a[..., 3] / 255
    forte = al * (np.abs(L - np.median(L[al > .9]) if (al > .9).any() else L * 0) < 60)          # ignora a sombra
    b = Image.fromarray(((forte > .5) * 255).astype(np.uint8)).getbbox()
    if not b: return 0, 0, 1
    c = forte[b[1]:b[3], b[0]:b[2]]; return max(c.shape), float((c > .5).mean()), float(((c > .15) & (c < .85)).sum() / max(1, (c > .15).sum()))

def erros(ics):
    """ics: {nome: imagem no tamanho final}. Só ícones, sem o botão atrás."""
    r = []; m = {n: medidas(i) for n, i in ics.items()}; L = [v[0] for v in m.values()]
    for n, (l, cheio, meio) in m.items():
        if l < 12: r.append(f'{n}: {l} px, pequeno demais para ler (mínimo 12)')
        if cheio < .22: r.append(f'{n}: traço fino, só {cheio:.0%} preenchido; o jogo usa forma cheia')
        if meio > .62: r.append(f'{n}: {meio:.0%} da tinta é borda borrada; tire detalhes ou engrosse')
    if L and max(L) - min(L) > 5: r.append(f'tamanhos muito diferentes no mesmo grupo: de {min(L)} a {max(L)} px')
    return r

def folha(ics, saida, fundo='5b86d6', colunas=6):
    L = list(ics.items())
    if len(L) > colunas:
        P = [folha(dict(L[i:i + colunas]), None, fundo, colunas) for i in range(0, len(L), colunas)]; S = Image.new('RGB', (max(p.width for p in P), sum(p.height for p in P)), P[0].getpixel((0, 0))); y = 0
        for p in P: S.paste(p, (0, y)); y += p.height
        S.save(saida); return S
    w = max(i.width for i in ics.values()); h = max(i.height for i in ics.values()); S = Image.new('RGBA', (len(ics) * (w * 6 + 16) + 16, h * 6 + h + 48), tuple(int(v) for v in hx(fundo)) + (255,)); d = ImageDraw.Draw(S)
    for k, (n, i) in enumerate(ics.items()):
        x = 16 + k * (w * 6 + 16); i = i.convert('RGBA'); S.alpha_composite(i, (x, 8)); S.alpha_composite(i.resize((i.width * 6, i.height * 6), Image.NEAREST), (x, h + 16)); d.text((x, h * 7 + 24), n[:28], fill='white')
    S = S.convert('RGB')
    if saida: S.save(saida)
    return S

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    if len(sys.argv) < 3: sys.exit(__doc__)
    if sys.argv[1] == 'conferir':
        ics = {os.path.basename(p)[:-4]: Image.open(p) for p in sys.argv[2:]}; e = erros(ics); folha(ics, 'icones.png')
        for n, i in ics.items(): print('%-24s %2d px  %3.0f%% cheio' % (n, *[medidas(i)[0], medidas(i)[1] * 100]))
        print('folha em icones.png'); print('\n'.join('ERRO ' + x for x in e) or 'ícones aprovados'); sys.exit(bool(e))
    PT = {'pasta': 'save', 'salvar': 'save', 'lixeira': 'trash delete', 'desfazer': 'undo', 'refazer': 'redo', 'cadeado': 'lock', 'buscar': 'search find', 'fechar': 'close cancel', 'ok': 'accept ok apply', 'mais': 'add plus', 'camera': 'camera', 'girar': 'rotate', 'copiar': 'copy clone duplicate', 'seta': 'arrow next prev', 'favorito': 'favorite heart', 'filtro': 'filter', 'casa': 'home house', 'sim': 'sim', 'comprar': 'buy purchase shop', 'vender': 'sell', 'planta': 'plant garden', 'flor': 'flower', 'arvore': 'tree', 'dinheiro': 'money funds simoleon', 'carrinho': 'cart shopping', 'comida': 'food recipe', 'menos': 'minus remove', 'ajuda': 'help', 'opcoes': 'options settings', 'inventario': 'inventory', 'foto': 'photo picture', 'musica': 'music', 'livro': 'book', 'dado': 'random dice', 'ordenar': 'sort', 'mapa': 'map', 'telefone': 'phone'}
    pal = [w for t in sys.argv[2].lower().split(',') for w in PT.get(t, t).split()]; ach = {}
    for nome in ts3.nomes_dos_layouts().values():
        for o, *_ in ts3.janelas(ts3.layout_do_jogo(nome)):
            t = ' '.join(filter(None, [(ts3.prop(o, k).get('value') if ts3.prop(o, k) is not None else '') for k in ('TooltipText', 'Caption', 'Name')])).lower()
            if any(w in t.replace('/', ' ').replace(':', ' ').replace('_', ' ').split() or len(w) > 4 and w in t for w in pal):
                for i in ts3.imagens(o):
                    if i not in ach and len(ach) < 24:
                        try: im = ts3.textura(i)
                        except Exception: continue
                        if max(im.size) <= 72: ach[i] = (im, nome, t)
    if not ach: sys.exit('nada com esse nome; veja as folhas dos layouts parecidos: ts3.py folha NOME')
    p = ts3.saida('folhas', 'achados.png'); folha({i.split(':')[-1][:12]: v[0] for i, v in ach.items()}, p); print('\n'.join(f'{i}  {v[1]}  {v[2][:60]}' for i, v in ach.items())); print('folha em', p)
