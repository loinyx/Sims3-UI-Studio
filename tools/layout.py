"""Writes The Sims 3 layouts (LAYO). The properties are the same as in the original layouts.

Use one image per window, the same size as its Area. Window ids are unique in the whole layout.
x, y are relative to the outer window. Image names become FNV64 (type 0x2F7D0004, group 0).

  background(id, R(x,y,w,h), 'image', children)   window with an image; image None = only groups
  text(id, R(...), FONT[12], align, color, caption='')   align: 1 left, 2 right, 4 centre
  button(id, R(...), 'img', on='img_selected', icon=True)   uses img, img_d, img_h and img_p
  appear(dx, dy), glow()                          the game's own animations; pass in effects=[...]
  mini(id, R(...), img=None)                      thumbnail set by the script; img only shows until then
  tip='Undo', enabled=False                       only in button: help text and start disabled
  visible=False in button, text and mini          starts hidden
  layout(window)                                  final XML
"""
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape
from ts3 import fnv64
FONT = {8:'0x062eae0b', 9:'0x062eae02', 10:'0x062eae06', 11:'0x062eae08', 12:'0x062eae00', 13:'0x062eae07', 15:'0x062eae0d', 18:'0x062eae0e'}
VISIBLE, HIDDEN, DRAW_ONLY = '0x00002003', '0x00002002', '0x00000013'   # DRAW_ONLY lets the mouse through
PNG = lambda n: '2f7d0004:00000000:%016x' % fnv64(n) if n else ''
R = lambda x, y, w, h: '%g,%g,%g,%g' % (x, y, x + w, y + h)

def pr(n,i,t,v): return f'<prop name="{n}" propid="{i}" type="{t}" value="{v}" />'
def base(cls,cid,id,area,flags,font_='0',sound=1,cap=None,shade='0xffffffff'):
    return f'<object cls="{cls}" clsid="{cid}">'+pr('WindowFlags','0xeec1b000','uint32',flags)+pr('ControlID','0xeec1b001','uint32','0x%08X'%id)+pr('CommandID','0xeec1b002','uint32','0')+pr('Area','0xeec1b005','rectf',area)+(pr('Caption','0xeec1b00a','string',cap) if cap is not None else '')+pr('FillColor','0xeec1b006','uint32','0x00000000')+pr('ShadeColor','0xeec1b004','uint32',shade)+pr('TextFont','0xeec1b00e','uint32',font_)+pr('SoundGroup','0xeec1b010','uint32',sound)
VZ='<value type="image" key="" />'
def borders(n,i,v): return f'<prop name="{n}" propid="{i}" type="struct"><struct cls="Borders" clsid="Borders">'+''.join(pr(k,j+1,'float',v) for j,k in enumerate(('Left','Top','Right','Bottom')))+'</struct></prop>'
def std(imgs,lighting=False):
    im=[*imgs]+['']*(8-len(imgs))
    return '<object cls="StdDrawable" clsid="0xb03c196f"><prop name="Image" propid="0x0f3ac75e" type="image" count="8">'+''.join(f'<value type="image" key="{PNG(i)}" />' for i in im)+'</prop><prop name="DrawMask" propid="0x0f3c000f" type="image" count="8">'+VZ*8+'</prop><prop name="HitMask" propid="0x0f3c000d" type="hitmask" />'+pr('ScaleType','0xef3c000a','uint32',1)+pr('ScaleFactor','0xef3c000b','pointf','1,1')+borders('ScaleArea','0xef3c000c','0.333333343')+pr('GlowType','0x0f3c0010','uint32',5 if lighting else 0)+pr('GlowScale','0x0f3c0012','pointf','1.1,1.1' if lighting else '1,1')+pr('GlowColor','0x0f3c0013','uint32','0xffffffff' if lighting else '0x00000000')+'</object>'
def _effect(cls,cid,time_,trigger,curve,ease_in,ease_out,spring,extra):
    return f'<object cls="{cls}" clsid="{cid}">'+pr('EffectGroupID','0x4f2b000a','uint32',0)+pr('Time','0x4f2b0000','float',time_)+pr('Delay','0x4f2b0008','float',0)+pr('EndDelay','0x4f2b0009','float',0)+pr('Trigger','0x4f2b0001','uint32',trigger)+pr('InterpolationType','0x4f2b0002','uint32',curve)+pr('Ease-In','0x4f2b0003','float',ease_in)+pr('Ease-Out','0x4f2b0004','float',ease_out)+pr('Damping','0x4f2b0005','float',spring)+pr('Autoloop','0x4f2b0006','bool','False')+pr('LoopType','0x4f2b0007','uint32',0)+extra+'</object>'
def appear(dx=0,dy=-75):
    """Fades and slides in when shown, and back out when hidden: the same values as the SetHoursDialog dialog.
    dx, dy = where it comes from. Point to the side the panel is attached to: left means negative dx."""
    return [_effect('Fade','0x6f2b6d2c',.25,1,1,.5,.5,1,pr('StartAlpha','0x2a6d0000','float',1)+pr('EndAlpha','0x2a6d0001','float',0)),
            _effect('Glide','0xcf2b2ad4',.5,1,2,0,0,7,pr('Offset','0x4f2c0000','pointf',f'{dx:g},{dy:g}'))]
def glow():
    """Soft glow on hover: 0.23 s, the most common value on the game's buttons."""
    return [_effect('GlowModulate','0xa03be1de',.23,4,1,0,0,.1,pr('Color1','0xa03be100','uint32','0x00000000')+pr('Color2','0xa03be101','uint32','0x947999d3'))]
def _procs(ef): return f'<prop name="WinProcs" propid="0xeec1b00c" type="object" count="{len(ef)}">'+''.join(ef)+'</prop>' if ef else ''
def background(id,area,img,children=None,flags='0x00000013',effects=()):
    s=base('Window','0x4ec1b8d8',id,area,flags)+(f'<prop name="FillDrawable" propid="0xeec1b007" type="object">{std([img])}</prop>' if img is not None else '')
    if children: s+=f'<prop name="Children" propid="0xeec1b00b" type="object" count="{len(children)}">'+''.join(children)+'</prop>'
    return s+_procs(effects)+'</object>'
def mini(id,area,img=None,visible=True): return base('Window','0x4ec1b8d8',id,area,'0x00000013' if visible else '0x00000012')+'<prop name="FillDrawable" propid="0xeec1b007" type="object"><object cls="ImageDrawable" clsid="0xcf3c4eae"><prop name="Image" propid="0x4f3c4a26" type="image" key="'+PNG(img)+'" /><prop name="DrawMask" propid="0x4f3c4a2c" type="image" key="" />'+pr('AlignmentHorizontal','0x4f3c4a29','uint32',3)+pr('AlignmentVertical','0x4f3c4a28','uint32',3)+pr('ImageDrawableFlags','0x4f3c4a27','uint32','0x00000000')+pr('Tiling','0x4f3c4a2a','uint32',0)+pr('Scale','0x4f3c4a2b','float',1)+'</object></prop></object>'
def text(id,area,font_,ha,color='0xff0b246e',caption='',visible=True):
    return base('Text','0x6f15f51b',id,area,'0x00000013' if visible else '0x00000012',font_,1,escape(caption,{'"':'&quot;'}))+borders('TextBorder','0x6f43fcce','0')+pr('TextColor','0x6f43fccd','uint32',color)+pr('HorizontalAlign','0x6f43fccf','uint32',ha)+pr('VerticalAlign','0x6f43fcd0','uint32',3)+pr('WordWrap','0x6f43fcd1','uint32',5)+pr('Overflow','0x6f43fcd2','uint32',3)+'</object>'
def button(id,area,n,on=None,icon=False,lighting=True,visible=True,tip='',enabled=True):
    on=on or n; ims=[n,n+'_d',n+'_h',n+'_p',on,on+'_d',on+'_h',on+'_p']
    color=['0xffffffff','0xff606080','0xffffffff','0xffffffff']+['0xff1e3478','0xff606080','0xff1e3478','0xff1e3478']
    ic='<object cls="IconDrawable" clsid="0xbf7bfe30"><prop name="Image" propid="0x4f3c4a26" type="image" key="" />'+pr('AlignmentHorizontal','0x4f3c4a29','uint32',3)+pr('AlignmentVertical','0x4f3c4a28','uint32',3)+pr('ImageDrawableFlags','0x4f3c4a27','uint32','0x00000003')+pr('Scale','0x4f3c4a2a','float',1)+'<prop name="StateColors" propid="0x4f3c4a2b" type="uint32" count="8">'+''.join(f'<value>{c}</value>' for c in color)+'</prop></object>' if icon else '<value type="object" />'
    return base('Sims3IconButton','0x062569a8',id,area,'0x%08x'%(0x2008|bool(visible)|2*bool(enabled)),'0',2)+(pr('TooltipText','0xeec1b00f','string',escape(tip,{'"':'&quot;'})) if tip else '')+pr('ButtonFlags','0xeec1d002','uint32','0x00000000')+pr('ButtonStateFlags','0xeec1d001','uint32','0x00000000')+f'<prop name="ButtonDrawable" propid="0xeec1b007" type="object"><object cls="IconButtonMultiDrawable" clsid="0xb03c197f"><prop name="Drawables" propid="0x0f3ac75f" type="object" count="3">{std(ims,lighting)}{ic}<value type="object" /></prop></object></prop>'+pr('Alignment','0xeec1d004','uint32',1)+borders('CaptionBorder','0xeec1d006','1')+pr('CaptionOffset','0xeec1d00a','pointf','1,1')+'<prop name="CaptionColors" propid="0xeec1d00b" type="uint32" count="8">'+'<value>0xff000000</value>'*8+'</prop>'+pr('CaptionHAlign','0xeec1d00c','uint32',1)+pr('CaptionVAlign','0xeec1d00d','uint32',1)+pr('ButtonType','0xeec1d003','uint32',2 if on!=n else 1)+pr('ButtonGroupID','0xeec1d005','uint32',0)+_procs(glow() if lighting else ())+'</object>'
def wrap_xml(x):
    """One element per line, like the game's layouts: on a single line, the game will not load it."""
    r = ET.fromstring(x.lstrip('\ufeff')); ET.indent(r)
    return '\ufeff<?xml version="1.0" encoding="utf-8"?>\r\n' + ET.tostring(r, 'unicode').replace('\n', '\r\n')
def layout(window): return wrap_xml('<graph class="Layout" type="Layout">' + window + '</graph>')

if __name__ == '__main__': import sys; sys.stdout.reconfigure(encoding='utf-8'); print(__doc__, f'\nAll functions and parameters: python tools/ts3.py help layout')
