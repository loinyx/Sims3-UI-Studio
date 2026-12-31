"""Troca a tela de um mod que já existe por uma nova, sem mexer no script dele.

  python adaptar.py mod.package PASTA                                 1. raio-x: antes.png, o que está fora do padrão e o contrato
  python adaptar.py mod.package mapa.json desenho.package SAIDA       2. põe a tela nova no lugar da antiga e confere o contrato

O contrato (PASTA/contrato.json) é a lista de janelas que o script procura pelo número. A tela nova pode ter outra forma,
outra ordem e outra pele, mas cada número precisa continuar existindo, com o mesmo tipo.
mapa.json: {"layout": "0x...",                                        qual tela do mod (está no contrato)
  "janelas": {"nome na fábrica": "0xANTIGO", ...},                    nome de ids.json, ao lado do desenho.package
  "vivos": {"0xANTIGO": "nome do espaco", ...},                       controles que o jogo preenche (grade, campo de digitar, barra): vão para
                                                                      um bloco "espaco" da fábrica, ou [x, y, w, h]. Vários no mesmo espaço
                                                                      mantêm o arranjo antigo, a partir da esquerda
  "esconder": ["0xANTIGO", ...]}                                      o script procura, mas o jogador não precisa mais ver
O arquivo original nunca é alterado: a saída é outro pacote. Para publicar o mod de outra pessoa, peça a autorização dela.
"""
import copy, io, json, os, re, sys
import xml.etree.ElementTree as ET
from PIL import Image
import ts3, conferir, layout as _l

BOTAO = {'Button', 'Sims3IconButton', 'IconButton'}; SIMPLES = BOTAO | {'Window', 'Text'}
DIALOGOS = {'ObjectPickerDialog': 'lista de escolha', 'TwoButtonDialog': 'pergunta de sim ou não', 'ThreeButtonDialog': 'pergunta com três respostas', 'SimpleMessageDialog': 'aviso', 'StringInputDialog': 'campo de digitar', 'ComboSelectionDialog': 'caixa de opções', 'StyledNotification': 'bilhete no canto'}
def tipo(c): return 'botão' if c in BOTAO else {'Text': 'texto', 'Window': 'janela'}.get(c, c)
def val(o, n, p=''): q = ts3.prop(o, n); return q.get('value') if q is not None and q.get('value') is not None else p
def num(o): return int(val(o, 'ControlID', '0'), 0)
def layouts(rec): return {'0x%016X' % k[2]: (k, b.decode('utf-8-sig')) for k, b in rec.items() if k[0] == ts3.LAYO}
def tudo(o): return [q for q in o.iter('object') if ts3.prop(q, 'ControlID') is not None]

def contrato(xml):
    """{id: tipo, posição, texto, se começa visível} das janelas numeradas, na ordem das camadas."""
    r = {}
    for o, n, x, y, w, h in ts3.janelas(xml):
        if num(o): r['0x%08X' % num(o)] = dict(tipo=tipo(o.get('cls')), area=[round(v) for v in (x, y, w, h)], visivel=bool(int(val(o, 'WindowFlags', '1'), 0) & 1), **({'texto': val(o, 'Caption')} if val(o, 'Caption') else {}), **({'dica': val(o, 'TooltipText')} if val(o, 'TooltipText') else {}))
    return r

def raiox(rec, pasta):
    import acabamento
    os.makedirs(pasta, exist_ok=True); L = layouts(rec); A = []; C = {}; png = {k[2]: b for k, b in rec.items() if k[0] == ts3.PNG}
    dll = b''.join(ts3.desembrulhar_dll(b) for k, b in rec.items() if k[0] == ts3.S3SA); usa = [f'{n} ({p})' for n, p in DIALOGOS.items() if n.encode() in dll]
    if usa: print('usa diálogos do próprio jogo, que já estão no padrão:', ', '.join(usa))
    if not dll: print('sem script no pacote: ou é troca de tela do jogo, ou o script está em outro arquivo')
    if not L: print('o mod não tem tela própria. ' + ('Dar a ele uma tela sua pede mudar o script: é um mod novo de interface, siga o caminho normal.' if dll else '')); return
    pega = lambda q: Image.open(io.BytesIO(png[int(q, 16)])).convert('RGBA') if int(q, 16) in png else ts3.textura(q)
    for i, (n, (k, x)) in enumerate(L.items()):
        c = contrato(x); C[n] = dict(janelas=c); raiz = ET.fromstring(x.lstrip('\ufeff')).findall('object'); im = {q for o, *_ in ts3.janelas(x) for q in ts3.imagens(o)}; meu = [q for q in im if int(q, 16) in png]
        t = ts3.desenha(x, pega); arq = f'antes_{i + 1}.png'; t.save(os.path.join(pasta, arq)); C[n]['imagem'] = arq; vivos = [q for q, v in c.items() if v['tipo'] not in ('botão', 'texto', 'janela')]
        print(f'\n{n}: {arq}, {len(c)} janelas numeradas, {len(im) - len(meu)} peças do jogo e {len(meu)} imagens do mod')
        if vivos: print('  controles que o jogo preenche, vão em "vivos":', ', '.join(f'{q} {c[q]["tipo"]}' for q in vivos))
        if len(raiz) > 1: print(f'  {len(raiz)} raízes: só a primeira é trocada; as outras são moldes de linha que o script copia')
        so = {q: b for q, b in rec.items() if q[0] == ts3.PNG or q == k}; fora = {'%016x' % q: conferir.fora_da_paleta(pega('%016x' % q)) for q in (int(q, 16) for q in meu)}
        v = [f'{len([f for f in fora.values() if f > .12])} imagens com cores que os painéis do jogo não usam'] if any(f > .12 for f in fora.values()) else []
        f = {val(o, 'TextFont') for o, *_ in ts3.janelas(x) if o.get('cls') == 'Text'} - {'0', ''}; f = {int(q, 0) for q in f} - set(conferir.PT); v += [f'{len(f)} letras fora dos tamanhos dos painéis'] if f else []
        for fn in (conferir.erros, conferir.avisos, acabamento.acabamento):
            try: v += [q for q in fn(so) if 'cores que os pain' not in q]
            except Exception as e: v.append(f'não deu para conferir tudo ({type(e).__name__}): olhe {arq}')
        G = {}
        for q in dict.fromkeys(v): G.setdefault(re.sub(r'0x[0-9A-Fa-f]+|[0-9a-f]{16}|"[^"]*"|[\d.,]+', '#', q), []).append(q)
        for q in sorted(G.values(), key=len, reverse=True): print('  FORA DO PADRÃO', q[0] + (f'   (e mais {len(q) - 1} iguais)' if len(q) > 1 else ''))
    json.dump(C, open(os.path.join(pasta, 'contrato.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)

def aplica(rec, mapa, novo, nomes):
    """(pacote com a tela nova, erros, avisos)."""
    L = layouts(rec); n = mapa.get('layout') or next(iter(L)); n = '0x%016X' % int(n, 0)
    if n not in L: raise SystemExit(f'o mod não tem o layout {n}. Tem: {", ".join(L)}')
    k, x = L[n]; velho = ET.fromstring(x.lstrip('\ufeff')); raiz = velho.findall('object')[0]; antes = {num(o): o for o in tudo(raiz) if num(o)}; des = ET.fromstring(next(iter(layouts(novo).values()))[1].lstrip('\ufeff')).findall('object')[0]
    E, A = [], []; troca = {}
    for q, v in mapa.get('janelas', {}).items():
        if not re.match(r'0[xX]', q) and q not in nomes: E.append(f'"{q}" não existe em ids.json'); continue
        i = nomes.get(q, q)
        if isinstance(i, list): E.append(f'"{q}" é um espaço: use "vivos"'); continue
        troca[int(i, 0)] = int(v, 0)
    pos = {num(o): (px, py, w, h) for o, _, px, py, w, h in ts3.janelas(x) if num(o)}; grupo = {}; vivos = {}
    for q, a in mapa.get('vivos', {}).items():
        if isinstance(a, str):
            if not isinstance(nomes.get(a), list): E.append(f'não há bloco "espaco" chamado "{a}" na tela nova'); continue
            if int(q, 0) not in pos: E.append(f'{q} não existe na tela antiga'); continue
            grupo.setdefault(a, []).append(int(q, 0))
        else: vivos[int(q, 0)] = a
    for a, G in grupo.items():
        X, Y, W, H = nomes[a]; bx0, by0, bx1, by1 = min(pos[i][0] for i in G), min(pos[i][1] for i in G), max(pos[i][0] + pos[i][2] for i in G), max(pos[i][1] + pos[i][3] for i in G)
        if len(G) == 1: vivos[G[0]] = [X, Y, W, H]; continue
        if bx1 - bx0 > W or by1 - by0 > H: E.append(f'o espaço "{a}" tem {W}x{H} e o grupo antigo pede {bx1 - bx0:.0f}x{by1 - by0:.0f}')
        for i in G: vivos[i] = [round(X + pos[i][0] - bx0), round(Y + (H - by1 + by0) / 2 + pos[i][1] - by0), round(pos[i][2]), round(pos[i][3])]
    some = {int(q, 0) for q in mapa.get('esconder', [])}; usados = set()
    for o in tudo(des):
        i = num(o)
        if i in troca:
            v = troca[i]; usados.add(v)
            if v not in antes: E.append(f'0x{v:08X} não existe na tela antiga'); continue
            a, b = tipo(antes[v].get('cls')), tipo(o.get('cls'))
            if a != b: E.append(f'0x{v:08X}: era {a} e virou {b}; o script vai falhar ao procurar')
            if a == 'botão' and val(antes[v], 'Caption'): A.append(f'0x{v:08X}: o texto ficava dentro do botão. Se o script troca esse texto, a palavra nova não muda sozinha')
            ts3.prop(o, 'ControlID').set('value', '0x%08X' % v)
        elif i in antes: ts3.prop(o, 'ControlID').set('value', '0')          # número novo que por acaso é um antigo
    filhos = ts3.prop(des, 'Children'); sobra = [i for i in antes if i not in usados and i != num(raiz)]; W, H = [float(v) for v in val(des, 'Area').split(',')][2:]
    neto = {num(q) for i in set(vivos) | some if i in antes for q in tudo(antes[i])[1:]}; vivos = {i: v for i, v in vivos.items() if i not in neto}; some -= neto      # quem mora dentro de outro já vai junto
    dentro = {num(q) for i in set(vivos) | some if i in antes for q in tudo(antes[i])}
    tinta = next((val(o, 'TextColor') for o in tudo(des) if o.get('cls') == 'Text'), None)
    for i, a in vivos.items():
        if i not in antes: E.append(f'0x{i:08X} não existe na tela antiga'); continue
        o = copy.deepcopy(antes[i]); p = ts3.prop(o, 'WinProcs')
        if p is not None: [p.remove(q) for q in list(p) if 'Layout' in q.get('cls')]; p.set('count', str(len(p)))      # a âncora era da tela antiga
        for t in tudo(o):            # texto azul do jogo veste a cor de letra da tela nova; cor com significado (vermelho, verde) fica
            c = ts3.prop(t, 'TextColor'); v = c is not None and int(c.get('value'), 0); tinta and v is not False and (v & 255) > max(v >> 16 & 255, v >> 8 & 255) * 1.3 and c.set('value', tinta)
        ts3.prop(o, 'Area').set('value', '%g,%g,%g,%g' % (a[0], a[1], a[0] + a[2], a[1] + a[3])); filhos.append(o)
        if a[0] < 0 or a[1] < 0 or a[0] + a[2] > W or a[1] + a[3] > H: E.append(f'0x{i:08X}: a posição sai da tela nova')
    for i in some:
        if i in antes: o = copy.deepcopy(antes[i]); f = ts3.prop(o, 'WindowFlags'); f.set('value', '0x%08x' % (int(f.get('value'), 0) & ~1)); filhos.append(o); A.append(f'0x{i:08X} fica escondida: se o script mostrar essa janela durante o uso, ela aparece no lugar antigo')
    vistos = set()
    for o in list(filhos):                     # o que veio junto com um controle vivo não pode repetir número já mapeado
        for q in tudo(o):
            if num(q) and num(q) in vistos: E.append(f'0x{num(q):08X} aparece duas vezes: está em "janelas" e dentro de um controle de "vivos" ou "esconder"')
            vistos.add(num(q))
    for i in sobra:
        if i not in vivos and i not in some and i not in dentro: E.append(f'0x{i:08X} ({tipo(antes[i].get("cls"))}{" " + repr(val(antes[i], "Caption")) if val(antes[i], "Caption") else ""}) sumiu: ponha em "janelas", "vivos" ou "esconder"')
    filhos.set('count', str(len(filhos)))
    for q in ('Children', 'FillDrawable', 'DialogDrawable'):
        p = ts3.prop(raiz, q); p is not None and raiz.remove(p)
    raiz.append(filhos); a = [float(v) for v in val(raiz, 'Area').split(',')]; k_ = ts3.ancora(raiz)          # presa à direita ou embaixo cresce para o lado de dentro
    x0 = a[2] - W if k_ & 8 and not k_ & 4 else a[0]; y0 = a[3] - H if k_ & 2 and not k_ & 1 else a[1]
    if (k_ & 12) == 12 or (k_ & 3) == 3: A.append('a tela antiga estica com a janela do jogo; confira a posição da nova nas três resoluções')
    ts3.prop(raiz, 'Area').set('value', '%g,%g,%g,%g' % (x0, y0, x0 + W, y0 + H)); s = dict(rec); s[k] = _l.quebrar(ET.tostring(velho, 'unicode')).encode(); s.update({q: b for q, b in novo.items() if q[0] == ts3.PNG})
    c0, c1 = contrato(x), contrato(s[k].decode('utf-8-sig')); E += [f'{q} sumiu do pacote final' for q in c0 if q not in c1 and not any(q[2:].lower() in e.lower() for e in E)]; return s, list(dict.fromkeys(E)), A

def teste():
    """Uma tela do jogo faz o papel do mod: trocar por outra forma sem perder nenhuma janela; e cada quebra precisa ser acusada."""
    import tempfile, fabrica
    x = ts3.layout_do_jogo('HUDRewardTraitsShopDialog'); rec = {(ts3.LAYO, 0, 7): x.encode()}; c = contrato(x); bt = [q for q, v in c.items() if v['tipo'] == 'botão']; tx = [q for q, v in c.items() if v['tipo'] == 'texto']; vv = [q for q, v in c.items() if v['tipo'] not in ('botão', 'texto', 'janela')]; assert bt and vv, c
    with tempfile.TemporaryDirectory() as d:
        t = fabrica.monta({'nome': 'nova', 'partes': [{'moldura': 'lateral', 'h': 300, 'blocos': [{'tipo': 'titulo', 'nome': 't', 'texto': 'Prêmios'}, {'tipo': 'espaco', 'nome': 'grade'}, {'tipo': 'botoes', 'botoes': [{'nome': 'ok', 'texto': 'Comprar', 'principal': True}]}]}]}, d)
        novo = conferir.abrir(os.path.join(d, 'desenho.package')); m = {'janelas': {'ok': bt[0]}, 'vivos': {vv[0]: 'grade'}}
        _, E, _ = aplica(rec, m, novo, t.ids); assert any('sumiu' in e for e in E), E
        ja = {'0x%08X' % num(q) for o in ts3.janelas(x) if num(o[0]) == int(vv[0], 0) for q in tudo(o[0])}; m['esconder'] = []
        for o in tudo(ET.fromstring(x.lstrip('\ufeff'))):         # esconde o resto, sem repetir o que já vem dentro de outro
            q = '0x%08X' % num(o); f = {'0x%08X' % num(z) for z in tudo(o) if num(z)}
            if num(o) and q not in ja and bt[0] not in f and not f & ja and o.get('cls') != 'Dialog': m['esconder'].append(q); ja |= f
        s, E, _ = aplica(rec, m, novo, t.ids); assert not E, E; assert set(c) <= set(contrato(s[(ts3.LAYO, 0, 7)].decode('utf-8-sig')))
        _, E, _ = aplica(rec, dict(m, janelas={'t': bt[0]}), novo, t.ids); assert any('era botão e virou texto' in e for e in E), E
    print('adaptador em ordem')

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); a = sys.argv[1:]
    if a == ['--teste']: teste()
    elif len(a) == 2: raiox(conferir.abrir(a[0]), a[1])
    elif len(a) == 4:
        if os.path.exists(a[3]) and os.path.samefile(a[0], a[3]): sys.exit('a saída não pode ser o próprio mod: escolha outro nome')
        q = os.path.join(os.path.dirname(a[2]), 'ids.json'); s, E, A = aplica(conferir.abrir(a[0]), json.load(open(a[1], encoding='utf-8')), conferir.abrir(a[2]), json.load(open(q, encoding='utf-8')) if os.path.exists(q) else {})
        for v in A: print('AVISO', v)
        if E: print('\n'.join('ERRO ' + e for e in E)); sys.exit('nada foi gravado')
        ts3.gravar(a[3], [(*k, b) for k, b in s.items()]); print('gravado em', a[3], '- todas as janelas do contrato estão lá. Confira com conferir.py e abra no jogo.')
    else: sys.exit(__doc__)
