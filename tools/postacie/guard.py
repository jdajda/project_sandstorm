from parts import *
def guard():
    B=Body('male',1.09,curl=(75,70)); B.hs=1; J=B.J; y=B.y; C=[]; ST=dict(hexc='#5b5650',rough=.43,d=.15,wear='#a89c8a'); DK=dict(hexc='#2c2927',rough=.5,d=.15)
    rib=lambda P,N:.0016*np.sin(P[:,1]*620)*1+.001*np.sin(P[:,1]*620)
    under=lambda P:smax(B(P,1)-.009,np.maximum(P[...,1]-1.56,np.maximum(.33-P[...,1],B.ta(P)*(P[...,0]>.25)-.47)),.006)
    C.append(Comp('under',lambda P:under(AX(P)),(-.45,.31,-.17),(.45,1.58,.2),h=.003,tris=4200,disp=lambda P,N:rib(P,N)*.8+folds(B,.5)(P,N)*(np.abs(P[:,0])>.22),col=cloth_('#26221f',rough=.8,d=.25,var=.3)))
    # napiersnik
    def cui(P): Q=AX(P); d=smin(B(P,2)-.034,ell(P,(0,1.33,.055),(.165,.13,.115)),.05); low=1.125+.06*ss(.02,.15,Q[...,0])*(P[...,2]>0)-.0; return smax(smax(smax(d,Q[...,0]-(B.xb(P[...,1])-.004),.012),low-P[...,1],.008),P[...,1]-1.505+.35*np.maximum(np.abs(P[...,2])-.02,0)*0,.012)
    def cd(P,N):
        Q=AX(P); f=P[:,2]>0; r=.0045*ss(.0,.003,.030-np.abs(Q[:,0]-.0))*f; e=np.abs(P[:,1]-1.40+.55*Q[:,0]); v=np.abs(P[:,1]-1.20-.45*Q[:,0]); return r+groove(np.where(f,e,1),.0022,.0045)+groove(np.where(f,v,1),.0022,.0045)+groove(np.where(~f,Q[:,0]-.075,1),.0025,.005)+groove(np.where(~f,P[:,1]-1.33,1),.0025,.005)+lumps(.0007,22)(P,N)
    C.append(Comp('cuirass',cui,(-.22,1.08,-.20),(.22,1.54,.24),h=.0025,tris=2400,disp=cd,col=metal_(**ST)))
    def ab(P): Q=AX(P); d=9.
    def ab(P):
        d=B(P,2)-.026-.006*((( (P[...,1]-.985)/.052)%1)); return smax(smax(d,np.abs(P[...,1]-1.075)-.085,.006),np.abs(P[...,0])-B.xb(P[...,1])+.002,.006)
    C.append(Comp('abdomen',ab,(-.23,.97,-.19),(.23,1.18,.2),h=.0025,tris=1300,disp=lambda P,N:groove(((P[:,1]-.985)/.052)%1-.02,.06,.003),col=metal_(**DK)))
    C.append(Comp('belt',lambda P:np.minimum(band(B,1.005,.026,.040)(P),np.minimum(box(P,(0,1.005,.182),(.045,.034,.014),.006),np.minimum(box(P,(.19,.985,.02),(.022,.05,.04),.01),box(P,(-.19,.985,.02),(.022,.05,.04),.01)))),(-.26,.92,-.22),(.26,1.05,.22),h=.0025,tris=900,col=leather_('#251c16',rough=.5),w=rigid(hips=1)))
    # plyty bioder
    def tas(P):
        Q=AX(P); d=B(P,2)-.042-.05*np.maximum(1.0-P[...,1],0); a=np.arctan2(Q[...,0],P[...,2]); s=np.minimum(np.minimum(np.abs(a)-.36,np.abs(a-1.25)-.38),np.abs(a-2.75)-.40)*.17; return smax(smax(d,-(d+.012),.003),smax(s,np.abs(P[...,1]-.90-.02*np.cos(a*2))-.095,.012),.004)
    C.append(Comp('tasset',tas,(-.30,.76,-.27),(.30,1.03,.27),h=.0028,tris=1500,disp=lambda P,N:groove(P[:,1]-.94,.0022,.004)+lumps(.0008,20)(P,N),col=metal_(**ST),w=lambda B_,P:rigid(hips=.72,hp=.28)(B_,P)))
    # naramienniki: trzy zachodzace lamele
    s=J['sh']; ad=(J['el']-s)/np.linalg.norm(J['el']-s); ad=ad.astype(F)
    def pau(P):
        D=(P-s.astype(F))@ad; d=9.
        for i,(o,r) in enumerate(((-.0,.098),(.045,.092),(.085,.084))):
            c=s+ad*o*.9+np.array([.012,.012-.002*i,.0]); e=ell(P,c,(r,r*1.02,r*1.12)); lo=D-(o+.028); up=(o-.075)-D; d=np.minimum(d,smax(smax(e,-(e+.010),.002),smax(lo,up if i else -9.+0*D,.004),.003))
        return smax(d,(B.xb(P[...,1])-.055)-P[...,0],.005)
    C.append(Comp('pauldron',pau,(.10,1.20,-.15),(.38,1.60,.15),h=.0022,tris=1900,mirror=True,disp=lumps(.0008,24),col=metal_(**ST),w=rigid(sh=.62,chest=.38)))
    C.append(Comp('uarm',lambda P:smax(B(P,1)-.020,np.abs(B.ta(P)-.20)-.045,.006),(.2,1.1,-.12),(.42,1.35,.12),h=.0025,tris=600,mirror=True,disp=lumps(.0008,24),col=metal_(**DK),w=rigid(sh=1)))
    el=J['el']; C.append(Comp('elbow',lambda P:smax(ell(P,el+np.array([.012,0,-.018]),(.058,.062,.058)),-(P[...,0]*.5-P[...,2]-(el[0]*.5-el[2])+.002),.006),(.2,1.0,-.12),(.44,1.3,.08),h=.0022,tris=500,mirror=True,col=metal_(**ST),w=rigid(sh=.5,el=.5)))
    C.append(Comp('vambrace',lambda P:smin(smax(B(P,1)-.024,np.abs(B.ta(P)-.445)-.088,.006),smax(B(P,1)-.031,smax(np.abs(B.ta(P)-.45)-.06,P[...,2]-P[...,0]*.0-.045,.005),.005),.004),(.28,.88,-.08),(.50,1.15,.16),h=.0022,tris=1000,mirror=True,disp=lambda P,N:groove(np.abs(B.ta(AX(P))-.445)-.074,.002,.0035)+lumps(.0007,24)(P,N),col=metal_(**ST),w=rigid(el=1)))
    C.append(Comp('glove',lambda P:smax(B(P,0)-.005,.50-B.ta(P),.004),(.36,.68,.0),(.54,.98,.24),h=.002,tris=2400,mirror=True,disp=lumps(.0008,120),col=leather_('#1c1714',d=.12)))
    # nogi
    def lt(P): a=J['hp']; d=(J['kn']-a); L=np.linalg.norm(d); return ((P-a.astype(F))@(d/L).astype(F))
    C.append(Comp('thigh',lambda P:smax(smax(B(P,1)-.030,np.abs(lt(P)-.235)-.125,.008),smax(-(P[...,2]+.055+.35*(P[...,0]-.12)),np.maximum(.035-P[...,0],P[...,0]-.30),.01),.008),(.02,.50,-.13),(.28,.92,.2),h=.0026,tris=1000,mirror=True,disp=lambda P,N:groove(np.abs(lt(AX(P))-.235)-.10,.0022,.004)+groove(P[:,2]-.03+0*P[:,1],.0022,.003)+lumps(.0008,20)(P,N),col=metal_(**ST),w=rigid(hp=1)))
    kp=J['kn']+np.array([0,0,.035]); C.append(Comp('knee',lambda P:smax(np.minimum(ell(P,kp,(.070,.080,.072)),smax(ell(P,kp+[0,.045,-.002],(.066,.075,.066)),-(P[...,1]-kp[1]-.03),.004)),-(P[...,2]-J['kn'][2]+.0),.008),(.05,.40,-.04),(.26,.68,.14),h=.0022,tris=700,mirror=True,disp=lambda P,N:groove(P[:,0]-kp[0],.003,-.003)*1+lumps(.0007,24)(P,N),col=metal_(**ST),w=rigid(kn=.6,hp=.4)))
    C.append(Comp('greave',lambda P:smin(smax(B(P,2)-.026,np.abs(P[...,1]-.30)-.155,.008),smax(cap(P,(.158,.43,-.005),(.183,.17,-.028),.030),np.abs(P[...,1]-.30)-.15,.006),.02),(.08,.12,-.17),(.28,.48,.08),h=.0026,tris=1100,mirror=True,disp=lambda P,N:groove(np.abs(P[:,1]-.30)-.135,.0022,.004)+groove(P[:,2]+.055,.0022,.003)+lumps(.0008,20)(P,N),col=metal_(hexc='#5b5650',rough=.44,d=.45,y1=.5,wear='#a89c8a'),w=rigid(kn=1)))
    def bt(P):
        z=P.copy(); z[...,1]=np.maximum(z[...,1],.045); toe=B(z,2)-.017; return smax(np.where(P[...,1]<.045,np.maximum(toe,.0-P[...,1]),B(P,2)-.017),P[...,1]-.19,.006)
    C.append(Comp('boot',bt,(.09,-.004,-.15),(.31,.21,.15),h=.0026,tris=1300,mirror=True,disp=lambda P,N:groove((((P[:,2]-.3*P[:,1])*26)%1-.5)/26,.0025,.004)*(P[:,1]>.03)+groove(P[:,1]-.026,.002,.004),col=metal_(hexc='#35312e',rough=.55,d=.6,y1=.3)))
    # helm
    hc=np.array([0,1.705,.050])
    def hel(P):
        Q=AX(P); d=smin(ell(P,hc,(.112,.135,.138)),smax(ell(P,(0,1.63,.052),(.104,.13,.132)),1.545-P[...,1]-.25*np.maximum(P[...,2]-.0,0)*-1+0,.012),.03)      # czaszka i oslona szczeki
        d=smin(d,smax(ell(P,(0,1.60,.115),(.066,.085,.088)),1.545-P[...,1],.01),.03)                                                         # maska
        d=smin(d,smax(np.abs(P[...,0])-.011,np.maximum(np.hypot((P[...,1]-1.70),(P[...,2]-.035))-.168,-(P[...,1]-1.70+.4*(P[...,2]-.04)) ),.006),.012)       # grzebien
        d=np.minimum(d,smax(ell(P,(0,1.715,.050),(.121,.05,.148)),smax(np.abs(P[...,1]-1.722-.10*P[...,2])-.013,-P[...,2]-.02,.004),.004))             # okap nad szczelina
        d=smax(d,-box(P,(0,1.690,.19),(.082,.0105,.05),.004),.003)
        for k in(-1,0,1): d=smax(d,-box(P,(k*.017,1.600+abs(k)*.004,.205),(.0035,.026,.03),.002),.002)
        return np.minimum(d,ell(Q,(.114,1.675,.045),(.016,.034,.034)))
    C.append(Comp('helmet',hel,(-.14,1.52,-.15),(.14,1.90,.24),h=.0018,tris=3600,disp=lambda P,N:groove(np.where(np.abs(P[:,0])>.05,P[:,2]-.02,1),.0018,.003)*(P[:,1]<1.70)+groove(np.abs(P[:,0])-.052,.0016,.0025)*(P[:,2]<.02)+lumps(.0006,26)(P,N),col=metal_(hexc='#5f5a54',rough=.38,d=.1,wear='#b3a794'),w=rigid(head=1),uv=1.5))
    C.append(Comp('visor',lambda P:ell(P,(0,1.69,.055),(.090,.05,.112)),(-.1,1.62,.0),(.1,1.76,.19),h=.003,tris=250,sub=0,col=lambda P,N,k,d:(np.tile(np.array([.006,.005,.005],F),(len(P),1)),np.full(len(P),.15),np.zeros(len(P))),w=rigid(head=1),uv=.4,cull=False))
    C.append(Comp('gorget',lambda P:smax(smax(tor(P,(0,1.50,-.002),(.098),.034,1.08,1.0,.16),-9.+0*P[...,0],.01),9*0-1.+0*P[...,0],.01),(-.17,1.43,-.17),(.17,1.58,.17),h=.0025,tris=700,col=metal_(**DK),w=rigid(chest=1)))
    trim=lambda P:np.minimum(np.minimum(box(P,(0,1.36,.190),(.013,.034,.010),.004,rot(-.10)),box(P,(0,1.36,.190),(.034,.010,.008),.003,rot(-.10))),smax(np.abs(P[...,0])-.005,np.maximum(np.hypot(P[...,1]-1.70,P[...,2]-.035)-.172,-(P[...,1]-1.74)),.002))
    C.append(Comp('trim',trim,(-.05,1.31,-.16),(.05,1.90,.23),h=.0018,tris=700,col=metal_(**GOLD),w=lambda B_,P:np.eye(16)[np.where(P[:,1]>1.55,3,2)]))
    C.append(Comp('pack',lambda P:np.minimum(np.minimum(box(P,(0,1.30,-.175),(.105,.115,.040),.014),cap(P,(-.065,1.19,-.205),(-.065,1.40,-.205),.026)),cap(P,(.065,1.19,-.205),(.065,1.40,-.205),.026)),(-.13,1.14,-.25),(.13,1.45,-.11),h=.0025,tris=900,disp=lambda P,N:groove(np.abs(P[:,1]-1.3)-.07,.003,.004),col=metal_(**DK),w=rigid(chest=1)))
    o=np.array([2.,1,0],F)
    def rf(P):
        p=P-o; d=box(p,(0,.018,.06),(.022,.036,.20),.007); d=np.minimum(d,box(p,(0,.012,-.19),(.017,.040,.075),.010)); d=np.minimum(d,box(p,(0,-.055,-.005),(.0145,.055,.021),.007,rot(.25))); d=np.minimum(d,box(p,(0,-.045,.115),(.013,.05,.026),.005,rot(-.12))); d=np.minimum(d,cap(p,(0,.020,.2),(0,.020,.50),.0115)); d=np.minimum(d,cap(p,(0,.020,.25),(0,.020,.40),.0195)); d=np.minimum(d,cap(p,(0,.020,.505),(0,.020,.555),.017)); d=np.minimum(d,cap(p,(0,.075,-.02),(0,.075,.12),.015)); d=np.minimum(d,box(p,(0,.058,.05),(.007,.012,.045),.002)); d=np.maximum(d,-cap(p,(0,.020,.52),(0,.020,.60),.009))
        for i in range(5): d=np.maximum(d,-box(np.abs(p-[0,.020,0])*[1,1,1],(.02,0,.262+i*.028),(.012,.006,.007),.002))
        return d
    C.append(Comp('gun',rf,o+[-.05,-.13,-.29],o+[.05,.11,.59],h=.0019,tris=1500,col=metal_('#35312d',rough=.42),uv=1.0,off=o,sub=0))
    return B,C
