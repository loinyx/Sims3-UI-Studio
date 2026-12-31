"""Escreve layouts (LAYO) do The Sims 3. As propriedades são as mesmas dos layouts originais.

Use uma imagem por janela, com o mesmo tamanho da Area. Ids de janela únicos no layout inteiro.
x, y são relativos à janela de fora. Os nomes de imagem viram FNV64 (tipo 0x2F7D0004, grupo 0).

  fundo(id, R(x,y,w,h), 'imagem', filhos)      janela com imagem; imagem None = só agrupa
  texto(id, R(...), FONTE[12], alinhar, cor, legenda='')   alinhar: 1 esquerda, 2 direita, 4 centro
  botao(id, R(...), 'img', on='img_marcada', icone=True)   usa img, img_d, img_h e img_p
  aparecer(dx, dy), brilho()                   animações do próprio jogo; passe em efeitos=[...]
  mini(id, R(...), img=None)                   miniatura posta pelo script; img só aparece até lá
  dica='Desfazer', ligado=False                só em botao: texto de ajuda e começar desligado
  visivel=False em botao, texto e mini         começa escondido
  layout(janela)                               XML final
"""
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape
from ts3 import fnv64
FONTE = {8:'0x062eae0b', 9:'0x062eae02', 10:'0x062eae06', 11:'0x062eae08', 12:'0x062eae00', 13:'0x062eae07', 15:'0x062eae0d', 18:'0x062eae0e'}
VISIVEL, ESCONDIDO, SO_DESENHO = '0x00002003', '0x00002002', '0x00000013'   # SO_DESENHO deixa o mouse passar
PNG = lambda n: '2f7d0004:00000000:%016x' % fnv64(n) if n else ''
R = lambda x, y, w, h: '%g,%g,%g,%g' % (x, y, x + w, y + h)

def pr(n,i,t,v): return f'<prop name="{n}" propid="{i}" type="{t}" value="{v}" />'
def base(cls,cid,id,area,flags,fonte='0',som=1,cap=None,shade='0xffffffff'):
    return f'<object cls="{cls}" clsid="{cid}">'+pr('WindowFlags','0xeec1b000','uint32',flags)+pr('ControlID','0xeec1b001','uint32','0x%08X'%id)+pr('CommandID','0xeec1b002','uint32','0')+pr('Area','0xeec1b005','rectf',area)+(pr('Caption','0xeec1b00a','string',cap) if cap is not None else '')+pr('FillColor','0xeec1b006','uint32','0x00000000')+pr('ShadeColor','0xeec1b004','uint32',shade)+pr('TextFont','0xeec1b00e','uint32',fonte)+pr('SoundGroup','0xeec1b010','uint32',som)
VZ='<value type="image" key="" />'
def bordas(n,i,v): return f'<prop name="{n}" propid="{i}" type="struct"><struct cls="Borders" clsid="Borders">'+''.join(pr(k,j+1,'float',v) for j,k in enumerate(('Left','Top','Right','Bottom')))+'</struct></prop>'
def std(imgs,luz=False):
    im=[*imgs]+['']*(8-len(imgs))
    return '<object cls="StdDrawable" clsid="0xb03c196f"><prop name="Image" propid="0x0f3ac75e" type="image" count="8">'+''.join(f'<value type="image" key="{PNG(i)}" />' for i in im)+'</prop><prop name="DrawMask" propid="0x0f3c000f" type="image" count="8">'+VZ*8+'</prop><prop name="HitMask" propid="0x0f3c000d" type="hitmask" />'+pr('ScaleType','0xef3c000a','uint32',1)+pr('ScaleFactor','0xef3c000b','pointf','1,1')+bordas('ScaleArea','0xef3c000c','0.333333343')+pr('GlowType','0x0f3c0010','uint32',5 if luz else 0)+pr('GlowScale','0x0f3c0012','pointf','1.1,1.1' if luz else '1,1')+pr('GlowColor','0x0f3c0013','uint32','0xffffffff' if luz else '0x00000000')+'</object>'
def _efeito(cls,cid,tempo,gatilho,curva,ini,fim,mola,extra):
    return f'<object cls="{cls}" clsid="{cid}">'+pr('EffectGroupID','0x4f2b000a','uint32',0)+pr('Time','0x4f2b0000','float',tempo)+pr('Delay','0x4f2b0008','float',0)+pr('EndDelay','0x4f2b0009','float',0)+pr('Trigger','0x4f2b0001','uint32',gatilho)+pr('InterpolationType','0x4f2b0002','uint32',curva)+pr('Ease-In','0x4f2b0003','float',ini)+pr('Ease-Out','0x4f2b0004','float',fim)+pr('Damping','0x4f2b0005','float',mola)+pr('Autoloop','0x4f2b0006','bool','False')+pr('LoopType','0x4f2b0007','uint32',0)+extra+'</object>'
def aparecer(dx=0,dy=-75):
    """Surge e desliza ao ficar visível, e volta ao esconder: os mesmos valores do diálogo SetHoursDialog.
    dx, dy = de onde vem. Aponte para o lado em que o painel está preso: à esquerda, dx negativo."""
    return [_efeito('Fade','0x6f2b6d2c',.25,1,1,.5,.5,1,pr('StartAlpha','0x2a6d0000','float',1)+pr('EndAlpha','0x2a6d0001','float',0)),
            _efeito('Glide','0xcf2b2ad4',.5,1,2,0,0,7,pr('Offset','0x4f2c0000','pointf',f'{dx:g},{dy:g}'))]
def brilho():
    """Brilho suave com o mouse em cima: 0,23 s, o valor mais usado nos botões do jogo."""
    return [_efeito('GlowModulate','0xa03be1de',.23,4,1,0,0,.1,pr('Color1','0xa03be100','uint32','0x00000000')+pr('Color2','0xa03be101','uint32','0x947999d3'))]
def _procs(ef): return f'<prop name="WinProcs" propid="0xeec1b00c" type="object" count="{len(ef)}">'+''.join(ef)+'</prop>' if ef else ''
def fundo(id,area,img,filhos=None,flags='0x00000013',efeitos=()):
    s=base('Window','0x4ec1b8d8',id,area,flags)+(f'<prop name="FillDrawable" propid="0xeec1b007" type="object">{std([img])}</prop>' if img is not None else '')
    if filhos: s+=f'<prop name="Children" propid="0xeec1b00b" type="object" count="{len(filhos)}">'+''.join(filhos)+'</prop>'
    return s+_procs(efeitos)+'</object>'
def mini(id,area,img=None,visivel=True): return base('Window','0x4ec1b8d8',id,area,'0x00000013' if visivel else '0x00000012')+'<prop name="FillDrawable" propid="0xeec1b007" type="object"><object cls="ImageDrawable" clsid="0xcf3c4eae"><prop name="Image" propid="0x4f3c4a26" type="image" key="'+PNG(img)+'" /><prop name="DrawMask" propid="0x4f3c4a2c" type="image" key="" />'+pr('AlignmentHorizontal','0x4f3c4a29','uint32',3)+pr('AlignmentVertical','0x4f3c4a28','uint32',3)+pr('ImageDrawableFlags','0x4f3c4a27','uint32','0x00000000')+pr('Tiling','0x4f3c4a2a','uint32',0)+pr('Scale','0x4f3c4a2b','float',1)+'</object></prop></object>'
def texto(id,area,fonte,ha,cor='0xff0b246e',legenda='',visivel=True):
    return base('Text','0x6f15f51b',id,area,'0x00000013' if visivel else '0x00000012',fonte,1,escape(legenda,{'"':'&quot;'}))+bordas('TextBorder','0x6f43fcce','0')+pr('TextColor','0x6f43fccd','uint32',cor)+pr('HorizontalAlign','0x6f43fccf','uint32',ha)+pr('VerticalAlign','0x6f43fcd0','uint32',3)+pr('WordWrap','0x6f43fcd1','uint32',5)+pr('Overflow','0x6f43fcd2','uint32',3)+'</object>'
def botao(id,area,n,on=None,icone=False,luz=True,visivel=True,dica='',ligado=True):
    on=on or n; ims=[n,n+'_d',n+'_h',n+'_p',on,on+'_d',on+'_h',on+'_p']
    cor=['0xffffffff','0xff606080','0xffffffff','0xffffffff']+['0xff1e3478','0xff606080','0xff1e3478','0xff1e3478']
    ic='<object cls="IconDrawable" clsid="0xbf7bfe30"><prop name="Image" propid="0x4f3c4a26" type="image" key="" />'+pr('AlignmentHorizontal','0x4f3c4a29','uint32',3)+pr('AlignmentVertical','0x4f3c4a28','uint32',3)+pr('ImageDrawableFlags','0x4f3c4a27','uint32','0x00000003')+pr('Scale','0x4f3c4a2a','float',1)+'<prop name="StateColors" propid="0x4f3c4a2b" type="uint32" count="8">'+''.join(f'<value>{c}</value>' for c in cor)+'</prop></object>' if icone else '<value type="object" />'
    return base('Sims3IconButton','0x062569a8',id,area,'0x%08x'%(0x2008|bool(visivel)|2*bool(ligado)),'0',2)+(pr('TooltipText','0xeec1b00f','string',escape(dica,{'"':'&quot;'})) if dica else '')+pr('ButtonFlags','0xeec1d002','uint32','0x00000000')+pr('ButtonStateFlags','0xeec1d001','uint32','0x00000000')+f'<prop name="ButtonDrawable" propid="0xeec1b007" type="object"><object cls="IconButtonMultiDrawable" clsid="0xb03c197f"><prop name="Drawables" propid="0x0f3ac75f" type="object" count="3">{std(ims,luz)}{ic}<value type="object" /></prop></object></prop>'+pr('Alignment','0xeec1d004','uint32',1)+bordas('CaptionBorder','0xeec1d006','1')+pr('CaptionOffset','0xeec1d00a','pointf','1,1')+'<prop name="CaptionColors" propid="0xeec1d00b" type="uint32" count="8">'+'<value>0xff000000</value>'*8+'</prop>'+pr('CaptionHAlign','0xeec1d00c','uint32',1)+pr('CaptionVAlign','0xeec1d00d','uint32',1)+pr('ButtonType','0xeec1d003','uint32',2 if on!=n else 1)+pr('ButtonGroupID','0xeec1d005','uint32',0)+_procs(brilho() if luz else ())+'</object>'
def quebrar(x):
    """Um elemento por linha, como nos layouts do jogo: numa linha só, o jogo não carrega."""
    r = ET.fromstring(x.lstrip('\ufeff')); ET.indent(r)
    return '\ufeff<?xml version="1.0" encoding="utf-8"?>\r\n' + ET.tostring(r, 'unicode').replace('\n', '\r\n')
def layout(janela): return quebrar('<graph class="Layout" type="Layout">' + janela + '</graph>')

if __name__ == '__main__': import sys; sys.stdout.reconfigure(encoding='utf-8'); print(__doc__, f'\nTodas as funções e parâmetros: python ferramentas/ts3.py ajuda layout')
