"""Portões de funcionamento: fluxo, movimento, código e jogador. O validar.py chama este arquivo.

  python funciona.py prototipo PASTA    cria prototipo.html: a tela clicável, com os estados, o movimento e as tarefas
  python funciona.py filme PASTA        cria movimento.png: a abertura da tela quadro a quadro

fluxo.json:
  {"inicio": "Vazio",
   "cliques": {"Vazio": {"0x7E570100": "Um item", "0x7E570003": "fecha"}, "Um item": {...}},
   "tarefas": {"Compre uma maçã": "Pago"},              o que pedir ao jogador, sem usar nomes de botões: cena que prova que conseguiu
   "sem_volta": ["Pago"]}                               cenas em que não existe desfazer, de propósito

Tela com combinações demais (loja, inventário) usa modelo.js no lugar de fluxo.json: a tela viva, em JavaScript simples.
  var modelo = {
    inicio: function (n) { return {...}; },                      estado de quando a tela abre; n = 0 é o comum, 1, 2... são outros jogadores (pobre, loja cheia, nada à venda)
    clique: function (e, id) { ...; return e; },                 id em minúsculas ('0x7e570100'); null = fecha a tela
    tela: function (e) { return {'0x7e570100': {visivel: true, texto: '', estado: 'desligado', imagem: 'fotos/x.png', dica: ''}}; },
    confere: function (e) { return ''; },                        o que nunca pode ser falso; devolve o erro
    cenas: {'Vazio': [], 'Um item': ['0x7e570100']},             cliques que levam a cada situação; {n: 2, cliques: [...]} usa outro início; texto = por que não se aplica
    inicios: 3,                                                  quantos inícios diferentes existem
    tarefas: [{pede: 'Compre uma maçã', solucao: ['0x...'], fim: function (e) { return e.pago; }}] };
  python funciona.py cenas PASTA        escreve cenas.json a partir do modelo
"""
import base64, collections, glob, io, json, os, re, shutil, subprocess, sys, tempfile
from PIL import Image
import ts3, conferir

TEMPOS = {'Fade': (.2, .35), 'Glide': (.3, .6), 'GlowModulate': (.15, .3), 'Grow': (.15, .4)}

def botoes(rec):
    """{id: (x, y, w, h, ligado, imagens)} dos botões que aparecem, com a posição na tela."""
    from validar import visiveis
    r = {}
    for o, n, x, y, w, h in visiveis(rec):
        if 'Button' in (o.get('cls') or ''):
            p = ts3.prop(o, 'ButtonDrawable'); v = [int(i or '0', 16) for i in re.findall(r'<value type="image" key="(?:[0-9a-fA-F]{8}:[0-9a-fA-F]{8}:)?([0-9a-fA-F]{16})?"', ts3.ET.tostring(p, 'unicode'))[:8]] if p is not None else []
            r[int(ts3.prop(o, 'ControlID').get('value'), 16)] = (x, y, w, h, bool(int(ts3.prop(o, 'WindowFlags').get('value'), 16) & 2), v)
    return r

def ligados(rec, mud):
    q = conferir.aplicar(rec, mud)[0] if not any('imagem' in v for v in mud.values()) else conferir.aplicar(rec, {k: {a: b for a, b in v.items() if a != 'imagem'} for k, v in mud.items()})[0]
    des = {int(k, 0) for k, v in mud.items() if v.get('estado') == 'desligado'}; return {i for i, b in botoes(q).items() if b[4] and i not in des}

def caminho(F, de, ate):
    """Menor número de cliques entre duas cenas, ou None."""
    fila, visto = collections.deque([(de, 0)]), {de}
    while fila:
        c, n = fila.popleft()
        if c == ate: return n
        for d in F['cliques'].get(c, {}).values():
            if d not in visto: visto.add(d); fila.append((d, n + 1))

def le(pasta, n):
    from validar import le_json
    return le_json(os.path.join(pasta, n))

# o JavaScript que vem no Windows (cscript) é antigo: faltam estas duas peças. Com Node instalado, usa o Node, mais rápido
POLI = r'''if(![].indexOf)Array.prototype.indexOf=function(x){for(var i=0;i<this.length;i++)if(this[i]===x)return i;return -1};
if(typeof JSON=='undefined')JSON={parse:function(s){return eval('('+s+')')},stringify:function(v){var r=[],k;if(v===null||v===undefined)return 'null';if(typeof v=='string')return '"'+v.replace(/[\\"\x00-\x1f]/g,function(c){return '\\u'+('000'+c.charCodeAt(0).toString(16)).slice(-4)})+'"';if(typeof v!='object')return String(v);if(v instanceof Array){for(k=0;k<v.length;k++)r.push(JSON.stringify(v[k]));return '['+r.join(',')+']'}for(k in v)if(typeof v[k]!='function'&&v[k]!==undefined)r.push(JSON.stringify(k)+':'+JSON.stringify(v[k]));return '{'+r.join(',')+'}'}};
'''
ROBO = r'''
function limpa(m){var r={},k;for(k in m)r[k.toLowerCase()]=m[k];return r}
function copia(e){return JSON.parse(JSON.stringify(e))}
function vivos(m){var r=[],i,b,p,q,ok;for(i in B){b=B[i];ok=b.l&&!(m[i]&&m[i].estado=='desligado');for(p=i;ok&&p;p=J[p].p){q=m[p]&&m[p].visivel!==undefined?m[p].visivel:J[p].v;if(!q)ok=false}if(ok)r.push(i)}return r}
var sem=7;function acaso(n){sem=(sem*1103515245+12345)%2147483648;return Math.floor(sem/2147483648*n)}
function anda(l){var n=l.n||0,e,i;l=l.cliques||l;e=modelo.inicio(n);for(i=0;i<l.length;i++){if(vivos(limpa(modelo.tela(e))).indexOf(l[i].toLowerCase())<0)throw new Error('clique '+(i+1)+' em '+l[i]+': escondido ou desligado');e=modelo.clique(e,l[i].toLowerCase());if(e===null)break}return e}
var S={cenas:{},erros:[],tarefas:[],cliques:0,usados:{}},k,t,e,m,v,i,a,b,x;function erro(s){if(S.erros.length<25&&S.erros.indexOf(s)<0)S.erros.push(s)}
for(k in modelo.cenas){if(typeof modelo.cenas[k]=='string'){S.cenas[k]=modelo.cenas[k];continue}try{S.cenas[k]=limpa(modelo.tela(anda(modelo.cenas[k])))}catch(x){erro('cena "'+k+'": '+x.message)}}
for(i=0;i<modelo.tarefas.length;i++){t=modelo.tarefas[i];try{e=anda({n:t.n,cliques:t.solucao});S.tarefas.push({tarefa:t.pede,cliques:t.solucao.length});if(e===null||!t.fim(e))erro('a solução não cumpre a tarefa "'+t.pede+'"');if(t.fim(modelo.inicio(t.n||0)))erro('a tarefa "'+t.pede+'" já nasce cumprida')}catch(x){erro('tarefa "'+t.pede+'": '+x.message)}}
var volta=0;if(EXPLORA){e=modelo.inicio(0);for(k=0;k<EXPLORA;k++){try{m=limpa(modelo.tela(e));for(a in m)if(!J[a])erro('tela() muda '+a+', que não existe no layout');v=vivos(m);if(!v.length){erro('nenhum botão ligado: beco sem saída');break}i=v[acaso(v.length)];a=JSON.stringify(m);b=JSON.stringify(e);e=modelo.clique(copia(e),i);S.usados[i]=1;S.cliques++;if(e===null){e=modelo.inicio(++volta%(modelo.inicios||1));continue}if(JSON.stringify(limpa(modelo.tela(e)))==a)erro('botão '+i+' ligado não muda nada na tela, no estado '+b.substr(0,160));x=modelo.confere?modelo.confere(e):'';if(x)erro(x+', depois de clicar em '+i);if(acaso(400)==0)e=modelo.inicio(++volta%(modelo.inicios||1))}catch(x){erro('o modelo quebrou no clique em '+i+': '+x.message);break}}
for(i in B)if(!S.usados[i])erro('botão '+i+' nunca apareceu ligado em '+EXPLORA+' cliques')}
SAIDA(JSON.stringify(S));'''

def janelas_do_modelo(rec):
    J, B, pilha = {}, {}, []
    for k, b in rec.items():
        if k[0] != ts3.LAYO: continue
        for o, n, x, y, w, h in ts3.janelas(b.decode('utf-8-sig')):
            i = ts3.prop(o, 'ControlID').get('value').lower(); f = int(ts3.prop(o, 'WindowFlags').get('value'), 16); pilha = pilha[:n]; J[i] = {'p': pilha[-1] if pilha else '', 'v': f & 1}; pilha.append(i)
            if 'Button' in (o.get('cls') or ''): B[i] = {'l': bool(f & 2)}
    return J, B

def robo(pasta, rec, explora=0):
    J, B = janelas_do_modelo(rec); js = open(os.path.join(pasta, 'modelo.js'), encoding='utf-8-sig').read()
    corpo = f'{POLI}{js}\n(function(modelo,J,B,EXPLORA){{' + ROBO + f'}})(modelo,{json.dumps(J)},{json.dumps(B)},{explora});'; asc = ''.join(c if ord(c) < 128 else '\\u%04x' % ord(c) for c in corpo); node = shutil.which('node')
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, 'robo.js'); open(p, 'w', encoding='ascii').write('var SAIDA=function(s){s=s.replace(/[^\\x00-\\x7f]/g,function(c){return "\\\\u"+("000"+c.charCodeAt(0).toString(16)).slice(-4)});if(typeof WScript!="undefined")WScript.Echo(s);else console.log(s)};' + asc)
        q = subprocess.run([node, p] if node else ['cscript', '//nologo', p], capture_output=True, text=True, errors='replace', timeout=110)
    try: return json.loads(q.stdout)
    except ValueError: return {'erros': ['modelo.js não roda: ' + (q.stdout + q.stderr).strip()[-300:].replace(p, 'modelo.js')], 'cenas': {}, 'tarefas': [], 'cliques': 0}

def tarefas(pasta, rec):
    """[(tarefa, menor número de cliques)]"""
    if os.path.exists(os.path.join(pasta, 'modelo.js')): return [(t['tarefa'], t['cliques']) for t in robo(pasta, rec)['tarefas']]
    F = le(pasta, 'fluxo.json')[0]; return [(t, caminho(F, F['inicio'], f)) for t, f in F.get('tarefas', {}).items()] if F else []

def fluxo(pasta, rec):
    if os.path.exists(os.path.join(pasta, 'modelo.js')):
        S = robo(pasta, rec, 6000); r = list(S['erros']); C = le(pasta, 'cenas.json')[0]
        if S['cenas'] and C != S['cenas']: r.append('cenas.json não é o que o modelo mostra: rode funciona.py cenas PASTA')
        if len(S['tarefas']) < 3: r.append('escreva pelo menos 3 tarefas de jogador: a principal, corrigir um erro e a situação impedida')
        return r + [f'tarefa "{t["tarefa"]}" pede {t["cliques"]} cliques; com mais de 7 o caminho está comprido demais' for t in S['tarefas'] if t['cliques'] > 7]
    F, e = le(pasta, 'fluxo.json'); C, e2 = le(pasta, 'cenas.json')
    if e or e2: return [e or e2]
    r = []; K = F.get('cliques', {}); ini = F.get('inicio')
    if ini not in C: return [f'a cena de início "{ini}" não existe em cenas.json']
    for c in {ini, *K, *(d for v in K.values() for d in v.values() if d != 'fecha')}:
        if not isinstance(C.get(c), dict): r.append(f'a cena "{c}" do fluxo não está em cenas.json'); continue
        vivos = ligados(rec, C[c]); tem = {int(i, 0) for i in K.get(c, {})}
        if c in K:
            r += [f'cena "{c}": o botão 0x{i:08X} aparece ligado e não faz nada' for i in sorted(vivos - tem)] + [f'cena "{c}": o fluxo clica em 0x{i:08X}, que está escondido ou desligado' for i in sorted(tem - vivos)]
        else: r.append(f'cena "{c}": o fluxo chega nela e não diz o que cada botão faz')
        r += [f'cena "{c}": clicar em {i} não muda nada na tela' for i, d in K.get(c, {}).items() if d == c]
        if caminho(F, ini, c) is None: r.append(f'a cena "{c}" nunca é alcançada')
        if caminho(F, c, 'fecha') is None: r.append(f'beco sem saída: da cena "{c}" não dá para fechar')
        if c != ini and c not in F.get('sem_volta', []) and caminho(F, c, ini) is None: r.append(f'da cena "{c}" não dá para voltar ao começo: falta desfazer, ou diga em "sem_volta"')
    T = F.get('tarefas', {})
    if len(T) < 3: r.append('escreva pelo menos 3 tarefas de jogador: a principal, corrigir um erro e a situação impedida')
    for t, f in T.items():
        n = caminho(F, ini, f)
        if n is None: r.append(f'tarefa impossível: "{t}"')
        elif n > 7: r.append(f'tarefa "{t}" pede {n} cliques; com mais de 7 o caminho está comprido demais')
    return r

def efeitos(o):
    f = next((p for p in o.findall('prop') if p.get('name') == 'WinProcs'), None); return [] if f is None else f.findall('object')

def movimento(pasta, rec, md):
    r = []; abre = False; tempos = collections.defaultdict(set); C = le(pasta, 'cenas.json')[0] or {}
    vars_ = [rec] + [conferir.aplicar(rec, {k: {a: b for a, b in v.items() if a != 'imagem'} for k, v in m.items()})[0] for m in C.values() if isinstance(m, dict)]; vistos = set()
    from validar import visiveis
    for q in vars_:
        for o, n, x, y, w, h in visiveis(q):
            id = ts3.prop(o, 'ControlID').get('value')
            if id in vistos: continue
            vistos.add(id); ef = efeitos(o); bot = 'Button' in (o.get('cls') or '')
            for f in ef:
                t = ts3.prop(f, 'Time')
                if t is None or f.get('cls') not in TEMPOS: continue
                t = float(t.get('value')); a, b = TEMPOS[f.get('cls')]; tempos[f.get('cls'), n if f.get('cls') != 'GlowModulate' else 0].add(t)
                if not a <= t <= b: r.append(f'janela {id}: {f.get("cls")} de {t:g} s; no jogo fica entre {a:g} e {b:g}')
            abre |= any(f.get('cls') in ('Fade', 'Glide', 'Grow') for f in ef)
            if bot:
                s = ts3.prop(o, 'SoundGroup')
                if s is None or not int(s.get('value'), 0): r.append(f'botão {id} mudo: sem grupo de som')
                p = ts3.prop(o, 'ButtonDrawable'); im = re.findall(r'<value type="image" key="([^"]+)"', ts3.ET.tostring(p, 'unicode'))[:4] if p is not None else []
                if not any(f.get('cls') == 'GlowModulate' for f in ef) and len(set(im)) < 3: r.append(f'botão {id}: não reage ao mouse')
    if not abre: r.append('a tela aparece de uma vez: use aparecer() na janela de fora')
    r += [f'{k[0]} com tempos diferentes no mesmo nível: {sorted(v)}. Um relógio só' for k, v in tempos.items() if len(v) > 1]
    m = re.search(r'^#+\s*(?:\d+\.?\s*)?Movimento.*?\n(.*?)(?=^#|\Z)', md, re.M | re.S | re.I); L = [l for l in (m[1].splitlines() if m else []) if l.count('|') >= 4 and not set(l) <= set('|-: ')][1:]
    if len(L) < 5: r.append('PROJETO.md: a seção "Movimento" precisa da tabela ação | o que se move | tempo | som, com pelo menos 5 ações')
    for l in L:
        v = [c.strip() for c in l.strip('| \n').split('|')]
        if any(not c for c in v[:4]): r.append('movimento incompleto: ' + l.strip()[:70])
        else: r += [f'movimento "{v[0]}": {t} ms; passe de 600 só com motivo' for t in re.findall(r'(\d+)\s*ms', v[2]) if int(t) > 600 or int(t) < 80]
    return r

def codigo(pasta, rec):
    """Erros que travam ou incomodam no jogo, e a lógica testada fora dele com cliques ao acaso."""
    cs = [p for p in glob.glob(os.path.join(pasta, '*.cs'))]; L = [p for p in cs if p.endswith('Logica.cs')]; T = [p for p in cs if p.endswith('Teste.cs')]; mod = [p for p in cs if p not in T]
    if not mod: return ['sem o código (.cs) na pasta']
    r = conferir.script(rec, mod); c = re.sub(r'//[^\n]*|/\*.*?\*/', '', '\n'.join(open(p, encoding='utf-8-sig').read() for p in mod), flags=re.S)
    metodo = lambda n: (re.search(r'\b' + n + r'\s*\([^)]*\)\s*\{(.*?)\n        \}', c, re.S) or [0, None])[1]
    for ev in re.findall(r'(?:OnWorldLoadFinished\w*|\.Tick)\s*\+=\s*(?:new [\w.<>]+\()?(\w+)', c):
        b = metodo(ev)
        if b is not None and 'try' not in b: r.append(f'{ev}: sem try; um erro aqui trava o jogo ou se repete a cada quadro')
    if 'IgnoreMouse = true' in c and 'IgnoreMouse = false' not in c: r.append('o cenário é bloqueado e nunca liberado')
    if 'IgnoreMouse' not in c and 'UICategory.Dialogs' not in c and 'ModalDialog' not in c: r.append('o clique no painel atravessa para o cenário: use Utilidades.SegurarCenario')
    if re.search(r'LoadLayout\s*\(', c) and 'LoadLayoutAndAddToWindow' not in c: r.append('carregue com LoadLayoutAndAddToWindow e UICategory, senão a dica fica embaixo')
    if re.search(r'\$"|\basync\b|\?\.|=>\s*\{?', c) and re.search(r'\$"|\basync\b|\w\?\.\w', c): r.append('C# novo demais: o jogo usa C# 3')
    if re.search(r'catch\s*(\([^)]*\))?\s*\{\s*\}', c) and 'StyledNotification' not in c: r.append('erros engolidos sem nenhum aviso ao jogador')
    for ev in set(re.findall(r'(\w+\.\w*(?:Changed|Tick))\s*\+=', c)):
        if ev + ' -=' not in c: r.append(f'{ev}: ligado e nunca desligado; na segunda abertura roda em dobro')
    v = {}
    for n, e in re.findall(r'\b(k\w+)\s*=\s*([\w\s+]+?)\s*[,;]', c):
        try: v[n] = sum(v[p] if p in v else int(p, 0) for p in map(str.strip, e.split('+')))
        except ValueError: pass
    usado = {n: len(re.findall(r'\b' + n + r'\b', c)) > 1 for n in v}
    for k, b in rec.items():
        if k[0] != ts3.LAYO: continue
        for o, *_ in ts3.janelas(b.decode('utf-8-sig')):
            if 'Button' in (o.get('cls') or ''):
                i = int(ts3.prop(o, 'ControlID').get('value'), 16); a = [(i - x, n) for n, x in v.items() if 0 <= i - x < 0x100 and x >> 16 == i >> 16]
                if not a or not usado[min(a)[1]]: r.append(f'botão 0x{i:08X}: o código não cuida dele')
    if not L or not T: return r + ['separe as regras do mod em *Logica.cs (sem Sims3.UI) e escreva *Teste.cs; veja exemplo/ExemploLogica.cs']
    if any('Sims3.UI' in open(p, encoding='utf-8-sig').read() for p in L): return r + ['*Logica.cs não pode usar Sims3.UI: assim ela roda e é testada fora do jogo']
    csc = os.path.join(os.environ.get('WINDIR', 'C:\\Windows'), 'Microsoft.NET', 'Framework', 'v3.5', 'csc.exe')
    if not os.path.exists(csc): return r + ['falta o .NET Framework 3.5 para testar a lógica']
    with tempfile.TemporaryDirectory() as d:
        x = os.path.join(d, 'teste.exe'); q = subprocess.run([csc, '/nologo', '/out:' + x, *L, *T], capture_output=True, text=True, errors='replace')
        if q.returncode: return r + ['a lógica não compila: ' + q.stdout.strip()[:300]]
        try: q = subprocess.run([x], capture_output=True, text=True, errors='replace', timeout=60)
        except subprocess.TimeoutExpired: return r + ['o teste da lógica não terminou em 60 s']
        m = re.search(r'cliques:\s*(\d+)', q.stdout)
        if q.returncode: r.append('teste da lógica falhou: ' + (q.stdout + q.stderr).strip()[-300:])
        elif not m or int(m[1]) < 10000: r.append('o teste precisa de pelo menos 10000 cliques ao acaso e escrever "cliques: N"')
    return r

def jogador(pasta, marca, rec):
    U, e = le(pasta, 'jogador.json'); T = tarefas(pasta, rec)
    if e or not T: return [(e or 'sem tarefas') + ': dê prototipo.html e JOGADOR.md a quem nunca viu a tela']
    r = [] if U.get('marca') == marca else ['o teste com jogador é de outra versão']
    if not U.get('jogador') or U.get('conhecia'): r.append('quem testou precisa ser alguém que nunca viu a tela')
    for t, n in T:
        v = next((x for x in U.get('tarefas', []) if x.get('tarefa') == t), None)
        if not v: r.append(f'tarefa não testada: "{t}"'); continue
        if not v.get('conseguiu'): r.append(f'o jogador não conseguiu: "{t}". {v.get("duvida", "")}')
        elif n is not None and v.get('cliques', 99) > n * 1.5 + 1: r.append(f'"{t}": {v["cliques"]} cliques para um caminho de {n}')
        if v.get('no_vazio', 0) > 1: r.append(f'"{t}": {v["no_vazio"]} cliques onde nada acontece')
        if v.get('duvida'): r.append(f'dúvida em "{t}": {v["duvida"]}')
    return r + ['expectativa quebrada: ' + x for x in U.get('surpresas', [])]

def filme(pasta):
    """A abertura da tela em 6 quadros, com os efeitos que estão no layout."""
    from validar import pacote
    rec = conferir.abrir(pacote(pasta)); C = le(pasta, 'cenas.json')[0] or {}; F = le(pasta, 'fluxo.json')[0] or {}; im = conferir.previa(conferir.aplicar(rec, C.get(F.get('inicio'), {}) or next((v for v in C.values() if isinstance(v, dict)), {}), pasta)[0]); bg = Image.new('RGBA', im.size, (96, 84, 70, 255)); I = []; dx = dy = 0; tf = tg = 0
    for k, b in rec.items():
        if k[0] == ts3.LAYO:
            for o, *_ in ts3.janelas(b.decode('utf-8-sig')):
                for f in efeitos(o):
                    t = float(ts3.prop(f, 'Time').get('value'))
                    if f.get('cls') == 'Fade' and not tf: tf = t
                    if f.get('cls') == 'Glide' and not tg: tg = t; dx, dy = map(float, ts3.prop(f, 'Offset').get('value').split(','))
    for t in (0, .06, .12, .2, .3, .5):
        a = min(1, t / tf) if tf else 1; q = 1 - (1 - min(1, t / tg)) ** 4 if tg else 1; s = Image.new('RGBA', im.size, (96, 84, 70, 255)); s.paste(im, (round(dx * (1 - q)), round(dy * (1 - q)))); I.append((f'{t * 1000:.0f} ms', Image.blend(bg, s, a)))
    conferir.folha(I, 2400).convert('RGB').save(os.path.join(pasta, 'movimento.png')); return dx, dy, tf, tg

def fonte_css(pt): return round(pt * 4 / 3)
def vivo(pasta, titulo='Protótipo', extra=''):
    """prototipo.html movido pelo modelo.js: cada janela do layout é um elemento, com os 8 estados."""
    from validar import pacote, marca
    rec = conferir.abrir(pacote(pasta)); dx, dy, tf, tg = filme(pasta); png = {k[2]: b for k, b in rec.items() if k[0] == ts3.PNG}; G = {}; W = []; pilha = []
    u = lambda b, m='png': f'data:image/{m};base64,' + base64.b64encode(b).decode()
    def g(i):
        if not i: return ''
        if i not in png:
            s = io.BytesIO(); ts3.textura('%016x' % i).save(s, 'PNG'); png[i] = s.getvalue()
        s = io.BytesIO(); Image.open(io.BytesIO(png[i])).save(s, 'WEBP', quality=94, method=4); G['%016x' % i] = u(s.getvalue(), 'webp'); return '%016x' % i
    for k, b in rec.items():
        if k[0] != ts3.LAYO: continue
        for o, n, x, y, w, h in ts3.janelas(b.decode('utf-8-sig')):
            v = lambda p, z='': (ts3.prop(o, p).get('value') if ts3.prop(o, p) is not None else None) or z
            id = v('ControlID').lower(); f = int(v('WindowFlags'), 16); pilha = pilha[:n]; bot = 'Button' in (o.get('cls') or ''); j = {'i': id, 'p': pilha[-1] if pilha else '', 'x': round(x, 1), 'y': round(y, 1), 'w': w, 'h': h, 'v': f & 1, 'l': bool(f & 2), 'd': v('TooltipText')}; pilha.append(id)
            if bot: j['b'] = [g(int(q or '0', 16)) for q in re.findall(r'<value type="image" key="(?:[0-9a-fA-F]{8}:[0-9a-fA-F]{8}:)?([0-9a-fA-F]{16})?"', ts3.ET.tostring(ts3.prop(o, 'ButtonDrawable'), 'unicode'))[:8]]
            elif o.get('cls') == 'Text': j['t'] = v('Caption'); j['f'] = fonte_css(conferir.PT.get(int(v('TextFont', '0'), 0), 12)); j['c'] = '#' + v('TextColor')[-6:]; j['a'] = v('HorizontalAlign') == '4'
            else: q = ts3.imagens(o)[:1]; j['g'] = g(int(q[0].split(':')[-1], 16)) if q else ''
            W.append(j)
    js = open(os.path.join(pasta, 'modelo.js'), encoding='utf-8-sig').read(); F = {}
    for p in glob.glob(os.path.join(pasta, 'fotos', '*.png')): s = io.BytesIO(); Image.open(p).save(s, 'WEBP', quality=94); F['fotos/' + os.path.basename(p)] = u(s.getvalue(), 'webp')
    X = [(j['x'], j['y'], j['x'] + j['w'], j['y'] + j['h']) for j in W if j.get('g') or j.get('b')]; d = json.dumps({'W': W, 'G': G, 'F': F, 'marca': marca(pasta), 'x': min(a[0] for a in X), 'y': min(a[1] for a in X), 'w': max(a[2] for a in X) - min(a[0] for a in X), 'h': max(a[3] for a in X) - min(a[1] for a in X), 'dx': dx, 'dy': dy, 'tf': tf, 'tg': tg}, ensure_ascii=False).replace('</', '<\\/')
    return VIVO.replace('/*DADOS*/', d).replace('/*MODELO*/', js).replace('<!--TITULO-->', titulo).replace('/*EXTRA*/', extra)

def prototipo(pasta):
    if os.path.exists(os.path.join(pasta, 'modelo.js')): open(os.path.join(pasta, 'prototipo.html'), 'w', encoding='utf-8').write(vivo(pasta)); print('prototipo.html pronto; contém imagens do jogo: não publique'); return
    from validar import pacote, marca
    rec = conferir.abrir(pacote(pasta)); C, F = le(pasta, 'cenas.json')[0], le(pasta, 'fluxo.json')[0]; dx, dy, tf, tg = filme(pasta); png = {k[2]: b for k, b in rec.items() if k[0] == ts3.PNG}
    def b64(i, fmt='PNG'): s = io.BytesIO(); (i.convert('RGB') if fmt == 'JPEG' else i).save(s, fmt, **({'quality': 92} if fmt == 'JPEG' else {})); return f'data:image/{fmt.lower()};base64,' + base64.b64encode(s.getvalue()).decode()
    S = {}; G = {}
    def guarda(i):
        k = '%016x' % i
        if k not in G and i in png: G[k] = b64(Image.open(io.BytesIO(png[i])))
        return k if k in G else ''
    for n in {F['inicio'], *F['cliques'], *(d for v in F['cliques'].values() for d in v.values() if d != 'fecha')}:
        q = conferir.aplicar(rec, C[n], pasta)[0]; vivos = ligados(rec, C[n]); dic = {}
        for k, b in q.items():
            if k[0] == ts3.LAYO:
                for o, *_ in ts3.janelas(b.decode('utf-8-sig')):
                    t = ts3.prop(o, 'TooltipText')
                    if t is not None: dic[int(ts3.prop(o, 'ControlID').get('value'), 16)] = C[n].get(ts3.prop(o, 'ControlID').get('value'), {}).get('dica', t.get('value'))
        B = []
        for i, (x, y, w, h, lig, im) in botoes(q).items():
            m = im[0] == im[4] if len(im) > 4 else 0; B.append([round(x), round(y), round(w), round(h), i in vivos, F['cliques'].get(n, {}).get('0x%08X' % i, ''), dic.get(i, ''), guarda(im[2]) if len(im) > 3 else '', guarda(im[3]) if len(im) > 3 else ''])
        S[n] = {'img': b64(conferir.previa(q), 'JPEG'), 'b': B}
    w, h = Image.open(io.BytesIO(base64.b64decode(S[F['inicio']]['img'].split(',')[1]))).size
    d = json.dumps({'cenas': S, 'img': G, 'inicio': F['inicio'], 'tarefas': F['tarefas'], 'marca': marca(pasta), 'w': w, 'h': h, 'dx': dx, 'dy': dy, 'tf': tf, 'tg': tg}, ensure_ascii=False).replace('</', '<\\/')
    open(os.path.join(pasta, 'prototipo.html'), 'w', encoding='utf-8').write(PAGINA.replace('/*DADOS*/', d)); print('prototipo.html pronto; contém imagens do jogo: não publique')

PAGINA = r'''<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Protótipo</title><style>
body{margin:0;background:#60543f;font:15px/1.4 system-ui;color:#fff}#t{padding:10px 16px;background:#1e2846;display:flex;gap:16px;align-items:center;flex-wrap:wrap;min-height:44px}#t b{font-size:17px}button{font:inherit;padding:6px 12px}
#p{position:relative;overflow:hidden;margin:auto}#p>img{position:absolute;inset:0;transition:opacity .24s cubic-bezier(.25,1,.5,1)}.b{position:absolute;padding:0;border:0;background:none;background-size:100% 100%;cursor:pointer}.b:focus-visible{outline:2px solid #fff}.b[aria-disabled=true]{cursor:default}.b.nao{animation:n .24s}@keyframes n{25%{transform:translateX(-3px)}75%{transform:translateX(3px)}}
#d{position:absolute;pointer-events:none;background:#fff;color:#0b246e;border:1px solid #36568e;border-radius:6px;padding:3px 8px;font-size:13px;opacity:0;transition:opacity .14s;white-space:nowrap;z-index:9}pre{white-space:pre-wrap;background:#111a33;margin:0;padding:12px}@media(prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}</style>
<div id="t"></div><div id="p"><div id="d"></div></div><pre id="r" hidden></pre><script>const D=/*DADOS*/;
const P=document.getElementById('p'),T=document.getElementById('t'),dica=document.getElementById('d'),R=document.getElementById('r');P.style.width=D.w+'px';P.style.height=D.h+'px';
const L=Object.keys(D.tarefas);let k=-1,cena,reg=[],v=null,t0=0;
function mostra(n,abre){cena=n;const S=D.cenas[n],i=new Image;i.src=S.img;i.style.opacity=0;P.querySelectorAll('.b').forEach(e=>e.remove());dica.style.opacity=0;const vel=[...P.querySelectorAll('img')];P.insertBefore(i,dica);
 if(abre){vel.forEach(e=>e.remove());i.style.opacity=1;i.animate([{opacity:0,transform:`translate(${D.dx}px,${D.dy}px)`},{opacity:1,offset:D.tg?Math.min(1,D.tf/D.tg):1},{opacity:1,transform:'none'}],{duration:(D.tg||.25)*1000,easing:'cubic-bezier(.25,1,.5,1)'})}else{requestAnimationFrame(()=>i.style.opacity=1);setTimeout(()=>vel.forEach(e=>e.remove()),260)}
 S.b.forEach(([x,y,w,h,on,vai,txt,a,b])=>{const e=document.createElement('button');e.className='b';e.style.cssText=`left:${x}px;top:${y}px;width:${w}px;height:${h}px`;e.setAttribute('aria-label',txt||'botão');e.setAttribute('aria-disabled',!on);
  const luz=(f)=>{e.style.backdropFilter=on&&f?`brightness(${f})`:''};e.onpointerenter=()=>{luz(1.12);if(txt){dica.textContent=txt;dica.style.left=Math.max(4,Math.min(D.w-dica.offsetWidth-4,x+w/2-dica.offsetWidth/2))+'px';dica.style.top=(y>34?y-30:y+h+6)+'px';dica.style.opacity=1}};
  e.onpointerleave=()=>{luz(0);dica.style.opacity=0};e.onpointerdown=()=>luz(.85);e.onclick=ev=>{ev.stopPropagation();if(!on||!vai){e.classList.remove('nao');void e.offsetWidth;e.classList.add('nao');if(v)v.no_vazio++;return}
   if(v){v.cliques++;v.caminho.push(txt||'?')}if(vai=='fecha'){P.animate([{opacity:1},{opacity:0}],{duration:250}).onfinish=()=>mostra(D.inicio,1);if(v)v.fechou=(v.fechou||0)+1;return}mostra(vai);if(v&&vai==D.tarefas[L[k]]){v.conseguiu=true;v.segundos=Math.round((Date.now()-t0)/1000);setTimeout(prox,900)}};P.insertBefore(e,dica)})}
P.onclick=()=>{if(v)v.no_vazio++};
function prox(){if(v)reg.push(v);v=null;if(++k>=L.length)return fim();T.innerHTML='';const b=document.createElement('b');b.textContent=`Tarefa ${k+1} de ${L.length}: ${L[k]}`;const s=document.createElement('button');s.textContent='Não consegui';s.onclick=prox;T.append(b,s);v={tarefa:L[k],conseguiu:false,cliques:0,no_vazio:0,caminho:[],duvida:''};t0=Date.now();mostra(D.inicio,1)}
function fim(){T.innerHTML='<b>Fim. Copie o resultado para jogador.json e escreva suas dúvidas e surpresas.</b>';window.resultado={marca:D.marca,jogador:'',conhecia:false,tarefas:reg,surpresas:[]};R.hidden=false;R.textContent=JSON.stringify(resultado,null,1)}
(function(){T.innerHTML='';const b=document.createElement('b');b.textContent='Explore à vontade';const s=document.createElement('button');s.textContent='Começar as tarefas';s.onclick=()=>{k=-1;reg=[];prox()};T.append(b,s);mostra(D.inicio,1)})()
</script></html>'''

VIVO = r'''<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title><!--TITULO--></title><style>
body{margin:0;background:#5c6058;font:15px/1.4 system-ui;color:#fff}#t{padding:10px 16px;background:#1e2846;display:flex;gap:16px;align-items:center;flex-wrap:wrap;min-height:36px}#t button{font:inherit;padding:6px 12px}pre{white-space:pre-wrap;background:#111a33;margin:0;padding:12px}
#cx{overflow:hidden;margin:18px auto;position:relative}#p{position:relative;transform-origin:0 0}.j{position:absolute;padding:0;border:0;margin:0;background:none center/100% 100% no-repeat;font-family:Arial,sans-serif;font-weight:700;display:flex;align-items:center;line-height:1.2;pointer-events:none;overflow:visible}.j.b{pointer-events:auto;cursor:pointer;touch-action:manipulation}.j.b:focus-visible{outline:2px solid #fff;outline-offset:1px;border-radius:6px}.j.b[aria-disabled=true]{cursor:default}.j[hidden]{display:none}
.luz{transition:filter .23s ease}@keyframes n{25%{transform:translateX(-3px)}75%{transform:translateX(3px)}}#d{position:absolute;pointer-events:none;background:#fff;color:#0b246e;border:1px solid #36568e;border-radius:6px;padding:4px 9px;font:13px Arial;opacity:0;transition:opacity .14s;white-space:nowrap;z-index:9}
@media(prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}/*EXTRA*/</style><div id="t"></div><div id="cx"><div id="p"><div id="d"></div></div></div><pre id="r" hidden></pre><script>/*MODELO*/
const D=/*DADOS*/,$=i=>document.getElementById(i),P=$('p'),T=$('t'),dica=$('d'),R=$('r'),CX=$('cx'),E={},M={},CURVA='cubic-bezier(.25,1,.5,1)',calmo=matchMedia('(prefers-reduced-motion:reduce)').matches;let e,mud={},tar=-1,reg=[],v=null,t0=0,sob=null;
const baixa=m=>Object.fromEntries(Object.entries(m).map(([k,x])=>[k.toLowerCase(),x])),url=k=>k?`url("${D.G[k]}")`:'none';Object.values(D.G).forEach(u=>{new Image().src=u});
D.W.forEach(j=>{const b=j.b?'button':'div',x=document.createElement(b);x.className='j'+(j.b?' b':'');x.style.cssText=`left:${j.x-D.x}px;top:${j.y-D.y}px;width:${j.w}px;height:${j.h}px`;if(j.t!==undefined){x.style.fontSize=j.f+'px';x.style.color=j.c;x.style.justifyContent=j.a?'center':'flex-start';x.style.textAlign=j.a?'center':'left'}if(j.g)x.style.backgroundImage=url(j.g);E[j.i]=x;M[j.i]=j;P.insertBefore(x,dica);
 if(j.b){j.s=0;x.onpointerenter=()=>{if(sob&&sob!==j)solta(sob);sob=j;j.m=1;pinta(j);mostraDica(j)};x.onpointerleave=()=>solta(j);x.onpointerdown=()=>{j.a_=1;pinta(j)};x.onpointerup=()=>{j.a_=0;pinta(j)};x.onfocus=()=>{if(x.matches(':focus-visible'))mostraDica(j)};x.onblur=()=>dica.style.opacity=0;x.onclick=ev=>{ev.stopPropagation();clica(j)}}});
function solta(j){j.m=j.a_=0;pinta(j);if(sob===j)sob=null;dica.style.opacity=0}
function pinta(j){const m=mud[j.i]||{},des=m.estado?m.estado=='desligado':!j.l,on=m.estado=='marcado'?4:0;E[j.i].style.backgroundImage=url(j.b[on+(des?1:j.a_?3:j.m?2:0)]);E[j.i].setAttribute('aria-disabled',des);if(on||j.b[0]!=j.b[4])E[j.i].setAttribute('aria-pressed',!!on);j.des=des}
function mostraDica(j){const t=(mud[j.i]||{}).dica||j.d,x=E[j.i];if(!t||x.hidden)return;dica.textContent=t;const l=x.offsetLeft+j.w/2-dica.offsetWidth/2;dica.style.left=Math.max(4,Math.min(D.w-dica.offsetWidth-4,l))+'px';dica.style.top=(x.offsetTop>34?x.offsetTop-30:x.offsetTop+j.h+6)+'px';dica.style.opacity=1}
function some(j){for(let q=j;q;q=M[q.p]){const m=mud[q.i];if(!(m&&m.visivel!==undefined?m.visivel:q.v))return true}return false}
function redesenha(de){const antes={};D.W.forEach(j=>antes[j.i]=[E[j.i].hidden,j.im,E[j.i].textContent]);mud=baixa(modelo.tela(e));D.W.forEach(j=>{const x=E[j.i],m=mud[j.i]||{};x.hidden=some(j);if(j.t!==undefined)x.textContent=m.texto!==undefined?m.texto:j.t;else if(j.b){pinta(j);x.setAttribute('aria-label',m.dica||j.d||'botão')}else if(m.imagem!==undefined){j.im=m.imagem;x.style.background=`url("${D.F[m.imagem]||''}") center/contain no-repeat`}else if(m.visivel===false)j.im='';
  const a=antes[j.i];if(calmo||x.hidden||!de)return;if(j.im&&!j.b&&(a[0]||a[1]!=j.im)){const o=D.W.find(q=>q!==j&&q.im==j.im&&!E[q.i].hidden&&Math.abs(q.x+q.w/2-de.x-de.w/2)<de.w/2&&Math.abs(q.y+q.h/2-de.y-de.h/2)<de.h/2);x.animate(o?[{transform:`translate(${o.x+o.w/2-j.x-j.w/2}px,${o.y+o.h/2-j.y-j.h/2}px) scale(${o.w/j.w})`},{transform:'none'}]:[{opacity:0,transform:'translateY(-8px)'},{opacity:1,transform:'none'}],{duration:240,easing:CURVA})}else if(j.t!==undefined&&a[2]!=x.textContent)x.animate([{opacity:.2,transform:'translateY(3px)'},{opacity:1,transform:'none'}],{duration:240,easing:CURVA})});if(sob&&!E[sob.i].hidden)mostraDica(sob);else dica.style.opacity=0}
function clica(j){if(j.des){E[j.i].style.animation='none';void E[j.i].offsetWidth;E[j.i].style.animation='n .24s';if(v)v.no_vazio++;mostraDica(j);return}if(v){v.cliques++;v.caminho.push((mud[j.i]||{}).dica||j.d)}const n=modelo.clique(JSON.parse(JSON.stringify(e)),j.i);if(n===null){if(v)v.fechou=(v.fechou||0)+1;P.animate([{opacity:1,transform:'none'},{opacity:0,transform:`translate(${D.dx}px,${D.dy}px)`}],{duration:D.tf*1000||1,easing:CURVA}).onfinish=()=>abre();return}e=n;redesenha(j);if(v&&!v.conseguiu&&modelo.tarefas[tar].fim(e)){v.conseguiu=true;v.segundos=Math.round((Date.now()-t0)/1000);setTimeout(prox,1100)}}
function abre(){e=modelo.inicio(tar>=0&&modelo.tarefas[tar]?modelo.tarefas[tar].n||0:0);redesenha();if(!calmo)P.animate([{opacity:0,transform:`${esc()} translate(${D.dx}px,${D.dy}px)`},{opacity:1,offset:D.tg?Math.min(1,D.tf/D.tg):1},{opacity:1,transform:esc()}],{duration:(D.tg||.25)*1000,easing:CURVA})}
let z=1;const esc=()=>`scale(${z})`;function cabe(){z=Math.min(1.5,(document.documentElement.clientWidth-8)/D.w);if(z>1)z=Math.max(1,Math.min(z,(innerHeight-90)/D.h));P.style.width=D.w+'px';P.style.height=D.h+'px';P.style.transform=esc();CX.style.width=D.w*z+'px';CX.style.height=D.h*z+'px'}addEventListener('resize',cabe);cabe();
P.onclick=()=>{if(v)v.no_vazio++};
function prox(){if(v)reg.push(v);v=null;if(++tar>=modelo.tarefas.length)return fim();T.innerHTML='';const b=document.createElement('b');b.textContent=`Tarefa ${tar+1} de ${modelo.tarefas.length}: ${modelo.tarefas[tar].pede}`;const s=document.createElement('button');s.textContent='Não consegui';s.onclick=prox;T.append(b,s);v={tarefa:modelo.tarefas[tar].pede,conseguiu:false,cliques:0,no_vazio:0,caminho:[],duvida:''};t0=Date.now();abre()}
function fim(){T.innerHTML='<b>Fim. Copie o resultado para jogador.json e escreva suas dúvidas e surpresas.</b>';window.resultado={marca:D.marca,jogador:'',conhecia:false,tarefas:reg,surpresas:[]};R.hidden=false;R.textContent=JSON.stringify(resultado,null,1);tar=-1;reg=[]}
(function(){const b=document.createElement('b');b.textContent='Explore à vontade';const s=document.createElement('button');s.textContent='Começar as tarefas';s.onclick=()=>{tar=-1;reg=[];prox()};T.append(b,s);abre()})()
</script></html>'''

def teste():
    F = {'inicio': 'A', 'cliques': {'A': {'0x1': 'B'}, 'B': {'0x2': 'C', '0x3': 'A'}, 'C': {}}}; assert caminho(F, 'A', 'C') == 2 and caminho(F, 'C', 'A') is None and caminho(F, 'A', 'fecha') is None; print('funciona em ordem')

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); a = sys.argv[1:]
    if a[:1] == ['--teste']: teste()
    elif len(a) == 2 and a[0] == 'prototipo': prototipo(a[1])
    elif len(a) == 2 and a[0] == 'filme': filme(a[1])
    elif len(a) == 2 and a[0] == 'cenas':
        from validar import pacote
        S = robo(a[1], conferir.abrir(pacote(a[1]))); json.dump(S['cenas'], open(os.path.join(a[1], 'cenas.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('cenas:', ', '.join(S['cenas'])); print('\n'.join('ERRO ' + x for x in S['erros']))
    else: sys.exit(__doc__)
