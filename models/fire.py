# The moving pictures of the fire: a small 3D gas simulation (hot gas rises, swirls and cools into soot), photographed from the side.
# "loop" is a fire that burns on the ground, "burst" one ball of fire that opens, rolls up and turns into smoke.
# Run: blender --background --python models/fire.py            both, about ten minutes, writes fire.js
#      blender --background --python models/fire.py -- loop    one step: loop, burst (simulations, kept in $OUT) or pack (the picture sheet)
import sys,os,time,base64,numpy as np
OUT=os.environ.get('OUT','/tmp/fire');ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.makedirs(OUT,exist_ok=True)
F=np.float32
class Gas:
    def __init__(s,nx,ny,nz,seed=3):
        s.n=(nx,ny,nz);s.r=np.random.default_rng(seed);z=lambda:np.zeros(s.n,F);s.u,s.v,s.w,s.T,s.D=z(),z(),z(),z(),z()
        s.I,s.J,s.K=np.meshgrid(np.arange(nx,dtype=F),np.arange(ny,dtype=F),np.arange(nz,dtype=F),indexing='ij')
        kx,ky,kz=np.meshgrid(np.fft.fftfreq(nx)*2*np.pi,np.fft.fftfreq(ny)*2*np.pi,np.fft.rfftfreq(nz)*2*np.pi,indexing='ij')
        s.k=[kx.astype(F),ky.astype(F),kz.astype(F)];k2=kx**2+ky**2+kz**2;k2[0,0,0]=1;s.k2=k2.astype(F);s.t=0
    def noise(s,lo,hi):
        # smooth random field with waves between lo and hi cells long
        k=np.sqrt(s.k2);f=np.fft.rfftn(s.r.standard_normal(s.n).astype(F));f*=np.exp(-(k*lo/6.28)**2)*(k>6.28/hi);q=np.fft.irfftn(f,s.n,axes=(0,1,2)).astype(F);return q/q.std()
    def back(s,x,y,z,fs):
        nx,ny,nz=s.n;y=np.clip(y,0,ny-1.001);i,j,k=np.floor(x).astype(np.int32),np.floor(y).astype(np.int32),np.floor(z).astype(np.int32);a,b,c=(x-i).astype(F),(y-j).astype(F),(z-k).astype(F)
        i0,i1,j1,k0,k1=i%nx,(i+1)%nx,j+1,k%nz,(k+1)%nz;A,B,C,E=(i0*ny+j)*nz,(i1*ny+j)*nz,(i0*ny+j1)*nz,(i1*ny+j1)*nz;out=[]
        for f in fs:
            q=f.ravel();g=lambda p:q.take(p+k0)*(1-c)+q.take(p+k1)*c
            out.append((g(A)*(1-a)+g(B)*a)*(1-b)+(g(C)*(1-a)+g(E)*a)*b)
        return out
    def flow(s,dt):
        X,Y,Z=s.I-dt*s.u,s.J-dt*s.v,s.K-dt*s.w;fs=[s.u,s.v,s.w,s.T,s.D];p=s.back(X,Y,Z,fs)
        # there and back again: what plain advection blurs is put back, inside the range of the neighbours
        q=s.back(s.I+dt*s.u,s.J+dt*s.v,s.K+dt*s.w,p);r=[]
        for f,a,b in zip(fs,p,q):
            c=a+.5*(f-b);lim=.25*(np.abs(a)+.02);r.append(np.clip(c,a-lim,a+lim))
        s.u,s.v,s.w=r[:3];s.T,s.D=np.maximum(r[3],0),np.maximum(r[4],0)
    def curl(s,dt,e):
        d=lambda f,a:(np.roll(f,-1,a)-np.roll(f,1,a))*.5
        x,y,z=d(s.w,1)-d(s.v,2),d(s.u,2)-d(s.w,0),d(s.v,0)-d(s.u,1);m=np.sqrt(x*x+y*y+z*z);a,b,c=d(m,0),d(m,1),d(m,2);l=np.sqrt(a*a+b*b+c*c)+1e-4;a/=l;b/=l;c/=l
        s.u+=dt*e*(b*z-c*y);s.v+=dt*e*(c*x-a*z);s.w+=dt*e*(a*y-b*x)
    def solve(s,grow=None):
        f=[np.fft.rfftn(q) for q in(s.u,s.v,s.w)];kx,ky,kz=s.k;d=1j*(kx*f[0]+ky*f[1]+kz*f[2])
        if grow is not None:d=d-np.fft.rfftn(grow)
        p=-d/s.k2;p[0,0,0]=0
        s.u,s.v,s.w=[np.fft.irfftn(q-1j*k*p,s.n,axes=(0,1,2)).astype(F) for q,k in zip(f,s.k)]
def lines(T):
    # looking through a thin flame: how hot it glows along each line of sight
    glow=(np.clip(T-.1,0,3)**1.6).sum(2);return 1-np.exp(-glow*.075)
def shoot(T,D):
    # a thick cloud, seen from the front with light from above: the heat that gets out, how solid it is, how bright its smoke
    thick=D*.085+np.clip(T-.06,0,1)*.11;top=np.cumsum(D[:,::-1],1)[:,::-1]*.02;side=np.cumsum(D,0)*.008;sun=np.exp(-top-side)
    clear=np.exp(-np.cumsum(thick,2));part=np.concatenate([np.ones_like(clear[:,:,:1]),clear[:,:,:-1]],2)-clear;solid=1-clear[:,:,-1]
    return (part*np.clip(T,0,1.6)).sum(2)/1.35,solid,(part*sun).sum(2)/np.maximum(solid,.02)
def loop(nx=128,ny=192,nz=88,pre=74,frames=50):
    # frames holds ten more than the forty used: they melt into the beginning, so the picture has no seam
    g=Gas(nx,ny,nz,5);cx,cz=nx/2,nz/2;r=np.sqrt(((g.I-cx)/(nx*.29))**2+((g.K-cz)/(nz*.32))**2);bed=np.clip((1-r)*2.2,0,1)*np.exp(-((g.J-5)/3.6)**2);out=[];t0=time.time()
    ns=[g.noise(8,46) for _ in range(6)];side=np.clip((np.abs(g.I-cx)/(nx*.5)-.8)*5,0,1)+np.clip((np.abs(g.K-cz)/(nz*.5)-.8)*5,0,1)+np.clip((g.J/ny-.86)*8,0,1);side=np.exp(-side*.5).astype(F)
    for f in range(pre+frames):
        k=f/11.;a=int(k)%6;b=(a+1)%6;m=k-int(k);n=ns[a]*(1-m)+ns[b]*m;src=bed*np.clip(.5+n*.85,0,1.6)
        g.T=np.maximum(g.T,(src*1.5).astype(F));g.v+=(g.T*.21).astype(F);push=np.exp(-((g.J-ny*.22)/(ny*.25))**2)*.055;g.u+=(np.roll(ns[(a+3)%6],f*3,1)*push).astype(F);g.w+=(np.roll(ns[(a+4)%6],f*3,1)*push).astype(F)
        g.curl(1,.36);g.solve();g.v[:,:2]*=.2
        for q in('u','v','w','T'):setattr(g,q,getattr(g,q)*side)
        g.flow(1.);g.T=np.maximum(0,g.T-.0105-.021*g.T)
        if f>=pre:out.append(lines(g.T))
        if f%20==0:print('loop',f,round(time.time()-t0),'s vmax',float(np.abs(g.v).max()),flush=True)
    np.save(OUT+'/loop.npy',np.array(out,F))
STEPS=[*range(0,10),*range(10,26,2),*range(26,54,3),*range(54,94,8)]
def burst(n=160):
    # it opens in a few steps, so those are all kept; the slow smoke at the end needs few pictures
    g=Gas(n,n,n,8);c=n/2;cy=n*.4;d=np.sqrt((g.I-c)**2+(g.J-cy)**2+(g.K-c)**2);a=g.noise(6,40);b=g.noise(14,70);h=g.noise(4,18);R=n*.1;ball=np.clip((R*(1+.35*b+.1*a)-d)/2.5,0,1);out=[];t0=time.time()
    g.T=(ball*np.clip(1.5+.5*a+.3*h,.4,3)).astype(F);g.D=(ball*np.clip(.5-.3*a,.1,2)).astype(F);q=g.noise(7,30);side=np.exp(-np.clip((np.maximum(np.maximum(np.abs(g.I-c),np.abs(g.K-c)),np.abs(g.J-c))/c-.86)*7,0,1)*.6).astype(F)
    for f in range(STEPS[-1]+1):
        if f in STEPS:out.append(shoot(g.T,g.D))
        e=max(0,1-f/12.)**1.3;grow=(e*.4*np.clip(g.T,0,1.2)*np.clip(1+.9*np.roll(q,f*3,1),0,3)).astype(F) if e>0 else None
        g.v+=(g.T*.05).astype(F)
        if f<34:
            l=.16*(1-f/34)*np.clip(g.T*4+g.D*2,0,1);g.u+=(np.roll(a,f*2,0)*l).astype(F);g.v+=(np.roll(a,f*2+40,1)*l).astype(F);g.w+=(np.roll(a,f*2+17,2)*l).astype(F)
        g.curl(1,.5);g.solve(grow)
        for k in('u','v','w'):setattr(g,k,getattr(g,k)*side*(.96 if f>8 else .985))
        g.T*=side;g.D*=side;g.flow(1.);hot=g.T;cool=.014+.045*hot;g.T=np.maximum(0,hot-cool);g.D=g.D*(.985 if f<40 else .965)+np.minimum(hot,cool)*.9
        if f%15==0:print('burst',f,round(time.time()-t0),'s vmax',float(np.abs(g.v).max()),flush=True)
    np.save(OUT+'/burst.npy',np.array(out,F));print('burst pictures',len(out))
def pack(q=62):
    # one grey sheet, 960 x 1456: 40 pictures of the loop (96 x 184), 32 of the burst (120 x 120), then its solidity and its light at half size (60 x 60)
    import bpy
    L=np.load(OUT+'/loop.npy');B=np.load(OUT+'/burst.npy')[:32];n=40;tail=len(L)-n
    for i in range(tail):k=(i+1)/(tail+1);L[i]=L[i]*k+L[n+i]*(1-k)
    H,W=1456,960;S=np.zeros((H,W),F);put=lambda im,x,y:S.__setitem__((slice(y,y+im.shape[1]),slice(x,x+im.shape[0])),im[:,::-1].T)
    def edge(im,m):
        a,b=im.shape;x=np.minimum(np.arange(a),np.arange(a)[::-1])/m;y=np.minimum(np.arange(b),np.arange(b)[::-1])/m;return im*np.clip(x,0,1)[:,None]*np.clip(y,0,1)[None]
    c=L[:n].sum((0,2));mid=int(round((c*np.arange(len(c))).sum()/c.sum()));x0=min(max(0,mid-48),L.shape[1]-96)
    for i in range(n):put(edge(L[i][x0:x0+96,2:186],3),i%10*96,i//10*184)
    m=(B[:,1].sum(0)*1.);X=int(round((m.sum(1)*np.arange(len(m))).sum()/m.sum()));Y=int(round((m.sum(0)*np.arange(len(m))).sum()/m.sum()));f=lambda im:im[X-60:X+60,Y-60:Y+60];half=lambda im:im.reshape(60,2,60,2).mean((1,3))
    for i in range(32):
        put(edge(f(B[i,0]),4),i%8*120,736+i//8*120);put(edge(half(f(B[i,1])),3),i%16*60,1216+i//16*60);put(half(f(B[i,2])),i%16*60,1336+i//16*60)
    print('crop',x0,X,Y,'max',S[:736].max(),S[736:1216].max(),S[1336:].max());S=np.clip(S,0,1);im=bpy.data.images.new('fire',W,H);im.colorspace_settings.name='Non-Color';a=np.ones((H,W,4),F);a[...,:3]=S[::-1,:,None];im.pixels.foreach_set(a.ravel());im.file_format='WEBP';im.save(filepath=OUT+'/fire.webp',quality=q)
    d=open(OUT+'/fire.webp','rb').read();open(ROOT+'/fire.js','w').write("// made by models/fire.py\nwindow.FIRE_SHEET='data:image/webp;base64,"+base64.b64encode(d).decode()+"';\n");print('fire.js',len(d))
if __name__=='__main__':
    want=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['loop','burst','pack']
    if 'loop' in want:loop()
    if 'burst' in want:burst()
    if 'pack' in want:pack()
