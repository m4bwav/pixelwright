"""Taking the colours and mood of a reference picture over to sprites: six ways, measured and drawn.

    python ai-docs/notes/2026-12-25-mood-bench.py <folder of cut-out sprites> <picture to write>

Six drawn scenes are the references. For each sprite with 4 to 64 colours, every second of up to 80: % of colour pairs with
a visible light step that keep their order, % of visibly different pairs that become one, and % of the distance between the
colours of sprite and reference that is left. The picture shows for each reference: the sprite, `swap --ramp`, the multiply
and the curve ("mood"). Nothing here is part of pxw.py; the idea was dropped (2026-12-25-mood-measured.md)."""
import importlib.util,sys,numpy as np
from pathlib import Path
from PIL import Image
def load(p,n):
    s=importlib.util.spec_from_file_location(n,p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
px = load(Path(__file__).resolve().parents[2] / 'skills/pixelwright/scripts/pxw.py', 'pxw')
def scene(stops,blobs,seed,n=96):
    r=np.random.default_rng(seed); c=np.array(stops,float); t=np.linspace(0,len(c)-1.001,n); i=t.astype(int); f=(t-i)[:,None]
    a=np.repeat((c[i]*(1-f)+c[i+1]*f)[:,None],n,1)
    y,x=np.mgrid[0:n,0:n]
    for k in range(18):
        cy,cx,s=r.integers(n//3,n),r.integers(0,n),r.integers(4,14); b=np.array(blobs[k%len(blobs)],float)
        m=np.hypot(y-cy,(x-cx)*.7)<s; a[m]=b; a[m&(np.hypot(y-cy+s*.3,(x-cx+s*.3)*.7)<s*.6)]=np.clip(b*1.25+8,0,255)
    return np.dstack([a.round().astype(np.uint8),np.full((n,n),255,np.uint8)])
REFS={'dusk':scene([(60,30,90),(180,70,100),(250,150,80)],[(70,30,60),(110,45,70),(40,20,50)],1),
'night':scene([(10,14,40),(24,36,84),(40,66,120)],[(16,24,50),(30,50,80),(230,220,150),(20,30,66)],2),
'forest':scene([(150,190,150),(70,120,70),(30,60,40)],[(40,84,44),(90,130,50),(70,50,34)],3),
'desert':scene([(150,200,220),(240,210,150),(214,160,96)],[(196,130,76),(150,90,60),(230,190,120)],4),
'ice':scene([(200,230,250),(150,200,230),(90,140,190)],[(230,244,252),(110,160,210),(70,100,150)],5),
'poison':scene([(30,20,40),(60,40,70),(90,140,40)],[(130,200,50),(70,30,90),(40,60,30)],6)}
def cols(a):
    k=a[a[...,3]>0][:,:3]; c,w=np.unique(k,axis=0,return_counts=True); return c,w
def apply(a,c,new):
    o=a.copy(); op=a[...,3]>0
    lut={tuple(k):v for k,v in zip(c.tolist(),new)}
    o[op,:3]=[lut[tuple(v)] for v in a[op][:,:3].tolist()]; return o
def stats(lab,w): m=(lab*w[:,None]).sum(0)/w.sum(); return m,np.sqrt(((lab-m)**2*w[:,None]).sum(0)/w.sum())
def gamut(lab):
    lab=lab.copy(); lab[:,0]=np.clip(lab[:,0],0.02,0.99)
    for i in range(len(lab)):
        lo,hi=0.,1.
        ok=lambda s: (lambda q: q.min()>=-.5 and q.max()<=255.5)(px.oklab_to_rgb((lab[i]*[1,s,s])[None]))
        if not ok(1.):
            for _ in range(8):
                m=(lo+hi)/2
                if ok(m): lo=m
                else: hi=m
            lab[i,1:]*=lo
    return np.clip(np.round(px.oklab_to_rgb(lab)),0,255).astype(np.uint8)
def shift(a,ref,strength=1.,tint=1.):
    c,w=cols(a); rc,rw=cols(ref); L=px.oklab(c); R=px.oklab(rc)
    ms,ss=stats(L,np.sqrt(w)); mr,sr=stats(R,rw.astype(float))
    k=np.clip(sr/np.maximum(ss,1e-3),.6,1.3); k[1:]=np.clip(np.hypot(*sr[1:])/max(np.hypot(*ss[1:]),1e-3),.5,1.)
    T=mr+(L-ms)*k
    return gamut(L+(T-L)*strength)
def nearest(a,ref):
    c,w=cols(a); p=px.reduce_colours(ref[ref[...,3]>0][:,:3],16,'cluster',None) ; d=np.linalg.norm(px.oklab(c)[:,None]-px.oklab(p)[None],axis=-1); return p[d.argmin(1)]
def ramp(a,ref):
    c,w=cols(a); p=px.reduce_colours(ref[ref[...,3]>0][:,:3],16,'cluster',None); p=p[np.argsort(px.oklab(p)[:,0])]
    g=px.gradient_map(np.dstack([c[None],np.full((1,len(c)),255,np.uint8)]),p); return g[0,:,:3]
def measure(c,w,n,ref):
    A,B=px.oklab(c),px.oklab(n); i,j=np.triu_indices(len(c),1); d=A[i,0]-A[j,0]; v=np.abs(d)>.03
    order=((B[i,0]-B[j,0])*np.sign(d)>.005)[v].mean() if v.any() else 1
    vis=np.linalg.norm(A[i]-A[j],axis=-1)>.03; merged=(np.linalg.norm(B[i]-B[j],axis=-1)<.01)[vis].mean() if vis.any() else 0
    rc,rw=cols(ref); R=px.oklab(rc)
    def far(X):  # sliced distance of the distributions
        q=np.linspace(.05,.95,19); t=0
        for v in np.eye(3).tolist()+[[0,.7,.7],[0,.7,-.7]]:
            s=lambda Y,W:(lambda o:np.interp(q,np.cumsum(W[o])/W.sum(),(Y@v)[o]))(np.argsort(Y@v)); t+=np.abs(s(X,w.astype(float))-s(R,rw.astype(float))).mean()
        return t*20
    return order*100,merged*100,far(B)/max(far(A),1e-6)*100
def mood(a,ref,own=.5,strength=1.):
    c,w=cols(a); rc,rw=cols(ref); L=px.oklab(c); R=px.oklab(rc); w=np.sqrt(w)
    ms,ss=stats(L,w); mr,sr=stats(R,rw.astype(float)); top=max(L[:,0].max(),.05); x=L[:,0]/top
    # lightness: a gain, or a curve when the gain would leave the range; black stays black either way
    goal=ms[0]+(mr[0]-ms[0])*strength; end=min(.97,top*goal/ms[0]); lo,hi=.2,5.
    for _ in range(30):
        g=(lo*hi)**.5
        if (end*x**g*w).sum()/w.sum()>goal: lo=g
        else: hi=g
    l=end*x**g
    kc=1+(np.clip(np.hypot(*sr[1:])/max(np.hypot(*ss[1:]),1e-3),.55,1.)-1)*strength
    ab=(L[:,1:]-own*strength*ms[1:]*np.minimum(x*top/ms[0],1)[:,None])*kc+mr[1:]*strength*np.minimum(l/goal,1.2)[:,None]
    return gamut(np.column_stack([l,ab]))
def mult(a,ref):
    c,w=cols(a); m=ref[...,:3].reshape(-1,3).mean(0); m=m/m.max(); return np.round(c*m).astype(np.uint8)
def blend(a,ref):
    c,w=cols(a); m=ref[...,:3].reshape(-1,3).mean(0); return np.round(c*.5+m*.5).astype(np.uint8)
if __name__=='__main__':
    held=[px.load_u8(f) for f in sorted(Path(sys.argv[1]).glob('*.png'))[:80][::2]]
    for name,sp in (('sprites',held),):
        W={'nearest':nearest,'ramp':ramp,'multiply':mult,'blend 50%':blend,'shift':shift,'mood':mood,'mood own 1':lambda a,r:mood(a,r,1.),'mood own 0':lambda a,r:mood(a,r,0.)}
        R={k:[] for k in W}
        for a in sp:
            c,w=cols(a)
            if len(c)>64 or len(c)<4: continue
            for r in REFS.values():
                for k,f in W.items(): R[k].append(measure(c,w,f(a,r),r))
        print(name,len(R['mood']))
        for k,v in R.items(): print('  ',k.ljust(10),'order %.1f merged %.1f distance left %.1f'%tuple(np.mean(v,0)))
    pick=[a for a in held if 6<=len(cols(a)[0])<=64 and max(a.shape[:2])<=64][:4]; rows=[]
    for n,r in REFS.items():
        cells=[Image.fromarray(r[...,:3]).resize((132,132))]
        for a in pick[:3]:
            c,_=cols(a)
            for o in [a]+[apply(a,c,f(a,r)) for f in (ramp,mult,mood)]:
                s=Image.new('RGBA',(66,66),tuple(int(v) for v in r[60:].reshape(-1,4)[:,:3].mean(0))+(255,)); s.alpha_composite(Image.fromarray(o),((66-o.shape[1])//2,(66-o.shape[0])//2)); cells.append(s.convert('RGB').resize((132,132),0))
        im=Image.new('RGB',(136*len(cells),136),'white')
        for i,q in enumerate(cells): im.paste(q,(i*136,0))
        rows.append(im)
    o=Image.new('RGB',(rows[0].width,136*len(rows)),'white')
    for i,q in enumerate(rows): o.paste(q,(0,i*136))
    o.save(sys.argv[2])
