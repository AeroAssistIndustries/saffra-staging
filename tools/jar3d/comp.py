from PIL import Image,ImageFilter,ImageDraw
import random,numpy as np
def bg(w,h,seed=3):
    y,x=np.mgrid[0:h,0:w].astype('float32');x/=w;y/=h
    base=np.zeros((h,w,3),'float32');base[:]=(0x2a,0x08,0x19)
    def glow(cx,cy,r,col,k):
        d=np.exp(-(((x-cx)*w/h)**2+(y-cy)**2)/(r*r));
        for i in range(3):base[...,i]+=d*col[i]*k
    glow(.5,.62,.55,(0x7a,0x1c,0x48),.75);glow(.22,.35,.32,(0xD5,0xB5,0xD8),.22);glow(.80,.38,.32,(0xA7,0xC9,0xCC),.20);glow(.5,.95,.30,(0xF0,0xA9,0x1E),.05)
    im=Image.fromarray(np.clip(base,0,255).astype('uint8'));d=ImageDraw.Draw(im,'RGBA');random.seed(seed)
    for _ in range(170):
        sx,sy=random.random()*w,random.random()*h*.62;r=random.choice([1,1,1.4,2]);d.ellipse((sx-r,sy-r,sx+r,sy+r),fill=(255,240,250,random.randint(40,150)))
    return im.convert('RGBA')
def place(name,out,w,h,scale=1.0,dy=0,floor=True):
    j=Image.open(f'r/{name}.png');b=bg(w,h)
    jw=int(w*scale);jh=int(j.height*jw/j.width);j=j.resize((jw,jh),Image.LANCZOS)
    ox=(w-jw)//2;oy=(h-jh)//2+dy
    if floor: # reflection
        rf=j.transpose(Image.FLIP_TOP_BOTTOM);a=rf.split()[3];import numpy as np
        g=np.linspace(.20,0,rf.height)[:,None]*np.ones((1,rf.width));a=Image.fromarray((np.asarray(a)*np.clip(g*3-.0,0,.22)).astype('uint8'))
        rf.putalpha(a);b.alpha_composite(rf.filter(ImageFilter.GaussianBlur(5)),(ox,oy+int(jh*.80)))
    b.alpha_composite(j,(ox,oy));b.convert('RGB').save(out,quality=88,optimize=False)
place('duo-wide','/home/claude/saffra/img/set.jpg',2400,1800,1.0,0,False)
place('duo-open','/home/claude/saffra/img/duo-dark.jpg',2400,1800,1.0,0,False)
for n,o in [('bottle-her','bottle-her.webp'),('bottle-him','bottle-him.webp'),('duo','duo.webp'),('open-her','open-her.webp'),('open-him','open-him.webp'),('top','lid-top.webp')]:
    Image.open(f'r/{n}.png').save('/home/claude/saffra/img/'+o,quality=90,method=5)
