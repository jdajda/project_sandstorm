import bpy,sys,math,os
a=sys.argv[sys.argv.index('--')+1:]; k=a[0]; W=os.path.dirname(os.path.abspath(__file__))+'/out/'; sc=bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
bpy.ops.import_scene.gltf(filepath=W+k+'.glb')
piv=bpy.data.objects.new('p',None); sc.collection.objects.link(piv)
for o in list(sc.objects):
    if o.parent is None and o!=piv: o.parent=piv
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.42,.36,.30,1); w.node_tree.nodes['Background'].inputs[1].default_value=.7
for e,r,s in((4,(.95,0,.75),'a'),(1.2,(1.2,0,-1.2),'b')): l=bpy.data.objects.new(s,bpy.data.lights.new(s,'SUN')); l.data.energy=e; l.data.color=(1,.86,.7) if s=='a' else (.7,.8,1); l.rotation_euler=r; sc.collection.objects.link(l)
c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera=c; c.data.type='ORTHO'; sc.render.image_settings.file_format='JPEG'; sc.view_settings.view_transform='AgX'
def shot(n,ry,z,s,rx,W_,H): piv.rotation_euler[2]=ry; piv.rotation_mode='XYZ'; c.location=(0,-6,z); c.rotation_euler=(math.pi/2,0,0); c.data.ortho_scale=s; sc.render.resolution_x=W_; sc.render.resolution_y=H; sc.render.filepath=W+n; bpy.ops.render.render(write_still=True)
for n,r in(('f',.35),('b',math.pi+.45)): shot(f'{k}_{n}.jpg',r,.92,2.0,0,620,1000)
shot(f'{k}_h.jpg',.45,1.62,.55,0,900,700)
