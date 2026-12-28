import bpy,math,sys
from mathutils import Vector
OUT,NF,SPP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.engine='CYCLES';C=S.cycles;C.device='CPU';C.samples=SPP;C.use_denoising=True;C.max_bounces=3
    S.render.resolution_x=460;S.render.resolution_y=460;S.render.film_transparent=True;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
    W=bpy.data.worlds.new('w');S.world=W;W.use_nodes=True;W.node_tree.nodes['Background'].inputs[0].default_value=(.6,.75,1,1);W.node_tree.nodes['Background'].inputs[1].default_value=.75
    l=bpy.data.lights.new('s','SUN');l.energy=4;l.color=(1,.88,.7);l.angle=.05;o=bpy.data.objects.new('s',l);S.collection.objects.link(o);o.rotation_euler=Vector((-.6,-.7,.9)).to_track_quat('Z','Y').to_euler()
    c=bpy.data.cameras.new('c');c.type='ORTHO';c.ortho_scale=2.3;o=bpy.data.objects.new('c',c);S.collection.objects.link(o);S.camera=o;o.location=(.9,-6,2.6);o.rotation_euler=(Vector((0,0,.98))-o.location).to_track_quat('-Z','Y').to_euler();return S
def mat(c,r=.45,m=0):
    k=bpy.data.materials.new('m');k.use_nodes=True;b=k.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m;return k
def cyl(a,b,r,m,r2=None):
    a,b=Vector(a),Vector(b);d=b-a;bpy.ops.mesh.primitive_cone_add(radius1=r,radius2=r2 or r,depth=d.length,location=(a+b)/2,rotation=d.to_track_quat('Z','Y').to_euler(),vertices=20);o=bpy.context.object;o.data.materials.append(m);bpy.ops.object.shade_smooth()
    for p,q in((a,r),(b,r2 or r)):sph(p,q,m)
def sph(p,r,m,s=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=p,segments=24,ring_count=14);o=bpy.context.object;o.scale=s;o.data.materials.append(m);bpy.ops.object.shade_smooth()
def ik(a,b,l1,l2,s):
    d=math.hypot(b[0]-a[0],b[1]-a[1]);d=min(d,l1+l2-.002);t=math.atan2(b[1]-a[1],b[0]-a[0]);k=math.acos(max(-1,min(1,(l1*l1+d*d-l2*l2)/(2*l1*d))));return (a[0]+l1*math.cos(t+s*k),a[1]+l1*math.sin(t+s*k))
def bike(ph,fc,rot):
    tyre=mat((.015,.015,.018),.8);rim=mat((.5,.5,.52),.3,1);fr=mat(fc,.25);bk=mat((.02,.02,.025),.4)
    for x in(-.52,.52):
        bpy.ops.mesh.primitive_torus_add(major_radius=.325,minor_radius=.035,location=(x,0,.36),rotation=(math.pi/2,0,0),major_segments=48);bpy.context.object.data.materials.append(tyre);bpy.ops.mesh.primitive_torus_add(major_radius=.285,minor_radius=.012,location=(x,0,.36),rotation=(math.pi/2,0,0),major_segments=48);bpy.context.object.data.materials.append(rim)
        for q in range(8):a=rot+q*math.pi/8*2;cyl((x,0,.36),(x+.285*math.cos(a),0,.36+.285*math.sin(a)),.006,rim)
    B=(-.06,0,.33);St=(-.20,0,.80);Hd=(.36,0,.86);Hb=(.40,0,.70)
    for a,b,r in((B,St,.024),(St,Hd,.022),(B,Hb,.028),(Hd,Hb,.026),(B,(-.52,.05,.36),.014),(St,(-.52,.05,.36),.013),(B,(-.52,-.05,.36),.014),(St,(-.52,-.05,.36),.013)):cyl(a,b,r,fr)
    for y in(-.05,.05):cyl((.41,y,.68),(.52,y,.36),.016,bk)
    cyl(St,(-.235,0,.93),.014,bk);sph((-.24,0,.945),.07,bk,(1.9,.9,.45));cyl(Hd,(.36,0,.96),.016,bk);cyl((.40,-.26,.97),(.40,.26,.97),.014,bk);cyl((.36,0,.96),(.40,0,.97),.016,bk)
    p=[]
    for s in(0,1):
        a=-ph+s*math.pi;e=(B[0]+.165*math.cos(a),B[2]+.165*math.sin(a));y=-.09 if s==0 else .09;cyl((B[0],y*.6,B[2]),(e[0],y*.6,e[1]),.013,bk);cyl((e[0],y*.6,e[1]),(e[0],y*1.6,e[1]),.018,bk);p.append((e,y*1.35))
    return p
def render(S,n):S.render.filepath=f'{OUT}/{n}.png';bpy.ops.render.render(write_still=True)
COL=[((.85,.07,.05),(.9,.9,.9)),((.02,.30,.75),(.95,.55,.03)),((.95,.62,.02),(.05,.05,.06)),((.03,.50,.25),(.8,.08,.06))]
for ci,(jc,fc) in enumerate(COL):
    for k in range(NF+(1 if ci==0 else 0)):
        S=setup();ph=k/NF*2*math.pi;ch=k==NF
        jer=mat(jc,.6);sh=mat((.02,.02,.03),.6);sk=mat((.62,.38,.26),.6);he=mat(fc,.25);so=mat((.9,.9,.9),.7)
        if not ch:
            ped=bike(ph,fc,-ph*2);bob=.012*math.sin(2*ph);hip=(-.21,1.02+bob);shd=(.13,1.40+bob);hand=(.40,.99)
            for e,y in ped:
                an=(e[0]-.05,e[1]+.09);kn=ik(hip,an,.44,.45,1);cyl((hip[0],y*.9,hip[1]),(kn[0],y,kn[1]),.085,sh,.062);cyl((kn[0],y,kn[1]),(an[0],y,an[1]),.058,sk,.036);sph((e[0]+.02,y,e[1]+.045),.05,so,(1.9,.9,.8))
            for y in(-.17,.17):
                el=ik(shd,hand,.30,.30,-1);cyl((shd[0],y,shd[1]),(el[0],y*1.25,el[1]),.055,jer,.045);cyl((el[0],y*1.25,el[1]),(hand[0],y*1.2,hand[1]+.02),.038,sk,.03)
            cyl((hip[0],0,hip[1]+.02),(shd[0]-.02,0,shd[1]-.02),.135,jer,.16);H=(.27,0,1.62+bob);cyl((shd[0]+.03,0,shd[1]+.03),(H[0]-.03,0,H[2]-.05),.05,sk)
        else:
            hip=(0,.86);shd=(0,1.36)
            for y in(-.09,.09):cyl((0,y,.86),(.02*(1 if y>0 else -1),y*1.4,.48),.085,sh,.06);cyl((.02*(1 if y>0 else -1),y*1.4,.48),(0,y*1.6,.1),.056,sk,.036);sph((.03,y*1.6,.05),.05,so,(1.9,.9,.8))
            for x in(-1,1):cyl((x*.15,0,1.40),(x*.36,-.02,1.62),.055,jer,.045);cyl((x*.36,-.02,1.62),(x*.42,-.03,1.92),.038,sk,.03)
            cyl((0,0,.92),(0,0,1.33),.135,jer,.16);H=(0,0,1.64);cyl((0,0,1.4),(0,0,1.58),.05,sk)
        sph(H,.115,sk,(1,.9,1.15));sph((H[0]-.02,0,H[2]+.055),.135,he,(1.22,.95,.82));sph((H[0]+.085,0,H[2]-.0),.06,mat((.01,.01,.02),.1),(.8,1.5,.55))
        render(S,'cheer' if ch else f'{ci}_{k:02d}')
