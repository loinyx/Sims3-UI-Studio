"""Scene example: a quest noticeboard that is one piece of furniture. Run: python examples/panel/noticeboard.py
Note the method, do not copy the screen: one main material, components from materials.py, papers that vary,
text always straight, the selected item nearer, the confirm button inside the frame, and a shelf that shows progress."""
import os,sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
from materials import *; from sculptor import _noise; from assembler import *; import factory, ts3, numpy as np
W,H=940,718; c=factory.Screen('noticeboard',ts3.output('examples','noticeboard'),W,H,0x7E5A0000,{'frame':'5a3418','plate':'f3e8cd','action':'c9973a'}); c.t.update(lettering='2f190b',soft='5a3a20',empty='c9b58c')
mad=Material('wood','d9a468'); T='2f190b'; T2='5a3a20'
bx,by,bw,bh=6,4,910,692; A=(48,62,874,452); N=(48,476,874,578)      # cork board and shelf, in one piece of furniture
def furniture(t):
    d=t.box(bx,by,bx+bw,by+bh,9); wood(t,d,'d9a468',True,3)
    for x0,y0,x1,y1 in (A,N):
        q=t.box(x0-9,y0-9,x1+9,y1+9,3); m=np.clip(1-np.abs(q-3)/2.2,0,1); t.paint(hx('6a3a14'),.5*np.clip(1-np.abs(q)/1.2,0,1)); t.paint(hx('fff0cc'),.6*m)
    d=t.box(*A,2); r=np.random.default_rng(3); g=.5*_noise(d.shape,5,5,1)+.3*_noise(d.shape,14,14,2)+.2*_noise(d.shape,120,120,3); t.paint(np.clip(hx('b98a52')*(.74+.5*g)[...,None],0,255),t.cover(d))
    d2=t.box(*N,2); t.paint(ramp((t.Y-N[1])/(N[3]-N[1]),[0,.35,1],['7a4a26','a56b3b','b87b47']),t.cover(d2)); p=t.box(N[0],N[3]-34,N[2],N[3]+9,0); t.paint(ramp((t.Y-N[3]+34)/34,[0,1],['b27643','deab70']),t.cover(d2)*t.cover(p)); t.paint(hx('1a0a04'),.35*t.cover(d2)*np.clip(1-np.abs(t.Y-N[3]+34)/2.5,0,1))      # the shelf floor, where trophies stand
    for q in (d,d2):
        s=np.clip(1-np.minimum(q,t.shadow(q,3,6))/13,0,1); t.paint(hx('2a1004'),.55*s**1.6*t.cover(q))
c.paint(0,0,W,H,furniture)
for i in range(1,5): x=N[0]+i*(N[2]-N[0])/5; c.paint(round(x-10),N[1],22,N[3]-N[1],lambda t:(t.paint(hx('120602'),.45*np.clip(1-np.abs(t.X-x-4)/7,0,1)),wood(t,t.box(x-4,N[1]-6,x+4,N[3]+6,1),'d9a468',False,9)))
M=[('The old tombstone','At the cemetery','UrnstoneHuman',1,2,250),('The rare orchid','In the greenhouse','SculptureVaseModern',1,3,400),('The shipwreck chest','At the lake','fishingChest',3,4,650),('The fallen rock','In the field','meteorMedium',3,3,700),('The singing toad','In the swamp','ep7GoldToad',4,5,900),('The runaway gnome','In the garden','MagicGnome',5,2,1200)]
P=[(58+i%3*275,79+i//3*187,256,175) for i in range(6)]
c.t['soft']=T2='4a2a12'
for k,((n,l,o,e,pz,v),(x,y,w,h)) in enumerate(zip(M,P)):
    sel=k==2
    p=Shape(w+40,h+40,-20,-20);
    d=p.box(0,0,w,h,2); p.paint(hx('160803'),(.55 if sel else .4)*smooth(np.clip((p.shadow(d,5 if sel else 2,9 if sel else 4)+(9 if sel else 5))/(18 if sel else 10),0,1))*(1-p.cover(d))); paper(p,d,'fff8e4' if sel else ('efe2c2','f3e8cd','eadbb6')[k%3],k+3)
    if sel:
        for o_,cc,al in ((4,'b07a24',.95),(5.2,'ffe9ae',.7)): p.paint(hx(cc),al*np.clip(1.15-np.abs(d-o_)*1.3,0,1))
    c.paste_on(p.image(),x-20,y-20)
    if sel: c.paint(x+w//2-22,y-17,46,44,lambda t:(ribbon(t,np.minimum(t.box(x+w/2-13,y-11,x+w/2+13,y+12,1),y+8-t.Y+np.abs(t.X-x-w/2)*.5),'a8322a'),nail(t,x+w/2,y-2,5)))
    else: c.paint(x+w//2-12,y-6,26,26,lambda t:(t.paint(hx('160803'),.4*t.cover(t.circle(x+w/2+2,y+10,5.5))),t.paint(ramp(np.hypot(t.X-x-w/2+2,t.Y-y-4),[0,3,8],['fff0d0','c98a2c','6b4310']),t.cover(t.circle(x+w/2,y+6,6)))))
    c.object_(f'f{k}','object:'+o,x+10,y+42,round(w*.45),h-56); tx=x+round(w*.5)+4; tw=w-round(w*.5)-14
    c.text(x+14,y+17,w-28,23,n,12,'c',T); c.stars(f'e{k}',e,tx,y+52); c.text(tx,y+68,tw,20,l,10,'l',T2); c.text(tx,y+88,tw,20,f'{pz} days',10,'l',T); c.text(x+w-90,y+h-66,76,18,'Reward',9,'r',T2); c.text(x+w-90,y+h-48,76,28,'§'+f'{v:,}',15,'r',T); c.zone(x,y,w,h,n)
nw=(N[2]-N[0])/5
F=[('toyDragon','Purple dragon'),('gemCut','Moonstone'),('SculptureGlobe','Antique globe'),None,None]
for i,f in enumerate(F):
    x=round(N[0]+i*nw); pw=124; px=x+round((nw-pw)/2)
    # same nameplate in every niche: flush with the wood, no shadow, so it is no button; gets paper and name when the trophy arrives
    c.comp(mad.name(pw,26,bool(f)),px,N[3]+16)
    if f: c.object_(f't{i}','object:'+f[0],x+20,N[1]+5,round(nw)-40,N[3]-N[1]-8); c.text(px+14,N[3]+16,pw-28,26,f[1],9,'c',T)
c.text(48,11,826,32,'Guild quests',18,'c',mad.lettering)
y=632
c.text(68,y-2,380,24,'Adventurer',12,'l',mad.lettering); c.text(68,y+21,380,20,'Two more trophies and you become a Veteran',10,'l',mad.smooth)
c.button_of(mad,540,y+1,130,38,'Back','Back\nCloses the board',12); c.button_of(mad,690,y+1,190,38,'Take the poster','Take\nThe quest goes into the Sim journal',12,True)
c.save(); print('ok')
