from parts import *
from prince import robe_sk,pleat,trimmed,wide_sleeve,orn
def scribe():
    B=Body('female',1.05,curl=(30,30)); B.hs=.975; J=B.J; S=B.S; C=[]; sk_='#a8744f'; dy=1.5737-B.eyes[0][1]/S; k=B.k
    C+=[head_comp(B,skin=sk_,beard=0,brow='#1d120b',lips='#8f4a3c',fem=True,ylo=1.42),eyes_comp(B,'#3d2614')]
    e=B.eyes[0]; hc=np.array([0,e[1]+.022*S,.055*S]); tan=cloth_('#7d6a4c',d=.3,y1=.6); shawl=cloth_('#4f4030',d=.12,cav=70,var=.4)
    # chusta na glowie z otworem na twarz, przechodzi w szal
    def hood(P):
        q=P+(np.stack([noise(P,8,s) for s in(1,2,3)],-1)-.5)*.014; h=ell(q,hc+np.array([0,.012,-.022]),(.098*S,.130*S,.125*S)); h=smin(h,cap(q,(0,e[1]-.05,-.045),(0,1.40,-.055),.075,.10),.04); fo=np.sqrt((P[...,0]/.0655)**2+((P[...,1]-(e[1]-.012))/.098)**2)-1; return smax(h,-np.maximum(fo*.075,.055*S-P[...,2]),.010)
    def hdd(P,N): a=np.arctan2(P[:,2]-.02,P[:,1]-hc[1]+.03); Q=np.stack([P[:,0]*.6,a*.07,np.abs(P[:,0])*.5],1).astype(F); return .007*(ridge(Q,(20,70,20),3,1.5)-.5)+.004*(ridge(P,(26,26,26),5,1.5)-.5)
    C.append(Comp('hood',hood,(-.15,1.36,-.19),(.15,1.83,.24),h=.0025,tris=4200,disp=hdd,col=shawl,over=False,cull=False,w=lambda B_,P:weights(B_,P,0)))
    hr=lambda P:smax(B(P,0)*.7+B(P,1)*.3-.007,-(np.sqrt((P[...,0]/.066)**2+((P[...,1]-(e[1]-.030))/.092)**2)-1)*.07,.006); bh=hx('#1d120c'); C.append(Comp('hair',lambda P:np.maximum(hr(P),e[1]+.02-P[...,1]),(-.1,e[1],-.02),(.1,e[1]+.14,.2),h=.0024,tris=900,over=False,cull=False,disp=lambda P,N:.003*(ridge(P,(190,30,60),3,1.4)-.5),col=lambda P,N,k_,d:(bh*(.5+1.1*noise(P,(500,40,120),12))[:,None],np.full(len(P),.8),np.zeros(len(P))),w=rigid(head=1)))
    def sh(P):
        q=P+(np.stack([noise(P,8,s) for s in(4,5,6)],-1)-.5)*.02; d=tor(q,(0,1.462,-.004),.080,.030,1.1,1.0,.22); d=smin(d,tor(q,(0,1.425,.006),.104,.031,1.12,1.0,.30,.05),.02); Q=AX(P); a=np.arctan2(P[...,0],P[...,2]); low=1.22-.05*np.cos(2*a)+.02*np.sin(a*3); m=smax(smax(B(P,2)-.032-.022*ss(1.36,1.2,P[...,1]),low-P[...,1],.006),smax(Q[...,0]-.265,P[...,1]-1.42,.01),.01); return smin(d,m,.02)
    C.append(Comp('shawl',sh,(-.30,1.08,-.21),(.30,1.54,.24),h=.0028,tris=4800,disp=lambda P,N:.010*(ridge(P,(17,8,17),7,1.6)-.5)+.007*np.sin(np.arctan2(P[:,0],P[:,2])*10+5*noise(P,7,4))*ss(1.36,1.22,P[:,1])*.6,col=trimmed(shawl,cloth_('#a5763c',d=0),lambda P:.8*ss(.006,.004,np.abs(P[:,1]-(1.255-.05*np.cos(2*np.arctan2(P[:,0],P[:,2]))+.02*np.sin(np.arctan2(P[:,0],P[:,2])*3))))),w=lambda B_,P:weights(B_,P,.7)))
    sk=robe_sk(B,(.140,.122),(.29,.26),1.06,.02,1.1); up=lambda P:smax(smax(B(P,2)-.018,np.abs(P[...,0])-B.xb(P[...,1])-.03*ss(1.25,1.33,P[...,1]),.01),1.0-P[...,1],.01)
    robe=lambda P:smax(smin(up(P),smax(sk(P),P[...,1]-1.08,.01),.04),np.maximum(.014-P[...,1],P[...,1]-1.44),.006)
    C.append(Comp('robe',robe,(-.32,0,-.29),(.32,1.48,.29),h=.0033,tris=6500,disp=lambda P,N:pleat(22,.013,1.0,.4)(P,N)+tfolds(B,.9,1.0)(P,N)*ss(.92,1.05,P[:,1]),col=trimmed(tan,cloth_('#4a3323',d=.4),lambda P:.85*np.maximum(ss(.006,.004,np.abs(P[:,1]-.10)),ss(.012,.009,np.abs(P[:,1]-.075)))),w=lambda B_,P:weights(B_,P,.6*ss(1.2,1.3,P[:,1]),True)))
    C.append(Comp('sleeve',wide_sleeve(B,.085,.014,.47),(.10,.72,-.17),(.50,1.48,.18),h=.0028,tris=3000,mirror=True,disp=lambda P,N:folds(B,1.25)(P,N),col=trimmed(tan,cloth_('#4a3323',d=.1),lambda P:.85*ss(.445,.449,B.ta(P)))))
    C.append(Comp('hand',lambda P:smax(B(P,0),.42-B.ta(P),.004),(.32,.66,-.03),(.50,.95,.2),h=.0018,tris=2600,mirror=True,over=False,col=lambda P,N,k_,d:(hx(sk_)*(.8+.35*fbm(P,60,3))[:,None]*np.clip(1+k_*2,.6,1.15)[:,None],np.full(len(P),.6),np.zeros(len(P)))))
    el=lambda P:(np.hypot(P[...,0]/.170,(P[...,2]-.010)/.150)-1)*.15
    def belt(P): return np.minimum(np.minimum(smax(el(P)-.004,np.abs(P[...,1]-1.045)-.026,.005),smax(el(P)-.012,np.abs(P[...,1]-1.005-.16*P[...,0])-.013,.004)),np.minimum(box(P,(.175,.90,.05),(.034,.085,.075),.014,rot(0,.15,-.12)),box(P,(.183,.945,.052),(.034,.045,.080),.012,rot(0,.15,-.12))))
    C.append(Comp('belt',belt,(-.20,.78,-.18),(.25,1.09,.19),h=.0025,tris=1500,disp=lumps(.001,45),col=leather_('#4a2f1c',rough=.55,d=.1),w=lambda B_,P:weights(B_,P,0,True)))
    def tubes(P):
        d=9.
        for i,(x,z,t) in enumerate(((-.175,.04,.10),(-.180,-.005,-.06))): d=np.minimum(d,cap(P,(x,1.03,z),(x-.035,.80,z+t*.5),.022))
        return d
    C.append(Comp('scrolls',tubes,(-.27,.75,-.09),(-.12,1.08,.16),h=.0022,tris=700,disp=lambda P,N:groove((P[:,1]*14)%1-.5,.05,-.003),col=metal_(hexc='#7a5526',wear='#d9b070',rough=.42,d=.05),w=rigid(hips=.85,hp=.15)))
    C.append(Comp('boot',lambda P:smax(B(P,2)-.013,P[...,1]-.14,.006),(.06,-.02,-.14),(.24,.16,.16),h=.003,tris=500,mirror=True,col=leather_('#2f1e13',d=.4),cull=False))
    return B,C
