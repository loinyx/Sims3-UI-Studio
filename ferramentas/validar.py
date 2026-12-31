"""Os portões da receita. Só um projeto que passa em todos pode ser entregue.

  python validar.py PASTA            roda os portões e escreve VALIDACAO.md e validacao.png na pasta
  python validar.py PASTA --ideias   portão das alternativas: cada uma em alternativas/A, alternativas/B..., com um .package de desenho
  python validar.py PASTA --juri TELA [TELA...]     prepara a prova do juiz: juri.png (telas originais e a sua, embaralhadas)
  python validar.py --teste          confere o próprio validador

A PASTA do projeto tem: PROJETO.md, referencias.png, ideias.png, MOD.package, MOD.cs, cenas.json, fluxo.json ou modelo.js, *Logica.cs, *Teste.cs, jogador.json, juiz.json e, no fim, jogo.json.
Saída: 0 = entregue; 1 = falta o teste no jogo; 2 = reprovado.
"""
import glob, hashlib, json, os, random, re, sys, shutil
import numpy as np
from PIL import Image, ImageFilter
import ts3, conferir, funciona, acabamento
import detalhes

FORMAS = ('janela dupla', 'janela única', 'painel lateral', 'gaveta', 'canto', 'objeto', 'cena', 'mapa', 'diagrama', 'um por vez', 'no mundo')
SECOES = ('Cena de uso', 'Produto', 'Verbo', 'Família', 'Caminho', 'Grau', 'Referências', 'Alternativas', 'Escolha', 'Ações', 'Coerência')
CENAS = {'vazio': 'nada para mostrar', 'cheio': 'tudo o que cabe, com conteúdo real', 'texto longo': 'os maiores textos possíveis', 'limite': 'a ação principal impedida (sem dinheiro, sem seleção)', 'mouse': 'o mouse em cima do item principal', 'oculto': 'o painel recolhido'}
NOTAS = ('Parentesco', 'Forma', 'Clareza', 'Hierarquia', 'Ideia', 'Comportamento', 'Acabamento', 'Cor', 'Ícones', 'Ergonomia')
JOGO = ('abre', 'dicas por cima', 'todos os botões', 'clique duplo rápido', 'ocultar e voltar', 'desfazer', 'cancelar', 'confirmar', 'clique não atravessa', 'salvar, sair e carregar', 'interface aumentada', '1280x720', 'igual à imagem aprovada')

def marca(pasta, tudo=False):
    """Impressão digital do que foi julgado: imagens, layout, cenas e fluxo. Mudou o desenho, o julgamento antigo não vale mais.
    tudo=True inclui o script: é a do teste no jogo."""
    h = hashlib.sha256(); rec = conferir.abrir(pacote(pasta))
    for k in sorted(rec):
        if tudo or k[0] in (ts3.LAYO, ts3.PNG): h.update(repr(k).encode() + rec[k])
    for n in ('cenas.json', 'fluxo.json', 'modelo.js'):
        p = os.path.join(pasta, n)
        if os.path.exists(p): h.update(open(p, 'rb').read())
    return h.hexdigest()[:12]

def le_json(p):
    try: return json.load(open(p, encoding='utf-8-sig')), None
    except FileNotFoundError: return None, os.path.basename(p) + ' não existe'
    except ValueError as e: return None, f'{os.path.basename(p)} está com erro: {e}'

def ideia(pasta, md):
    r = []; partes = {m[1].strip().lower(): m[2].strip() for m in re.finditer(r'^#+\s*(?:\d+\.?\s*)?(.+?)\s*$\n(.*?)(?=^#|\Z)', md, re.M | re.S)}
    for s in SECOES:
        t = next((v for k, v in partes.items() if k.startswith(s.lower())), None)
        if t is None: r.append(f'PROJETO.md sem a seção "{s}"')
        elif len(t) < 25: r.append(f'seção "{s}" sem conteúdo')
    # Caminho: a tela original de onde esta nasce, com o destino de cada peça dela
    c = next((v for k, v in partes.items() if k.startswith('caminho')), ''); m = re.search(r'tela:\s*(\w+)', c, re.I)
    if not m: r.append('Caminho sem a linha "tela: NOME" (a tela original mais próxima; veja ts3.py caminho NOME)')
    else:
        try: falta = [q for q, v in ts3.pecas(m[1]).items() if any(w * h > 900 and s for *_, w, h, s in v) and q not in c.lower()]
        except Exception: falta = []; r.append(f'Caminho aponta para uma tela que não existe no jogo: {m[1]}')
        if falta: r.append('Caminho não diz o destino destas peças de ' + m[1] + ' (usada, adaptada ou retirada, e por quê): ' + ', '.join(falta))
    # Produto: em que momentos o jogador precisa disto, e o que se resolve sem janela nova
    d = next((v for k, v in partes.items() if k.startswith('produto')), '')
    for w, q in (('antes', 'o que acontece antes de abrir'), ('durante', 'a decisão que se toma nela'), ('depois', 'onde o jogador acompanha quando a tela está fechada'), ('sem tela', 'o que o jogo já resolve sem janela nova')):
        if not re.search(rf'^[-*|\s]*{w}\s*[:|]\s*\S.{{24,}}', d, re.M | re.I): r.append(f'Produto sem a linha "{w}: ..." ({q})')
    # Alternativas: 5 (ou 3 num pedido pequeno), sendo 1 fiel e 2 que repensam o uso
    t = next((v for k, v in partes.items() if k.startswith('alternativas')), ''); linhas = re.findall(r'^[-*\s]*([A-H])[).:\s-]+\(?(fiel|repensada|livre|imersiva)\b(.*)$', t, re.M | re.I); T = [x[1].lower() for x in linhas]
    if not 3 <= len(T) <= 8 or T.count('fiel') < 1 or T.count('repensada') < min(2, len(T) - 1) or len(T) > 3 and not (T.count('livre') and T.count('imersiva')): r.append(f'Alternativas: preciso de 5 linhas como "A: fiel, ..."; uma fiel, duas repensadas, uma livre e uma imersiva (3 num pedido pequeno: fiel e duas repensadas). Achei {T}')
    F, O = {}, {}
    for l, _, resto in linhas:
        f = re.search(r'forma:?\s*(' + '|'.join(FORMAS) + r')\b', resto, re.I); o = re.search(r'tela:?\s*(\w+)', resto, re.I)
        if not f: r.append(f'alternativa {l} sem "forma ..." (uma destas: {", ".join(FORMAS)})')
        else: F.setdefault(f[1].lower(), []).append(l)
        if not o: r.append(f'alternativa {l} sem "tela NOME" (a original de onde ela nasce)')
        else: O.setdefault(o[1].lower(), []).append(l)
        if not re.search(r'aposta:?\s*\S.{20,}', resto, re.I): r.append(f'alternativa {l} sem "aposta ..." (o que ela muda na vida do jogador, e o que ela perde)')
    r += [f'{" e ".join(v)} têm a mesma forma ({k}): é a mesma tela com outra roupa. Mude a estrutura de uma' for k, v in F.items() if len(v) > 1] + [f'{" e ".join(v)} nascem da mesma tela original ({k})' for k, v in O.items() if len(v) > 1]
    for n in ('referencias.png',) + (() if os.path.isdir(os.path.join(pasta, 'alternativas')) else ('ideias.png',)):
        p = os.path.join(pasta, n)
        if not os.path.exists(p): r.append(n + ' não existe')
        elif min(Image.open(p).size) < 300: r.append(n + ' pequena demais para comparar')
    return r

def visiveis(rec):
    """Janelas que aparecem mesmo, na ordem do layout."""
    for k, b in rec.items():
        if k[0] != ts3.LAYO: continue
        oculto = None
        for o, n, x, y, w, h in ts3.janelas(b.decode('utf-8-sig')):
            if oculto is not None and n > oculto: continue
            oculto = None
            if not int(ts3.prop(o, 'WindowFlags').get('value'), 16) & 1: oculto = n; continue
            yield o, n, x, y, w, h

def ergonomia(rec):
    r = []; J = list(visiveis(rec)); ch = lambda o: ts3.prop(o, 'ControlID').get('value')
    B = [(x, y, w, h, ch(o), o) for o, n, x, y, w, h in J if 'Button' in (o.get('cls') or '')]
    D = [j for j in J if ts3.imagens(j[0])]
    if D:
        x0, y0, x1, y1 = min(j[2] for j in D), min(j[3] for j in D), max(j[2] + j[4] for j in D), max(j[3] + j[5] for j in D)
        if x1 - x0 > 1024 or y1 - y0 > 720: r.append(f'a tela mede {x1-x0:g}x{y1-y0:g}; em 1280x720 não cabe (máximo 1024x720)')
    for i, a in enumerate(B):
        t = ts3.prop(a[5], 'TooltipText'); cap = ts3.prop(a[5], 'Caption')
        if (t is None or not t.get('value')) and (cap is None or not cap.get('value')): r.append(f'botão {a[4]} sem dica')
        for b in B[i + 1:]:
            ix, iy = min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0]), min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1])
            if ix > 0 and iy > 0 and ix * iy > .25 * min(a[2] * a[3], b[2] * b[3]): r.append(f'botões {a[4]} e {b[4]} disputam o mesmo clique')
    T = [(x, y, w, h, ts3.prop(o, 'Caption').get('value'), ch(o), o) for o, n, x, y, w, h in J if o.get('cls') == 'Text' and ts3.prop(o, 'Caption') is not None and ts3.prop(o, 'Caption').get('value')]
    cx = []
    for x, y, w, h, s, id, o in T:
        pt = conferir.PT.get(int(ts3.prop(o, 'TextFont').get('value'), 0), 12); l = conferir._fonte(pt).getlength(s); li = max(1, int(h // (pt * 1.6))); m = ts3.prop(o, 'HorizontalAlign').get('value') == '4'
        lw = min(l, w); cx.append((x + ((w - lw) / 2 if m else 0), y + h / 2 - min(li, -(-l // max(w, 1))) * pt * .8, lw, min(li, -(-l // max(w, 1))) * pt * 1.6, s, id))
        if re.search('[A-Za-zÀ-ú]{3}', s) and l * 1.3 > w * li: r.append(f'texto {id} "{s[:22]}" não tem 30% de folga para outros idiomas: precisa de {l * 1.3 / li:.0f} de largura e tem {w:g}')
    for i, a in enumerate(cx):
        for b in cx[i + 1:]:
            if min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0]) > 2 and min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1]) > 3: r.append(f'textos se cobrem: "{a[4][:18]}" ({a[5]}) e "{b[4][:18]}" ({b[5]})')
    return r

def sem_cor(rec):
    """Marcado precisa se distinguir do normal também para quem não vê cores: em tons de cinza."""
    r = []; png = {k[2]: b for k, b in rec.items() if k[0] == ts3.PNG}; vistos = set()
    for o, *_ in visiveis(rec):
        p = ts3.prop(o, 'ButtonDrawable')
        if p is None: continue
        v = [int(i, 16) for i in re.findall(r'key="[0-9a-fA-F]{8}:[0-9a-fA-F]{8}:([0-9a-fA-F]{16})"', ts3.ET.tostring(p, 'unicode'))[:8]]
        if len(v) < 5 or v[0] == v[4] or (v[0], v[4]) in vistos or v[0] not in png or v[4] not in png: continue
        vistos.add((v[0], v[4])); a, b = [np.asarray(Image.alpha_composite(Image.new('RGBA', i.size, (150, 170, 200, 255)), i).convert('L'), float) for i in (Image.open(__import__('io').BytesIO(png[q])).convert('RGBA') for q in (v[0], v[4]))]
        if a.shape == b.shape and np.sort(np.abs(a - b).ravel())[-max(1, a.size // 12):].mean() < 28: r.append(f"botão {ts3.prop(o, 'ControlID').get('value')}: marcado só se percebe pela cor")
    return r

def situacoes(pasta, rec):
    C, e = le_json(os.path.join(pasta, 'cenas.json')); r = []; I = []
    if e: return [e], I
    nomes = {k.lower(): v for k, v in C.items()}
    for n, q in CENAS.items():
        v = next((v for k, v in nomes.items() if k.startswith(n)), None)
        if v is None: r.append(f'falta a cena "{n}": {q}')
        elif isinstance(v, str) and len(v) < 30: r.append(f'cena "{n}": explique por que não se aplica')
    for nome, mud in C.items():
        if isinstance(mud, str): continue
        q, faltam = conferir.aplicar(rec, mud, pasta); I.append((nome, conferir.previa(q))); r += [f'cena "{nome}": não existe a janela 0x{f:08X}' for f in faltam]
        r += [f'cena "{nome}": {x}' for x in ergonomia(q) + [a for a in conferir.avisos(q) if 'texto' in a or 'contraste' in a]]
    f = [np.asarray(i.convert('L').resize((64, 48)), float) for _, i in I]
    for a in range(len(f)):
        for b in range(a + 1, len(f)):
            if np.abs(f[a] - f[b]).max() < 3: r.append(f'cenas "{I[a][0]}" e "{I[b][0]}" são a mesma imagem')
    return list(dict.fromkeys(r)), I

def juiz(pasta):
    J, e = le_json(os.path.join(pasta, 'juiz.json'))
    if e: return [e + ': quem desenhou não aprova. Siga a seção do juiz em guia/provar.md']
    r = []
    if J.get('marca') != marca(pasta): r.append(f'o julgamento é de outra versão do desenho (a atual é {marca(pasta)}): julgue de novo')
    if not J.get('juiz'): r.append('juiz.json não diz quem julgou')
    if J.get('desenhou'): r.append('quem julgou também desenhou')
    N = J.get('notas') or {}
    for n in NOTAS:
        v = N.get(n) or {}; v = v if isinstance(v, dict) else {'nota': v}
        if v.get('nota') != 2: r.append(f'nota de {n}: {v.get("nota")}. {v.get("porque", "")}')
        elif len(v.get('porque', '')) < 25: r.append(f'nota de {n} sem dizer o que foi visto')
    if J.get('parece_de_fora'): r.append('no júri, a tela pareceu de fora: ' + str(J.get('motivo', '')))
    return r + [f'defeito {d.get("gravidade")}: {d.get("o_que")} em {d.get("onde")}' for d in J.get('defeitos', []) if d.get('gravidade') != 'baixa']

def jogo(pasta):
    J, e = le_json(os.path.join(pasta, 'jogo.json'))
    if e: return [e + ': falta alguém testar no jogo']
    r = [] if J.get('marca') == marca(pasta, True) else ['o teste no jogo é de outra versão (a atual é ' + marca(pasta, True) + ')']
    if not any(os.path.exists(os.path.join(pasta, p)) for p in J.get('prints', [])): r.append('sem print do jogo')
    return r + [f'no jogo, "{n}": {J.get(n, "não testado")}' for n in JOGO if J.get(n) != 'ok']

def juri(pasta, telas):
    """Telas originais e a sua, no mesmo fundo e na mesma escala, embaralhadas. A resposta fica em juri-resposta.txt."""
    rec = conferir.abrir(pacote(pasta)); C, e = le_json(os.path.join(pasta, 'cenas.json')); cheio = next((v for k, v in (C or {}).items() if k.lower().startswith('cheio')), {})
    minha = conferir.previa(conferir.aplicar(rec, cheio, pasta)[0]); fundo = (92, 96, 88); T = []
    for n, i in [('MOD', minha)] + [(t, ts3.tela(t)) for t in telas]:
        a = np.asarray(i.convert('RGB')).astype(int); m = np.abs(a - a[-1, -1]).max(-1) > 6; y, x = np.where(m); i = i.convert('RGB').crop((max(0, x.min() - 12), max(0, y.min() - 12), x.max() + 12, y.max() + 12)); q = np.asarray(i).copy(); q[(np.abs(q.astype(int) - a[-1, -1]).max(-1) <= 6)] = fundo; T.append((n, Image.fromarray(q)))
    random.shuffle(T); conferir.folha([('ABCDEFGH'[k], i.convert('RGBA')) for k, (_, i) in enumerate(T)], 2000).convert('RGB').save(os.path.join(pasta, 'juri.png'))
    open(os.path.join(pasta, 'juri-resposta.txt'), 'w', encoding='utf-8').write('\n'.join('ABCDEFGH'[k] + ' = ' + n for k, (n, _) in enumerate(T))); print('juri.png pronta. Dê ao juiz: juri.png, validacao.png, JUIZ.md e a marca', marca(pasta), '- nunca juri-resposta.txt')

def pacote(pasta):
    p = glob.glob(os.path.join(pasta, '*.package'))
    if len(p) != 1: sys.exit(f'a pasta precisa ter um .package só; tem {len(p)}')
    return p[0]

def ideias(pasta):
    """As alternativas, antes da escolha: estruturas diferentes de verdade e todas com acabamento."""
    md = open(os.path.join(pasta, 'PROJETO.md'), encoding='utf-8').read() if os.path.exists(os.path.join(pasta, 'PROJETO.md')) else ''
    m = re.search(r'^[-*\s]*referência de cor:\s*(.+)$', md, re.M | re.I); conferir.REFERENCIA[:] = m[1].replace(',', ' ').split() if m else []
    G = [('1. Ideia', [x for x in ideia(pasta, md) if '"Escolha"' not in x])]; I = {}; boas = []
    for d in sorted(glob.glob(os.path.join(pasta, 'alternativas', '[A-H]'))):
        rec = conferir.abrir(pacote(d)); l = os.path.basename(d); I[l] = conferir.previa(rec); v = ['ERRO ' + x for x in conferir.erros(rec)] + conferir.avisos(rec) + acabamento.acabamento(rec) + [x for x in ergonomia(rec) if '30%' not in x]
        ok = aceitos(md); v = [x for x in dict.fromkeys(v) if x.startswith('ERRO') or not any(a in x.lower() for a, _ in ok)] + detalhes.portao(d); G.append((f'Alternativa {l}', v)); boas += [] if v else [(l, d)]      # defeito de detalhe não se aceita, corrige-se
    k = sorted(I); v = [] if len(k) >= 3 else [f'achei {len(k)} alternativa(s) em alternativas/A, B...; preciso de 5 (3 num pedido pequeno)']
    v += acabamento.contornos(I, md)
    for l in k:
        q = [x for x in ergonomia(conferir.abrir(pacote(os.path.join(pasta, 'alternativas', l)))) if '30%' in x]; q and print(f'{l}: {len(q)} textos sem folga para outros idiomas; resolva na letra escolhida')
    G.append(('Diferença', v))
    for n, v in G: print(f'{n}: {"passou" if not v else "REPROVADO"}'); [print('  -', x) for x in v]
    if I: conferir.folha([(l, i) for l, i in I.items()], 2600).convert('RGB').save(os.path.join(pasta, 'ideias.png')); print('ideias.png: as alternativas lado a lado, na mesma escala')
    e = os.path.join(pasta, 'entrega'); shutil.rmtree(e, ignore_errors=True)
    if any(v for _, v in G): print('\nNADA PARA MOSTRAR AINDA. Corrija e rode de novo; a pasta entrega/ só existe quando tudo passa.'); return 2
    os.makedirs(e); [shutil.copy(os.path.join(d, 'desenho.png'), os.path.join(e, l + '.png')) for l, d in boas]; print('entrega/: estas imagens podem ser mostradas'); return 0

def aceitos(md):
    """Linhas "aceito: trecho do aviso | motivo". Só avisos de desenho podem ser aceitos; motivo com menos de 25 letras não vale."""
    return [(a.strip().lower(), m.strip()) for a, m in re.findall(r'^[-*\s]*aceito:\s*(.+?)\s*\|\s*(.+)$', md, re.M | re.I) if len(m.strip()) >= 25 and len(a.strip()) >= 8]

def validar(pasta):
    md = open(os.path.join(pasta, 'PROJETO.md'), encoding='utf-8').read() if os.path.exists(os.path.join(pasta, 'PROJETO.md')) else ''; ok = aceitos(md); rec = conferir.abrir(pacote(pasta))
    m = re.search(r'^[-*\s]*referência de cor:\s*(.+)$', md, re.M | re.I); conferir.REFERENCIA[:] = m[1].replace(',', ' ').split() if m else []
    cenas, I = situacoes(pasta, rec); est = conferir.estados(rec)
    G = [('1. Ideia', ideia(pasta, md), 0), ('2. Desenho', [('ERRO ' + x) for x in conferir.erros(rec)] + conferir.avisos(rec) + acabamento.acabamento(rec) + [f'{n}: {x}' for n, im in I if n.lower().startswith('cheio') for x in acabamento.peso(im)], 1), ('3. Uso', ergonomia(rec) + sem_cor(rec), 1), ('4. Situações', cenas, 1),
         ('5. Fluxo', funciona.fluxo(pasta, rec), 0), ('6. Movimento', funciona.movimento(pasta, rec, md), 1), ('7. Jogador', funciona.jogador(pasta, marca(pasta), rec), 0), ('8. Juiz', juiz(pasta), 0),
         ('9. Código', funciona.codigo(pasta, rec), 0), ('10. Jogo', jogo(pasta), 0)]
    L = ['# Validação', '', f'Versão do desenho: `{marca(pasta)}`. Versão do pacote: `{marca(pasta, True)}`', '']; falhou = []
    for nome, v, pode in G:
        ac = [(x, m) for x in v for a, m in ok if pode and not x.startswith('ERRO') and a in x.lower()]; v = [x for x in v if x not in [q for q, _ in ac]]
        L += [f'## {nome}: {"passou" if not v else "REPROVADO"}', ''] + ['- ' + x for x in v] + [f'- aceito: {x} ({m})' for x, m in ac] + ['']; falhou += [nome] if v else []
    r = 0 if not falhou else 1 if falhou == ['10. Jogo'] else 2
    L += ['**' + ('Pronto para entregar.', 'Desenho aprovado. Falta o teste no jogo: diga isso na entrega.', 'Não entregue: volte à etapa reprovada.')[r] + '**']
    open(os.path.join(pasta, 'VALIDACAO.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    if I:   # a mesma tela normal, desfocada (o destaque é o que sobra) e sem cor
        b = I[next((k for k, (n, _) in enumerate(I) if n.lower().startswith('cheio')), 0)][1].convert('RGB'); F = conferir.folha(I + [('desfocada: o que sobra é o destaque', b.filter(ImageFilter.GaussianBlur(7)).convert('RGBA')), ('sem cor', b.convert('L').convert('RGBA'))])
        S = Image.new('RGB', (max(F.width, est.width), F.height + est.height + 12), (30, 40, 70)); S.paste(F.convert('RGB'), (0, 0)); S.paste(est.convert('RGB'), (0, F.height + 12)); S.save(os.path.join(pasta, 'validacao.png'))
    if I:   # depois da escolha: as situações que podem ser mostradas, com a mesma exigência das alternativas
        e = os.path.join(pasta, 'entrega'); ruins = [f for f in falhou if f[:2] in ('1.', '2.', '3.', '4.')]; falta = detalhes.portao(pasta) if os.path.exists(os.path.join(pasta, 'desenho.png')) else ['falta desenho.png na pasta do projeto']
        shutil.rmtree(e, ignore_errors=True)
        if ruins or falta: L += ['', 'entrega/ não foi criada: ' + '; '.join(ruins + falta[:4])]
        else: os.makedirs(e); [im.convert('RGB').save(os.path.join(e, f'{k:02d} {re.sub(chr(91) + "^" + chr(92) + "w -]", "", n)}.png')) for k, (n, im) in enumerate(I, 1)]; L += ['', 'entrega/: uma imagem por situação, podem ser mostradas']
    curto = [l for l in L[4:] if l and not l.startswith('- aceito')]; n = 0
    for l in curto:      # na tela, até 6 linhas por portão; tudo está em VALIDACAO.md
        n = n + 1 if l.startswith('- ') else 0
        if n <= 6: print(l[:220])
        elif n == 7: print('  ... mais em VALIDACAO.md')
    return r

def teste():
    from layout import fundo, botao, texto, R, FONTE, layout, VISIVEL
    f = lambda filhos: {(ts3.LAYO, 0, 1): layout(fundo(1, R(0, 0, 300, 200), None, filhos, VISIVEL)).encode()}
    a = ergonomia(f([botao(2, R(0, 0, 40, 40), 'x'), botao(3, R(10, 0, 40, 40), 'x', dica='Ok')])); assert any('sem dica' in x for x in a) and any('mesmo clique' in x for x in a), a
    a = ergonomia(f([texto(4, R(0, 0, 60, 16), FONTE[10], 1, legenda='Ingredientes'), texto(5, R(0, 6, 60, 16), FONTE[10], 1, legenda='Preços')])); assert any('se cobrem' in x for x in a) and any('30%' in x for x in a), a
    assert not ergonomia(f([botao(2, R(0, 0, 40, 40), 'x', dica='Ok'), texto(4, R(60, 0, 200, 16), FONTE[10], 1, legenda='Tudo certo')]))
    assert aceitos('aceito: botões iguais | são estrelas, a posição é do céu de verdade') and not aceitos('aceito: botões iguais | ok')
    L = '# Alternativas\nA: fiel; tela Shop; forma janela dupla; aposta: ninguém percebe que é mod, mas ocupa tudo\nB: repensada; tela Buy; forma canto; aposta: fica aberta enquanto se joga, mas cabe pouco\nC: repensada; tela Shop; forma janela dupla; aposta: a mesma lista com outra pergunta no título\n'
    a = ideia('.', L); assert any('A e C têm a mesma forma' in x for x in a) and any('A e C nascem' in x for x in a) and not any('alternativa B' in x for x in a), a
    print('validador em ordem')

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    if a[0] == '--teste': teste()
    elif not os.path.isdir(a[0]): sys.exit(f'a pasta "{a[0]}" não existe. A pasta vem primeiro: python validar.py PASTA --ideias')
    elif '--ideias' in a: sys.exit(ideias(a[0]))
    elif '--juri' in a: juri(a[0], a[a.index('--juri') + 1:])
    else: sys.exit(validar(a[0]))
