"""TTF → SDF-атлас для TextMeshPro. python fonts/make_atlas.py → plugin/data/fonts/*.sdf
Фармат: 'SDF1', w,h,pt,pad,n (int32), asc,desc,cap,mean,line (float32), n × (u32 код, 4×i32 прастакутнік знізу-зьлева, 5×f32 памеры), gzip(alpha8, радкі зьнізу ўверх)"""
import struct,gzip,os,sys
import numpy as np
from scipy.ndimage import distance_transform_edt as edt
from PIL import Image,ImageDraw,ImageFont
PT,S=64,8
BASE='АБВГҐДЕЁЖЗІЙКЛМНОПРСТУЎФХЦЧШЫЬЭЮЯИЩЪЇЄабвгґдеёжзійклмнопрстуўфхцчшыьэюяищъїє’‘“”„«»—–…'
def make(ttf,out,pad,axes=None,cond=1.0):
    f=ImageFont.truetype(ttf,PT*S); 
    if axes: f.set_variation_by_axes(axes)
    asc,desc=f.getmetrics(); items=[]
    miss=f.getmask('\uffff'); 
    for c in BASE:
        l,t,r,b=f.getbbox(c,anchor='ls')
        if r<=l: print('няма',c); continue
        l0,t0,r0,b0=[int(np.floor(v/S)) for v in(l,t)]+[int(np.ceil(v/S)) for v in(r,b)]
        w,h=r0-l0,b0-t0; W,H=(w+2*pad),(h+2*pad); im=Image.new('L',(W*S,H*S)); ImageDraw.Draw(im).text(((pad-l0)*S,(pad-t0)*S),c,font=f,fill=255,anchor='ls')
        m=np.asarray(im)>127; d=(edt(m)-edt(~m))/S; d=d.reshape(H,S,W,S).mean((1,3)); a=np.clip(d/(pad+1)*127.5+127.5,0,255).round().astype(np.uint8)
        items.append((ord(c),a,w,h,l0,-t0,f.getlength(c)/S))
    items.sort(key=lambda i:-i[1].shape[0]); A=512
    while True:
        pos=[];x=y=rh=0;ok=True
        for it in items:
            H,W=it[1].shape
            if x+W>A: x=0;y+=rh;rh=0
            if y+H>A: ok=False;break
            pos.append((x,y));x+=W;rh=max(rh,H)
        if ok: break
        A*=2
    at=np.zeros((A,A),np.uint8); rec=b''
    for (u,a,w,h,bx,by,adv),(x,y) in zip(items,pos):
        at[y:y+a.shape[0],x:x+a.shape[1]]=a[::-1]; rec+=struct.pack('<I4i5f',u,x+pad,y+pad,w,h,w,h,bx,by,adv)
    cap=-f.getbbox('Н',anchor='ls')[1]/S; mean=-f.getbbox('н',anchor='ls')[1]/S
    os.makedirs(os.path.dirname(out),exist_ok=True)
    open(out,'wb').write(b'SDF1'+struct.pack('<5i',A,A,PT,pad,len(items))+struct.pack('<5f',asc/S,-desc/S,cap,mean,(asc+desc)/S)+rec+gzip.compress(at.tobytes(),9,mtime=0)); print(out,A,len(items),'cap',cap,os.path.getsize(out))
if __name__=='__main__':
    from concurrent.futures import ThreadPoolExecutor
    D='plugin/data/fonts/'; J=[('fonts/Pata-Bold.ttf',D+'pata12.sdf',12),('fonts/Pata-Bold.ttf',D+'pata4.sdf',4),('refs/fonts/Rubik.ttf',D+'sans4.sdf',4,[500]),('refs/fonts/Rubik.ttf',D+'sans14.sdf',14,[500]),('refs/fonts/Rubik.ttf',D+'sans32.sdf',32,[500])]
    with ThreadPoolExecutor(5) as e: list(e.map(lambda j:make(*j),J))
