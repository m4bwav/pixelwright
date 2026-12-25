"""Rotation of pixel art against a true answer: figures made of shapes are drawn at 0 degrees and drawn again already turned.

    python ai-docs/notes/2026-12-25-rotate-bench.py

Seven ways, 120 figures, 15, 30 and 45 degrees: % of pixels like the drawing that was turned before it was drawn, lone pixels more
than in that drawing, and % of the figure that comes back when it is turned back. `slope` is an own enlargement that
cuts corners along the 1:1, 2:1 or 1:2 slope of the steps beside them; `vote` takes the commonest of 25 samples a pixel."""
import importlib.util
from pathlib import Path
import numpy as np

spec = importlib.util.spec_from_file_location("pxw", Path(__file__).resolve().parents[2] / "skills/pixelwright/scripts/pxw.py")
px = importlib.util.module_from_spec(spec)
spec.loader.exec_module(px)
KEY=px._key
def slope_up(a,n=8,square=True):
    """n times larger; a corner is cut along the slope that the steps beside it show"""
    h,w=a.shape[:2]; k=np.pad(KEY(a),2,mode='edge'); P=np.pad(a,((2,2),(2,2),(0,0)),mode='edge')
    g=lambda dy,dx:k[2+dy:2+dy+h,2+dx:2+dx+w]
    c=lambda dy,dx:P[2+dy:2+dy+h,2+dx:2+dx+w]
    o=np.repeat(np.repeat(a,n,0),n,1).copy(); t=(np.arange(n)+.5)/n
    for sy in (-1,1):
        for sx in (-1,1):
            E,F,H,B,D=g(0,0),g(0,sx),g(sy,0),g(-sy,0),g(0,-sx)
            C,G,I=g(-sy,sx),g(sy,-sx),g(sy,sx)
            hit=(F==H)&(E!=F)&(H!=D)&(B!=F)
            # when E and I are joined over the corner, the thinner side wins (a line stays whole)
            hor=(G==H)&(D==E); ver=(C==F)&(B==E)
            both=hor&ver
            v,u=np.meshgrid(t if sy>0 else t[::-1],t if sx>0 else t[::-1],indexing='ij')
            m45=u+v>1.5; mh=.5*u+v>1; mv=u+.5*v>1
            M=np.zeros((h,w,n,n),bool)
            M[hit&~hor&~ver]=m45; M[hit&hor&~ver]=mh; M[hit&ver&~hor]=mv
            M[hit&both]=False if square else m45
            M=M.transpose(0,2,1,3).reshape(h*n,w*n)
            o[M]=np.repeat(np.repeat(c(0,sx),n,0),n,1)[M]
    return o
def turn(src,up,shape,deg,vote=0):
    h,w=shape; th=np.deg2rad(deg); py,px_=(h-1)/2,(w-1)/2
    oy,ox=np.mgrid[0:h,0:w].astype(float); H,W=src.shape[:2]
    def at(ey,ex):
        dy,dx=oy+ey-py,ox+ex-px_; sy=np.cos(th)*dy-np.sin(th)*dx+py; sx=np.sin(th)*dy+np.cos(th)*dx+px_
        iy,ix=np.floor((sy+.5)*up).astype(int),np.floor((sx+.5)*up).astype(int); ok=(iy>=0)&(iy<H)&(ix>=0)&(ix<W)
        o=np.zeros((h,w,4),np.uint8); o[ok]=src[iy[ok],ix[ok]]; return o
    if not vote: return at(0,0)
    e=(np.arange(vote)+.5)/vote-.5; s=np.stack([at(y,x) for y in e for x in e]); k=np.stack([KEY(q) for q in s])
    cnt=(k[:,None]==k[None]).sum(1); best=cnt.argmax(0); return np.take_along_axis(s,best[None,...,None],0)[0]
s3=lambda a:px.scale2x(px.scale2x(px.scale2x(a)))
W={'nearest':lambda a,d:px.rotate_sprite(a,d,method='nearest'),'rotsprite':lambda a,d:px.rotate_sprite(a,d),
 'rotsprite vote':lambda a,d:turn(s3(a),8,a.shape[:2],d,5),'slope':lambda a,d:turn(slope_up(a),8,a.shape[:2],d),
 'slope round':lambda a,d:turn(slope_up(a,square=False),8,a.shape[:2],d),'slope vote':lambda a,d:turn(slope_up(a),8,a.shape[:2],d,5),'nearest vote':lambda a,d:turn(a,1,a.shape[:2],d,5)}
def figure(r,n=48):
    """shapes as functions of place, later ones over earlier"""
    parts=[]; 
    for _ in range(int(r.integers(3,7))):
        kind=int(r.integers(4)); c=r.uniform(-10,10,2); s=r.uniform(3,9,2); a=r.uniform(0,np.pi) if r.random()<.5 else 0; col=r.integers(30,250,3)
        parts.append((kind,c,s,a,col))
    for _ in range(int(r.integers(1,4))): # thin lines
        parts.append((9,r.uniform(-10,10,2),(r.uniform(6,14),.5),r.choice([0,np.pi/4,np.pi/2,r.uniform(0,np.pi)]),r.integers(0,60,3)))
    def draw(deg):
        th=np.deg2rad(deg); y,x=np.mgrid[0:n,0:n]-(n-1)/2.; y0=np.cos(th)*y-np.sin(th)*x; x0=np.sin(th)*y+np.cos(th)*x
        o=np.zeros((n,n,4),np.uint8)
        for kind,c,s,a,col in parts:
            u=(x0-c[1])*np.cos(a)+(y0-c[0])*np.sin(a); v=-(x0-c[1])*np.sin(a)+(y0-c[0])*np.cos(a)
            if kind==0: m=(u/s[0])**2+(v/s[1])**2<1
            elif kind==2: m=(np.abs(u)/s[0]+np.abs(v)/s[1])<1
            elif kind==9: m=(np.abs(u)<s[0])&(v>=-.5)&(v<.5)
            else: m=(np.abs(u)<s[0])&(np.abs(v)<s[1])
            o[m]=[*col,255]
        return o
    return draw
def orphans(a):
    k=np.pad(KEY(a),1,constant_values=-1); h,w=a.shape[:2]; c=k[1:-1,1:-1]
    same=sum((k[1+dy:1+dy+h,1+dx:1+dx+w]==c) for dy in(-1,0,1) for dx in(-1,0,1) if dy or dx); return int(((same==0)&(a[...,3]>0)).sum())
if __name__=='__main__':
    for deg in (15,30,45):
        R={k:[] for k in W}
        for s in range(120):
            f=figure(np.random.default_rng(s)); a,t=f(0),f(deg)
            for k,g in W.items():
                o=g(a,deg); u=(o[...,3]>0)|(t[...,3]>0); back=g(o,-deg); ub=(a[...,3]>0)|(back[...,3]>0)
                R[k].append((100*(KEY(o)==KEY(t))[u].mean(),orphans(o)-orphans(t),100*(KEY(back)==KEY(a))[ub].mean()))
        print(deg); [print('  ',k.ljust(15),'right %.1f lone %+.2f back %.1f'%tuple(np.mean(v,0))) for k,v in R.items()]
