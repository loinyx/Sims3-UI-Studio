"""Exemplo de cena: um mural de missões que é um móvel só. Rode: python exemplo/mural.py
Repare no método, não copie a tela: um material principal, componentes de contexto.py, papéis que variam,
texto sempre reto, item marcado mais à frente, a confirmação dentro da moldura, e a estante que conta o progresso."""
import os,sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '..', 'ferramentas'))
from contexto import *; from escultor import _ruido; from montador import *; import fabrica, ts3, numpy as np
W,H=940,718; c=fabrica.TelaPronta('mural',ts3.saida('exemplo','mural'),W,H,0x7E5A0000,{'moldura':'5a3418','placa':'f3e8cd','acao':'c9973a'}); c.t.update(letra='2f190b',suave='5a3a20',vazia='c9b58c')
mad=Material('madeira','d9a468'); T='2f190b'; T2='5a3a20'
bx,by,bw,bh=6,4,910,692; A=(48,62,874,452); N=(48,476,874,578)      # quadro de cortiça e estante, no mesmo móvel
def movel(t):
    d=t.caixa(bx,by,bx+bw,by+bh,9); madeira(t,d,'d9a468',True,3)
    for x0,y0,x1,y1 in (A,N):
        q=t.caixa(x0-9,y0-9,x1+9,y1+9,3); m=np.clip(1-np.abs(q-3)/2.2,0,1); t.pinta(hx('6a3a14'),.5*np.clip(1-np.abs(q)/1.2,0,1)); t.pinta(hx('fff0cc'),.6*m)
    d=t.caixa(*A,2); r=np.random.default_rng(3); g=.5*_ruido(d.shape,5,5,1)+.3*_ruido(d.shape,14,14,2)+.2*_ruido(d.shape,120,120,3); t.pinta(np.clip(hx('b98a52')*(.74+.5*g)[...,None],0,255),t.cob(d))
    d2=t.caixa(*N,2); t.pinta(ramp((t.Y-N[1])/(N[3]-N[1]),[0,.35,1],['7a4a26','a56b3b','b87b47']),t.cob(d2)); p=t.caixa(N[0],N[3]-34,N[2],N[3]+9,0); t.pinta(ramp((t.Y-N[3]+34)/34,[0,1],['b27643','deab70']),t.cob(d2)*t.cob(p)); t.pinta(hx('1a0a04'),.35*t.cob(d2)*np.clip(1-np.abs(t.Y-N[3]+34)/2.5,0,1))      # o piso da prateleira, onde os troféus pisam
    for q in (d,d2):
        s=np.clip(1-np.minimum(q,t.sombra(q,3,6))/13,0,1); t.pinta(hx('2a1004'),.55*s**1.6*t.cob(q))
c.pinta(0,0,W,H,movel)
for i in range(1,5): x=N[0]+i*(N[2]-N[0])/5; c.pinta(round(x-10),N[1],22,N[3]-N[1],lambda t:(t.pinta(hx('120602'),.45*np.clip(1-np.abs(t.X-x-4)/7,0,1)),madeira(t,t.caixa(x-4,N[1]-6,x+4,N[3]+6,1),'d9a468',False,9)))
M=[('A lápide antiga','No cemitério','UrnstoneHuman',1,2,250),('A orquídea rara','Na estufa','SculptureVaseModern',1,3,400),('O baú do naufrágio','No lago','fishingChest',3,4,650),('A pedra que caiu','No campo','meteorMedium',3,3,700),('O sapo cantor','No brejo','ep7GoldToad',4,5,900),('O gnomo fujão','No jardim','MagicGnome',5,2,1200)]
P=[(58+i%3*275,79+i//3*187,256,175) for i in range(6)]
c.t['suave']=T2='4a2a12'
for k,((n,l,o,e,pz,v),(x,y,w,h)) in enumerate(zip(M,P)):
    sel=k==2
    p=Tela(w+40,h+40,-20,-20);
    d=p.caixa(0,0,w,h,2); p.pinta(hx('160803'),(.55 if sel else .4)*suave(np.clip((p.sombra(d,5 if sel else 2,9 if sel else 4)+(9 if sel else 5))/(18 if sel else 10),0,1))*(1-p.cob(d))); papel(p,d,'fff8e4' if sel else ('efe2c2','f3e8cd','eadbb6')[k%3],k+3)
    if sel:
        for o_,cc,al in ((4,'b07a24',.95),(5.2,'ffe9ae',.7)): p.pinta(hx(cc),al*np.clip(1.15-np.abs(d-o_)*1.3,0,1))
    c.cola(p.imagem(),x-20,y-20)
    if sel: c.pinta(x+w//2-22,y-17,46,44,lambda t:(fita(t,np.minimum(t.caixa(x+w/2-13,y-11,x+w/2+13,y+12,1),y+8-t.Y+np.abs(t.X-x-w/2)*.5),'a8322a'),prego(t,x+w/2,y-2,5)))
    else: c.pinta(x+w//2-12,y-6,26,26,lambda t:(t.pinta(hx('160803'),.4*t.cob(t.circulo(x+w/2+2,y+10,5.5))),t.pinta(ramp(np.hypot(t.X-x-w/2+2,t.Y-y-4),[0,3,8],['fff0d0','c98a2c','6b4310']),t.cob(t.circulo(x+w/2,y+6,6)))))
    c.objeto(f'f{k}','objeto:'+o,x+10,y+42,round(w*.45),h-56); tx=x+round(w*.5)+4; tw=w-round(w*.5)-14
    c.texto(x+14,y+17,w-28,23,n,12,'c',T); c.estrelas(f'e{k}',e,tx,y+52); c.texto(tx,y+68,tw,20,l,10,'e',T2); c.texto(tx,y+88,tw,20,f'{pz} dias',10,'e',T); c.texto(x+w-90,y+h-66,76,18,'Ganha',9,'d',T2); c.texto(x+w-90,y+h-48,76,28,'§'+f'{v:,}'.replace(',','.'),15,'d',T); c.zona(x,y,w,h,n)
nw=(N[2]-N[0])/5
F=[('toyDragon','Dragão roxo'),('gemCut','Pedra da lua'),('SculptureGlobe','Globo antigo'),None,None]
for i,f in enumerate(F):
    x=round(N[0]+i*nw); pw=124; px=x+round((nw-pw)/2)
    # a mesma plaquinha em todos os nichos: rente à madeira, sem sombra, para não parecer botão; ganha papel e nome quando o troféu chega
    c.comp(mad.nome(pw,26,bool(f)),px,N[3]+16)
    if f: c.objeto(f't{i}','objeto:'+f[0],x+20,N[1]+5,round(nw)-40,N[3]-N[1]-8); c.texto(px+14,N[3]+16,pw-28,26,f[1],9,'c',T)
c.texto(48,11,826,32,'Missões da guilda',18,'c',mad.letra)
y=632
c.texto(68,y-2,380,24,'Aventureira',12,'e',mad.letra); c.texto(68,y+21,380,20,'Mais dois troféus e você vira Veterana',10,'e',mad.suave)
c.botao_de(mad,540,y+1,130,38,'Voltar','Voltar\nFecha o mural',12); c.botao_de(mad,690,y+1,190,38,'Pegar o cartaz','Pegar\nA missão entra no diário do Sim',12,True)
c.grava(); print('ok')
