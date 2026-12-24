"""Уласны беларускі шрыфт «Пата» для Patapon: літары зь ламаных штрыхоў, быццам выразаныя нажом.
python fonts/make_font.py → fonts/Pata-Bold.ttf, build/pata.png"""
import math
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
CAP,XH,W0=100,76,18.6; SB=6.5
LB=dict.fromkeys('олсеёбэюядазчхуўтфжаз',3.2); LB.update(dict.fromkeys('ухўтжзяла',1.6)); RB=dict.fromkeys('оеёсбвьъэюфрз',3.2); RB.update(dict.fromkeys('гґткхуўжс',1.2)); RB.update(цд=0) if 0 else None; UPM=1000; K=UPM/128*51/64*1.0   # 100 адзінак = вышыня вялікай літары
G={}   # знак → (шырыня, штрыхі[(кропкі, замкнёны, таўшчыня)])
def S(*p,w=W0,c=False): return (list(p),c,w)
def hexa(w,b,t,skew=.06): m=(b+t)/2; H=t-b; return S((0,b+H*.27),(0,b+H*.71),(w*(.5+skew),t),(w,b+H*.73),(w,b+H*.29),(w*(.5-skew),b),c=True)
def breve(w,h): return S((w*.14,h+26),(w*.36,h+13.5),(w*.64,h+13.5),(w*.88,h+27),w=11.5)
def dots(w,h): return [S((w*.2,h+13),(w*.2,h+28),w=14),S((w*.8,h+13.5),(w*.8,h+28.5),w=14)]
def common(h,k):
    """формы, агульныя для вялікіх і малых; h — вышыня, k — шырыня асноўнай літары"""
    e=8.7; n=k; o={}
    o['в']=(n*.95,[S((0,0),(0,h)),S((0,h-e),(n*.62,h-e-1),(n*.8,h*.72),(n*.5,h*.54),(0,h*.53)),S((n*.4,h*.54),(n*.93,h*.37),(n*.88,h*.19),(n*.55,e),(0,e))])
    o['г']=(n*.74,[S((0,0),(0,h-e),(n*.8,h-e+1.5))]); o['ґ']=(n*.8,[S((0,0),(0,h-e),(n*.78,h-e),(n*.84,h+13))])
    o['д']=(n*1.12,[S((-2,-17),(0,e),(n*1.13,e),(n*1.15,-17)),S((n*.14,e),(n*.34,h-e),(n*.94,h-e),(n*.94,e))])
    o['ж']=(n*1.55,[S((n*.775,0),(n*.775,h)),S((0,h),(n*.58,h*.5),(-2,0)),S((n*1.55,h),(n*.97,h*.5),(n*1.57,0))])
    o['з']=(n*.84,[S((0,h*.84),(n*.42,h-e+1),(n*.8,h*.77),(n*.36,h*.53),(n*.84,h*.33),(n*.42,e-1),(-2,h*.17))])
    o['и']=(n,[S((0,h),(0,0)),S((n,h),(n,0)),S((1,h*.14),(n-1,h*.86))]); o['й']=(n,o['и'][1]+[breve(n,h)])
    o['к']=(n*.95,[S((0,0),(0,h)),S((n*.93,h),(n*.2,h*.5),(n*.98,0))])
    o['л']=(n*.98,[S((-5,e*.8),(n*.12,h*.2),(n*.3,h-e),(n*.98,h-e),(n*.98,0))])
    o['м']=(n*1.24,[S((0,0),(n*.08,h-3),(n*.62,h*.3),(n*1.16,h-3),(n*1.24,0))])
    o['н']=(n,[S((0,0),(0,h)),S((n,0),(n,h)),S((0,h*.49),(n,h*.52))]); o['о']=(n,[hexa(n,e,h-e)]); o['п']=(n,[S((0,0),(0,h-e),(n,h-e),(n,0))])
    o['с']=(n*.86,[S((n*.9,h*.8),(n*.5,h-e),(0,h*.7),(0,h*.28),(n*.44,e),(n*.9,h*.2))]); o['т']=(n*.92,[S((-3,h-e),(n*.96,h-e+1)),S((n*.46,h-e),(n*.46,0))])
    o['х']=(n*.94,[S((0,h),(n*.96,0)),S((n*.93,h),(-2,0))]); o['ц']=(n*1.05,[S((0,h),(0,e),(n*1.22,e),(n*1.24,-17)),S((n*.97,h),(n*.97,e))])
    o['ч']=(n*.92,[S((0,h),(0,h*.52),(n*.3,h*.4),(n*.92,h*.45)),S((n*.92,h),(n*.92,0))]); o['ш']=(n*1.5,[S((0,h),(0,e),(n*1.5,e),(n*1.5,h)),S((n*.75,h),(n*.75,e))])
    o['щ']=(n*1.55,[S((0,h),(0,e),(n*1.72,e),(n*1.74,-17)),S((n*.74,h),(n*.74,e)),S((n*1.48,h),(n*1.48,e))])
    B=lambda x:[S((x,h),(x,0)),S((x,h*.58),(x+n*.5,h*.57),(x+n*.86,h*.4),(x+n*.82,h*.2),(x+n*.5,e),(x,e))]
    o['ь']=(n*.88,B(0)); o['ъ']=(n*1.1,B(n*.26)+[S((-4,h-e),(n*.26,h-e))]); o['ы']=(n*1.36,B(0)+[S((n*1.36,h),(n*1.36,0))])
    o['э']=(n*.88,[S((-2,h*.82),(n*.4,h-e),(n*.88,h*.7),(n*.88,h*.3),(n*.42,e),(-2,h*.19)),S((n*.28,h*.5),(n*.88,h*.51))])
    ho=hexa(n*.9,e,h-e); o['ю']=(n*1.5,[S((0,0),(0,h)),S((0,h*.5),(n*.6,h*.5)),([(x+n*.6,y) for x,y in ho[0]],True,W0)])
    o['я']=(n*.94,[S((n*.94,0),(n*.94,h)),S((n*.94,h-e),(n*.36,h-e-1),(n*.02,h*.7),(n*.32,h*.44),(n*.94,h*.43)),S((n*.5,h*.43),(-3,0))])
    return o
U=common(CAP,53); L=common(XH,44.5); h=CAP; n=53; e=8.7
U['а']=(n*1.02,[S((-4,0),(n*.42,h-4),(n*.62,h-4),(n*1.08,0)),S((n*.16,h*.3),(n*.88,h*.31))])
U['б']=(n*.92,[S((n*.86,h-e+1),(0,h-e),(0,0)),S((0,h*.58),(n*.52,h*.57),(n*.9,h*.4),(n*.86,h*.2),(n*.52,e),(0,e))])
U['е']=(n*.78,[S((n*.8,h-e+1.5),(0,h-e),(0,e),(n*.84,e-1)),S((0,h*.52),(n*.7,h*.53))]); U['ё']=(n*.78,U['е'][1]+dots(n*.78,h))
U['р']=(n*.9,[S((0,0),(0,h)),S((-9,h-5),(n*.94,h*.7),(0,h*.36))]); U['у']=(n*.96,[S((0,h),(n*.52,h*.38)),S((n*.98,h),(n*.56,h*.34),(n*.12,0))]); U['ў']=(n*.96,U['у'][1]+[breve(n,h)])
U['ф']=(n*1.3,[S((n*.65,0),(n*.65,h)),hexa(n*1.3,h*.24,h*.82,.04)]); U['і']=(0,[S((0,0),(0,h))])
h=XH; n=44.5
L['а']=(n*.92,[S((n*.04,h*.82),(n*.46,h-e+1),(n*.92,h*.76),(n*.92,0)),S((n*.92,h*.56),(n*.28,h*.52),(-1,h*.3),(n*.3,e-1),(n*.92,h*.24))])
L['б']=(n,[S((n*1.0,CAP+3),(n*.3,CAP-8),(0,h*.86),(0,h*.28),(n*.46,e),(n,h*.27),(n,h*.56),(n*.56,h*.8),(0,h*.58))])
L['е']=(n*.94,[S((2,h*.46),(n*.94,h*.52),(n*.9,h*.74),(n*.5,h-e),(0,h*.7),(0,h*.28),(n*.45,e),(n*.96,h*.19))]); L['ё']=(n*.94,L['е'][1]+dots(n*.94,h))
L['р']=(n,[S((0,-25),(0,h)),S((0,h*.72),(n*.5,h-e),(n,h*.7),(n,h*.3),(n*.52,e),(0,h*.22))]); L['у']=(n*.94,[S((0,h),(n*.5,h*.14)),S((n*.96,h),(n*.54,h*.12),(n*.12,-25))]); L['ў']=(n*.94,L['у'][1]+[breve(n*.94,h)])
L['ф']=(n*1.4,[S((n*.7,-25),(n*.7,CAP)),hexa(n*1.4,e,h-e,.04)]); L['і']=(0,[S((0,0),(0,h)),S((0,h+12),(0,h+29),w=17)])
P={'’':(0,[S((2,CAP+2),(-3,CAP-24),w=14)]),'‘':(0,[S((-2,CAP+2),(3,CAP-24),w=14)]),'“':(20,[S((-2,CAP+2),(3,CAP-24),w=14),S((18,CAP+2),(23,CAP-24),w=14)]),'”':(20,[S((2,CAP+2),(-3,CAP-24),w=14),S((22,CAP+2),(17,CAP-24),w=14)]),
 '„':(20,[S((2,13),(-4,-14),w=14),S((22,13),(16,-14),w=14)]),'«':(40,[S((18,62),(0,38),(18,14),w=13),S((40,62),(22,38),(40,14),w=13)]),'»':(40,[S((0,62),(18,38),(0,14),w=13),S((22,62),(40,38),(22,14),w=13)]),
 '—':(78,[S((-8,37),(86,39),w=14)]),'–':(44,[S((-6,37),(50,39),w=14)]),'…':(62,[S((x,0),(x,17),w=17) for x in(0,31,62)])}
for c,v in U.items(): G[c.upper()]=v
G.update(L); G.update(P)
def outline(pts,closed,w):
    """абводка ламанай: востры стык з абмежаваньнем, канцы крыху скошаныя, як ад нажа"""
    r=w/2; m=len(pts); nr=lambda a,b:(lambda d:((-(b[1]-a[1])/d*r,(b[0]-a[0])/d*r)))(math.hypot(b[0]-a[0],b[1]-a[1]))
    def join(a,b,c,s):
        n1,n2=nr(a,b),nr(b,c); n1=(n1[0]*s,n1[1]*s); n2=(n2[0]*s,n2[1]*s); x=(n1[0]+n2[0],n1[1]+n2[1]); q=(x[0]**2+x[1]**2)/(2*r*r)
        cr=((b[0]-a[0])*(c[1]-b[1])-(b[1]-a[1])*(c[0]-b[0]))*s
        if q<.62 and cr<0: 
            u1=((b[0]-a[0]),(b[1]-a[1]));l1=math.hypot(*u1);u2=((c[0]-b[0]),(c[1]-b[1]));l2=math.hypot(*u2);t=r*.55
            return [(b[0]+n1[0]+u1[0]/l1*t,b[1]+n1[1]+u1[1]/l1*t),(b[0]+n2[0]-u2[0]/l2*t,b[1]+n2[1]-u2[1]/l2*t)]
        q=max(q,.3); return [(b[0]+x[0]/q,b[1]+x[1]/q)]
    if closed:
        A=[p for i in range(m) for p in join(pts[i-1],pts[i],pts[(i+1)%m],1)]; B=[p for i in range(m) for p in join(pts[i-1],pts[i],pts[(i+1)%m],-1)]
        return [A,B[::-1]]
    def end(p,q,s):
        n_=nr(p,q); d=math.hypot(q[0]-p[0],q[1]-p[1]); u=((q[0]-p[0])/d,(q[1]-p[1])/d); vert=abs(u[1])>.6; k=(1.3 if vert else .9)*(1 if (n_[0] if vert else n_[1])*s>0 else -1); k*=(1 if u[1]<0 else -1) if vert else 1
        return (p[0]+n_[0]*s+u[0]*-k*1,p[1]+n_[1]*s+u[1]*-k*1)
    l=[end(pts[0],pts[1],1)]+[p for i in range(1,m-1) for p in join(pts[i-1],pts[i],pts[i+1],1)]+[end(pts[-1],pts[-2],-1)]
    rr=[end(pts[0],pts[1],-1)]+[p for i in range(1,m-1) for p in join(pts[i-1],pts[i],pts[i+1],-1)]+[end(pts[-1],pts[-2],1)]
    return [l+rr[::-1]]
def area(p): return sum(p[i-1][0]*p[i][1]-p[i][0]*p[i-1][1] for i in range(len(p)))/2
def build():
    k=UPM*51/64/100   # вялікая літара 51 пры кеглі 64, як у гульні
    order=['.notdef','space']; cm={32:'space'}; gl={}; mt={}
    pen=TTGlyphPen(None); gl['.notdef']=pen.glyph(); gl['space']=TTGlyphPen(None).glyph(); mt['.notdef']=(500,0); mt['space']=(int(27*k),0)
    for c,(w,st) in G.items():
        nm=f'uni{ord(c):04X}'; order.append(nm); cm[ord(c)]=nm; pen=TTGlyphPen(None); C=[(i,cnt) for p,cl,sw in st for i,cnt in enumerate(outline(p,cl,sw))]; X=[x for _,q in C for x,y in q]; lo=c.lower(); lb=LB.get(lo,6.6)*(1.12 if c!=lo else 1); rb=RB.get(lo,6.6)*(1.12 if c!=lo else 1)
        if c in 'йЙ': X=[x for _,q in C[:3] for x,y in q]
        xo=lb-min(X); adv=max(X)+xo+rb
        for p,cl,sw in st:
            for i,cnt in enumerate(outline(p,cl,sw)):
                a=area(cnt); want=-1 if i==0 else 1
                if a*want<0: cnt=cnt[::-1]
                q=[(round((x+xo)*k),round(y*k)) for x,y in cnt]; pen.moveTo(q[0]); [pen.lineTo(z) for z in q[1:]]; pen.closePath()
        gl[nm]=pen.glyph(); mt[nm]=(round(adv*k),0)
    fb=FontBuilder(UPM,isTTF=True); fb.setupGlyphOrder(order); fb.setupCharacterMap(cm); fb.setupGlyf(gl)
    fb.setupHorizontalMetrics({g:(mt[g][0],getattr(gl[g],'xMin',0) or 0) for g in order}); fb.setupHorizontalHeader(ascent=1050,descent=-280)
    fb.setupNameTable(dict(familyName='Pata',styleName='Bold',copyright='Copyright 2026 mashninski',licenseDescription='SIL Open Font License 1.1',licenseInfoURL='https://openfontlicense.org')); fb.setupOS2(sTypoAscender=1050,sTypoDescender=-280,usWinAscent=1100,usWinDescent=300,sCapHeight=797,sxHeight=606); fb.setupPost(); fb.save('fonts/Pata-Bold.ttf')
if __name__=='__main__':
    build()
    from PIL import Image,ImageDraw,ImageFont
    o=Image.new('RGB',(1500,900),(70,58,45)); o.paste(Image.open('build/take.png').crop((0,0,1300,170)),(0,0)); d=ImageDraw.Draw(o)
    f=ImageFont.truetype('fonts/Pata-Bold.ttf',66); T=['Спрадвечныя патапоны,','з ласкі Магутнага бубна,','АБВГҐДЕЁЖЗІЙКЛМНОП','РСТУЎФХЦЧШЫЬЭЮЯ ИЩЪ','абвгґдеёжзійклмнопрстуў','фхцчшыьэюя ищъ «Мы» „так“ — ’…','Жэўжыкі, фіга ў сьпіну! Ёсьць бубен? Гэй, бацька']
    for i,t in enumerate(T): d.text((14,185+i*100),t,font=f,fill='white')
    o.save('build/pata.png')
