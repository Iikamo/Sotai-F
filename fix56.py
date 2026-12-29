"""Figure05 v056: no swelling at the sides of the back when an arm goes up.
The armature turns the skin with "preserve volume", which pushes the skin between trunk and arm outwards. Around the shoulder a second armature modifier without it is mixed in
(same input, same weights, same bones). Setting 背中のふくらみ : 0 = without, 1 = as in v055. The soft body and its settings are not touched.
blender -b --disable-autoexec -P fix56.py -- build56"""
import bpy,json,sys
import numpy as np
GROUP='F56 • 背中のふくらみを抑える';PROP='背中のふくらみ';EDIT='F56 • 背中のふくらみ • 量';ARM2='F56 • 骨架 • 背中'
MIX=(.85,.5);SPAN=(.25,.55);GATE=.3
ss=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0.,1.))
def trunk(o,r):
    """share of the weight that belongs to the trunk (everything but the arm and the hand), per point"""
    G={g.index:not any(k in g.name for k in('arm','hand','thumb','index','middle','ring','pinky')) for g in o.vertex_groups if g.name in r.data.bones and r.data.bones[g.name].use_deform};t=np.zeros(len(o.data.vertices));a=t.copy()
    for v in o.data.vertices:
        for g in v.groups:
            if g.group in G:a[v.index]+=g.weight;t[v.index]+=g.weight*G[g.group]
    return t/np.maximum(a,1e-6)
def mask(V,r,mix=MIX,span=SPAN,T=None,gate=GATE):
    """share of the plain bending : around the shoulder joint, 0 from span[1] of the upper arm on, and only where trunk and arm both pull (T) ; mix = back, front"""
    M=np.array(r.matrix_world);m=np.zeros(len(V));at=lambda n:(M@np.r_[np.array(r.data.bones[n].head_local),1])[:3]
    for s in 'lr':
        a,b=at('c_arm_twist_offset.'+s),at('forearm_stretch.'+s);d=b-a;l=np.linalg.norm(d);t=(V-a)@(d/l)/l;side=(V[:,0]>0)==(a[0]>0);m=np.where(side,1-ss((t-span[0])/(span[1]-span[0])),m)
    f=ss((V[:,1]+.005)/.045);m=m*(mix[0]*f+mix[1]*(1-f));return m if T is None or not gate else m*ss(T/gate)
def add(h,r,c,first=False,mix=MIX,span=SPAN,gate=GATE):
    """on one object ; the vertex group belongs to the mesh, so it is filled once"""
    if first:
        n=len(h.data.vertices);x=np.empty(n*3,'f4');h.data.shape_keys.key_blocks[0].data.foreach_get('co',x);W=np.array(h.matrix_world);V=x.reshape(-1,3)@W[:3,:3].T+W[:3,3]
        vg=h.vertex_groups.get(GROUP) or h.vertex_groups.new(name=GROUP);vg.remove(list(range(n)));q=(mask(V.astype(float),r,mix,span,trunk(h,r),gate)*200).round().astype(int)
        for u in np.unique(q[q>0]):vg.add(np.where(q==u)[0].tolist(),u/200.,'REPLACE')
    base=h.modifiers['骨架'];w=h.modifiers.new(EDIT,'VERTEX_WEIGHT_EDIT');w.vertex_group=GROUP;w.default_weight=0.;w.falloff_type='CURVE'
    for p in w.map_curve.curves[0].points:p.location[1]=0.
    w.map_curve.update()
    if c is None:w.mask_constant=0.
    else:
        dr=w.driver_add('mask_constant').driver;dr.type='SCRIPTED';v=dr.variables.new();v.name='v';v.targets[0].id=c;v.targets[0].data_path=f'["{PROP}"]';dr.expression='v'
    n=h.modifiers.new(ARM2,'ARMATURE');n.object=r;n.use_deform_preserve_volume=False;n.use_multi_modifier=True;n.vertex_group=GROUP;n.use_vertex_groups=base.use_vertex_groups;n.use_bone_envelopes=base.use_bone_envelopes
    for m in(w,n):m.show_viewport=base.show_viewport;m.show_render=base.show_render
    h.modifiers.move(h.modifiers.find(EDIT),h.modifiers.find('骨架'));h.modifiers.move(h.modifiers.find(ARM2),h.modifiers.find('骨架')+1)
def build(src,dest):
    from standard30 import load,C,save22,S,values,defaults
    c,o,r=load(src,True);S._busy=True;spec=json.loads(c['f05_spec']);orig=json.loads(c['f30_original']);assert PROP not in c
    c[PROP]=0.;c.id_properties_ui(PROP).update(min=0.,max=1.,default=0.,precision=2,description='腕を上げたときの背中の両脇のふくらみ（1で従来の状態）')
    spec[PROP]=dict(lo=0.,hi=1.,default=0.,key='F56_Back');orig[PROP]=1.;c['f05_spec']=json.dumps(spec,ensure_ascii=False);c['f30_original']=json.dumps(orig,ensure_ascii=False);c['f56_back']=True
    h=c.get('f24_source') or bpy.data.objects['F24 • 接触の入力'];add(h,r,c,True);add(o,r,c);c.update_tag();h.update_tag();o.update_tag();C.view_layer.update();assert values(c)==defaults(c);save22(dest)
if __name__=='__main__':
    from pathlib import Path
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    if 'build56' in sys.argv:
        from standard30 import DEST,sha
        src=DEST/'Versions/Figure05_v055_Contact.blend';dest=DEST/'Versions/Figure05_v056_Back.blend';assert not dest.exists();print('QA source',sha(src));build(src,dest);print('QA saved',sha(dest))
