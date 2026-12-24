"""Надпісы-малюнкі → plugin/data/images/*.png + index.txt. Усе літары намаляваныя тут, графікі гульні ў файлах няма.
Каманды: tex АДРАС | fill x y w h r g b a | clean x y w h r (сьцерці цёмныя літары зь фону) | soft x y w h r (заліць смугой ад краёў) | copy x y w h x2 y2 | png x y файл | quad АДРАС косьць uv(x0 y0 x1 y1) x0 x1"""
import os,sys,glob
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
sys.path.insert(0,os.path.dirname(__file__)); import spiky as Z
O='plugin/data/images/'; os.makedirs(O,exist_ok=True); [os.remove(f) for f in glob.glob(O+'*')]
A='Assets/AddressableMediaData/'; idx=[]; n=0; done={}
WHITE=(255,255,255); BLACK=(0,0,0); RED=(215,0,15); CL=[(224,154,56),(172,212,126),(190,180,220),(226,222,48),RED,(236,176,160),(150,190,225)]
def tex(a): idx.append('tex '+('Px/' if a.startswith('Launcher/') else A)+a)
def fill(x,y,w,h,c=(0,0,0,0)): idx.append(f'fill {x} {y} {w} {h} '+' '.join(map(str,c)))
def soft(x,y,w,h,r): idx.append(f'soft {x} {y} {w} {h} {r}')
def clean(x,y,w,h,r): idx.append(f'clean {x} {y} {w} {h} {r}')
def put(im,x,y):
    global n
    b=im.getbbox()
    if not b: return
    im=im.crop(b); k=(im.size,im.tobytes())
    if k not in done: n+=1; done[k]=f'{n:02}.png'; im.save(O+done[k],optimize=True)
    idx.append(f'png {x+b[0]} {y+b[1]} {done[k]}')
def word(t,x,y,w,h,cap,fl,outs=(),clear=True,m=4,**k):
    """Шып у прастакутнік x,y,w,h; clear — спачатку зрабіць яго празрыстым."""
    if clear: fill(x,y,w,h)
    o=max([q for q,_ in outs] or [0]); im=Image.new('RGBA',(w,h)); Z.draw(im,t,(m+o,0,w-m-o,h),cap,fl,outs,**k); put(im,x,y)
def F(name,s): return ImageFont.truetype(f'fonts/ofl/{name}-Regular.ttf',s)
def text(lines,x,y,w,step,font,c,glow=None,sp=0,bold=0):
    H=step*len(lines)+step; im=Image.new('RGBA',(w,H)); d=ImageDraw.Draw(im)
    for i,l in enumerate(lines):
        L=font.getlength(l)+sp*(len(l)-1); f=font
        if L>w-20: f=font.font_variant(size=int(font.size*(w-20)/L)); L=f.getlength(l)+sp*(len(l)-1)
        cx=(w-L)/2; b=i*step+step*.95
        if sp:
            for ch in l: d.text((cx,b),ch,font=f,fill=c,anchor='ls'); cx+=f.getlength(ch)+sp
        else: d.text((cx,b),l,font=f,fill=c,anchor='ls',stroke_width=bold,stroke_fill=c)
    if glow:
        col,r,k=glow; a=im.getchannel('A').filter(ImageFilter.GaussianBlur(r)).point(lambda v:min(255,int(v*k))); g=Image.new('RGBA',im.size,col+(0,)); g.putalpha(a); g.alpha_composite(im); im=g
    put(im,x,y)
# ---- Галоўнае мэню
S='Launcher/Special/EN/'; T='Launcher/Title/EN/'
tex(S+'sp_allclear_text.tga'); word('УСЕ ЭТАПЫ ПРОЙДЗЕНЫЯ!',0,0,2048,192,112,(255,255,0),slant=0); word('ВІНШУЕМ!!',0,192,2048,192,112,(255,0,144),slant=0)
tex(S+'sp_clear.tga'); word('ПРОЙДЗЕНА!',0,0,3584,736,265,CL,[(72,WHITE),(40,BLACK)])
tex(S+'sp_gameover.tga'); word('КАНЕЦ ГУЛЬНІ',0,0,3584,512,196,RED,[(56,WHITE),(32,BLACK)])
tex(S+'sp_logo_01.tga'); fill(790,312,590,104,BLACK+(255,)); word('АДМЫСЛОВАЯ МІСІЯ',790,312,590,104,46,WHITE,clear=False); fill(440,428,1300,384,BLACK+(255,)); word('БІТВА З БОСАМІ',440,436,1300,220,140,(255,0,0),clear=False); word('ВЫПРАБАВАНЬНЕ',600,640,980,170,92,(255,225,0),clear=False)
tex(S+'sp_menu_back_01.tga'); word('НАЗАД',0,0,492,92,52,WHITE,base=78)
tex(S+'sp_result_new.tga'); word('НОВАЕ',90,0,166,64,42,(255,0,0),align='r',slant=0)
tex(T+'title_menu_firststart_01.tga'); word('ЦІСЬНІ КНОПКУ',0,0,1652,160,84,BLACK,[(14,WHITE)])
for f,t in(('quit','ВЫЙСЬЦІ'),('setting','НАЛАДЫ'),('special','БІТВА З БОСАМІ')): tex(T+f'title_menu_{f}_01.tga'); word(t,0,0,800,132,58,BLACK,[(13,WHITE)],base=98)
tex(T+'title_setting_text_01.tga'); word('НАЛАДЫ',0,0,612,128,72,WHITE,base=106)
# ---- Старонка пра бітву з босамі
MAN=[(('Гэта рэжым, дзе войскі, выгадаваныя ў PATAPON 1 і PATAPON 2, адольваюць босаў аднаго за адным.',),338)]
tex(S+'sp_manual.tga')
from PIL import ImageFont as IF
def R(s,wg=500): f=IF.truetype('refs/fonts/Rubik.ttf',s); f.set_variation_by_axes([wg]); return f
def lines(L,x,y,step,s,c,wg=500):
    im=Image.new('RGBA',(3500,step*(len(L)+1))); d=ImageDraw.Draw(im); f=R(s,wg)
    for i,l in enumerate(L):
        assert f.getlength(l)<3300,(l,f.getlength(l)); d.text((0,i*step+s),l,font=f,fill=c,anchor='ls')
    put(im,x,y)
clean(780,110,2200,140,60); word('ШТО ТАКОЕ «БІТВА З БОСАМІ»?'.replace('«','').replace('»','').replace('?',''),700,96,2360,170,76,RED,[(13,BLACK)],gap=.2,clear=False)
fill(180,305,3480,108,BLACK+(255,)); lines(['Гэта рэжым, дзе войскі з PATAPON 1 і PATAPON 2 б’юцца з босамі аднаго за адным.'],220,325,80,66,WHITE)
fill(190,440,3460,1110,(228,232,228,255))
B=['– Гуляць можна толькі з захаваньнем, зробленым пасьля праходжаньня асноўнай гульні.','– Колькі босаў выйдзе і якія яны моцныя, залежыць ад этапу.','   Босы зьяўляюцца наўздагад — выпрабаваньне, вартае бажаства!','– Здароўе й страты войска пераходзяць зь бітвы ў бітву да канца этапу.','   Патапон, чыё здароўе ўпала да 0, гіне і шапкі не пакідае.','– Пасьля кожнай бітвы патапоны крыху ачуньваюць,','   у запасе — болей, чым у баі. Адзін Хатапон ачуньвае цалкам.','– Калі этап пройдзены, войска вяртаецца да таго стану, зь якім пачынала:','   усе жывыя і зноў поўныя сілаў.','   Захавацца можна толькі пасьля этапу','   (па адным захаваньні на PATAPON 1 і PATAPON 2).','– Прайграеш — пачнеш з апошняга захаваньня. Прайдзі ўсе этапы!']
lines(B,220,455,89,62,(30,34,30))
fill(180,1585,3480,190,(238,242,238,255)); lines(['Страты патапонаў і рэчаў у гэтым рэжыме на асноўную гульню не ўплываюць,','дык гуляй на поўную і нічога ня бойся!!'],220,1590,84,64,(20,20,20))
# ---- Тытульныя экраны
for g in('P1','P2'):
    tex(g+'/Localize/EN/titledata/title_labo02_0.tga'); fill(192,2176,1024,576)
    for i,t in enumerate(('НОВАЯ ГУЛЬНЯ','ПРАЦЯГНУЦЬ','НАЗАД')): word(t,192,2216+168*i,1016,160,92,WHITE,clear=False)
    if g=='P2': fill(0,256,1472,192); word('ЗАГРУЗКА ЗЬВЕСТАК',8,276,1352,130,80,WHITE,clear=False,align='l')
# ---- Дамова (P1)
INK=(92,46,22,255); DARK=(52,30,14,255)
tex('P1/Localize/EN/titledata/title_labo02_1.tga')
clean(300,258,3280,166,30); text(['ТЫМ, ХТО ШУКАЕ КРАЙ СЬВЕТУ'],560,258,2680,150,F('RuslanDisplay',150),DARK)
clean(860,480,2100,1230,26)
POEM=['Сьвяты хто бубен адшукаў,','той бацькам патапонаў стаў.','Ці маеш слых, ці, можа, не —','круці сьцягном, і страх міне!','Твая руплівасьць дасьць свой плён,','і ў маршы скажа патапон:','','«Магутны патапонаў бог,','як дзякаваць, што ты памог!','Ізноў нам сьвеціць слава зор:','ты падпісаў наш дагавор!»']
for i,l in enumerate(POEM):
    if l: text([l],800,470+int(110*i)-(20 if i>6 else 0),2220,110,F('Kurale',98),INK)
def sign(x,y,w,c,glow,r=26):
    text(['ПАДПІСАЦЬ'],x,y,w,150,F('RuslanDisplay',138),c,glow)
clean(1590,1722,720,218,34); sign(1540,1740,820,(40,24,12,255),((196,166,96),7,2))
idx.append('copy 1600 1756 700 172 752 3125'); sign(692,3109,820,(120,0,0,255),((255,205,120),9,2.2))
fill(160,3590,860,470); sign(131,3713,820,(255,240,190,255),((255,120,20),16,2.6))
# ---- Клятва (P2)
tex('P2/Localize/EN/titledata/title_labo02_1.tga')
OATH=[(['Клянуся шанаваць і трымаць слова:','быць Вялікім Правадыром патапонаў','і давесьці іх да Краю Сьвету.'],596,156),(['Я не адступлюся ад мэты нават перад','сьмерцю ці вялікай небясьпекай.','Нават у хвіліны слабасьці я буду','трымаць рытм і чуць пульс зямлі.'],1158,157),(['Адгэтуль абяцаю трымаць сваю клятву,','узяць гэты бубен адвагі','і быць Магутным Правадыром,','якім мне наканавана быць...'],2196,160)]
for dx,c,gl in((0,(14,8,6,255),((30,16,10),9,1.1)),(1890,(255,226,176,255),((225,20,20),17,2.6))):
    soft(505+dx,276,880,162,70 if dx else 12); text(['Клятва патапона'],470+dx,290,960,120,F('RuslanDisplay',104),c,gl)
    for L,y,st in OATH: soft(24+dx,y-26,1826,st*len(L)+44,24 if dx else 5); text(L,24+dx,y,1826,st,F('Kurale',102),c,gl,bold=3)
    soft(630+dx,3126,620,138,150 if dx else 60); text(['Гэта мая клятва.'],600+dx,3128,680,110,F('RuslanDisplay',88),c,gl if dx else None)
soft(496,3742,622,138,255); text(['Гэта мая клятва.'],462,3742,680,110,F('RuslanDisplay',88),(110,12,16,255),((255,255,225),10,3))
# ---- Мапа, штаб, падказкі
for g in('P1','P2'):
    tex(g+'/Localize/EN/headquarters/uconfig.tga'); fill(36,640,1262,176,BLACK+(255,)); word('ШТАБ',48,640,1240,176,118,WHITE,clear=False,gap=.42)
    for s in('','_STEAM'): tex(g+f'/Localize/EN/tips/tisp_push{s}.tga'); fill(0,0,1160,192); word('ЦІСЬНІ КНОПКУ',8,8,1136,176,100,WHITE,clear=False)
    tex(g+'/Localize/EN/worldmapdata/worldmap_window0.tga'); clean(176,72,1740,252,34); word('МАПА СЬВЕТУ',176,72,1740,252,138,(112,80,48),[(9,(74,48,26))],clear=False)
tex('P2/Localize/EN/evolutionmapdata/evol000.tga'); fill(240,112,1450,184,BLACK+(255,)); word('МАПА ЭВАЛЮЦЫІ',240,112,1450,184,112,WHITE,clear=False)
# ---- Бой, P2
P2='P2/Localize/EN/gamedata/'; tex(P2+'labomenu.tga')
def grad(sz,stops):
    im=Image.new('RGBA',sz); d=ImageDraw.Draw(im); h=sz[1]
    for y in range(h):
        t=y/h
        for (a,c),(b,e) in zip(stops,stops[1:]):
            if a<=t<=b: q=(t-a)/(b-a); d.line((0,y,sz[0],y),fill=tuple(int(c[i]+(e[i]-c[i])*q) for i in range(3))+(255,)); break
    return im
OR=[(0,(255,120,10)),(1,(255,215,60))]; YE=[(0,(255,230,0)),(.45,(255,255,235)),(1,(255,230,0))]
def fev(x,y,w,h,fl,outs): word('ШАЛ!!',x,y,w,h,190,grad((w,h),fl) if isinstance(fl,list) else fl,outs,gap=.16)
fev(64,724,1016,380,WHITE,[(78,WHITE)]); fev(64,1108,960,360,OR,[(44,(196,0,0))]); fev(64,1476,960,360,YE,[(44,(255,196,0))])
word('КОМБА!',16,1892,576,140,82,CL,[(17,BLACK)])
# Стужка «місія…» разьбітая на два радкі атляса: рэжам напалам
def strip(words,cols,cap,W_,H_): im=Image.new('RGBA',(W_,H_)); Z.draw(im,words,(40,0,W_-40,H_),cap,cols,[(30,BLACK)],gap=.14); return im
tex(P2+'show_info0.tga'); fill(0,0,2048,1812); s=strip('МІСІЯ ВЫКАНАНАЯ',CL,215,4064,424); put(s.crop((0,0,2032,424)),8,8); put(s.crop((2032,0,4064,424)),8,440)
# «МІСІЯ ПРАВАЛЕНАЯ»: левы кавалак 0..1808 — ніжні радок, правы 1808..3840 — верхні
s=strip('МІСІЯ ПРАВАЛЕНАЯ',RED,215,3840,416); put(s.crop((0,0,1808,416)),8,1392); put(s.crop((1808,0,3840,416)),8,880)
# ---- Бой, P1: літары паасобку
G1='P1/Gx/loadinggroup/'; cells={}
for a in('gamedata.bnd/loadinggroupcmn.bnd/modellist.bnd/game.mdll','systemdata.bnd/loadinggroupcmn.bnd/texturelist.bnd/system.texls'):
    tex(f'{G1}{a}/show_info0.tga'); fill(0,0,1470,830)
    for i,ch in enumerate('МІСЯВЫКАН'):
        x,y=4+(i%5)*292,8+(i//5)*412; cells[ch]=(x,y,x+288,y+392); word(ch,x,y,288,392,250,WHITE,[(30,BLACK)],clear=False,base=y*0+330,align='l',m=8)
    fill(8,890,980,392); word('МІСІІ',12,900,948,376,200,RED,[(30,BLACK)],clear=False); fill(8,1384,1230,430); word('ПРАВАЛ',12,1390,1214,416,215,RED,[(30,BLACK)],clear=False)
for a in('systemdata.bnd/loadinggroupcmn.bnd/texturelist.bnd/system.texls','systemdata.bnd/sound.dat'):
    tex(f'{G1}{a}/labomenu.tga')
    for x0,f1,f2 in((8,OR,(196,0,0)),(1032,YE,(255,200,0))):
        fill(x0,712,950,216); fill(x0,1160,950,216)
        for ch,k in(('Ш',0),('А',1),('Л',2),('!!',4)):
            x=x0+int(192*k); word(ch,x,712,176,216,138,grad((176,216),f1),clear=False,base=178); word(ch,x,1160,176,216,138,f2,[(17,f2)],clear=False,base=178)
    fill(8,1800,1112,240)
    for ch,(u0,u1) in(('Ш',(8,200)),('А',(216,440)),('Л',(456,648)),('!!',(904,1120))): word(ch,u0,1800,u1-u0,240,138,WHITE,[(34,WHITE)],clear=False,base=189,m=0)
    fill(500,988,600,149,BLACK+(255,)); fill(440,1138,645,26); word('КОМБА!',520,1024,560,112,70,CL,clear=False); fill(440,1588,645,20)
# ---- Сеткі P1: якая костка якую літару паказвае
for c,(a0,a1,b0,b1) in {'r':(0,0,0,0)}.items(): pass
FV='P1/Gx/loadinggroup/systemdata.bnd/sound.dat/fever.gxx'
def cell(x0,y0,x1,y1): return ' '.join(f'{v/2048:.5f}' for v in(x0,y0,x1,y1))
blank=cell(1500,1700,1504,1704)
import re
def fq(names,x0,y):
    f,e1,v,e2,r,b=names; K=lambda k:cell(x0+192*k,y,x0+192*k+176,y+216)
    for bn,c in((e1,K(0)),(v,K(1)),(e2,K(2)),(r,K(4)),(f,K(3)),(b,K(3))): idx.append(f'quad {A}{FV} {bn} {c} - -')
fq('f_r01 e_r02 v_r03 e_r04 r_r05 b_r06'.split(),8,1160); fq('f_r02 e_r05 v_r04 e_r06 r_r06 b_r07'.split(),1032,1160)
fq('f_y01 e_y02 v_y03 e_y04 r_y05 b_y06'.split(),8,712); fq('f_y02 e_y05 v_y04 e_y06 r_y06 b_y07'.split(),1032,712)
for bn,(u0,u1) in(('e_w02',(8,200)),('v_w03',(216,440)),('e_w04',(456,648)),('r_w05',(904,1120)),('f_w01',(664,888)),('b_w06',(664,888))): idx.append(f'quad {A}{FV} {bn} {cell(u0,1800,u1,2040)} - -')
MC='P1/Gx/loadinggroup/gamedata.bnd/loadinggroupcmn.bnd/modellist.bnd/game.mdll/mcomp_anime0.gxx'
fin={'01_m':72,'02_i':101.7,'03_s':109,'04_s':123.7,'05_i':151.7,'06_o':164.7,'07_n':189.7,'08_c':222.7,'09_o':250.7,'10_m':276.7,'11_p':297.7,'12_l':318.7,'13_e':329.7,'14_t':355.7,'15_e':373.7}
bones=list(fin); msg='МІСІЯ ВЫКАНАНАЯ'; L,tw=Z.layout(msg,.055); cap=250/8; tot=tw*cap; x=241-tot/2; j=0
for ch,gx in L:
    if ch==' ': continue
    b=bones[j]; j+=1; X=x+gx*cap-38/8-fin[b]; idx.append(f'quad {A}{MC} {b} {cell(*cells[ch])} {X:.2f} {X+36:.2f}')
idx.append(f'quad {A}{MC} {bones[j]} {cell(1400,700,1404,704)} - -')
open(O+'index.txt','w',encoding='utf-8',newline='\n').write('\n'.join(idx)+'\n'); print(n,'малюнкаў',sum(os.path.getsize(f) for f in glob.glob(O+'*'))//1024,'КБ')
