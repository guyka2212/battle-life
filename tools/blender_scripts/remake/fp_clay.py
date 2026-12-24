# quick look at the canonical left arm: args <out png> [part,part] [h scale]
import sys; S_=SCRIPT_ARGS; RD=r"C:/Users/User/Documents/battle life/battle lifebattle life/tools/blender_scripts/remake/"; out=S_[0]; only=S_[1].split(",") if len(S_)>1 and S_[1]!="all" else None; hs=float(S_[2]) if len(S_)>2 else 1.6
SCRIPT_ARGS=[out.rsplit("/",1)[0],RD+"final","none","520","10"]; _s=open(RD+"sheet.py",encoding="utf-8").read(); exec(_s[:_s.index("def sold_mat")]); sc_,cam_,bg_,L_,TH_,OUT_=sc,cam,bg,L,TH,OUT
for _f in ("_sdf.py","soldier_parts.py","_bake.py","fp_parts.py"): exec(open(RD+_f,encoding="utf-8").read())
COL=[(.030,.036,.043),(.15,.18,.080),(.24,.245,.245),(.045,.049,.055),(.013,.013,.014),(.5,.3,.05),(1,.6,.2),(.20,.155,.09),(.75,.30,.045),(.062,.055,.046)]; ms=[]
for i,c in enumerate(COL): m=bpy.data.materials.new("c%d"%i); m.use_nodes=True; b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); b.inputs[0].default_value=(*c,1); b.inputs["Roughness"].default_value=.5; ms.append(m)
import time; tm={}
for n,(f,p,(lo,hi),h,t,w) in FPARTS.items():
    if only and n not in only: continue
    t0=time.time(); v,q=mesh(f,lo,hi,h*hs); o=mesh_obj(n,v,q,sc_.collection); s=p(v[q].mean(1)); [o.data.materials.append(m) for m in ms]; o.data.polygons.foreach_set("material_index",s.astype(np.int32)); o.data.polygons.foreach_set("use_smooth",[True]*len(q)); o.data.update(); tm[n]=[len(q),round(time.time()-t0,1)]
sc,cam,bg,L,TH,OUT=sc_,cam_,bg_,L_,TH_,OUT_
def view(d,up,tgt,size,asp):
    T=Vector(tgt); D=Vector(d).normalized(); cam.location=T+D*size*3; z=D; x=Vector(up).cross(z).normalized(); R=Matrix((x,z.cross(x),z)).transposed().to_4x4(); R.translation=cam.location; cam.matrix_world=R; cam.data.angle_y=2*math.atan(1/6)
    for (o,r),e in zip(L,(4.6,3.2,.9)): o.data.energy=e; o.matrix_world=(R.to_3x3()@(Matrix.Rotation(math.radians(-r[0]*.8),3,'X')@Matrix.Rotation(math.radians(r[2]*-.7),3,'Y'))).to_4x4() if 0 else (R.to_3x3()@Vector(((-.7,.8,.7),(.9,.3,-.2),(0,-.6,.8))[L.index((o,r))])).to_track_quat('Z','Y').to_matrix().to_4x4()
    sc.render.resolution_x,sc.render.resolution_y=int(TH*asp),TH; sc.render.filepath=OUT+"/_c.png"; bpy.ops.render.render(write_still=True); im=bpy.data.images.load(sc.render.filepath,check_existing=False); a=np.empty(im.size[0]*im.size[1]*4,F); im.pixels.foreach_get(a); a=a.reshape(im.size[1],im.size[0],4).copy(); bpy.data.images.remove(im); return a
h=(0,.065,-.02)
grid([[view((.25,-.2,1),(0,1,0),h,.25,1),view((1,.1,.25),(0,1,0),h,.25,1),view((-.2,0,-1),(0,1,0),h,.25,1),view((-1,.3,.5),(0,1,0),h,.25,1)],[view((.4,0,1),(-1,0,0),(0,-.25,0),.30,2),view((1,0,.15),(0,0,1),(0,-.25,0),.30,2)],[view((.5,0,-1),(-1,0,0),(0,-.16,0),.17,2),view((-.6,0,-1),(-1,0,0),(0,-.16,0),.17,2)]],out.rsplit("/",1)[1]); result["t"]=tm
