import bpy,sys,math,numpy as np
from mathutils import Vector
f=sys.argv[-1]
with bpy.data.libraries.load(f) as (a,b): b.objects=[n for n in a.objects if n.startswith('GEO-body_') and 'realistic' in n]
sc=bpy.context.scene
for o in list(sc.objects): bpy.data.objects.remove(o)
for k in('male','female'):
    o=bpy.data.objects[f'GEO-body_{k}_realistic']; sc.collection.objects.link(o)
    off=o.location.copy(); eyes=[]
    for s in 'LR':
        e=bpy.data.objects[f'GEO-body_{k}_realistic.eye.{s}']; sc.collection.objects.link(e); eyes.append(e)
    m=o.modifiers[0]
    for lv in(1,3):
        m.levels=lv; m.render_levels=lv; dg=bpy.context.evaluated_depsgraph_get(); dg.update()
        me=o.evaluated_get(dg).to_mesh(); n=len(me.vertices); v=np.empty(n*3,'f4'); me.vertices.foreach_get('co',v); v=v.reshape(-1,3)
        q=np.empty(len(me.loops),'i4'); me.loops.foreach_get('vertex_index',q); ls=np.empty(len(me.polygons),'i4'); me.polygons.foreach_get('loop_total',ls)
        uv=np.empty(len(me.loops)*2,'f4'); me.uv_layers[0].data.foreach_get('uv',uv)
        print(k,lv,n,set(ls.tolist()),v.min(0),v.max(0))
        d=dict(v=v,q=q.reshape(-1,4),uv=uv.reshape(-1,2))
        for s,e in zip('LR',eyes):
            M=np.array(o.matrix_world.inverted()@e.matrix_world); ev=np.array([c.co[:] for c in e.data.vertices]); d['eye'+s]=(ev@M[:3,:3].T+M[:3,3]).mean(0)
        print(d['eyeL'],d['eyeR']); np.savez(f'{k}{lv}.npz',**d)
    mat=bpy.data.materials.new(k); mat.use_nodes=True; mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.45,.28,.2,1); o.data.materials.clear(); o.data.materials.append(mat)
    o.location=((-.55 if k=='male' else .55),0,0)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.35,.4,1)
l=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN')); l.data.energy=3; l.rotation_euler=(.9,0,.7); sc.collection.objects.link(l)
c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera=c; c.data.type='ORTHO'
sc.render.resolution_x=1300; sc.render.resolution_y=1000
def shot(n,p,r,s): c.location=p; c.rotation_euler=r; c.data.ortho_scale=s; sc.render.filepath=n; bpy.ops.render.render(write_still=True)
import os; W=os.getcwd()+'/'
shot(W+'base_front.png',(0,-5,.86),(math.pi/2,0,0),2.35)
shot(W+'base_face.png',(-.55,-5,1.55),(math.pi/2,0,0),.5)
