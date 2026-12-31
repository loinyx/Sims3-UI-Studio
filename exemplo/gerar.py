"""Exemplo completo: painel com aba lateral, poço, quadros e orbe. Gera ExemploPainel.package.
Copie, troque nomes e ids, e adapte."""
import glob, os, subprocess, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '..', 'ferramentas'))
import ts3; from escultor import *; from layout import *; from icones import icone
TEX = os.path.join(AQUI, 'tex'); P = 'exemplo_'                 # prefixo só seu, para não bater com outro mod
W, H = 412, 380
os.makedirs(TEX, exist_ok=True)

# fundo: uma forma só (moldura + lateral + base do orbe soldadas), depois placa, poço e orbe
t = Tela(W, H); XL, XR = 11, 346; BY = 323; ox, oy = 289, BY - 11
f = t.caixa(XL, 18, XR, BY, 11, arco_cima=-8.3, arco_baixo=8.3); f = t.lateral_s(f, XR, 380, 78, 176)
f = une(f, t.circulo(ox, oy, 29.5), 7); t.moldura(f, XL, XR)
b = t.caixa(22, 25.5, 335, BY - 6.5, 9, arco_cima=-8.3, arco_baixo=15); b = corta(b, t.circulo(ox, oy, 29.5), 6); t.placa(b, 22, 335)
t.poco(t.caixa(26, 60, 330, 60 + 202, 8), 60, 262); t.original('ea3bde17', ox, oy, 25.3, 43.5)
t.imagem().save(os.path.join(TEX, P + 'fundo.png'))
for nome, m in (('quadro', False), ('quadro_on', True)): q = Tela(104, 104); q.quadro(8, 8, 88, m); estados(TEX, P + nome, q.imagem())
# abas e ícones: textura original do jogo, lida da instalação de quem compila o mod
estados(TEX, P + 'aba', ts3.textura('416d061a').transpose(Image.FLIP_LEFT_RIGHT)); estados(TEX, P + 'aba_on', ts3.textura('74767973').transpose(Image.FLIP_LEFT_RIGHT))
estados(TEX, P + 'ok', icone(ts3.textura('0de16a4e'), 44, 44, 25))

B = 0x7E570000                                                 # faixa de ids só sua
fil = [fundo(B + 1, R(0, 0, W, H), P + 'fundo'), texto(B + 2, R(50, 32, 257, 24), FONTE[12], 4, legenda='Painel de exemplo')]
fil += [botao(B + 0x10 + i, R(330, 78 + 48 * i, 50, 50), P + 'aba', P + 'aba_on', dica='Categoria %d' % (i + 1)) for i in range(2)]
fil += [botao(B + 0x100 + k, R(30 + 96 * (k % 3), 60 + 96 * (k // 3) - 1, 104, 104), P + 'quadro', P + 'quadro_on', dica='Item %d' % (k + 1)) for k in range(6)]
fil += [botao(B + 3, R(ox - 22, oy - 22, 44, 44), P + 'ok', dica='Aceitar')]
xml = layout(fundo(B, R(0, 200, W, H), None, fil, VISIVEL, aparecer(-75, 0)))

if '--desenho' in sys.argv:                                    # só texturas e layout, para aprovar a imagem antes do C#
    N = ['ExemploPainelLayout'] + [os.path.basename(p)[:-4] for p in sorted(glob.glob(os.path.join(TEX, '*.png')))]
    ts3.gravar(os.path.join(AQUI, 'ExemploPainel.package'), [(ts3.LAYO, 0, ts3.fnv64(N[0]), xml.encode('utf-8'))] + [(ts3.PNG, 0, ts3.fnv64(n), open(os.path.join(TEX, n + '.png'), 'rb').read()) for n in N[1:]], N); sys.exit('desenho pronto: exemplo/ExemploPainel.package')

# script: compila com o csc do Windows contra as bibliotecas do seu jogo
dll = os.path.join(ts3.SAIDA, 'dll'); csc = os.path.join(os.environ.get('WINDIR', 'C:\\Windows'), 'Microsoft.NET', 'Framework', 'v3.5', 'csc.exe')
if not os.path.exists(os.path.join(dll, 'UI.dll')): sys.exit('Rode antes: python ferramentas/ts3.py dlls')
if not os.path.exists(csc): sys.exit('Falta o .NET Framework 3.5 (Ativar ou desativar recursos do Windows).')
r = subprocess.run([csc, '/nologo', '/noconfig', '/nostdlib+', '/target:library', '/optimize+', '/out:' + os.path.join(AQUI, 'ExemploPainel.dll')] + ['/r:' + os.path.join(dll, n + '.dll') for n in ('mscorlib', 'System', 'System.Xml', 'ScriptCore', 'SimIFace', 'UI', 'Sims3GameplaySystems')] + [os.path.join(AQUI, n) for n in ('ExemploPainel.cs', 'Utilidades.cs')])
if r.returncode: sys.exit('o script não compilou')

nomes = ['ExemploPainel', 'Exemplo.Painel.Inicio', 'ExemploPainelLayout'] + [os.path.basename(p)[:-4] for p in sorted(glob.glob(os.path.join(TEX, '*.png')))]
le = lambda p: open(p, 'rb').read()
rec = [(ts3.S3SA, 0, ts3.fnv64(nomes[0]), ts3.embrulhar_dll(le(os.path.join(AQUI, 'ExemploPainel.dll')))),
       (ts3.XML, 0, ts3.fnv64(nomes[1]), b'<?xml version="1.0" encoding="utf-8"?><base><Current_Tuning><kLigar value="True" /></Current_Tuning></base>'),
       (ts3.LAYO, 0, ts3.fnv64(nomes[2]), xml.encode('utf-8'))] + [(ts3.PNG, 0, ts3.fnv64(n), le(os.path.join(TEX, n + '.png'))) for n in nomes[3:]]
ts3.gravar(os.path.join(AQUI, 'ExemploPainel.package'), rec, nomes); print('pronto:', os.path.join(AQUI, 'ExemploPainel.package'))
