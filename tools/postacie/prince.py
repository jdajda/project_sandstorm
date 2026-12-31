from parts import *
def robe_sk(B,r0,r1,ytop,bot,flare=1.2):      # spodnica szaty: przekroje eliptyczne od pasa do ziemi
    def f(P):
        t=np.clip((ytop-P[...,1])/(ytop-bot),0,1.1); k=t**flare; rx=r0[0]+(r1[0]-r0[0])*k; rz=r0[1]+(r1[1]-r0[1])*k; z=P[...,2]-.012+.03*t; q=np.hypot(P[...,0]/rx,z/rz); return (q-1)*np.minimum(rx,rz)*.93
    return f
def pleat(n,amp,y0,y1,seed=3):
    def f(P,N): a=np.arctan2(P[:,0],P[:,2]); t=ss(y0,y1,P[:,1]); w=a*n+2.2*noise(P,(3,1.2,3),seed); return amp*t*(np.abs(np.sin(w/2))**.8*2-1.1)+amp*.35*t*(ridge(P,(26,5,26),seed+4,1.6)-.5)
    return f
def trimmed(base,gold,mask):
    b,g=base,gold
    def f(P,N,k,d): a=b(P,N,k,d); c=g(P,N,k,d); m=np.clip(mask(P),0,1); return mix(a[0],c[0],m),a[1]*(1-m)+c[1]*m,a[2]*(1-m)+c[2]*m
    return f
def orn(u,v,f=1.):   # powtarzalny haft: romby i linie
    a=np.abs(((u*f)%1)-.5)+np.abs(((v*f)%1)-.5); return np.clip(ss(.10,.06,np.abs(a-.33))+ss(.10,.06,a),0,1)
def wide_sleeve(B,r1,off=.018,t1=.50):
    J=B.J
    def f(P):
        t=B.ta(P); g=ss(.12,t1,t); c=B(P,1)-off; a=J['el']; b=J['ha']; d=(b-a)/np.linalg.norm(b-a); q=P-a.astype(F); s=q@d.astype(F); rr=np.linalg.norm(b-a); r=.058+(r1-.058)*np.clip(s/rr,0,1.15); ax=q-s[...,None]*d.astype(F); ax=ax+np.array([0,1,0],F)*(np.clip(s/rr,0,1.15)*r1*.55)[...,None]; con=smax(ln(ax)-r,np.maximum(-s-.02,s-rr*1.02),.01); return smax(smin(c,con,.05),np.maximum(t-t1,B.xb(P[...,1])-.05-P[...,0]),.008)
    return f
def prince():
    B=Body('male',1.10,curl=(35,35)); B.hs=1.02; J=B.J; y=B.y; C=[]; RED='#4d1410'; GD=dict(hexc='#a8783a',wear='#ecca90',rough=.34,d=.0)
    hair,sc=hair_comp(B,color='#17100c',thick=.024,tousle=.004,back=1.425,hl=1.655,grey=.5); C+=[head_comp(B,skin='#a5714e',scalp=sc,beard=.95,brow='#140d09',old=.5),eyes_comp(B,'#3a3a2c'),hair]
    S=B.S
    def bd(P): p=P/S; x=np.abs(p[...,0]); yy=p[...,1]; z=p[...,2]; m=np.minimum(np.minimum(1.512-yy-.45*np.maximum(x-.028,0)*-1.2,(z-.045)),yy-1.40); mo=np.sqrt((x/1.9)**2+((yy-1.5025)*1.15)**2)-.0145; return np.minimum(m,mo*1.2)
    beard=lambda P:B(P,0)*.6+B(P,1)*.4-.0075*ss(-.002,.022,bd(P))*(1+.9*ss(1.50,1.45,P[...,1]/S)*ss(.08,.12,P[...,2]/S))+np.maximum(-bd(P),0)*1.0+.002
    br=hx('#1a120d')
    def bc(P,N,k,d): s=noise(P,(420,60,420),12); g=.45*ss(.55,.85,noise(P,(300,30,300),13)); c=br*(.5+1.1*s)[:,None]; return mix(c,hx('#8a8078')*.6,g),.85-.1*s,np.zeros(len(P))
    C.append(Comp('beard',beard,(-.1,1.50,.02),(.1,1.72,.23),h=.0022,tris=1600,disp=lambda P,N:.0028*(ridge(P,(110,22,110),3,1.4)-.5)*ss(0,.012,bd(P)),col=bc,w=rigid(head=1),cull=False,over=False,uv=1.1))
    # szata: gora i spodnica w jednej bryle
    sk=robe_sk(B,(.172,.150),(.36,.31),1.10,.02); red=cloth_(RED,rough=.72,d=.12,var=.35,cav=55,y1=.3); gold=metal_(**GD)
    up=lambda P:smax(smax(B(P,2)-.022,np.abs(P[...,0])-B.xb(P[...,1])-.03*ss(1.3,1.4,P[...,1]),.01),1.02-P[...,1],.01)
    robe=lambda P:smax(smin(up(P),smax(sk(P),P[...,1]-1.11,.01),.03),np.maximum(.014-P[...,1],P[...,1]-1.56),.006)
    def rd(P,N): fr=(P[:,2]>0); return pleat(26,.013,1.06,.35)(P,N)*(1-.8*ss(.10,.06,np.abs(P[:,0]))*fr)+tfolds(B,.7,1.02)(P,N)*ss(.98,1.1,P[:,1])+groove(np.where(fr,np.abs(P[:,0])-.052,1),.003,.005)
    pan=lambda P:np.maximum(((P[:,2]>0)&(np.abs(P[:,0])<.050))*np.maximum(ss(.0065,.004,np.abs(np.abs(P[:,0])-.043)),.8*orn(P[:,0]/.036+.5,P[:,1]/.075)*(np.abs(P[:,0])<.036)),np.maximum(ss(.004,.002,np.abs(P[:,1]-.115)),(P[:,1]<.105)*np.maximum(.85*orn(np.arctan2(P[:,0],P[:,2])*4.0,P[:,1]/.075),ss(.03,.026,P[:,1]))))
    C.append(Comp('robe',robe,(-.39,.0,-.36),(.39,1.60,.34),h=.0035,tris=7500,disp=rd,col=trimmed(red,gold,pan),w=lambda B_,P:weights(B_,P,.6*ss(1.25,1.35,P[:,1]),True)))
    C.append(Comp('sleeve',wide_sleeve(B,.125),(.12,.72,-.17),(.56,1.60,.24),h=.003,tris=3200,mirror=True,disp=lambda P,N:folds(B,1.2)(P,N)+pleat(9,.004,1.2,.95)(P,N),col=trimmed(cloth_('#5e1912',rough=.7,d=0,cav=55),gold,lambda P:ss(.462,.468,B.ta(P))*np.maximum(ss(.4835,.4855,B.ta(P)),.85*orn(P[:,2]*22,(B.ta(P)-.466)/.018)))))
    C.append(Comp('hand',lambda P:smax(B(P,0)-.0,.47-B.ta(P),.004),(.36,.68,.0),(.56,1.0,.26),h=.0018,tris=2600,mirror=True,over=False,col=lambda P,N,k,d:(hx('#a5714e')*(.8+.35*fbm(P,60,3))[:,None]*np.clip(1+k*2,.6,1.15)[:,None],np.full(len(P),.6),np.zeros(len(P)))))
    # naramienny plaszcz i kolnierz stojacy
    def mant(P): Q=AX(P); a=np.arctan2(Q[...,0],P[...,2]); low=1.23+.13*np.exp(-((a-1.55)/.5)**2); return smax(smax(B(P,2)-.040-.015*ss(1.5,1.35,P[...,1]),low-P[...,1],.006),smax(Q[...,0]-.285,smax(P[...,1]-1.56,.018+.16*ss(1.25,1.5,P[...,1])*0-Q[...,0]-9*(P[...,2]<0),.004),.008),.008)
    me=lambda P:1.23+.13*np.exp(-((np.arctan2(np.abs(P[:,0]),P[:,2])-1.55)/.5)**2)
    dark=cloth_('#1f0f0d',rough=.68,d=0,var=.3,cav=55)
    C.append(Comp('mantle',mant,(-.31,1.18,-.22),(.31,1.60,.26),h=.0028,tris=3200,disp=lambda P,N:.006*(ridge(P,(14,7,14),7,1.6)-.5)+lumps(.001,40)(P,N),col=trimmed(dark,gold,lambda P:np.maximum(ss(.034,.031,P[:,1]-me(P))*np.maximum(ss(.008,.006,P[:,1]-me(P)),.9*orn(np.arctan2(P[:,0],P[:,2])*6,(P[:,1]-me(P)-.008)/.026)),ss(.0045,.003,np.abs(P[:,1]-me(P)-.039)))),w=lambda B_,P:weights(B_,P,.68)))
    def col(P): q=np.hypot(P[...,0]/1.04,P[...,2]+.0)-(.093+.20*np.maximum(P[...,1]-1.52,0)); top=1.60+.05*ss(.06,-.08,P[...,2]); fr=np.abs(P[...,0])-.035-.9*np.maximum(P[...,1]-1.53,0); return smax(smax(np.abs(q)-.0055,np.maximum(1.49-P[...,1],P[...,1]-top),.004),-np.maximum(fr,.0-P[...,2]),.004)
    C.append(Comp('collar',col,(-.17,1.46,-.17),(.17,1.68,.17),h=.0025,tris=1500,cull=False,col=trimmed(dark,gold,lambda P:np.maximum(ss(.012,.009,1.60+.05*ss(.06,-.08,P[:,2])-P[:,1]),.8*orn(np.arctan2(P[:,0],P[:,2])*7,P[:,1]/.034)*(P[:,1]>1.54))),w=rigid(chest=1)))
    C.append(Comp('belt',lambda P:np.minimum(smax((np.hypot(P[...,0]/.208,(P[...,2]-.010)/.176)-1)*.175,np.abs(P[...,1]-1.075)-.036,.006),np.minimum(ell(P,(0,1.075,.190),(.042,.046,.016)),smax(box(P,(0,.80,.225),(.040,.25,.006),.004,rot(-.13)),-9.+0*P[...,0],.01))),(-.24,.52,-.20),(.24,1.13,.30),h=.0028,tris=1600,disp=lambda P,N:groove(np.abs(P[:,1]-1.075)-.026,.0022,.003),col=trimmed(cloth_('#24110d',d=0,rough=.65),gold,lambda P:np.where(P[:,1]>1.03,np.maximum(ss(.005,.003,np.abs(np.abs(P[:,1]-1.075)-.031)),np.maximum((np.hypot(P[:,0],P[:,1]-1.075)<.05)*(P[:,2]>.17)*1.,.9*orn(np.arctan2(P[:,0],P[:,2])*5,(P[:,1]-1.047)/.056))),np.maximum(ss(.005,.003,np.abs(np.abs(P[:,0])-.034)),.85*orn(P[:,0]/.056+.5,P[:,1]/.07)*(np.abs(P[:,0])<.028)))),w=lambda B_,P:weights(B_,P,0,True)))
    def jew(P):
        yc=1.40; d=9.
        ch=[(np.array([.105*math.sin(a),1.50-.115*(1-math.cos(a))*.5-.0,0])) for a in np.linspace(-1.5,1.5,2)]
        hc=B.eyes[0]*[0,1,1]+np.array([0,.045*S,-.065*S]); d=tor(P,hc,.0875*S,.0058,.90,1.20,-.10); d=np.minimum(d,ell(P,hc+[0,.012,.107*S],(.012,.019,.007))); pz=.158; d=np.minimum(d,np.minimum(np.maximum(np.hypot(P[...,0],P[...,1]-1.27)-.036,np.abs(P[...,2]-.215)-.005),ell(P,(0,1.27,.219),(.016,.016,.010)))); return d
    C.append(Comp('jewels',jew,(-.13,1.22,-.14),(.13,1.80,.26),h=.002,tris=2200,cull=False,over=False,col=gold,w=lambda B_,P:np.eye(16)[np.where(P[:,1]>1.60,3,2)],uv=1.2))
    C.append(Comp('boot',lambda P:smax(B(P,2)-.015,P[...,1]-.14,.006),(.09,-.02,-.16),(.32,.16,.15),h=.003,tris=500,mirror=True,col=leather_('#1c110c',d=.2),cull=False))
    return B,C
