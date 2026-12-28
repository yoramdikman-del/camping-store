import bpy,math,random,sys,numpy as np
from mathutils import noise,Vector
K,RX,RY,SPP,OUT=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;random.seed(5)
S.render.engine='CYCLES';C=S.cycles;C.device='CPU';C.samples=SPP;C.use_denoising=True;C.max_bounces=4;C.use_adaptive_sampling=True;C.adaptive_threshold=.03
S.render.resolution_x=RX;S.render.resolution_y=RY;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
def mat(n):
    m=bpy.data.materials.new(n);m.use_nodes=True;m.node_tree.nodes.clear();return m,m.node_tree
def grid(n,xs,ys,fz,m,smooth=True,fan=0):
    X,Y=np.meshgrid(xs,ys)
    if fan:X=X/np.abs(xs).max()*(18+1.5*np.maximum(Y,0))
    v=[(float(a),float(b),fz(float(a),float(b))) for a,b in zip(X.ravel(),Y.ravel())];w=len(xs);f=[(j*w+i,j*w+i+1,(j+1)*w+i+1,(j+1)*w+i) for j in range(len(ys)-1) for i in range(w-1)]
    me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);me.update();o=bpy.data.objects.new(n,me);S.collection.objects.link(o);me.materials.append(m)
    if smooth:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    return o
def surf(c1,c2,scale,rough=.9,slope=None,bump=.3,haze=None,hz=(0,1)):
    m,nt=mat('s');N=nt.nodes;L=nt.links.new;o=N.new('ShaderNodeOutputMaterial');b=N.new('ShaderNodeBsdfPrincipled');b.inputs['Roughness'].default_value=rough;b.inputs['Specular IOR Level'].default_value=.2
    g=N.new('ShaderNodeNewGeometry');t=N.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=scale;t.inputs['Detail'].default_value=10;L(g.outputs['Position'],t.inputs['Vector'])
    r=N.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.3;r.color_ramp.elements[1].position=.7;r.color_ramp.elements[0].color=(*c1,1);r.color_ramp.elements[1].color=(*c2,1);L(t.outputs[0],r.inputs[0]);col=r.outputs[0]
    if slope:
        sx=N.new('ShaderNodeSeparateXYZ');L(g.outputs['Normal'],sx.inputs[0]);ad=N.new('ShaderNodeMath');ad.operation='MULTIPLY_ADD';ad.inputs[1].default_value=.25;L(t.outputs[0],ad.inputs[0]);L(sx.outputs[2],ad.inputs[2]);r2=N.new('ShaderNodeValToRGB');r2.color_ramp.elements[0].position=slope[1];r2.color_ramp.elements[1].position=slope[1]+.08;L(ad.outputs[0],r2.inputs[0]);mx=N.new('ShaderNodeMix');mx.data_type='RGBA';L(r2.outputs[0],mx.inputs[0]);L(col,mx.inputs[6]);mx.inputs[7].default_value=(*slope[0],1);col=mx.outputs[2]
    L(col,b.inputs['Base Color'])
    if bump:
        bm=N.new('ShaderNodeBump');bm.inputs['Strength'].default_value=bump;bm.inputs['Distance'].default_value=.1;L(t.outputs[0],bm.inputs['Height']);L(bm.outputs[0],b.inputs['Normal'])
    last=b.outputs[0]
    if haze:
        cd=N.new('ShaderNodeCameraData');mr=N.new('ShaderNodeMapRange');mr.inputs['From Min'].default_value=hz[0];mr.inputs['From Max'].default_value=hz[1];mr.inputs['To Max'].default_value=hz[2] if len(hz)>2 else .8;L(cd.outputs['View Distance'],mr.inputs['Value']);e=N.new('ShaderNodeEmission');e.inputs[0].default_value=(*haze,1);ms=N.new('ShaderNodeMixShader');L(mr.outputs[0],ms.inputs[0]);L(last,ms.inputs[1]);L(e.outputs[0],ms.inputs[2]);last=ms.outputs[0]
    L(last,o.inputs[0]);return m
def sky(stops,clouds=None,stars=0,strength=1):
    W=bpy.data.worlds.new('w');S.world=W;W.use_nodes=True;nt=W.node_tree;N=nt.nodes;N.clear();L=nt.links.new;o=N.new('ShaderNodeOutputWorld');bg=N.new('ShaderNodeBackground');tc=N.new('ShaderNodeTexCoord');sx=N.new('ShaderNodeSeparateXYZ');L(tc.outputs['Generated'],sx.inputs[0]);r=N.new('ShaderNodeValToRGB');el=r.color_ramp.elements
    while len(el)<len(stops):el.new(.5)
    for q,(p,c) in zip(el,stops):q.position=p;q.color=(*c,1)
    L(sx.outputs[2],r.inputs[0]);col=r.outputs[0]
    if clouds:
        mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1.3,1.3,5);ns=N.new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=clouds[1];ns.inputs['Detail'].default_value=10;ns.inputs['Distortion'].default_value=.4;L(tc.outputs['Generated'],mp.inputs[0]);L(mp.outputs[0],ns.inputs[0]);cr=N.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].position=clouds[2];cr.color_ramp.elements[1].position=clouds[2]+.2;cr.color_ramp.elements[1].color=(.8,.8,.8,1);L(ns.outputs[0],cr.inputs[0]);mx=N.new('ShaderNodeMix');mx.data_type='RGBA';L(cr.outputs[0],mx.inputs[0]);L(col,mx.inputs[6]);mx.inputs[7].default_value=(*clouds[0],1);col=mx.outputs[2]
    if stars:
        vo=N.new('ShaderNodeTexVoronoi');vo.inputs['Scale'].default_value=170;L(tc.outputs['Generated'],vo.inputs['Vector']);r3=N.new('ShaderNodeValToRGB');r3.color_ramp.elements[0].color=(1,1,1,1);r3.color_ramp.elements[1].color=(0,0,0,1);r3.color_ramp.elements[1].position=.13;L(vo.outputs['Distance'],r3.inputs[0]);n2=N.new('ShaderNodeTexNoise');n2.inputs['Scale'].default_value=9;L(tc.outputs['Generated'],n2.inputs['Vector']);mu=N.new('ShaderNodeVectorMath');mu.operation='SCALE';L(r3.outputs[0],mu.inputs[0]);mm=N.new('ShaderNodeMath');mm.operation='MULTIPLY';mm.inputs[1].default_value=stars;L(n2.outputs[0],mm.inputs[0]);L(mm.outputs[0],mu.inputs['Scale']);ad=N.new('ShaderNodeVectorMath');L(col,ad.inputs[0]);L(mu.outputs[0],ad.inputs[1]);col=ad.outputs[0]
    L(col,bg.inputs[0]);bg.inputs[1].default_value=strength;L(bg.outputs[0],o.inputs[0])
def sun(az,el,e,c,ang=1.5):
    l=bpy.data.lights.new('sun','SUN');l.energy=e;l.color=c;l.angle=math.radians(ang);o=bpy.data.objects.new('sun',l);S.collection.objects.link(o);a,b=math.radians(az),math.radians(el);d=Vector((math.sin(a)*math.cos(b),math.cos(a)*math.cos(b),math.sin(b)));o.rotation_euler=d.to_track_quat('Z','Y').to_euler();return d
def cam(p,t,lens=35):
    c=bpy.data.cameras.new('c');c.lens=lens*(.4286 if RX==RY else 1);c.sensor_fit='HORIZONTAL';c.clip_end=20000;o=bpy.data.objects.new('c',c);S.collection.objects.link(o);S.camera=o;o.location=p;o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();return o
def disc(d,dist,r,c,e):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=Vector(d)*dist,segments=64,ring_count=32);o=bpy.context.object;m,nt=mat('d');em=nt.nodes.new('ShaderNodeEmission');em.inputs[0].default_value=(*c,1);em.inputs[1].default_value=e;ou=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(em.outputs[0],ou.inputs[0]);o.data.materials.append(m);o.visible_diffuse=False;o.visible_glossy=True
rmf=lambda x,y,s,sd,oc=8:noise.ridged_multi_fractal(Vector((x*s+sd,y*s+sd,sd)),1.0,2.1,oc,1.0,2.0)
fr=lambda x,y,s,sd,oc=6:noise.fractal(Vector((x*s+sd,y*s,sd)),1,2,oc)
ys=lambda a,b,n,p=2:a+(b-a)*np.linspace(0,1,n)**p
def trees(cnt,area,hz,c1,c2,sn=0,rng=(1,2)):
    m=surf(c1,c2,6,bump=0);sm=surf((.8,.85,.95),(.95,.97,1),4,bump=0);base=[]
    for k in range(3):
        v=[];f=[];mi=[]
        for q in range(9):
            z=.12+q*.1;R=.26*(1-q/9.6);n=13;s=len(v);v.append((0,0,z+.17))
            for i in range(n*2):
                a=i*math.pi/n+q;rr=R*(1 if i%2 else .55)*random.uniform(.8,1.15);v.append((rr*math.cos(a),rr*math.sin(a),z-(.03 if i%2 else 0)))
            for i in range(n*2):f.append((s,s+1+i,s+1+(i+1)%(n*2)));mi.append(1 if sn and random.random()<sn else 0)
        me=bpy.data.meshes.new('t');me.from_pydata(v,[],f);me.materials.append(m);me.materials.append(sm);me.polygons.foreach_set('material_index',mi);base.append(me)
    for _ in range(cnt):
        x,y=area();z=hz(x,y);h_=random.uniform(*rng);o=bpy.data.objects.new('t',random.choice(base));o.location=(x,y,z-.05*h_);o.scale=(h_*random.uniform(.8,1.1),)*2+(h_,);o.rotation_euler[2]=random.random()*6;S.collection.objects.link(o)
if K=='snow':
    H=lambda x,y:fr(x,y,.05,2,5)*.9+max(0,y-60)*.0+max(0,min(1,(y-70)/170))**1.2*(118*(.22+.42*rmf(x,y,.0085,4.4)))*math.exp(-((x-6)/120)**2)
    grid('g',np.linspace(-190,190,760),ys(-2,330,620),H,fan=1,m=surf((.05,.055,.07),(.13,.13,.15),.35,slope=((.82,.88,1),.80),bump=.5,haze=(.40,.60,.92),hz=(60,420,.55)))
    trees(620,lambda:(lambda y:(random.choice([-1,1])*random.uniform(5+y*.05,20+y*1.4),y))(random.uniform(12,95)),H,(.012,.05,.035),(.03,.09,.05),.33,(4,8.5))
    sky([(0,(.55,.75,1)),(.18,(.18,.42,.92)),(.7,(.03,.12,.5))],((1,1,1),2.2,.55));sun(-62,24,4.5,(1,.86,.70));cam((0,-1,3.2),(0,60,13.5),30)
elif K=='desert':
    def H(x,y):
        w=x*.05+y*.075+fr(x,y,.018,3,3)*2.4;s=(w%1);d=(s/.72 if s<.72 else (1-s)/.28);return (d*d*(3-2*d))*4.6*min(1,(y+6)/40)+fr(x,y,.01,9,3)*5
    m=surf((.50,.18,.055),(.72,.30,.10),.5,bump=.12,haze=(.16,.13,.38),hz=(60,700,.7));N=m.node_tree.nodes;L=m.node_tree.links.new;wv=N.new('ShaderNodeTexWave');wv.inputs['Scale'].default_value=1.6;wv.inputs['Distortion'].default_value=5;wv.inputs['Detail'].default_value=3;g=[q for q in N if q.type=='NEW_GEOMETRY'][0];b=[q for q in N if q.type=='BUMP'][0];L(g.outputs['Position'],wv.inputs[0]);L(wv.outputs[1],b.inputs['Height'])
    grid('g',np.linspace(-260,260,900),ys(-3,600,800),H,m,fan=1)
    sky([(0,(.95,.35,.22)),(.1,(.42,.15,.38)),(.3,(.06,.05,.26)),(.8,(.008,.012,.07))],None,2.6,.55);d=sun(-48,13,2.6,(1,.62,.42));cam((0,-2,9),(0,60,16),28);v=Vector((.29,.93,.40)).normalized();disc(v,3000,150,(1,.93,.80),2.2)
elif K=='sea':
    m,nt=mat('sea');N=nt.nodes;L=nt.links.new;o=N.new('ShaderNodeOutputMaterial');b=N.new('ShaderNodeBsdfPrincipled');b.inputs['Base Color'].default_value=(.004,.10,.13,1);b.inputs['Roughness'].default_value=.06;b.inputs['IOR'].default_value=1.33
    g=N.new('ShaderNodeNewGeometry');mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(.6,1.1,1);L(g.outputs['Position'],mp.inputs[0]);t=N.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=.9;t.inputs['Detail'].default_value=7;t.inputs['Distortion'].default_value=.6;L(mp.outputs[0],t.inputs[0]);bm=N.new('ShaderNodeBump');bm.inputs['Strength'].default_value=.55;bm.inputs['Distance'].default_value=.5;L(t.outputs[0],bm.inputs['Height']);L(bm.outputs[0],b.inputs['Normal']);L(b.outputs[0],o.inputs[0])
    grid('w',np.linspace(-3000,3000,3),np.linspace(-20,6000,3),lambda x,y:0,m)
    rk=surf((.10,.075,.05),(.30,.22,.14),.5,slope=((.05,.13,.025),.93),bump=.8,haze=(.95,.55,.32),hz=(60,900,.7))
    for cx,cy,r,h_ in((-34,95,17,46),(-16,120,7,26),(36,140,20,58),(24,108,6,17),(-75,330,50,95),(80,420,60,120),(-13,42,3.4,3.6),(12,34,2.4,1.9)):
        grid('r',np.linspace(cx-r*1.6,cx+r*1.6,150),np.linspace(cy-r*1.6,cy+r*1.6,150),lambda x,y:-3+(h_+3)*max(0,1-max(0,(math.hypot(x-cx,y-cy)/r+fr(x,y,2.2/r,cx,6)*.35)-.25)*1.05)**.55*(.78+.3*rmf(x,y,1.3/r,cx+cy,6)*.5),rk)
    sky([(0,(1.5,.62,.26)),(.09,(1.15,.50,.36)),(.28,(.36,.36,.62)),(.8,(.06,.14,.42))],((1.4,.66,.45),1.6,.5),0,.95);sun(4,7,3.2,(1,.55,.28));cam((0,-6,4.2),(0,60,14),28);disc(Vector((math.sin(math.radians(4))*.99,.99,math.sin(math.radians(6)))),4000,150,(1,.72,.38),9)
elif K=='forest':
    H=lambda x,y:abs(x)**1.35*.10+fr(x,y,.09,2,5)*1.0-.6*math.exp(-(x/2.2)**2)
    grid('g',np.linspace(-90,90,600),ys(-4,220,500),H,fan=1,m=surf((.03,.055,.012),(.13,.17,.03),4.5,bump=.9,haze=(.62,.80,.62),hz=(18,170,.92)))
    trees(1700,lambda:(lambda y:(random.choice([-1,1])*(random.uniform(3.2,9)+y*.03+random.random()**1.6*(30+y*1.2)),y))(random.uniform(5,150)),H,(.012,.05,.02),(.05,.13,.03),0,(7,17))
    for q in bpy.data.materials:
        if q!=bpy.data.materials[0] and q.use_nodes and not any(n.type=='CAMERA' for n in q.node_tree.nodes):
            nt=q.node_tree;N=nt.nodes;L=nt.links.new;o=[n for n in N if n.type=='OUTPUT_MATERIAL'][0];s_=o.inputs[0].links[0].from_socket;cd=N.new('ShaderNodeCameraData');mr=N.new('ShaderNodeMapRange');mr.inputs['From Min'].default_value=14;mr.inputs['From Max'].default_value=150;mr.inputs['To Max'].default_value=.93;L(cd.outputs['View Distance'],mr.inputs['Value']);e=N.new('ShaderNodeEmission');e.inputs[0].default_value=(.62,.80,.62,1);ms=N.new('ShaderNodeMixShader');L(mr.outputs[0],ms.inputs[0]);L(s_,ms.inputs[1]);L(e.outputs[0],ms.inputs[2]);L(ms.outputs[0],o.inputs[0])
    sky([(0,(.80,.95,.74)),(.35,(.62,.86,.85)),(.9,(.3,.6,.85))],None,0,1.0);sun(25,38,5,(1,.88,.58),3);cam((0,-3,2.3),(0,40,9),28)
elif K=='giant':
    import os
    ON=int(os.environ.get('ON','1'));LX,LY=6,66
    H=lambda x,y:fr(x,y,.045,2,5)*1.3*min(1,abs(y-LY)/18+.25)+max(0,abs(x)-26)**1.2*.13-.35*math.exp(-((x-2-6*math.sin(y*.045))/1.7)**2)+max(0,y-90)*.05
    gm=surf((.035,.045,.02),(.17,.17,.07),3.5,bump=.9,haze=(.16,.20,.42),hz=(70,600,.85))
    nt=gm.node_tree;N=nt.nodes;L=nt.links.new;b=[q for q in N if q.type=='BSDF_PRINCIPLED'][0];src=b.inputs['Base Color'].links[0].from_socket;pa=N.new('ShaderNodeAttribute');pa.attribute_name='path';mx=N.new('ShaderNodeMix');mx.data_type='RGBA';L(pa.outputs['Fac'],mx.inputs[0]);L(src,mx.inputs[6]);mx.inputs[7].default_value=(.30,.22,.14,1);L(mx.outputs[2],b.inputs['Base Color'])
    G=grid('g',np.linspace(-130,130,620),ys(-3,420,760),H,gm);at=G.data.attributes.new('path','FLOAT','POINT');at.data.foreach_set('value',[math.exp(-((v.co.x-2-6*math.sin(v.co.y*.045))/1.5)**4) if v.co.y<LY-7 else 0 for v in G.data.vertices])
    def area():
        while 1:
            y=random.uniform(16,230);x=random.choice([-1,1])*random.uniform(7,22+y*.65)
            if math.hypot(x-LX,y-LY)>24 and not(y<LY and abs(x-LX*y/LY)<13):return x,y
    trees(430,area,H,(.012,.035,.02),(.03,.07,.03),0,(6,13))
    def ridge(y0,amp,sd,c,hzv):
        m,nt=mat('r');e=nt.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(*c,1);o=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(e.outputs[0],o.inputs[0]);xs=np.linspace(-y0,y0,900);v=[];f=[]
        for i,x in enumerate(xs):v+=[(x,y0,-20),(x,y0,amp*(.35+.33*rmf(x,0,2.2/y0,sd)))]
        for i in range(len(xs)-1):f.append((2*i,2*i+2,2*i+3,2*i+1))
        me=bpy.data.meshes.new('r');me.from_pydata(v,[],f);o=bpy.data.objects.new('r',me);S.collection.objects.link(o);me.materials.append(m)
    ridge(500,75,3,(.045,.06,.16),0);ridge(900,190,8,(.10,.11,.26),0);ridge(1500,360,12,(.22,.18,.36),0)
    sky([(0,(1.0,.42,.22)),(.13,(.62,.30,.36)),(.27,(.20,.18,.42)),(.5,(.05,.08,.27)),(.9,(.012,.025,.11))],((.55,.28,.38),1.9,.55),1.2,.75);sun(-70,30,.9,(.6,.7,1),8)
    im=bpy.data.images.load('/home/claude/pop/cam/lamp.png');w=27;h=w*im.size[1]/im.size[0];gz=H(LX,LY)
    m,nt=mat('lamp');N=nt.nodes;L=nt.links.new;ti=N.new('ShaderNodeTexImage');ti.image=im;ti.extension='CLIP';ti.interpolation='Cubic';e=N.new('ShaderNodeEmission');src=ti.outputs[0]
    if ON:e.inputs[1].default_value=1.7
    else:
        hs=N.new('ShaderNodeHueSaturation');hs.inputs['Saturation'].default_value=.25;L(src,hs.inputs['Color']);mu=N.new('ShaderNodeVectorMath');mu.operation='MULTIPLY';mu.inputs[1].default_value=(.13,.15,.25);L(hs.outputs[0],mu.inputs[0]);src=mu.outputs[0]
    L(src,e.inputs[0]);tp=N.new('ShaderNodeBsdfTransparent');ms=N.new('ShaderNodeMixShader');L(ti.outputs[1],ms.inputs[0]);L(tp.outputs[0],ms.inputs[1]);L(e.outputs[0],ms.inputs[2]);o=N.new('ShaderNodeOutputMaterial');L(ms.outputs[0],o.inputs[0])
    me=bpy.data.meshes.new('l');me.from_pydata([(-w/2,0,0),(w/2,0,0),(w/2,0,h),(-w/2,0,h)],[],[(0,1,2,3)]);uv=me.uv_layers.new()
    for l,c in zip(uv.data,[(0,0),(1,0),(1,1),(0,1)]):l.uv=c
    lo=bpy.data.objects.new('l',me);S.collection.objects.link(lo);me.materials.append(m);lo.location=(LX,LY,gz-.9);lo.rotation_euler[2]=-math.atan2(LX,LY);lo.visible_diffuse=False;lo.visible_shadow=False
    if ON:
        for dy,e_,rr in((-9,170000,6),(8,120000,6)):
            l=bpy.data.lights.new('p','POINT');l.energy=e_;l.color=(1,.62,.27);l.shadow_soft_size=rr;q=bpy.data.objects.new('p',l);S.collection.objects.link(q);q.location=(LX,LY+dy,gz+h*.42);q.visible_camera=False
    def solid(c,em=0):
        m,nt=mat('c');b=nt.nodes.new('ShaderNodeBsdfPrincipled');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=.8;b.inputs['Emission Color'].default_value=(1,.6,.25,1);b.inputs['Emission Strength'].default_value=em;o=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(b.outputs[0],o.inputs[0]);return m
    def mesh(v,f,m,loc,rz=0,sm=0):
        me=bpy.data.meshes.new('q');me.from_pydata(v,[],f);o=bpy.data.objects.new('q',me);S.collection.objects.link(o);me.materials.append(m);o.location=loc;o.rotation_euler[2]=rz;return o
    tx,ty=-3.6,33;tz=H(tx,ty);mesh([(-1.3,-1.6,0),(1.3,-1.6,0),(0,-1.6,1.7),(-1.3,1.6,0),(1.3,1.6,0),(0,1.6,1.7)],[(0,3,5,2),(1,2,5,4),(3,4,5)],solid((.75,.30,.08)),(tx,ty,tz-.05),.35);mesh([(-1.25,-1.5,0),(1.25,-1.5,0),(0,-1.5,1.62)],[(0,1,2)],solid((.5,.25,.1),.5),(tx,ty,tz-.05),.35)
    def person(x,y,c,hh,arm):
        z=H(x,y)-.03
        def cap(a,b,r,m):
            a,b=Vector(a)*hh,Vector(b)*hh;d=b-a;bpy.ops.mesh.primitive_cylinder_add(radius=r*hh,depth=d.length,location=(a+b)/2+Vector((x,y,z)),rotation=d.to_track_quat('Z','Y').to_euler(),vertices=14);bpy.context.object.data.materials.append(m)
            for p in(a,b):bpy.ops.mesh.primitive_uv_sphere_add(radius=r*hh,location=p+Vector((x,y,z)),segments=14,ring_count=8);bpy.context.object.data.materials.append(m)
        dk=solid((.05,.06,.10));sk=solid((.55,.33,.22));m=solid(c)
        cap((-.055,0,.04),(-.05,0,.48),.045,dk);cap((.07,0,.04),(.05,0,.48),.045,dk);cap((0,0,.52),(0,0,.80),.085,m);cap((-.1,0,.80),(-.15,.0,.50),.03,m)
        cap((.1,0,.80),(.27,0,.92) if arm else (.15,0,.5),.03,m);bpy.ops.mesh.primitive_uv_sphere_add(radius=.065*hh,location=(x,y,z+.955*hh));bpy.context.object.data.materials.append(sk)
    person(.9,31,(.55,.06,.05),1.8,1);person(-.2,31.4,(.07,.20,.45),1.7,0)
    cam((0,-1,2.1),(2.6,40,11.4),36)
S.render.filepath=OUT;S.render.image_settings.file_format='PNG';bpy.ops.render.render(write_still=True)
