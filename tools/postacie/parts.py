from lib import *
SAND=hx('#a4845f')
def dust(P,c,amt=.5,y1=.7,seed=3):   # kurz osiada od dolu
    n=fbm(P,11,seed); t=np.clip(amt*(1-ss(.0,y1,P[:,1]))*(.4+1.2*n)+ .16*amt*ss(.55,.75,n),0,.85); return c+(SAND*.42-c)*t[:,None]
def cloth_(hexc,rough=.92,var=.35,d=.4,cav=60,edge=.25,y1=.8,weave=.12):
    b=hx(hexc)
    def f(P,N,k,dd):
        n=fbm(P,14,5); m=fbm(P,60,8,2); g=noise(P,(700,260,700),2); s=(1-var/2+var*n)*(1-weave/2+weave*g)*(.92+.16*m); s=s*np.clip(1+dd*cav,.55,1.25)*(1+edge*np.clip(k*5,-.8,1)); c=dust(P,b*s[:,None],d,y1); return c,rough-.08*n,np.zeros(len(P))
    return f
def leather_(hexc,rough=.62,d=.35,wear='#a07a50',y1=.8,ed=1.):
    b,w=hx(hexc),hx(wear)
    def f(P,N,k,dd):
        n=fbm(P,16,15); g=noise(P,220,4); e=np.clip(k*4-.10+(n-.5)*.7,0,1)*ed; s=(.74+.5*n)*(.9+.2*g)*np.clip(1+k*2.2,.45,1.1)*np.clip(1+dd*70,.5,1.15); c=b*s[:,None]; c=c+(w*.8-c)*(.55*e)[:,None]; c=dust(P,c,d,y1); return c,rough+.2*n-.12*e,np.zeros(len(P))
    return f
def metal_(hexc,rough=.42,wear='#b8ab97',d=.25,y1=.8,ed=1.,met=.88):
    b,w=hx(hexc),hx(wear)
    def f(P,N,k,dd):
        n=fbm(P,13,25); s2=ridge(P,(18,140,18),9,10); e=np.clip(k*4.5-.12+(n-.5)*.9,0,1)*ed; e=np.maximum(e,.4*s2*(n>.58)); s=(.62+.7*n)*np.clip(1+k*2.6,.35,1.05)*np.clip(1+dd*120,.35,1.1); c=b*s[:,None]; c=c+(w-c)*(.7*e)[:,None]; g=np.clip((.42-n)*4,0,.5)+np.clip(-k*3,0,.4); c=c+(SAND*.22-c)*(g*.7)[:,None]; c=dust(P,c,d,y1); return c,rough+.3*np.clip(g,0,1)+.12*n-.1*e,met*(1-.55*np.clip(g,0,1))*(1-.8*d*(1-ss(0,y1,P[:,1])))
    return f
GOLD=dict(hexc='#a8783a',wear='#e8c58a',rough=.36,d=.1)
# ---------- faldy
def folds(B,amp=1.,limb='arm'):
    J=B.J
    def f(P,N):
        Q=AX(P); a,b,c=(J['sh'],J['el'],J['ha']) if limb=='arm' else (J['hp'],J['kn'],J['ft']); d=(c-a)/np.linalg.norm(c-a); e1=np.cross(d,[0,0,1]); e1/=np.linalg.norm(e1); e2=np.cross(d,e1); q=Q-a; L=np.stack([q@e1,q@d,q@e2],-1).astype(F)
        sd=np.where(P[:,0]<0,40,0)[:,None]; L=L+sd*.37; t=L[:,1]-sd[:,0]*.37; tb=(b-a)@d; T=(c-a)@d
        near=np.exp(-((t-tb)/.075)**2); end=ss(T-.13,T-.01,t); top=np.exp(-((t-.02)/.09)**2)
        w=ridge(L,(9,30,9),1,1.6)*(.35+1.0*near+.75*end)+ridge(L,(16,9,16),6,2)*(.35+.4*top)+ridge(L,(22,55,22),11,1.5)*.22
        return amp*.0085*(w-.55)
    return f
def tfolds(B,amp=1.,yb=1.0):
    def f(P,N):
        near=np.exp(-((P[:,1]-B.y(yb))/.07)**2); w=ridge(P,(15,8,15),21,1.7)*.6+ridge(P,(7,30,7),23,1.6)*(.25+.8*near)+ridge(P,(30,40,30),29,1.5)*.2; return amp*.008*(w-.5)
    return f
def lumps(a=.001,f=60): return lambda P,N:(fbm(P,f,31)-.5)*2*a
def groove(x,w=.0025,d=.003): return -d*np.exp(-(x/w)**2)
# ---------- glowa
def head_comp(B,skin='#8d5a3c',tris=6500,beard=.35,brow='#1c120c',lips='#7c4034',ylo=1.425,old=0,scalp=None,uv=2.1,fem=False):
    S=B.S; k=B.k/1.0; v=B.v; use=v[:,1]>ylo*B.k; use&=~((np.abs(v[:,0])>B.xb(v[:,1])-.005)); fm=use[B.q].all(1); q=B.q[fm]; luv=B.uv[fm]; u,q=np.unique(q,return_inverse=True); q=q.reshape(-1,4); v=v[u].astype(float); sk,br,lp=hx(skin),hx(brow),hx(lips); eL=B.eyes[0]/S; ey=eL[1]; ez=eL[2]
    dy=1.5737-ey
    def col(P,N,c,d):
        p=P/S; x=np.abs(p[:,0]); y=p[:,1]+dy; z=p[:,2]; front=ss(.04,.09,z); n=fbm(P,45,2); f=fbm(P,240,3,2); C=sk*(.86+.2*n+.12*f)[:,None]*np.clip(1+c*.9,.7,1.12)[:,None]
        red=np.exp(-((x-.045)/.022)**2-((y-1.535)/.02)**2)*front*.5+np.exp(-(x/.014)**2-((y-1.533)/.013)**2)*front*.6+ss(.071,.08,x)*(np.abs(y-1.55)<.045)*.55; C=C*(1+np.outer(red,[.22,-.16,-.18]))
        lipm=np.exp(-(x/.026)**4-((y-1.5025+.10*x*x*8)/.0085)**4)*ss(.10,.12,z); C=mix(C,lp*(.85+.3*f)[:,None],lipm*.72)
        jaw=ss(1.530,1.505,y+np.clip(x-.03,0,1)*-.55)*ss(1.425,1.45,y)*ss(-.02,.03,z)*(1-lipm)*(1-np.exp(-(x/.013)**2-((y-1.487)/.005)**2)*0); mu=np.exp(-(x/.034)**4-((y-1.5165)/.0065)**2)*ss(.09,.11,z); st=np.clip(np.maximum(jaw,mu),0,1)*beard; sp=.55+.45*ss(.35,.65,noise(P,520,6)); C=mix(C,br*1.6,st*sp*.85)
        by=1.5895+.004*np.sin((x-.012)/.045*3.0)-.10*np.maximum(x-.045,0); bm=ss(.009,.014,x)*ss(.058,.048,x)*np.exp(-((y-by)/(.0042 if not fem else .0028))**2)*ss(.05,.08,z); hair=.5+.5*ss(.3,.6,noise(P,(420,160,420),4)); C=mix(C,br,bm*hair*.95)
        de=np.sqrt((x-eL[0])**2+((y-dy-ey)*1.25)**2+((z-ez)*.6)**2); sh=np.exp(-((de-.0145)/.0045)**2)*front; C=C*(1-.42*sh)[:,None]
        if old: C=C*(1-.35*old*np.clip(-c*6,0,1))[:,None]
        if scalp: s=scalp(P); C=mix(C,br*1.2,s*.92)
        R=.62-.14*np.exp(-(x/.03)**2)*front+.1*n-.2*lipm; return C,R,np.zeros(len(P))
    def dsp(P,N): return (noise(P,420,51)-.5)*.0005*1.0
    def w(B_,P): return weights(B_,P)
    return Comp('head',None,None,None,tris=tris,disp=dsp,col=col,w=w,raw=(v,q,luv),uv=uv)
def eyes_comp(B,iris='#4a2f18'):
    r=.0127*B.S; vs=[];qs=[]; n=48; m=24
    th=np.linspace(0.02,math.pi-.02,m+1); ph=np.arange(n)/n*2*math.pi; T,Pp=np.meshgrid(th,ph,indexing='ij'); s=np.stack([np.sin(T)*np.cos(Pp),np.sin(T)*np.sin(Pp),np.cos(T)],-1).reshape(-1,3); q=np.array([[i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n] for i in range(m) for j in range(n)])
    for e in B.eyes: qs.append(q+len(vs)*len(s)); vs.append(s*r+e)
    v=np.concatenate(vs); E=B.eyes; ir=hx(iris)
    def col(P,N,c,d):
        a=np.arccos(np.clip(N[:,2],-1,1)); f=noise(P,900,3); C=np.tile(np.array([.36,.31,.27],F),(len(P),1))*(1-.5*ss(.5,1.1,a))[:,None]; i=ss(.52,.47,a); C=mix(C,ir*(.7+.9*f)[:,None]*(1.25-.9*ss(.36,.5,a))[:,None],i); C=C*(1-.97*ss(.21,.18,a))[:,None]; return C,np.full(len(P),.12),np.zeros(len(P))
    return Comp('eyes',None,None,None,tris=700,col=col,w=rigid(head=1),raw=(v,q),uv=2.2) if not np.save else Comp('eyes',None,None,None,tris=700,col=col,w=rigid(head=1),raw=(v,np.concatenate(qs)),uv=2.2)
def hair_comp(B,color='#1d130d',tris=3500,thick=.014,tousle=.006,back=1.44,hl=1.647,grey=0):
    S=B.S; dy=1.5737-B.eyes[0][1]/S
    def cover(P):       # >0 w obrebie wlosow (linia wlosow)
        p=P/S; x=np.abs(p[...,0]); y=p[...,1]+dy; z=p[...,2]; line=np.interp(z,[-.06,-.01,.03,.044,.058,.066,.082,.10,.115,.13,.15],[back,back+.035,1.572,1.560,1.560,1.598,1.622,1.650,1.648,hl-.004,hl+.004]).astype(F)+.003*(noise(P,70,71)-.5)*2; ear=np.sqrt(((y-1.555)/.034)**2+((z-.045)/.026)**2); return np.minimum(y-line,(ear-1)*.03+np.where(x<.06,1,0))
    def f(P): c=cover(P); y=P[...,1]/S+dy; t=thick*S*ss(-.004,.05,c)*(.22+.78*ss(1.575,1.655,y))+.0012; return B(P,0)*.7+B(P,1)*.3-t+np.maximum(-c,0)*.8
    def d(P,N):
        p=P-np.array([0,(1.63-dy)*S,.02*S],F); a=np.arctan2(p[:,0],p[:,2]+.03); Q=np.stack([a*.16+p[:,1]*.12,np.hypot(p[:,0],p[:,2])*.5+p[:,1]*.4,p[:,1]*.1],1).astype(F); s=ridge(Q,(170,26,40),3,1.4); b=noise(P,42,8)+.6*noise(P,90,9); u=ss(.0,.05,cover(P)); return u*tousle*(s*.7+b*1.25-1.05)
    b=hx(color); gr=hx('#8a8078')
    def col(P,N,k,dd):
        p=P-np.array([0,(1.63-dy)*S,.02*S],F); a=np.arctan2(p[:,0],p[:,2]+.03); Q=np.stack([a*.16+p[:,1]*.12,np.hypot(p[:,0],p[:,2])*.5+p[:,1]*.4,p[:,1]*.1],1).astype(F); s=noise(Q,(700,40,60),13); C=b*((.45+1.1*s)*np.clip(1+dd*110,.4,1.7))[:,None]; g=grey*ss(.5,.8,noise(Q,(500,20,40),14)); C=mix(C,gr*.6,g); return C,.86-.12*s,np.zeros(len(P))
    e=B.eyes[0]; return Comp('hair',f,(-.115*S,e[1]-.17*S,-.085*S),(.115*S,e[1]+.15*S,.19*S),h=.0022,tris=tris,disp=d,col=col,w=lambda B_,P:weights(B_,P),uv=1.2,sub=1),lambda P:ss(-.004,.004,cover(P))
def band(B,y,h,off,l=2,tilt=0,tz=0,r=.006):   # opaska wokol tulowia
    def f(P): Y=P[...,1]-y-tilt*P[...,0]-tz*P[...,2]; return smax(smax(B(P,l)-off,np.abs(Y)-h,r),P[...,0].__abs__()-B.xb(P[...,1]),.004)
    return f
def on_leg(B,a,b,t):     # punkt i os nogi (L)
    A,C=B.J[a],B.J[b]; d=C-A; L=np.linalg.norm(d); return A+d*t,d/L
