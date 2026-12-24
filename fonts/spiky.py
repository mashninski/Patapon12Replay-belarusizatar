"""Уласная вуглаватая азбука для надпісаў: літары — ломаныя лініі, вастрыі робяцца злучэньнямі. Ніякіх контураў з гульні."""
import math
from PIL import Image,ImageDraw,ImageChops
W=.2
G={ # шырыня, [ломаныя]; 'o' — кола з кропкай (цэнтар, радыюс); 'd' — рыска-кропка
'А':(.74,[[(.08,0),(.37,.98),(.66,0)],[(.24,.27),(.52,.27)]]),
'Б':(.62,[[(.6,.9),(.1,.9),(.14,.08),(.56,.3),(.24,.47)]]),
'В':(.64,[[(.24,.56),(.52,.74),(.08,.94),(.12,.07),(.58,.28),(.24,.45)]]),
'Г':(.56,[[(.1,0),(.1,.9),(.56,.96)]]),
'Д':(.84,[[(.08,-.14),(.08,.1),(.76,.1),(.76,-.14)],[(.2,.1),(.42,.98),(.64,.1)]]),
'Е':(.62,[[(.6,.96),(.1,.5),(.6,.04)],[(.14,.5),(.54,.5)]]),
'Ё':(.62,[[(.6,.96),(.1,.5),(.6,.04)],[(.14,.5),(.54,.5)],'d.24,1.1','d.5,1.1']),
'З':(.6,[[(.06,.94),(.5,.76),(.18,.51),(.54,.26),(.04,.05)]]),
'І':(.26,[[(.13,0),(.13,.7)],[(.13,.82),(.13,1)]]),
'Й':(.72,[[(.1,1),(.1,.06),(.62,.94),(.62,0)],[(.18,1.2),(.36,1.12),(.54,1.2)]]),
'К':(.66,[[(.1,1),(.1,0)],[(.62,1),(.22,.5),(.64,0)]]),
'Л':(.7,[[(.08,0),(.35,.98),(.62,0)]]),
'М':(.88,[[(.08,0),(.24,.96),(.44,.2),(.64,.96),(.8,0)]]),
'Н':(.68,[[(.1,0),(.1,1)],[(.58,0),(.58,1)],[(.1,.46),(.58,.54)]]),
'О':(.96,['o.48,.5,.46']),
'П':(.68,[[(.1,0),(.1,.9),(.58,.9),(.58,0)]]),
'Р':(.62,[[(.12,0),(.12,.92),(.56,.66),(.23,.47)]]),
'С':(.6,[[(.58,.96),(.1,.5),(.58,.04)]]),
'Т':(.66,[[(0,.86),(.66,.94)],[(.33,.9),(.33,0)]]),
'У':(.66,[[(.08,1),(.36,.4)],[(.6,1),(.2,0)]]),
'Ў':(.66,[[(.08,1),(.36,.4)],[(.6,1),(.2,0)],[(.16,1.2),(.34,1.12),(.52,1.2)]]),
'Ц':(.76,[[(.1,1),(.1,.1),(.68,.1),(.68,-.16)],[(.58,1),(.58,.1)]]),
'Ш':(.9,[[(.1,1),(.1,.1),(.8,.1),(.8,1)],[(.45,1),(.45,.1)]]),
'Ы':(.86,[[(.1,1),(.13,.08),(.5,.29),(.24,.43)],[(.74,1),(.74,0)]]),
'Ь':(.58,[[(.1,1),(.13,.08),(.52,.29),(.24,.44)]]),
'Э':(.6,[[(.04,.96),(.52,.5),(.04,.04)],[(.12,.5),(.48,.5)]]),
'Ю':(1.12,[[(.1,1),(.1,0)],[(.1,.5),(.3,.5)],'o.72,.5,.38']),
'Я':(.62,[[(.52,0),(.52,.92),(.08,.68),(.41,.49)],[(.4,.46,0),(.08,0)]]),
'!':(.3,[[(.15,1),(.15,.32)],[(.15,.2),(.15,0)]]),
' ':(.46,[]),
}
def poly(P,w,o):
    """Абводка ломанай: чатырохвугольнікі ды вастрыі. o — пашырэньне пад контур."""
    h=w/2+o; out=[]; n=len(P); closed=P[0]==P[-1]
    def off(a,b): L=math.hypot(b[0]-a[0],b[1]-a[1]); return (b[0]-a[0])/L,(b[1]-a[1])/L
    for i in range(n-1):
        a,b=P[i],P[i+1]; dx,dy=off(a,b); q=[]
        for (p,s,end) in((a,-1,i==0),(b,1,i==n-2)):
            for side in((1,-1) if s<0 else(-1,1)):
                x,y=p[0]-dy*h*side,p[1]+dx*h*side
                if end and not closed:
                    if len(p)>2: pass   # унутраны канец (трэці лік): контур яго не падаўжае
                    elif abs(dy)>.6: # роўны гарызантальны зрэз; палогія хвасты іначай вытыркаюцца з контуру
                        t=(p[1]+(o if (dy*s)>0 else -o)-y)/dy; x+=dx*t; y+=dy*t
                    else: e=min(o,.15) if abs(dy)>.42 else o; x+=dx*e*s; y+=dy*e*s
                q.append((x,y))
        out.append(q)
    J=list(range(1,n-1))+([0] if closed else [])
    for i in J:
        p=P[i]; a=P[i-1] if i else P[-2]; b=P[i+1]; d1,d2=off(a,p),off(p,b); cr=d1[0]*d2[1]-d1[1]*d2[0]
        if abs(cr)<1e-6: continue
        s=-1 if cr>0 else 1; n1=(-d1[1]*h*s,d1[0]*h*s); n2=(-d2[1]*h*s,d2[0]*h*s); c=1+d1[0]*d2[0]+d1[1]*d2[1]; k=1/max(c,1e-6); m=((n1[0]+n2[0])*k,(n1[1]+n2[1])*k)
        L=math.hypot(*m); lim=h*3.1
        if L>lim: # занадта доўгае вастрыё — зразаем
            m=(m[0]*lim/L,m[1]*lim/L)
        out.append([p,(p[0]+n1[0],p[1]+n1[1]),(p[0]+m[0],p[1]+m[1]),(p[0]+n2[0],p[1]+n2[1])])
    return out
def layout(text,gap):
    x=0;r=[]
    for ch in text: r.append((ch,x)); x+=G[ch][0]+(gap if ch!=' ' else 0)
    return r,x-gap
def mask(size,text,x0,base,cap,o=0,w=W,gap=.1,slant=.12,sx=1,only=None,hole=True):
    """Маска L памеру size: х0/base — левы край і базавая лінія ў пікселях, cap — вышыня вялікай літары, o — контур у пікселях."""
    S=3; W_,H_=size; im=Image.new('L',(W_*S,H_*S)); d=ImageDraw.Draw(im); oo=o/cap
    f=lambda p,gx:((x0+(gx+p[0]+slant*p[1])*cap*sx)*S,(base-p[1]*cap)*S)
    for n,(ch,gx) in enumerate(layout(text,gap)[0]):
        if only is not None and n not in only: continue
        for s in G[ch][1]:
            if isinstance(s,str) and s[0]=='d': c=[float(v) for v in s[1:].split(',')]; ps=[[(c[0]-.08-oo,c[1]-.08-oo),(c[0]+.08+oo,c[1]-.08-oo),(c[0]+.08+oo,c[1]+.08+oo),(c[0]-.08-oo,c[1]+.08+oo)]]
            elif isinstance(s,str):
                cx,cy,r=[float(v) for v in s[1:].split(',')]; circ=lambda q:[(cx+q*math.cos(t*math.pi/40),cy+q*math.sin(t*math.pi/40)) for t in range(80)]; ww=w*.78
                d.polygon([f(p,gx) for p in circ(r+oo)],fill=255)
                if r-ww-oo>.03 and hole: d.polygon([f(p,gx) for p in circ(r-ww-oo)],fill=0)
                d.polygon([f(p,gx) for p in circ(r*.36+oo)],fill=255); continue
            else: ps=poly(s,w,oo)
            for q in ps: d.polygon([f(p,gx) for p in q],fill=255)
            if not isinstance(s,str): # шво на стыках
                for p in s[1:-1]+([s[0]] if s[0]==s[-1] else []): c=f(p,gx); e=(w*.3+oo)*cap*S; d.ellipse((c[0]-e,c[1]-e,c[0]+e,c[1]+e),fill=255)
    return im.resize(size,Image.LANCZOS)
def draw(im,text,box,cap,fill,outs=(),align='c',base=None,**k):
    """Надпіс у прастакутніку box=(x0,y0,x1,y1). fill — колер ці сьпіс колераў па літарах; outs — [(пікселі, колер)] ад вонкавага."""
    gap=k.get('gap',.1); sl=k.get('slant',.12); w=(layout(text,gap)[1]+sl)*cap; bw=box[2]-box[0]; sx=min(1,bw/w); w*=sx; x={'c':box[0]+(bw-w)/2,'l':box[0],'r':box[2]-w}[align]
    b=base if base is not None else (box[1]+box[3]+cap)/2; k['sx']=sx
    for o,c in outs: im.alpha_composite(tint(mask(im.size,text,x,b,cap,o=o,**k),c))
    if isinstance(fill,list):
        n=0
        for i,ch in enumerate(text):
            if ch==' ': continue
            im.alpha_composite(tint(mask(im.size,text,x,b,cap,only={i},**k),fill[n%len(fill)])); n+=1
    else: im.alpha_composite(tint(mask(im.size,text,x,b,cap,**k),fill))
    return im
def tint(m,c):
    if isinstance(c,Image.Image): r=c.copy(); r.putalpha(ImageChops.multiply(m,c.getchannel('A'))); return r
    c=tuple(c)+((255,) if len(c)==3 else ()); r=Image.new('RGBA',m.size,c[:3]+(0,)); r.putalpha(m.point(lambda v:v*c[3]//255)); return r
if __name__=='__main__':
    im=Image.new('RGBA',(1500,900),(90,110,160,255)); T=['НОВАЯ ГУЛЬНЯ','ПРАЦЯГНУЦЬ  ШТАБ ЭЮЎЁ','БІТВА З БОСАМІ ВЫЙСЬЦІ','МІСІЯ ВЫКАНАНАЯ!','ШАЛ!! КОМБА! ПРОЙДЗЕНА']
    for i,t in enumerate(T): draw(im,t,(20,i*175+10,1480,i*175+170),105,(255,255,255) if i%2 else [(222,150,50),(170,210,120),(190,180,220),(225,222,50),(215,0,15)],[(26,(255,255,255)),(15,(0,0,0))] if i%2==0 else [(12,(0,0,0))])
    im.convert('RGB').save('build/spiky.png')
