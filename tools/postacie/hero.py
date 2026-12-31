from parts import *
def hero():
    B=Body('male',1.07); B.hs=1; J=B.J; y=B.y; C=[]
    neck=np.array([0,1.50,-.0])
    hair,sc=hair_comp(B,tris=4500); C+=[head_comp(B,scalp=sc,beard=.62),eyes_comp(B),hair]
    shirt=lambda P:smax(B(P,1)-.013,-(P[...,0]-.12),.01)
    C.append(Comp('sleeve',lambda P:smax(smax(B(P,1)-.014-.007*ss(.38,.5,B.ta(P)),B.xb(P[...,1])-.045*ss(1.22,1.32,P[...,1])-P[...,0],.01),B.ta(P)-.52,.008),(.12,.86,-.13),(.46,1.50,.16),h=.0025,tris=4200,mirror=True,disp=folds(B,1.15),col=cloth_('#83704f',d=.2)))
    # kamizelka ze skory: przeszycia, karczek, zapiecie
    def vest(P): Q=AX(P); hem=y(.985)-.0; return smax(smax(smax(B(P,2)-.021,Q[...,0]-(B.xb(P[...,1])-.012),.012),hem-P[...,1],.008),P[...,1]-1.50,.01)
    def vd(P,N): 
        Q=AX(P); fr=P[:,2]>.02; yk=P[:,1]-1.335-.10*Q[:,0]; return tfolds(B,.8,.99)(P,N)+np.where(fr,groove(P[:,0]-.012,.003,.006),groove(P[:,0],.0025,.004))+groove(Q[:,0]-.098-.12*(P[:,1]-1.2)*np.where(fr,.4,-.5),.0025,.0045)+groove(yk,.0025,.0045)*(~fr)+.0022*ss(.0,.002,yk)*(~fr)+groove(P[:,1]-y(.985)-.022,.002,.003)
    C.append(Comp('vest',vest,(-.21,1.03,-.18),(.21,1.52,.20),tris=5000,disp=vd,col=leather_('#40291a',rough=.6,d=.18)))
    # poly pod pasem
    def hem(P): Q=AX(P); s=.030+.026*ss(1.0,.80,P[...,1]); return smax(smax(smax(B(P,2)-s,np.maximum(P[...,1]-1.02,Q[...,0]-.26),.006),(.80+.05*ss(.02,.13,P[...,2])-.03*ss(.0,.1,Q[...,0]))-P[...,1],.006),-(smax(Q[...,0]-.02-.10*(1-ss(.78,1.0,P[...,1])),-P[...,2]+.02,.01)),.008)
    def hd(P,N): a=np.arctan2(P[:,0],P[:,2]); return (np.sin(a*13+3*noise(P,9,2))*.004*ss(1.0,.84,P[:,1])+tfolds(B,.5,.98)(P,N))
    C.append(Comp('hem',hem,(-.27,.74,-.24),(.27,1.07,.24),h=.003,tris=2600,disp=hd,col=cloth_('#5d472f',d=.3),w=lambda B_,P:weights(B_,P,0,True)*1,over=False))
    # pas z klamra i ladownicami
    C.append(Comp('belt',lambda P:np.minimum(band(B,1.015,.024,.036)(P),band(B,.968,.016,.050,tilt=.18)(P)),(-.26,.88,-.22),(.26,1.06,.22),h=.002,tris=1500,disp=lambda P,N:groove(np.abs(P[:,1]-1.015)-.017,.0015,.0012),col=leather_('#2a1a10',rough=.5,wear='#8d6238'),w=rigid(hips=1)))
    pts=[]
    for a,Y,s in((-1.05,1.0,(.034,.045,.021)),(1.0,1.0,(.034,.045,.021)),(1.55,.99,(.032,.05,.024)),(2.2,.995,(.036,.05,.024)),(-2.35,.995,(.036,.05,.024)),(3.14,1.0,(.05,.04,.022))): p,R=B.surf(a,Y,.048); pts.append((p,R,s))
    def pou(P):
        d=9
        for p,R,s in pts: d=np.minimum(d,box(P,p,s,.012,R)); q=p+np.array([0,s[1]*.45,0])+R@np.array([0,0,.003]); d=np.minimum(d,box(P,q,(s[0]+.003,s[1]*.55,s[2]+.002),.009,R))
        return d
    C.append(Comp('pouches',pou,(-.30,.92,-.26),(.30,1.07,.26),h=.0022,tris=2200,disp=lumps(.0016,45),col=leather_('#4c3220',rough=.58),w=rigid(hips=1)))
    pb,Rb=B.surf(0,1.015,.040); snaps=[p+np.array([0,.008,0])+R@np.array([0,0,s[2]+.006]) for p,R,s in pts]
    def buck(P):
        d=np.maximum(box(P,pb,(.036,.030,.008),.005),-box(P,pb+[0,0,.006],(.024,.018,.012),.003)); d=np.minimum(d,box(P,pb+[.004,0,.002],(.026,.004,.007),.003))
        for s in snaps: d=np.minimum(d,ell(P,s,(.0065,.0065,.0065)))
        return d
    C.append(Comp('buckle',buck,(-.30,.96,-.26),(.30,1.06,.26),h=.0018,tris=900,col=metal_(**GOLD),w=rigid(hips=1),uv=1.2))
    # pas na skos przez piers
    nrm=np.array([.74,.67,0.],F); 
    C.append(Comp('strap',lambda P:smax(smax(B(P,2)-.031,np.abs((P-np.array([0,1.24,0],F))@nrm)-.019,.004),smax(np.abs(P[...,0])-.17,1.03-P[...,1],.004),.004),(-.19,1.02,-.19),(.19,1.48,.21),h=.0022,tris=1100,disp=lambda P,N:groove(np.abs((P-np.array([0,1.24,0],F))@nrm)-.0145,.0014,.0012),col=leather_('#5a3a22',rough=.55)))
    # chusta, narzutka na ramionach, zlozony kaptur
    def scarf(P):
        q=P+(np.stack([noise(P,9,s) for s in(1,2,3)],-1)-.5)*.022; d=tor(q,(0,1.487,-.005),.092,.033,1.05,1.0,.20,.05); d=smin(d,tor(q,(0,1.522,-.004),.082,.027,1.0,1.05,.26,-.10),.014); d=smin(d,tor(q,(.004,1.455,.012),.108,.028,1.1,1.0,.30,.0),.016); return smin(d,ell(q,(0,1.445,-.118),(.115,.075,.050)),.03)
    def scd(P,N): a=np.arctan2(P[:,0],P[:,2]+.01); Q=np.stack([a*.10,P[:,1]+.02*np.sin(a*2),np.hypot(P[:,0],P[:,2])],1).astype(F); return .009*(ridge(Q,(9,48,30),3,1.5)-.5)+.004*(ridge(Q,(30,60,30),5,1.5)-.5)
    wn=lambda B_,P:weights(B_,P,.0)*.0+np.eye(16)[2][None]*(1-.35*ss(1.50,1.56,P[:,1]))[:,None]+np.eye(16)[3][None]*(.35*ss(1.50,1.56,P[:,1]))[:,None]
    C.append(Comp('scarf',scarf,(-.17,1.38,-.19),(.17,1.60,.18),h=.0025,tris=4500,disp=scd,col=cloth_('#5a3f29',d=.08,cav=75,var=.45),w=wn,uv=1.15))
    def mant(P): Q=AX(P); a=np.arctan2(P[...,0],P[...,2]); low=1.375+.075*ss(.02,.11,P[...,2])*ss(.17,.03,Q[...,0])+.014*np.sin(a*5+1)+.012*(noise(P,30,77)-.5)-.085*ss(.03,-.08,P[...,2])-.02*(P[...,0]>0); return smax(smax(B(P,2)-.034-.012*ss(1.42,1.32,P[...,1]),low-P[...,1],.007),smax(Q[...,0]-.262,P[...,1]-1.50,.01),.01)
    def md(P,N): a=np.arctan2(P[:,0],P[:,2]+.0); return .011*(np.sin(a*12+5*noise(P,8,4))*.5)*ss(1.46,1.34,P[:,1])+.012*(ridge(P,(20,8,20),7,1.6)-.5)+.005*(ridge(P,(40,20,40),8,1.5)-.5)
    C.append(Comp('mantle',mant,(-.29,1.24,-.20),(.29,1.52,.19),h=.0028,tris=4200,disp=md,col=cloth_('#5f432b',d=.1,cav=70,var=.4),w=lambda B_,P:weights(B_,P,.72)))
    # spodnie, ochraniacze kolan
    C.append(Comp('pants',lambda P:smax(smax(smin(B(P,1)-.016-.008*ss(.62,.42,P[...,1]),9,.01),P[...,1]-1.085,.01),smax(.30-P[...,1],np.abs(P[...,0])-.27,.01),.01),(-.27,.29,-.18),(.27,1.10,.20),h=.0028,tris=6500,disp=lambda P,N:folds(B,1.35,'leg')(P,N)*ss(.98,.86,P[:,1])+groove(np.abs(P[:,0])-.0-.17*ss(.93,.8,P[:,1])-.12,.002,.002)*0,col=cloth_('#5f5240',d=.45,y1=.6)))
    kp=J['kn']+np.array([.0,-.005,.045])
    C.append(Comp('knee',lambda P:smax(B(P,1)-.040,np.maximum(ell(P,kp,(.062,.088,.075)),-9),.006),(.06,.40,-.03),(.24,.60,.13),h=.002,tris=700,mirror=True,disp=lambda P,N:groove(np.abs(P[:,1]-J['kn'][1])-.032,.003,.004)+lumps(.001,50)(P,N),col=leather_('#3d291a',d=.5),w=rigid(kn=.75,hp=.25)))
    # buty
    def boot(P):
        z=P.copy(); z[...,1]=np.maximum(z[...,1],.045); up=smin(B(P,2)-.013,B(P,1)-.012,.01); toe=B(z,2)-.012; d=np.where(P[...,1]<.045,np.maximum(toe,.006-P[...,1]),up); d=smin(d,smax(B(P,2)-.018,np.abs(P[...,1]-.125)-.03,.02),.012); return smax(d,P[...,1]-(.375+.12*np.clip(P[...,2]+.05,-.05,.08)),.006)
    def bd(P,N): return .0045*(ridge(P,(16,34,16),41,1.5)-.5)*np.exp(-((P[:,1]-.14)/.06)**2)*1.4+groove(P[:,1]-.065-.1*np.maximum(P[:,2]-.02,0),.002,.003)+groove(np.abs(P[:,1]-.36),.002,.0025)
    C.append(Comp('boot',boot,(.09,0,-.14),(.30,.40,.13),h=.0025,tris=2600,mirror=True,disp=bd,col=leather_('#2c1e14',d=.55,y1=.36)))
    def sole(P): z=P.copy(); z[...,1]=.042; return smax(B(z,2)-.0165,np.abs(P[...,1]-.010)-.0125-.008*ss(-.02,-.05,P[...,2]),.004)
    C.append(Comp('sole',sole,(.09,-.012,-.15),(.30,.05,.14),h=.0025,tris=700,mirror=True,disp=lambda P,N:groove(((P[:,2]*50)%1-.5)/50,.003,.004)*(P[:,1]<.012),col=leather_('#120d09',rough=.85,d=.8,y1=.25),w=rigid(ft=1)))
    def bst(P): d=9.; 
    def bst(P):
        t=np.minimum(np.abs(P[...,1]-.335-.05*P[...,2]),np.minimum(np.abs(P[...,1]-.245+.1*P[...,2]),np.abs(P[...,1]-.155-.25*P[...,2]))); return smax(smax(B(P,1)-.020-.004*(P[...,1]<.2),t-.0125,.003),.1-P[...,0],.003)
    C.append(Comp('bstrap',bst,(.10,.11,-.14),(.26,.37,.06),h=.002,tris=1100,mirror=True,col=leather_('#4b3220',d=.35,y1=.4)))
    def bbk(P):
        d=9.
        for Y in(.335,.245,.155): p=np.array([.222+.0,Y,-.055]) ; f0=np.linspace(.12,.28,200); q=np.stack([f0,np.full(200,Y),np.full(200,-.055)],1).astype(F); s=B(q,1)-.020; i=np.where(s<0)[0][-1]; p=q[i].astype(float); d=np.minimum(d,np.maximum(box(P,p+[.002,0,0],(.006,.017,.014),.003),-box(P,p+[.006,0,0],(.008,.010,.007),.002)))
        return d
    C.append(Comp('bbuckle',bbk,(.15,.13,-.09),(.27,.36,-.02),h=.0016,tris=500,mirror=True,col=metal_(**GOLD),w=rigid(kn=1)))
    # rekawice i karwasze
    C.append(Comp('glove',lambda P:smax(B(P,0)-.0035,.43-B.ta(P),.004),(.33,.68,.0),(.52,1.02,.22),h=.0018,tris=4200,mirror=True,disp=lambda P,N:.0022*(ridge(P,(40,60,40),61,1.5)-.5)+lumps(.0006,150)(P,N),col=leather_('#33221a',d=.15,rough=.6),uv=1.1))
    C.append(Comp('bracer',lambda P:smax(B(P,1)-.026,np.abs(B.ta(P)-.445)-.075,.006),(.29,.88,-.07),(.46,1.13,.15),h=.002,tris=1700,mirror=True,disp=lambda P,N:groove(np.abs(np.abs(B.ta(AX(P))-.445)-.045),.004,.004)+groove(np.abs(B.ta(AX(P))-.445)-.066,.0016,.002),col=leather_('#4a2e1b',d=.12,rough=.5),w=rigid(el=1)))
    # kabura na prawym udzie
    hp,hd_=on_leg(B,'hp','kn',.40); ax=hd_*[-1,1,1]; hp=hp*[-1,1,1]; Rz=rot(0,0,-math.atan2(ax[0],-ax[1])*-1); q=np.linspace(-.35,-.05,400); L=np.stack([q,np.full(400,hp[1]),np.full(400,.012)],1).astype(F); xo=q[np.where(B(L,1)<.026)[0][0]]; hc=np.array([xo-.012,hp[1]-.0,.012])
    def hol(P): d=box(P,hc,(.021,.095,.043-.0),.012,Rz); d=np.maximum(d,-9); d=smin(d,box(P,hc+[.004,.055,0],(.016,.10,.030),.008,Rz),.01); D=(P-hp.astype(F))@ax.astype(F); s=smax(smax(B(P,1)-.029,np.minimum(np.abs(D+.035),np.abs(D-.055))-.012,.003),np.maximum(P[...,0]+.012,-.31-P[...,0]),.003); return np.minimum(d,s)
    C.append(Comp('holster',hol,(-.28,.62,-.13),(-.005,.96,.16),h=.002,tris=1800,disp=lambda P,N:lumps(.001,40)(P,N)+groove(P[:,1]-hc[1]-.05,.002,.003)*(P[:,0]<xo),col=leather_('#2e1d12',rough=.5,d=.25),w=lambda B_,P:rigid(hpR=1)(B_,P)))
    C+=pistol()
    return B,C
def pistol():      # uklad: lufa +Z, uchwyt w dol; obok ciala tylko na czas wypalania
    o=np.array([2.,1,0],F)
    def g(P):
        p=P-o; d=box(p,(0,.030,.075),(.0135,.019,.105),.004); d=np.minimum(d,box(p,(0,.012,.045),(.0115,.012,.07),.003)); d=smin(d,box(p,(0,-.037,-.012),(.0135,.05,.020),.007,rot(.22)),.004); d=np.minimum(d,cap(p,(0,.031,.17),(0,.031,.232),.0095)); d=np.minimum(d,cap(p,(0,.031,.212),(0,.031,.236),.0125))
        d=np.minimum(d,np.maximum(tor(p@rot(0,0,math.pi/2).astype(F),(-.012,0,.038),.02,.0032),-9)); d=np.minimum(d,box(p,(0,.052,-.015),(.004,.006,.006),.002)); d=np.minimum(d,box(p,(0,.052,.16),(.003,.005,.005),.0015)); d=np.minimum(d,cap(p,(0,.012,.10),(0,.012,.165),.008)); d=np.maximum(d,-cap(p,(0,.031,.2),(0,.031,.26),.006))
        for z in(-.004,.006,.016,.026): d=np.maximum(d,-box(np.abs(p),(.0145,.034,abs(z)),(.003,.012,.0018),.0008))
        return d
    m,l=metal_('#3b3630',rough=.38,ed=1.2),leather_('#3a2416')
    def c(P,N,k,d): p=P-o; a=m(P,N,k,d); b=l(P,N,k,d); t=((p[:,1]<-.004)&(p[:,2]<.02)).astype(F); return mix(a[0],b[0],t),a[1]*(1-t)+b[1]*t,a[2]*(1-t)
    return [Comp('gun',g,o+[-.03,-.10,-.06],o+[.03,.07,.25],h=.0012,tris=1600,col=c,uv=1.5,off=o,sub=0)]
