import bpy, numpy as np, math, json, struct, time, os, openvdb
F=np.float32; HERE=os.path.dirname(os.path.abspath(__file__))+'/'; T0=time.time()
def log(*a): print('##',f'{time.time()-T0:5.1f}s',*a,flush=True)
def hx(c): c=np.array([int(c[i:i+2],16)/255 for i in(1,3,5)]); return np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4).astype(F)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def mix(a,b,t): t=np.asarray(t)[...,None] if np.ndim(a)>0 and np.ndim(t)>0 else t; return a+(b-a)*t
# ---------- szum
_r=np.random.default_rng(7); _T=_r.random(65536).astype(F)
def _h(i,j,k): return _T[(i*73856093 ^ j*19349663 ^ k*83492791)&65535]
def noise(P,f=1,seed=0):
    p=P*np.asarray(f,F)+seed*17.31+100; i=np.floor(p).astype(np.int64); u=(p-i).astype(F); u=u*u*u*(u*(u*6-15)+10); x,y,z=i[...,0],i[...,1],i[...,2]; a,b,c=u[...,0],u[...,1],u[...,2]; o=0
    for dx,wx in((0,1-a),(1,a)):
        for dy,wy in((0,1-b),(1,b)):
            for dz,wz in((0,1-c),(1,c)): o=o+_h(x+dx,y+dy,z+dz)*wx*wy*wz
    return o
def fbm(P,f=1,seed=0,o=3): return sum(noise(P,np.asarray(f)*2.03**i,seed+i*3)*.5**i for i in range(o))/sum(.5**i for i in range(o))
def ridge(P,f,seed=0,k=2): 
    w=P+(np.stack([noise(P,9,seed+s) for s in(1,2,3)],-1)-.5)*.05; return (1-np.abs(2*noise(w,f,seed)-1))**k
# ---------- operacje na polach odleglosci
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def ln(P): return np.sqrt((P*P).sum(-1))
def box(P,c,s,r=.006,R=None):
    q=P-np.asarray(c,F); q=q@np.asarray(R,F) if R is not None else q; q=np.abs(q)-(np.asarray(s,F)-r); return ln(np.maximum(q,0))+np.minimum(q.max(-1),0)-r
def ell(P,c,s): s=np.asarray(s,F); q=(P-np.asarray(c,F))/s; k=ln(q); return (k-1)*s.min() if s.max()/s.min()<1.05 else k*(k-1)/np.maximum(ln(q/s),1e-6)
def cap(P,a,b,r,r2=None): a=np.asarray(a,F); d=np.asarray(b,F)-a; t=np.clip(((P-a)@d)/(d@d),0,1); return ln(P-a-t[...,None]*d)-(r if r2 is None else r+(r2-r)*t)
def tor(P,c,R,r,sx=1,sz=1,rx=0,rz=0):
    q=(P-np.asarray(c,F))@rot(rx,0,rz).astype(F); return np.hypot(np.hypot(q[...,0]/sx,q[...,2]/sz)-R,q[...,1])-r
def rot(x=0,y=0,z=0):
    cx,sx,cy,sy,cz,sz=math.cos(x),math.sin(x),math.cos(y),math.sin(y),math.cos(z),math.sin(z)
    return np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])
def AX(P): Q=P.copy(); Q[...,0]=np.abs(Q[...,0]); return Q
# ---------- cialo bazowe
class Body:
    def __init__(s,sex,S,curl=(70,45)):
        d=np.load(HERE+f'{sex}3.npz'); g=lambda v:np.stack([v[...,0],v[...,2],-v[...,1]],-1)*S
        s.S=S; s.v=g(d['v'].astype(float)); s.q=d['q']; s.uv=d['uv'].reshape(-1,4,2); s.eyes=[g(d['eyeL']),g(d['eyeR'])]
        J=dict(male=dict(sh=(.185,1.33,-.012),el=(.303,1.075,-.003),ha=(.376,.87,.066),kn_=(.41,.785,.105),hp=(.093,.87,0),kn=(.133,.47,-.012),ft=(.172,.1,-.06)),
               female=dict(sh=(.165,1.30,-.008),el=(.268,1.03,-.022),ha=(.342,.85,.028),kn_=(.385,.765,.07),hp=(.085,.86,0),kn=(.108,.47,-.005),ft=(.123,.1,-.045)))[sex]
        s.J={k:np.array(v)*S for k,v in J.items()}; k=s.k=S if sex=='male' else S*.975
        s.y=lambda y:y*k      # wysokosci podawane w skali meskiej bazy
        # zgiecie palcow: ciagly luk za kostkami
        h=s.J['ha']; a=s.J['kn_']-h; a/=np.linalg.norm(a)
        for sg,deg in((-1,curl[0]),(1,curl[1])):
            V=s.v*[sg,1,1]; t=(V-s.J['kn_'])@a; m=(V[:,0]>.3*S)&(t>-.008)&(V[:,1]<.86*S); L=.085*S; ax=np.array([0,0,1.]); ax-=a*(ax@a); ax/=np.linalg.norm(ax); inn=np.cross(ax,a); inn*=np.sign(inn@[-1,0,0])
            p=V[m]-s.J['kn_']; tt=np.maximum(t[m]+.008,0); K=math.radians(deg)/L; ph=np.minimum(tt,L)*K; w=p@inn; z=p@ax; r=1/K
            A=np.where(tt>0,np.sin(ph)*(r-w)-.008,t[m]); I=np.where(tt>0,r-np.cos(ph)*(r-w),w); ov=np.maximum(tt-L,0); A+=ov*np.cos(ph); I+=ov*np.sin(ph)
            V[m]=s.J['kn_']+A[:,None]*a+I[:,None]*inn+z[:,None]*ax; s.v=V*[sg,1,1]
        h=s.h=.004; s.o=np.array([-.62,-.06,-.26]); n=np.array([310,500,150]); T=openvdb.createLinearTransform(h)
        gr=openvdb.FloatGrid.createLevelSetFromPolygons((s.v-s.o).astype(F),quads=s.q.astype(np.uint32),transform=T,halfWidth=22); A=np.empty(n,F); gr.copyToArray(A); s.f=[A]
        for r in(2,5): s.f.append(blur(A,r))
        log('cialo',sex)
    def __call__(s,P,l=1):
        q=((P-s.o)/s.h).astype(F); A=s.f[l]; n=np.array(A.shape); q=np.clip(q,0,n-1.001); i=q.astype(np.int32); u=q-i; st=np.array([n[1]*n[2],n[2],1]); b=i@st; R=A.ravel(); a,c,d=u[...,0],u[...,1],u[...,2]
        g=lambda o:R[b+o]*(1-d)+R[b+o+1]*d
        return (g(0)*(1-c)+g(st[1])*c)*(1-a)+(g(st[0])*(1-c)+g(st[0]+st[1])*c)*a
    def xb(s,y): return np.interp(y/s.k,[.7,1.0,1.16,1.33,1.45],[.27,.215,.186,.168,.165]).astype(F)*s.S
    def arm(s,P): return P[...,0]-s.xb(P[...,1])       # >0 to ramie (strona L)
    def ta(s,P):  # odleglosc wzdluz reki od barku; nadgarstek = la
        a,b,c=s.J['sh'],s.J['el'],s.J['ha']; l=np.linalg.norm(b-a); d=(b-a)/l; e=(c-b)/np.linalg.norm(c-b); t1=(P-a)@d.astype(F); t2=(P-b)@e.astype(F); return np.where(np.abs(P[...,0])<s.xb(P[...,1])-.06*ss(1.18,1.30,P[...,1]/s.k),-1.,np.where(t1+t2-l>0 ,np.where(t2>0,l+t2,np.minimum(t1,l)),np.minimum(t1,l)))
    def surf(s,ang,y,off,l=2):   # punkt na powierzchni tulowia pod katem
        d=np.array([math.sin(ang),0,math.cos(ang)]); r=np.linspace(0,.4,400); P=(np.array([0,y,0])+d*r[:,None]).astype(F); f=s(P,l)-off; i=np.where(f<0)[0][-1]; return P[i],rot(0,ang)
def blur(A,r,n=2):
    A=A.copy()
    for _ in range(n):
        for ax in range(3):
            B=np.moveaxis(A,ax,0); C=np.cumsum(np.pad(B,((r+1,r),(0,0),(0,0)),'edge'),0,dtype=np.float64); A=np.moveaxis(((C[2*r+1:]-C[:-2*r-1])/(2*r+1)).astype(F),0,ax)
    return A
# ---------- siatki
def mesh_sdf(f,lo,hi,h):
    lo=np.array(lo,float); n=np.ceil((np.array(hi)-lo)/h).astype(int)+1; D=np.empty(n,F); ys=(lo[1]+np.arange(n[1])*h).astype(F); zs=(lo[2]+np.arange(n[2])*h).astype(F)
    st=max(1,int(1.5e6//(n[1]*n[2])))
    for i in range(0,n[0],st):
        xs=(lo[0]+np.arange(i,min(i+st,n[0]))*h).astype(F); P=np.stack(np.meshgrid(xs,ys,zs,indexing='ij'),-1); D[i:i+st]=f(P)
    D[0]=D[-1]=np.maximum(D[0],h); 
    for a in(1,2): B=np.moveaxis(D,a,0); B[0]=np.maximum(B[0],h); B[-1]=np.maximum(B[-1],h)
    g=openvdb.FloatGrid(background=h*3); g.copyFromArray(np.clip(D,-3*h,3*h)); v,q=g.convertToQuads(isovalue=0); v=v*h+lo
    return v.astype(float),q.astype(np.int64)
def normals(v,q):
    a=np.cross(v[q[:,2]]-v[q[:,0]],v[q[:,3]]-v[q[:,1]]) if q.shape[1]==4 else np.cross(v[q[:,1]]-v[q[:,0]],v[q[:,2]]-v[q[:,0]])
    N=np.stack([sum(np.bincount(q[:,k],a[:,c],len(v)) for k in range(q.shape[1])) for c in range(3)],1); return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
def edges(q): m=q.shape[1]; e=np.sort(np.concatenate([q[:,[i,(i+1)%m]] for i in range(m)]),1); return e
def lap(v,q):
    e=edges(q); i=np.concatenate([e[:,0],e[:,1]]); j=np.concatenate([e[:,1],e[:,0]]); c=np.bincount(i,minlength=len(v)); return np.stack([np.bincount(i,v[j,k],len(v)) for k in range(3)],1)/np.maximum(c,1)[:,None]-v
def subdiv(v,q):
    e=edges(q); n=len(v); u,inv=np.unique(e[:,0]*n+e[:,1],return_inverse=True); mid=(v[u//n]+v[u%n])/2; F0=len(q); E=[inv[i*F0:(i+1)*F0]+n for i in range(4)]; c=np.arange(F0)+n+len(u)
    V=np.concatenate([v,mid,v[q].mean(1)]); Q=np.concatenate([np.stack([q[:,i],E[i],c,E[i-1]],1) for i in range(4)]); return V,Q
def bmesh_(name,v,q,smooth=True):
    m=bpy.data.meshes.new(name); m.vertices.add(len(v)); m.vertices.foreach_set('co',v.astype(F).ravel()); k=q.shape[1]; m.loops.add(q.size); m.loops.foreach_set('vertex_index',q.astype(np.int32).ravel()); m.polygons.add(len(q)); m.polygons.foreach_set('loop_start',np.arange(0,q.size,k,dtype=np.int32)); 
    m.update(calc_edges=True); m.polygons.foreach_set('use_smooth',np.ones(len(q),bool)); o=bpy.data.objects.new(name,m); bpy.context.scene.collection.objects.link(o); return o
class Comp:
    """f: pole odleglosci, disp(P,N): faldy, col(P,N,curv,d)->(rgb,rough,metal), w: wagi kosci"""
    def __init__(s,name,f,lo,hi,h=.0025,tris=2000,disp=None,col=None,w=None,mirror=False,uv=1,sub=1,raw=None,cull=True,off=None,over=True):
        s.over=over; s.luv=raw[2] if raw and len(raw)>2 else None; raw=raw[:2] if raw else None
        s.name,s.f,s.tris,s.w,s.uv,s.cull,s.off=name,f,tris,w,uv,cull,off; s.mirror=mirror; s.args=(name,f,lo,hi,h,disp,col,mirror,sub,raw)
    def make(s):
        name,f,lo,hi,h,disp,col,mirror,sub,raw=s.args
        v,q=raw if raw else mesh_sdf(f,lo,hi,h)
        if not len(v): raise Exception('pusto '+name)
        if not raw: v=v+lap(v,q)*.5
        def dd(v,q):
            if disp is None: return v,np.zeros(len(v))
            N=normals(v,q); d=np.asarray(disp(v.astype(F),N.astype(F)),float)*np.ones(len(v)); return v+N*d[:,None],d
        a,_=dd(v,q); s.lo_v,s.lo_q=a,q
        for _ in range(sub if not raw else 0): v,q=subdiv(v,q); v=v+lap(v,q)*.5
        P0=v; v,d=dd(v,q); N=normals(v,q); L=lap(v,q); L=L+lap(L,q)*.5; ed=np.median(np.linalg.norm(v[q[:,0]]-v[q[:,1]],axis=1)); curv=-(L*N).sum(1)/ed      # >0 wypukle
        c,r,m=col(v.astype(F),N.astype(F),curv.astype(F),d.astype(F)); o=np.ones(len(v),F); s.v,s.q=v,q; s.c=np.clip(np.asarray(c)*o[:,None],0,1).astype(F); s.rm=np.stack([o,np.clip(r*o,.05,1),np.clip(m*o,0,1)],1).astype(F)
        if mirror:
            M=np.array([-1,1,1]); n=len(s.v); s.q=np.concatenate([s.q,s.q[:,::-1]+n]); s.v=np.concatenate([s.v,s.v*M]); s.c=np.tile(s.c,(2,1)); s.rm=np.tile(s.rm,(2,1)); n=len(s.lo_v); s.lo_q=np.concatenate([s.lo_q,s.lo_q[:,::-1]+n]); s.lo_v=np.concatenate([s.lo_v,s.lo_v*M])
        log(name,'gesta',len(s.v),'krzywizna 5/95%',np.percentile(curv,[5,95]).round(3))
# ---------- wagi
BN=['hips','spine','chest','head']+[a+b for b in 'RL' for a in('sh','el','ha','hp','kn','ft')]; BI={n:i for i,n in enumerate(BN)}
def weights(B,P,arm=1.,skirt=False):
    n=len(P); W=np.zeros((n,16)); J=B.J; k=B.k; y=P[:,1]; left=P[:,0]>=0; Q=np.abs(P[:,0:1]); Q=np.concatenate([Q,P[:,1:]],1)
    q=Q[:,0]-B.xb(y); wd=np.interp(y/k,[1.14,1.26,1.34],[.008,.03,.055]); a=ss(-wd,wd,q)*arm*(y>.6*k)*np.where((y<1.0*k)&(Q[:,0]<.27*k),0,1)
    def al(p,c,a0,b0,w): d=b0-a0; d=d/np.linalg.norm(d); return ss(-w,w,(p-c)@d)
    e=al(Q,J['el'],J['sh'],J['ha'],.04); h=al(Q,J['ha'],J['el'],J['kn_'],.018); kn=al(Q,J['kn'],J['hp'],J['ft'],.05); ft=1-ss(J['ft'][1]-.0,J['ft'][1]+.055,y)
    hd=ss(1.445*k,1.50*k,y-(P[:,2])*.25); ch=ss(1.10*k,1.22*k,y); sp=ss(.94*k,1.04*k,y); lg=1-ss(.80*k,.92*k,y)
    if skirt: lg=.62*(1-ss(.25*k,.95*k,y)); kn=kn*0; ft=ft*0
    lw=.12 if skirt else np.interp(y/k,[.70,.78,.9],[.004,.02,.05]); sL=ss(-lw,lw,P[:,0])
    t=1-a; W[:,3]=t*hd; r=t*(1-hd); W[:,2]=r*ch; r=r*(1-ch); W[:,1]=r*sp; r=r*(1-sp); W[:,0]=r*(1-lg); r=r*lg
    for s,sd,lr in(('R',1-sL,~left),('L',sL,left)):
        A=a*lr; W[:,BI['sh'+s]]=A*(1-e); W[:,BI['el'+s]]=A*e*(1-h); W[:,BI['ha'+s]]=A*e*h; g=r*sd; W[:,BI['hp'+s]]=g*(1-kn); W[:,BI['kn'+s]]=g*kn*(1-ft); W[:,BI['ft'+s]]=g*kn*ft
    return W
def rigid(**kw):    # wagi stale; nazwa bez strony -> strona wg x
    def f(B,P):
        W=np.zeros((len(P),16))
        for n,v in kw.items():
            if n in BI: W[:,BI[n]]+=v
            else:
                for s,m in(('R',P[:,0]<0),('L',P[:,0]>=0)): W[m,BI[n+s]]+=v
        return W
    return f
# ---------- skladanie, wypalanie, GLB
def build(kind,B,comps,size=2048,out='.',preview=True,q=88):
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4) as ex: list(ex.map(lambda c:c.make(),comps))
    log('siatki gotowe')
    sc=bpy.context.scene
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for c in comps:
        if (kind,c.name) in {('hero','knee'),('hero','mantle'),('guard','knee'),('guard','elbow'),('guard','pauldron'),('guard','tasset')}: c.over=False
    fs=[(c.name,c.f,c.mirror) for c in comps if c.f is not None and c.over and c.off is None]; mats={}; LO=[]; HI=[]
    ne=bpy.data.materials.new('emit'); ne.use_nodes=True; ne.cycles.emission_sampling='NONE'; sc.cycles.use_light_tree=False; nt=ne.node_tree; nt.nodes.clear(); at=nt.nodes.new('ShaderNodeAttribute'); em=nt.nodes.new('ShaderNodeEmission'); ou=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(at.outputs['Color'],em.inputs[0]); nt.links.new(em.outputs[0],ou.inputs[0])
    imgs={n:bpy.data.images.new(n,size,size,alpha=True,float_buffer=False,is_data=n!='col') for n in('col','rm','nor','ao')}
    for i in imgs.values(): i.generated_color=(.5,.5,1,0) if i.name.startswith('nor') else (.2,.15,.1,0) if i.name=='col' else (1,.8,0,0)
    for c in comps:
        # niska siatka: usun to, co gleboko pod innymi warstwami
        o=bmesh_(c.name,c.lo_v,c.lo_q)
        if c.luv is not None: o.data.uv_layers.new(name='UVMap').data.foreach_set('uv',c.luv.astype(F).ravel())
        md=o.modifiers.new('d','DECIMATE'); md.ratio=min(1,c.tris/(len(c.lo_q)*2)); md.use_collapse_triangulate=True
        dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o)
        v=np.empty(len(me.vertices)*3,F); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); t=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',t); t=t.reshape(-1,3)
        uv=None
        if c.luv is not None: uv=np.empty(t.size*2,F); me.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,3,2)
        if c.cull and c.off is None and c.name not in('eyes',):
            deep=np.zeros(len(v),bool)
            for n,f,mir in fs:
                if n!=c.name: deep|=f(AX(v) if mir else v)<-.009
            kp=~deep[t].all(1); t=t[kp]; uv=uv[kp] if uv is not None else None
        u,t=np.unique(t,return_inverse=True); t=t.reshape(-1,3); v=v[u]; o=bmesh_(c.name,v,t)
        if uv is not None: o.data.uv_layers.new(name='UVMap').data.foreach_set('uv',uv.ravel())
        m=bpy.data.materials.new(c.name); m.use_nodes=True; o.data.materials.append(m); LO.append(o); c.nt=len(t); log('niska',c.name,c.nt)
    for c in comps:
        g=bmesh_(c.name+'_hi',c.v,c.q)
        for n,d in(('col',c.c),('rm',c.rm)): a=g.data.attributes.new(n,'FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.concatenate([d,np.ones((len(d),1),F)],1).ravel())
        g.data.materials.append(ne); HI.append(g)
    log('trojkaty',{c.name:c.nt for c in comps},sum(c.nt for c in comps))
    # UV: rozwiniecie na skladowa, skala, wspolne pakowanie
    act=lambda os:(bpy.ops.object.select_all(action='DESELECT'),[o.select_set(True) for o in os],setattr(bpy.context.view_layer.objects,'active',os[-1]))
    for o,c in zip(LO,comps):
        act([o])
        if c.luv is None: o.data.uv_layers.new(name='UVMap'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(80 if c.name in('hair','scarf','mantle','glove','hand','hood','shawl','beard','sleeve') else 62),island_margin=0,area_weight=.3); bpy.ops.object.mode_set(mode='OBJECT')
        log('uv',c.name)
        # skala wg rzeczywistej powierzchni
        n=len(o.data.loops); uv=np.empty(n*2,F); o.data.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,3,2); v=np.empty(len(o.data.vertices)*3,F); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3); t=np.empty(n,np.int32); o.data.loops.foreach_get('vertex_index',t); t=t.reshape(-1,3)
        A3=np.linalg.norm(np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]),axis=1).sum(); d1,d2=uv[:,1]-uv[:,0],uv[:,2]-uv[:,0]; A2=abs(d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0]).sum(); uv*=math.sqrt(A3/A2)*c.uv; o.data.uv_layers[0].data.foreach_set('uv',uv.ravel())
    act(LO); bpy.ops.object.join(); lo=bpy.context.view_layer.objects.active; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True,scale=True,margin_method='FRACTION',margin=3/size,shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT'); log('UV')
    order=[m.name for m in lo.data.materials]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.separate(type='MATERIAL'); bpy.ops.object.mode_set(mode='OBJECT'); LO=[]
    for c in comps: LO.append(next(o for o in sc.objects if o.type=='MESH' and not o.name.endswith('_hi') and o.data.materials and any(o.data.materials[p].name.split('.')[0]==c.name for p in {o.data.polygons[0].material_index})))
    sc.render.engine='CYCLES'; sc.cycles.samples=1; sc.cycles.use_denoising=False; bk=sc.render.bake; bk.use_selected_to_active=True; bk.cage_extrusion=.008; bk.max_ray_distance=.022; bk.use_clear=False; bk.margin=6; bk.margin_type='EXTEND'
    for o in LO:
        for sl in o.data.materials: 
            if not sl.node_tree.nodes.get('T'): n=sl.node_tree.nodes.new('ShaderNodeTexImage'); n.name='T'
            sl.node_tree.nodes.active=sl.node_tree.nodes['T']
    def target(im):
        for o in LO:
            for sl in o.data.materials: sl.node_tree.nodes['T'].image=im
    for x in LO+HI: x.hide_render=True
    for ps in('col','rm','nor'):
        target(imgs[ps]); at.attribute_name=ps
        for o,g,c in zip(LO,HI,comps): o.hide_render=False; fz=c.name in('hair','beard','hood','scarf','shawl'); bk.max_ray_distance=.05 if fz else .022; bk.cage_extrusion=.016 if fz else .008 if c.name!='eyes' else .001; g.hide_render=False; act([g,o]); bpy.ops.object.bake(type='NORMAL' if ps=='nor' else 'EMIT'); g.hide_render=True; o.hide_render=True
        log('wypalone',ps)
    for g in HI: bpy.data.objects.remove(g)
    for o in LO: o.hide_render=False
    bk.use_selected_to_active=False; sc.cycles.samples=20; w=sc.world or bpy.data.worlds.new('w'); sc.world=w; w.light_settings.distance=.25; target(imgs['ao'])
    for o in LO: act([o]); bpy.ops.object.bake(type='AO')
    log('wypalone ao')
    def fill(a):      # puste teksele dostaja kolor sasiadow
        L=[a[...,:3]*(m:=(a[...,3:]>.5).astype(F))]; Ms=[m]
        while L[-1].shape[0]>4: x,w=L[-1],Ms[-1]; f=lambda z:z[::2,::2]+z[1::2,::2]+z[::2,1::2]+z[1::2,1::2]; L.append(f(x)); Ms.append(f(w)); k=np.maximum(Ms[-1],1e-6); g=Ms[-1]>0; L[-1]=np.where(g,L[-1]/k,0); Ms[-1]=g.astype(F)
        o=L[-1]
        for x,w in zip(L[-2::-1],Ms[-2::-1]): u=o.repeat(2,0).repeat(2,1); o=np.where(w>0,x,u)
        a[...,:3]=o; a[...,3]=1; return a
    px={}
    for n,i in imgs.items(): a=np.empty(size*size*4,F); i.pixels.foreach_get(a); px[n]=a.reshape(size,size,4)
    log('puste teksele %',round(100*float((px['col'][...,3]<.5).mean())))
    for n in('col','rm','nor'): px[n]=fill(px[n])
    imgs['nor'].pixels.foreach_set(px['nor'].ravel())
    ao=px['ao'][...,0]; r=px['rm'].copy(); r[...,0]=.25+.75*ao; imgs['rm'].pixels.foreach_set(r.ravel()); c=px['col']; c[...,:3]*=(.62+.38*np.clip(ao*1.25,0,1))[...,None]; imgs['col'].pixels.foreach_set(c.ravel())
    sc.render.image_settings.file_format='WEBP'; sc.render.image_settings.color_mode='RGB'; blobs=[]; sc.view_settings.view_transform='Standard'
    for n in('col','nor','rm'):
        im=imgs[n]; sc.render.image_settings.quality=q if n!='nor' else min(q+5,95); p=f'{out}/{kind}_{n}.webp'; im.file_format='WEBP'; im.filepath_raw=p; im.save(quality=q if n!='nor' else min(q+5,95)); blobs.append(open(p,'rb').read())
    log('tekstury KB',[len(b)//1024 for b in blobs])
    export(kind,B,comps,LO,blobs,f'{out}/{kind}.glb')
def bind(B):
    J=B.J; Y={'hips':.96*B.hs,'spine':1.04*B.hs,'chest':1.24*B.hs,'head':1.54*B.hs}; G={n:(np.array([0,y,z]),np.eye(3)) for (n,y),z in zip(Y.items(),(0,-.005,-.01,.0))}
    def al(d):
        d=d/np.linalg.norm(d); a=np.array([0,-1,0.]); v=np.cross(a,d); c=a@d; K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
    for s,k in(('R',-1),('L',1)):
        m=np.array([k,1,1]); p={n:v*m for n,v in J.items()}
        for a,b in(('sh','el'),('el','ha'),('ha','kn_'),('hp','kn'),('kn','ft')): G[a+s]=(p[a],al(p[b]-p[a]))
        G['ft'+s]=(p['ft'],rot(0,math.radians(14)*k))
    par={'spine':'hips','chest':'spine','head':'chest'}
    for s in 'RL': par.update({'sh'+s:'chest','el'+s:'sh'+s,'ha'+s:'el'+s,'hp'+s:'hips','kn'+s:'hp'+s,'ft'+s:'kn'+s})
    return G,par
def quat(R):
    w=math.sqrt(max(0,1+R[0,0]+R[1,1]+R[2,2]))/2; return [(R[2,1]-R[1,2])/(4*w),(R[0,2]-R[2,0])/(4*w),(R[1,0]-R[0,1])/(4*w),w]
def export(kind,B,comps,LO,blobs,path):
    G,par=bind(B); prims={}
    for o,c in zip(LO,comps):
        me=o.data; n=len(me.loops); v=np.empty(len(me.vertices)*3,F); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); N=np.empty(len(v)*3,F); me.vertices.foreach_get('normal',N); N=N.reshape(-1,3); t=np.empty(n,np.int32); me.loops.foreach_get('vertex_index',t); uv=np.empty(n*2,F); me.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2)
        k=np.concatenate([t[:,None],np.round(uv*65536).astype(np.int64)],1); u,ix,inv=np.unique(k,axis=0,return_index=True,return_inverse=True); vi=t[ix]; P=v[vi]; W=(c.w or weights)(B,P.astype(float)); 
        o4=np.argsort(-W,1)[:,:4]; w4=np.take_along_axis(W,o4,1); w4/=w4.sum(1,keepdims=True); o4[w4<=0]=0
        if c.off is not None: P=P-np.asarray(c.off,F)
        prims.setdefault('gun' if c.off is not None else 'body',[]).append((P,N[vi],np.stack([uv[ix,0],1-uv[ix,1]],1),o4,w4,inv.reshape(-1)))
    buf=bytearray(); bv=[]; acc=[]
    def add(a,ct,ty,tgt=None,mm=False):
        while len(buf)%4: buf.append(0)
        b=a.tobytes(); d=dict(buffer=0,byteOffset=len(buf),byteLength=len(b)); 
        if tgt: d['target']=tgt
        buf.extend(b); bv.append(d); q=dict(bufferView=len(bv)-1,componentType=ct,count=len(a) if ty!='SCALAR' else a.size,type=ty)
        if mm: q['min']=a.min(0).tolist(); q['max']=a.max(0).tolist()
        acc.append(q); return len(acc)-1
    nodes=[]; idx={}
    for n in BN:
        p,R=G[n]
        if n in par: pp,pR=G[par[n]]; p=pR.T@(p-pp); R=pR.T@R
        idx[n]=len(nodes); nodes.append(dict(name=n,translation=[round(float(x),6) for x in p],rotation=[float(x) for x in quat(R)]))
    for n in par: nodes[idx[par[n]]].setdefault('children',[]).append(idx[n])
    ib=np.stack([np.linalg.inv(np.block([[G[n][1],G[n][0][:,None]],[np.zeros((1,3)),np.ones((1,1))]])).T for n in BN]).astype(F).reshape(-1,16); meshes=[]; top=[idx['hips']]
    for name,L in prims.items():
        o=0; I=[]
        for p in L: I.append(p[5]+o); o+=len(p[0])
        P,N,U,J,W=[np.concatenate([p[i] for p in L]) for i in range(5)]; I=np.concatenate(I); at=dict(POSITION=add(P.astype(F),5126,'VEC3',34962,True),NORMAL=add(N.astype(F),5126,'VEC3',34962),TEXCOORD_0=add(U.astype(F),5126,'VEC2',34962))
        if name=='body': at['JOINTS_0']=add(J.astype(np.uint8),5121,'VEC4',34962); at['WEIGHTS_0']=add(W.astype(F),5126,'VEC4',34962)
        meshes.append(dict(name=name,primitives=[dict(attributes=at,indices=add(I.astype(np.uint32),5125,'SCALAR',34963),material=0)])); nodes.append(dict(name=name,mesh=len(meshes)-1,**(dict(skin=0) if name=='body' else {})))
        if name=='body': top.append(len(nodes)-1)
        else: nodes[idx['haR']].setdefault('children',[]).append(len(nodes)-1)
        log(name,'wierzcholki',len(P),'trojkaty',len(I)//3)
    ibm=add(ib,5126,'MAT4'); ims=[]
    for b in blobs:
        while len(buf)%4: buf.append(0)
        bv.append(dict(buffer=0,byteOffset=len(buf),byteLength=len(b))); buf.extend(b); ims.append(dict(bufferView=len(bv)-1,mimeType='image/webp'))
    while len(buf)%4: buf.append(0)
    j=dict(asset=dict(version='2.0',generator='Project Sandstorm',copyright='Baza ciala: Blender Studio Human Base Meshes (CC0)'),extensionsUsed=['EXT_texture_webp'],extensionsRequired=['EXT_texture_webp'],scene=0,scenes=[dict(nodes=top)],nodes=nodes,meshes=meshes,skins=[dict(joints=[idx[n] for n in BN],inverseBindMatrices=ibm,skeleton=idx['hips'])],
        materials=[dict(name=kind,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicRoughnessTexture=dict(index=2)),normalTexture=dict(index=1),occlusionTexture=dict(index=2))],textures=[dict(extensions=dict(EXT_texture_webp=dict(source=i)),sampler=0) for i in range(3)],images=ims,samplers=[dict(magFilter=9729,minFilter=9987)],buffers=[dict(byteLength=len(buf))],bufferViews=bv,accessors=acc)
    s=json.dumps(j,separators=(',',':')).encode(); s+=b' '*(-len(s)%4); open(path,'wb').write(struct.pack('<4sIIII',b'glTF',2,28+len(s)+len(buf),len(s),0x4E4F534A)+s+struct.pack('<II',len(buf),0x004E4942)+buf); log('zapisano',path,os.path.getsize(path)//1024,'KB')
