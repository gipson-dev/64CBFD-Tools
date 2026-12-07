"""Independent grouping/rotation model with mutable services and real providers."""
from tools.experiments.game_mesh_centroid_rotation_151196d4_match import O,R,B,payload,bound_blob,SYMBOLS
from dataclasses import dataclass,replace
import itertools,json,math,struct
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_animation_timeline_oracle import bits,floating,signed
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import CFG
ENTRY=0x151196d4;PROP=0x151194d4;ANGLE=0x150484a0;SINE=0x15048a40;COS=0x150489b0
MESH,VERTS,ALT,COMMANDS,SCALE=0x30000,0x50000,0x60000,0x70000,0x800a315c
U=lambda v:v&0xffffffff;H=lambda v:((v&65535)^32768)-32768
def f32(v):return floating(bits(v))
image=(B/'conker/build/conker.us.elf').read_bytes()
def image_bytes(address,size):
    at=elf_slot_offset(image,address,size);return image[at:at+size]
CONSTANTS={a+i:v for a,n in((0x8009a020,0x800),(0x80098de0,28),(SCALE,4))for i,v in enumerate(image_bytes(a,n))}
SCALE_FLOAT=floating(read(CONSTANTS,SCALE))
@dataclass(frozen=True)
class Case:
    pattern:int=0;count:int=6;kind:int=0;preflags:int=0;code:int=64;mode:int=0;mutation:int=0;phase:int=0;seed:int=1
def capacity(c):return 608 if c.count==601 else 16
def coordinates(c,i):
    if c.pattern==0:return (20+10*i,i%3,5*(i%2))
    if c.pattern==1:return ((30 if i%2 else -30),i%2,0)
    if c.pattern==2:return ((-32768,32767,-32768,-1,0,32767)[i%6],H(i*7777),(-32768,32767,32767,-1,0,-32768)[i%6])
    if c.pattern==3:return (i-3,0,3-i)
    if c.pattern==4:return (10 if i%2 else 20,0,0)
    if c.pattern==5:return (21,i,21)
    if c.pattern in(6,7):return (0,i,30 if c.pattern==6 else -30)
    if c.pattern in(8,9):return (30 if c.pattern==8 else -30,i,0)
    return (32767,0,0)
def fixture(c):
    m={STACK+c.phase+i:(i*17+c.seed*13+165)&255 for i in range(-8192,512)};m.update(CONSTANTS)
    for base,n in((MESH,160),(VERTS,16*capacity(c)),(ALT,16*capacity(c)),(COMMANDS,256)):m.update({base+i:(i*29+c.seed*11+90)&255 for i in range(n)})
    for base in(VERTS,ALT):
        for i in range(capacity(c)):
            xyz=coordinates(c,i)
            for j,v in enumerate(xyz):put(m,base+16*i+2*j,v,2)
            flag=(0x77 if i%3==0 else 1 if i%3==1 else 0xffff)if c.preflags==1 else 1 if c.preflags==2 and i else 0
            put(m,base+16*i+6,flag,2)
    for p,v,n in((0x16,c.count,2),(0x1c,COMMANDS,4),(0x28,VERTS,4),(0x54,c.kind,2),(0x84,0x11223344,4)):put(m,MESH+p,v,n)
    for i,(op,w)in enumerate(((1,0x04000000),(5,0x00140a00),(5,0x00281e14),(5,0x00322814),(0xdf,0))):put(m,COMMANDS+8*i,op<<24);put(m,COMMANDS+8*i+4,w)
    return m
def public(m,c):return{a:b for a,b in m.items()if not STACK+c.phase-8192<=a<STACK+c.phase+512}
def snapshot(m,c):return(bytes(m[MESH+i]for i in range(160)),bytes(m[VERTS+i]for i in range(16*capacity(c))),bytes(m[ALT+i]for i in range(16*capacity(c))),read(m,SCALE))
def angle_answer(c):return bits(float(c.code)/SCALE_FLOAT)
def cosine_word(m,arg):
    a=arg&255
    if a<65:return read(m,0x8009a220+4*a)
    if a<129:return read(m,0x8009a420-4*a)^0x80000000
    if a<193:return read(m,0x8009a020+4*a)^0x80000000
    return read(m,0x8009a620-4*a)
def effect(m,c,t,ordinal,angle_base):
    if t==PROP:
        if c.mutation&1:put(m,MESH+0x16,0 if c.count>=32768 else min(c.count,3),2);put(m,MESH+0x54,0x21,2)
    elif t==ANGLE and c.mutation&2:put(m,MESH+0x28,ALT);put(m,MESH+0x16,min(c.count,3),2)
    elif t==SINE and c.mutation&4:put(m,SCALE,bits(2.0*SCALE_FLOAT));put(m,angle_base,32767,2);put(m,MESH+0x16,0,2)
    elif t==COS and c.mutation&8:put(m,MESH+0x16,min(c.count+1,12),2);put(m,angle_base+16+6,1,2);put(m,angle_base+16+4,-32768,2)
def reference(initial,c):
    m=dict(initial);calls=[];observations=[];counts={};angle_base=VERTS
    def record(t,a):
        calls.append((t,tuple(a)));observations.append(snapshot(m,c));counts[t]=counts.get(t,0)+1
    def prop(mesh,pos,threshold,group,depth=0):
        assert depth<32;record(PROP,(mesh,pos,U(threshold),group))
        if not c.mode&1:
            v=pos+16
            if v<VERTS+16*capacity(c)and read(m,v+6,2)==0:put(m,v+6,group,2)
            effect(m,c,PROP,counts[PROP],angle_base);return
        cursor=read(m,mesh+0x1c);base=None;steps=0
        while m[cursor]!=0xdf:
            steps+=1;assert steps<32
            if m[cursor]==1:base=(read(m,cursor+4)&0xffffff)>>4
            elif m[cursor]==5:
                assert base is not None;packed=read(m,cursor+4);indices=packed;found=False
                for _ in range(3):
                    vertex=read(m,mesh+0x28)+16*((indices&255)//10+base)
                    if all(H(read(m,vertex+2*j,2))==H(read(m,pos+2*j,2))for j in range(3)):found=True;put(m,vertex+6,group,2)
                    else:indices>>=8
                if found:
                    indices=packed
                    for _ in range(3):
                        vertex=read(m,mesh+0x28)+16*((indices&255)//10+base);x,z=H(read(m,vertex,2)),H(read(m,vertex+4,2))
                        if read(m,vertex+6,2)==0 and threshold<signed(U(x*x+z*z)):put(m,vertex+6,group,2);prop(mesh,vertex,threshold,group,depth+1)
                        indices>>=8
            cursor+=8
    def call(t,a):
        nonlocal angle_base
        record(t,a)
        if t==ANGLE:
            angle_base=read(m,MESH+0x28)
            if c.mode&4:
                x,z=map(floating,a);assert x==0 or z==0
                value=0 if x==0 and z>=0 else read(m,0x80098de0)if x==0 else read(m,0x80098de4)if x>0 else read(m,0x80098de8)
            else:value=angle_answer(c)
        elif c.mode&2:
            if t==SINE:value=call(COS,((a[0]-64)&255,))
            else:value=cosine_word(m,a[0])
        else:value=bits((0.5,-0.25,1.,-1.)[(c.seed+counts[t]-1)%4])if t==SINE else bits((1.,0.,-1.,0.75)[(c.seed+counts[t]-1)%4])
        effect(m,c,t,counts[t],angle_base);return value
    threshold=400 if read(m,MESH+0x54,2)in(0x21,0x22)else 100;cursor=read(m,MESH+0x28);put(m,MESH+0x84,1);group=0;index=0
    while index<read(m,MESH+0x16,2):
        x,z=H(read(m,cursor,2)),H(read(m,cursor+4,2))
        if read(m,cursor+6,2)==0 and threshold<signed(U(z*z+x*x)):group+=1;put(m,cursor+6,group,2);prop(MESH,cursor,threshold,group)
        index+=1;cursor+=16;assert index<=65535
    if not group:return m,calls,observations
    scale=floating(read(m,SCALE))
    while group:
        vertices=read(m,MESH+0x28);x=z=0
        for index in range(read(m,MESH+0x16,2)):
            cursor=vertices+16*index
            if read(m,cursor+6,2)==group:x=signed(U(x+H(read(m,cursor,2))));z=signed(U(z+H(read(m,cursor+4,2))))
        if x or z:
            angle=math.trunc(f32(floating(call(ANGLE,(bits(float(x)),bits(float(z)))))*scale))&255
            if group<angle:
                inverse=(-angle)&255;sine=floating(call(SINE,(inverse,)));cosine=floating(call(COS,(inverse,)));index=0
                while index<read(m,MESH+0x16,2):
                    cursor=vertices+16*index
                    if read(m,cursor+6,2)==group:
                        zf,xf=float(H(read(m,cursor+4,2))),float(H(read(m,cursor,2)));put(m,cursor+6,(((group-1)&3)<<8)|angle,2)
                        put(m,cursor,math.trunc(f32(f32(zf*sine)+f32(xf*cosine))),2);put(m,cursor+4,math.trunc(f32(f32(zf*cosine)-f32(xf*sine))),2)
                    index+=1;assert index<=65535
        group-=1
    return m,calls,observations
PROVIDERS=((1,PROP,'func_151194D4'),(2,SINE,'func_15048A40'),(2,COS,'func_150489B0'),(4,ANGLE,'func_150484A0'))
# Read immutable provider images once; every byte is checked before use.
import hashlib
PINS=json.loads((O/'interfaces-graph-v4.json').read_bytes())['windows']
IMAGES={name:(O/'interfaces-v4'/(name+'.bin')).read_bytes()for _,_,name in PROVIDERS}
for name,data in IMAGES.items():assert hashlib.sha256(data).hexdigest()==PINS[name]['sha256']
class Machine(FactoryOracle):
    def __init__(self,words,c):
        self.c=c;self.counts={};self.angle_base=VERTS;self.observations=[];connected={}
        for flag,t,name in PROVIDERS:
            if c.mode&flag:
                data=IMAGES[name];connected.update(zip(range(t,t+len(data),4),struct.unpack('>'+str(len(data)//4)+'I',data)))
        super().__init__(words,fixture(c),c,entry=ENTRY,s=SYMBOLS,arguments=(MESH,),connected=connected);self.saved_f=self.f[20:].copy()
    def execute(self,w):
        op,fmt,fs,fd,fn=w>>26,(w>>21)&31,(w>>11)&31,(w>>6)&31,w&63
        if op==17 and fmt==20 and fn==32:self.f[fd]=bits(float(signed(self.f[fs])))
        elif op==17 and fmt==16 and fn==13:self.f[fd]=U(math.trunc(floating(self.f[fs])))
        elif op==17 and fmt==16 and fn==7:self.f[fd]=self.f[fs]^0x80000000
        else:super().execute(w)
    def record_call(self,t):
        assert t in(PROP,ANGLE,SINE,COS),hex(t);a=tuple(map(U,self.arguments(4)))if t==PROP else(self.f[12],self.f[14])if t==ANGLE else(self.r[4],)
        self.calls.append((t,a));self.events.append(('CALL',t,a));self.observations.append(snapshot(self.memory,self.c));self.counts[t]=self.counts.get(t,0)+1
        if t==ANGLE:self.angle_base=read(self.memory,MESH+0x28)
    def hook(self,t):
        c=self.c;a=self.calls[-1][1];answer=None
        if t==PROP:
            assert not c.mode&1;v=a[1]+16
            if v<VERTS+16*capacity(c)and read(self.memory,v+6,2)==0:put(self.memory,v+6,a[3],2)
        elif t==ANGLE:assert not c.mode&4;answer=angle_answer(c)
        else:
            assert not c.mode&2;answer=bits((0.5,-0.25,1.,-1.)[(c.seed+self.counts[t]-1)%4])if t==SINE else bits((1.,0.,-1.,0.75)[(c.seed+self.counts[t]-1)%4])
        effect(self.memory,c,t,self.counts[t],self.angle_base)
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
        self.f[:20]=[0xa5000000+i for i in range(20)]
        if answer is not None:self.f[0]=answer
        self.hi,self.lo=0xa5000010,0xa5000011
    def verify(self,wanted):
        memory,calls,obs=wanted
        assert public(self.memory,self.c)==public(memory,self.c),('memory',self.c,[(hex(a),b,memory.get(a))for a,b in public(self.memory,self.c).items()if memory.get(a)!=b][:8])
        assert self.calls==calls,('calls',self.c,self.calls,calls)
        assert self.observations==obs,('observers',self.c)
        assert self.r[16:24]==self.before[16:24]and self.r[26:]==self.before[26:]and self.f[20:]==self.saved_f
        return self
def corpus():
    seed=0
    for pattern,count,kind,pre,code in itertools.product(range(6),(0,1,6),(0,0x21,0x22),(0,1),(0,1,2,64,127,255)):
        seed+=1;yield Case(pattern,count,kind,pre,code,phase=8*(seed%2),seed=seed)
    for pattern,count,kind,pre in itertools.product(range(6,10),(0,1,3,6,9),(0,0x21,0x22),(0,1)):
        seed+=1;yield Case(pattern,count,kind,pre,mode=7,phase=8*(seed%2),seed=seed)
    for pattern,count,kind,code in itertools.product(range(6),(3,6),(0,0x21,0x22),(64,128,255)):
        seed+=1;yield Case(pattern,count,kind,code=code,mode=1,phase=8*(seed%2),seed=seed)
    for code in(2,63,64,127,128,191,192,255):
        for pattern in(1,2):seed+=1;yield Case(pattern,code=code,mode=2,phase=8*(seed%2),seed=seed)
    for mutation,code in itertools.product(range(1,16),(0,2,127,255,-1)):
        seed+=1;yield Case(code=code,mutation=mutation,phase=8*(seed%2),seed=seed)
    for count,phase in itertools.product((32768,65535),(0,8)):
        seed+=1;yield Case(count=count,mutation=1,phase=phase,seed=seed)
    yield Case(pattern=10,count=601,preflags=2,code=1,seed=10001)
def streams():
    original=tuple(struct.unpack('>153I',(O/'original-target.bin').read_bytes()));raw=tuple(bound_blob(*payload(O/'selected-v16-owner.o','func_151196D4'),SYMBOLS));normal=tuple(bound_blob(*payload(O/'selected-v16-generated.o','func_151196D4'),SYMBOLS));assert normal==original;return original,raw,normal
def main():
    assert not(O/'guest-v17.json').exists();programs=streams();count=0;seen=set();provider={t:set()for t in(PROP,ANGLE,SINE,COS)}
    for c in corpus():
        wanted=reference(fixture(c),c);ms=[Machine(words,c).run().verify(wanted)for words in programs];a,b,d=ms
        assert(a.memory,a.r,a.f,a.hi,a.lo,a.condition,a.calls)==(d.memory,d.r,d.f,d.hi,d.lo,d.condition,d.calls)
        seen|={pc for pc in a.visits if ENTRY<=pc<ENTRY+612}
        for t,name in((PROP,'func_151194D4'),(ANGLE,'func_150484A0'),(SINE,'func_15048A40'),(COS,'func_150489B0')):provider[t]|={pc for pc in a.visits if t<=pc<t+len(IMAGES[name])}
        count+=1
        if count%200==0:print(json.dumps(dict(guest_cases_checked=count)),flush=True)
    cfg=CFG(programs[0],ENTRY);reachable={ENTRY+4*n[1]for n in cfg.edges if n[0]in('i','d')};assert seen==reachable,('missing coverage',list(map(hex,sorted(reachable-seen))))
    result=dict(passed=True,cases=count,executions=count*3,reachable_target_words=len(seen),unreachable_retained_word_indices=[i for i in range(153)if ENTRY+4*i not in reachable],real_provider_visited_words={hex(t):len(p)for t,p in provider.items()},real_angle_cases_axis_only=True,full_angle_sqrt_or_acos_paths_claimed=False,full_32bit_sum_to_float_conversion=True,mutable_count_type_base_scale_and_vertices=True,hostile_caller_saved_GPR_FPR_and_home_effects=True,all_raw_public_states_calls_observers_and_preserved_state_equal=True,original_normalized_complete_states_equal=True,hardware_FCSR_or_whole_parent_claimed=False,source_installed=False,matching_credit=0)
    (O/'guest-v17.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
