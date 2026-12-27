import bpy,math,random,sys,numpy as np
from mathutils import noise,Vector
RES,SPP,OUT,TABLE=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],int(sys.argv[4])
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;random.seed(3)
S.render.engine='CYCLES';C=S.cycles;C.device='CPU';C.samples=SPP;C.use_denoising=True;C.max_bounces=5;C.transparent_max_bounces=24;C.use_adaptive_sampling=True
S.render.resolution_x=S.render.resolution_y=RES;S.view_settings.view_transform='AgX';S.view_settings.exposure=float(sys.argv[5]) if len(sys.argv)>5 else 0
try:S.view_settings.look='AgX - Medium High Contrast'
except Exception as e:print(e)
def mat(n):
    m=bpy.data.materials.new(n);m.use_nodes=True;m.node_tree.nodes.clear();return m,m.node_tree
def link(nt,a,b):nt.links.new(a,b)
def obj(n,v,f,m=None):
    me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);me.update();o=bpy.data.objects.new(n,me);S.collection.objects.link(o)
    if m:me.materials.append(m)
    return o
def h(x,y):
    r=noise.fractal(Vector((x*.12,y*.12,1.3)),1,2,4)*.12;d=max(0,math.hypot(x,y-5)-7);return r*(1)+noise.fractal(Vector((x*.02,y*.02,7)),1,2,5)*min(d*.05,1.6)
# קרקע
gm,nt=mat('ground');N=nt.nodes;o=N.new('ShaderNodeOutputMaterial');b=N.new('ShaderNodeBsdfDiffuse');t=N.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=9;t.inputs['Detail'].default_value=8;r=N.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(.24,.15,.08,1);r.color_ramp.elements[1].color=(.50,.35,.19,1);g=N.new('ShaderNodeNewGeometry');link(nt,g.outputs['Position'],t.inputs['Vector']);link(nt,t.outputs[0],r.inputs[0]);link(nt,r.outputs[0],b.inputs[0]);link(nt,b.outputs[0],o.inputs[0])
n=220;v=[];f=[]
for j in range(n):
    for i in range(n):
        u=(i/(n-1)*2-1);w=j/(n-1);y=-3+w*w*110;x=u*(6+y*1.0+4);v.append((x,y,h(x,y)))
for j in range(n-1):
    for i in range(n-1):a=j*n+i;f.append((a,a+1,a+n+1,a+n))
G=obj('g',v,f,gm)
for p in G.data.polygons:p.use_smooth=True
# עשב
def grassmat(n,c1,c2):
    m,nt=mat(n);N=nt.nodes;o=N.new('ShaderNodeOutputMaterial');d=N.new('ShaderNodeBsdfDiffuse');tr=N.new('ShaderNodeBsdfTranslucent');mx=N.new('ShaderNodeMixShader');mx.inputs[0].default_value=.55;oi=N.new('ShaderNodeObjectInfo');r=N.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=c1;r.color_ramp.elements[1].color=c2;link(nt,oi.outputs['Random'],r.inputs[0]);link(nt,r.outputs[0],d.inputs[0]);link(nt,r.outputs[0],tr.inputs[0]);link(nt,d.outputs[0],mx.inputs[1]);link(nt,tr.outputs[0],mx.inputs[2]);link(nt,mx.outputs[0],o.inputs[0]);return m
dry=grassmat('dry',(.42,.27,.10,1),(.62,.46,.20,1));grn=grassmat('grn',(.13,.17,.05,1),(.30,.30,.09,1))
def clump(k,nb,ht,m):
    v=[];f=[]
    for _ in range(nb):
        a=random.uniform(0,6.28);r=random.random()**.7*.09;x,y=r*math.cos(a),r*math.sin(a);H=ht*random.uniform(.45,1.15);le=random.uniform(.1,.55)*H;la=random.uniform(0,6.28);w=random.uniform(.0014,.003);wa=random.uniform(0,3.14);cx,sx=math.cos(wa)*w,math.sin(wa)*w;s=len(v)
        for q in range(5):
            t=q/4;z=H*(t-.12*t*t);bx=x+math.cos(la)*le*t*t;by=y+math.sin(la)*le*t*t;W=1-t*.92;v+=[(bx-cx*W,by-sx*W,z),(bx+cx*W,by+sx*W,z)]
        for q in range(4):i=s+q*2;f.append((i,i+1,i+3,i+2))
    return obj(k,v,f,m)
def scatter(cl,cnt,ymax,sc,clear=0):
    v=[];f=[]
    for _ in range(cnt):
        y=-1.6+random.random()**1.7*ymax;x=random.uniform(-1,1)*(2.2+(y+1.6)*.75)
        den=noise.noise(Vector((x*.8,y*.8,5)))
        if den<-.12 and random.random()<.75:continue
        s=sc*random.uniform(.7,1.4)*(1+max(0,y-6)*.05);fx=random.uniform(0,6.28)
        dd=math.hypot((x-CX)/1.0,(y-CY)/.7)
        if dd<1:s*=.30
        if y<CY-.9 and abs(x-CX-.3)<1.3:s*=.55
        if clear and dd<1.1:continue
        s0=len(v);z=h(x,y)-.004
        for k in range(4):an=fx+k*math.pi/2;v.append((x+math.cos(an)*s*.7071,y+math.sin(an)*s*.7071,z))
        f.append((s0,s0+1,s0+2,s0+3))
    p=obj('sc',v,f);cl.parent=p;p.instance_type='FACES';p.use_instance_faces_scale=True;p.show_instancer_for_render=False;p.show_instancer_for_viewport=False
CX,CY=.25,3.85
for k in range(4):scatter(clump(f'd{k}',46,.20,dry),5200,30,1.0)
for k in range(2):scatter(clump(f'gr{k}',60,.12,grn),4200,24,1.0)
scatter(clump('tall',16,.48,dry),1300,34,1.0,1)
# אבנים
rm,nt=mat('rock');N=nt.nodes;o=N.new('ShaderNodeOutputMaterial');b=N.new('ShaderNodeBsdfDiffuse');b.inputs[0].default_value=(.42,.30,.20,1);link(nt,b.outputs[0],o.inputs[0])
for (x,y,s) in[(-1.75,3.2,.17),(-1.5,2.9,.09),(2.6,6.5,.32),(-3.6,8.5,.5),(4.4,11,.6),(-1.2,10.5,.28),(1.5,2.5,.06)]:
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4,radius=1);q=bpy.context.object;e=random.random()*50
    for w in q.data.vertices:c=w.co.copy();w.co=c*(1+.35*noise.fractal(c*1.1+Vector((e,0,0)),1,2,5))
    q.scale=(s,s*.8,s*.55);q.location=(x,y,h(x,y)+s*.12);q.rotation_euler[2]=e;q.data.materials.append(rm)
    for p in q.data.polygons:p.use_smooth=True
# הרים בשכבות עם אובך
def ridge(y0,amp,base,seed,col,haze,hz):
    m,nt=mat('r');N=nt.nodes;o=N.new('ShaderNodeOutputMaterial');b=N.new('ShaderNodeBsdfDiffuse');b.inputs[0].default_value=col;e=N.new('ShaderNodeEmission');e.inputs[0].default_value=haze;e.inputs[1].default_value=1;mx=N.new('ShaderNodeMixShader');mx.inputs[0].default_value=hz;link(nt,b.outputs[0],mx.inputs[1]);link(nt,e.outputs[0],mx.inputs[2]);link(nt,mx.outputs[0],o.inputs[0])
    nx,ny=360,60;W=y0*1.1;D=y0*.5;v=[];f=[]
    for j in range(ny):
        for i in range(nx):
            x=(i/(nx-1)*2-1)*W;t=j/(ny-1);y=y0+t*D;q=noise.ridged_multi_fractal(Vector((x/y0*1.9+seed,t*1.0+seed,seed)),1.0,2.1,7,1.0,2.0);env=math.sin(math.pi*min(1,t*1.1)*.5+.0);v.append((x,y,base+amp*env*(.35+.38*q)))
    for j in range(ny-1):
        for i in range(nx-1):a=j*nx+i;f.append((a,a+1,a+nx+1,a+nx))
    q=obj('ridge',v,f,m)
    for p in q.data.polygons:p.use_smooth=True
HZ=(1.0,.50,.25,1)
ridge(110,9,-2.5,3.1,(.20,.16,.08,1),HZ,.10);ridge(260,27,-4,8.4,(.17,.13,.09,1),HZ,.26);ridge(620,82,-6,14.2,(.14,.11,.10,1),HZ,.46);ridge(1300,190,-8,21.7,(.12,.10,.12,1),HZ,.66)
# שמיים, שמש ועננים דקים
W=bpy.data.worlds.new('w');S.world=W;W.use_nodes=True;nt=W.node_tree;N=nt.nodes;N.clear();o=N.new('ShaderNodeOutputWorld');bg=N.new('ShaderNodeBackground');sk=N.new('ShaderNodeTexSky');print([i.identifier for i in sk.bl_rna.properties['sky_type'].enum_items])
SE,SR=math.radians(4.2),math.radians(7.5)
sk.sun_elevation=SE;sk.sun_rotation=SR;sk.sun_disc=True;sk.sun_size=math.radians(1.1)
for k,vv in(('aerosol_density',2.2),('dust_density',2.5),('ozone_density',2.0),('sun_intensity',.25)):
    if hasattr(sk,k):setattr(sk,k,vv)
tc=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1.2,1.2,9);ns=N.new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=1.7;ns.inputs['Detail'].default_value=9;ns.inputs['Roughness'].default_value=.58;ns.inputs['Distortion'].default_value=.5;cr=N.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].position=.44;cr.color_ramp.elements[0].color=(0,0,0,1);cr.color_ramp.elements[1].position=.66;cr.color_ramp.elements[1].color=(.75,.75,.75,1)
mx=N.new('ShaderNodeMix');mx.data_type='RGBA';link(nt,tc.outputs['Generated'],mp.inputs[0]);link(nt,mp.outputs[0],ns.inputs[0]);link(nt,ns.outputs[0],cr.inputs[0]);link(nt,cr.outputs[0],mx.inputs[0]);link(nt,sk.outputs[0],mx.inputs[6])
sc=N.new('ShaderNodeVectorMath');sc.operation='MULTIPLY';sc.inputs[1].default_value=(2.6,1.35,.85);link(nt,sk.outputs[0],sc.inputs[0]);link(nt,sc.outputs[0],mx.inputs[7]);wm=N.new('ShaderNodeVectorMath');wm.operation='MULTIPLY';wm.inputs[1].default_value=(1.34,.86,.56);link(nt,mx.outputs[2],wm.inputs[0]);link(nt,wm.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.13 if 'NISHITA' in [i.identifier for i in sk.bl_rna.properties['sky_type'].enum_items] else .13;link(nt,bg.outputs[0],o.inputs[0])
L=bpy.data.lights.new('sun','SUN');L.energy=4.2;L.color=(1,.56,.27);L.angle=math.radians(1.5);lo=bpy.data.objects.new('sun',L);S.collection.objects.link(lo)
d=Vector((math.sin(SR)*math.cos(SE+.09),math.cos(SR)*math.cos(SE+.09),math.sin(SE+.09)));lo.rotation_euler=d.to_track_quat('Z','Y').to_euler()
# מצלמה
cam=bpy.data.cameras.new('c');cam.lens=56;co=bpy.data.objects.new('c',cam);S.collection.objects.link(co);S.camera=co;CAM=Vector((.2,1.0,.80));co.location=CAM;tg=Vector((.25,4.0,.50));co.rotation_euler=(tg-CAM).to_track_quat('-Z','Y').to_euler();cam.dof.use_dof=True;cam.dof.focus_distance=2.95;cam.dof.aperture_fstop=5
# המוצרים: התמונות המקוריות, עומדות בסצנה ומטילות צל
def prod(png,x,y,w,sink,tint):
    im=bpy.data.images.load(png);asp=im.size[1]/im.size[0];H=w*asp
    m,nt=mat('p');N=nt.nodes;o=N.new('ShaderNodeOutputMaterial');ti=N.new('ShaderNodeTexImage');ti.image=im;ti.interpolation='Cubic';ti.extension='CLIP';e=N.new('ShaderNodeEmission');mu=N.new('ShaderNodeVectorMath');mu.operation='MULTIPLY';mu.inputs[1].default_value=tint;tp=N.new('ShaderNodeBsdfTransparent');mx=N.new('ShaderNodeMixShader');link(nt,ti.outputs[0],mu.inputs[0]);link(nt,mu.outputs[0],e.inputs[0]);link(nt,ti.outputs[1],mx.inputs[0]);link(nt,tp.outputs[0],mx.inputs[1]);link(nt,e.outputs[0],mx.inputs[2]);link(nt,mx.outputs[0],o.inputs[0])
    q=obj('prod',[(-w/2,0,0),(w/2,0,0),(w/2,0,H),(-w/2,0,H)],[(0,1,2,3)],m);uv=q.data.uv_layers.new()
    for l,c in zip(uv.data,[(0,0),(1,0),(1,1),(0,1)]):l.uv=c
    q.location=(x,y,h(x,y)-sink);dv=CAM-Vector((x,y,.4));q.rotation_euler=(-math.radians(9),0,math.atan2(dv.y,dv.x)+math.pi/2)
prod('chair.png',-.12,3.95,1.0,.03,(1.0,.84,.66))
if TABLE:prod('table.png',.74,3.55,.50,.02,(.92,.66,.44))
S.render.filepath=OUT;S.render.image_settings.file_format='PNG';bpy.ops.render.render(write_still=True)
