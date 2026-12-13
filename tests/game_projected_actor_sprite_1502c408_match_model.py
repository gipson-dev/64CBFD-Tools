"""Root byte contract with five literal original helpers and three opaque leaves."""
from tools.experiments.game_projected_actor_sprite_1502c408_match import *
from dataclasses import dataclass,replace
from functools import lru_cache
import itertools,math
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_animation_timeline_oracle import bits,floating,signed
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests import game_projected_packet_oracle as projection

ENTRY=0x1502C408;INDEX_FN=0x1502C3BC;PREPARE=0x15094F70;DESCRIBE=0x15095060;EMIT=0x150950D4;RENDER=0x15095760;PROJECT=0x1509563C;TRANSFORM=0x150A7A00;DRAW=0x15095A90
BASE=0x800CC2D0;STRIDE=812;ENABLE=0x800BEAC0;TABLE=0x8008CA4C;DESC=0x800D2C90
SOURCES=0x80500000;FRAMES=0x80400000;FRAME_MIDDLE=FRAMES+512;OUTPUT=0x60000;VIEWS=0x50000;MATRIX=0x800D2CA8;FRAME_INDEX=0x80082FA4;VIEW_BASE=0x800BE628;VIEW_INDEX=0x800BE9C0;NEAR=0x800D9B20;MARK=0x700000
REGIONS=((BASE-16,26*STRIDE+32),(TABLE-16,70*4+32),(SOURCES-16,70*12+32),(FRAMES-16,1024+32),(OUTPUT-16,4096+32),(DESC-16,32),(VIEWS,0x300),(MATRIX,128),(FRAME_INDEX-4,16),(VIEW_BASE-4,16),(VIEW_INDEX-4,16),(NEAR-4,16),(ENABLE-4,16),(MARK,16))
KEYS=tuple(p+i for p,n in REGIONS for i in range(n));assert len(KEYS)==len(set(KEYS));OFFSETS={p:i for i,p in enumerate(KEYS)}
U=lambda x:x&0xFFFFFFFF;H=lambda x:((x&65535)^32768)-32768
ARGC={INDEX_FN:1,PREPARE:9,DESCRIBE:3,EMIT:10,RENDER:2,TRANSFORM:8,DRAW:9}
@dataclass(frozen=True)
class Case:
    seed:int=0
    phase:int=0
    slot:int=0
    gate:int=0
    alpha:int=255
    width:int=17
    active:int=1
    definition:int=11
    frame:int=0
    position:int=0
    asset:int=0
    projection:int=2
    mutation:int=0

def actor(c):return U(BASE+c.slot*STRIDE)
def packet(c):return STACK+c.phase-20
def outputs(c):return tuple(STACK+c.phase-128-72+i for i in(0x44,0x40,0x3C,0x38))
def coordinates(pattern):
    return((17.75,-91.25,255.5),(32767.75,32768.25,65535.75),(-32768.75,-32769.5,-65536.75),(-0.0,0.0,-0.5),(2147483520.0,-2147483008.0,16384.99))[pattern%5]
def transformed(c):return tuple(map(bits,(17.25,-91.5,0.25,(0.5,1.0,1.5,2.0,3999.0,4000.0,4096.0)[c.projection%7])))
def wire(m):return bytes(m.cache)if isinstance(m,Memory)else bytes(m[p]for p in KEYS)
class Memory(dict):
    def __init__(self,initial):super().__init__(initial);self.cache=bytearray(initial[p]for p in KEYS)
    def __setitem__(self,k,v):
        super().__setitem__(k,v);index=OFFSETS.get(k)
        if index is not None:self.cache[index]=v
    def update(self,*args,**kwargs):
        for k,v in dict(*args,**kwargs).items():self[k]=v
def public(m):return{p:v for p,v in m.items()if not STACK-640<=p<STACK+544}
def fixture(c):
    m={STACK+i:(i*17+c.seed*13+0xA5)&255 for i in range(-640,544)}
    for p,n in REGIONS:m.update({p+i:(i*29+c.seed*11+0x5A)&255 for i in range(n)})
    for i in range(26):
        p=BASE+i*STRIDE;put(m,p,(i+c.seed)%4);m[p+7]=(i*17+c.seed)&255;m[p+0x122]=(i*13+c.seed)&255;m[p+0x136]=(i*11+c.seed)&255;put(m,p+0x60,(i*255+c.seed)&65535,2)
        for at,value in zip((0x14,0x18,0x1C),(3.25+i,-7.5-i,17.0+i)):put(m,p+at,bits(value))
    for i in range(70):
        p=SOURCES+i*12;put(m,TABLE+4*i,p);put(m,p,FRAME_MIDDLE if c.asset==1 else 0x07000000+i*0x1000+c.seed);m[p+4]=(i*3+c.seed)&255;m[p+5]=(i+c.seed*7)&255;put(m,p+6,0x8001+i,2);put(m,p+8,0x7000+i,2);m[p+10]=(i+3)&255;m[p+11]=(255-i)&255
    for i in range(256):put(m,FRAMES+4*i,0x01020300+i*0x101)
    put(m,ENABLE,c.gate,1)
    if 0<=c.slot<26:
        p=actor(c);put(m,p,c.active);m[p+7]=c.alpha;m[p+0x122]=c.width;m[p+0x136]=c.definition;put(m,p+0x60,c.frame,2)
        for at,v in zip((0x14,0x18,0x1C),coordinates(c.position)):put(m,p+at,bits(v))
    if c.asset==2:
        index=c.definition if c.definition<70 else 11;put(m,TABLE+4*index,DESC);put(m,DESC,0x07004567);put(m,DESC+4,0x2468,2);put(m,DESC+6,0x8001,2);put(m,DESC+8,0x7000,2);m[DESC+10]=3;m[DESC+11]=0xFC
    for i in range(2):
        for at,v in zip((0xC,0x10,0x34,0x38),projection.frame_values(i)):put(m,VIEWS+i*0x180+at,bits(v))
        for view in(0,3):
            scale,translation=projection.viewport_values(view);put(m,VIEWS+i*0x180+view*16+0x44,scale,2);put(m,VIEWS+i*0x180+view*16+0x4C,translation,2)
    put(m,FRAME_INDEX,c.seed&1);put(m,VIEW_BASE,VIEWS);put(m,VIEW_INDEX,3 if c.seed&1 else 0,1);put(m,NEAR,bits(1.0));return m

def effect(m,c,target,args):
    put(m,MARK,target);p=actor(c)
    if target==EMIT:
        if c.mutation==1:
            for at,v in zip((0x14,0x18,0x1C),coordinates((c.position+1)%5)):put(m,p+at,bits(v))
            m[p+7]=3;m[p+0x122]=255;put(m,p,3);put(m,p+0x60,0xFFFF,2)
        elif c.mutation==2:
            index=c.definition if c.definition<70 else 11;src=read(m,TABLE+4*index);m[src+4]^=0x55;put(m,src+6,0xFFFE,2)
        elif c.mutation==3:put(m,OUTPUT+0x300,0x12345678)
        elif c.mutation==4:m[ENABLE]=255
    elif target==TRANSFORM:
        if c.mutation==5:projection.mutate(m)
        elif c.mutation==6:put(m,NEAR,bits(1.25))
    elif target==DRAW:
        if c.mutation==7:m[args[1]+13]=0xA7;put(m,p,0)
        elif c.mutation==8:put(m,DESC+4,0xBEEF,2);put(m,OUTPUT+0x308,0x89ABCDEF)
def returned(c,target,args):
    if target==EMIT:return U(args[0]+(0 if c.mutation==9 else 8*(1+c.seed%2)))
    if target==DRAW:return U(args[0]+(24 if c.mutation==10 else 8))
    return 0xDEADBEEF

def reference(initial,c):
    m=Memory(initial);calls=[];observations=[];packets=[];writes=[];q=packet(c);out=OUTPUT
    def observe(t,args):
        args=tuple(map(U,args));calls.append((t,args));observations.append((t,args,wire(m)))
        if t in(PREPARE,DESCRIBE,RENDER,DRAW):
            ptr=args[{PREPARE:3,DESCRIBE:2,RENDER:1,DRAW:1}[t]];packets.append((t,ptr,bytes(m[ptr+i]for i in range(20))))
    def emit(a,b,root=True):
        nonlocal out
        for at,v in((out,a),(out+4,b)):
            put(m,at,U(v))
            if root:writes.append(('W',at,4,U(v)))
        out+=8
    if m[ENABLE]!=0:return m,calls,observations,packets,writes,out
    p=actor(c);alpha=m[p+7];width=m[p+0x122];frame=H(read(m,p+0x60,2))
    if alpha==0:return m,calls,observations,packets,writes,out
    extent=(15 if read(m,p)==3 else 19)*width
    observe(INDEX_FN,(c.slot,));index=m[p+0x136];index=index if index<70 else 11
    emit(0xDE000000,SYMBOLS['D_800873D0']);emit(0xE7000000,0)
    src=read(m,TABLE+4*index);observe(PREPARE,(out,src,frame,q,0,0,0,2,3));observe(DESCRIBE,(src,frame,q));put(m,q+16,DESC)
    value=read(m,src)
    if value>=0x10000000:value=read(m,U(value+4*(frame>>8)))
    put(m,DESC,value)
    for dst,at,n in((4,6,2),(6,8,2),(8,10,1),(9,11,1),(10,4,1)):put(m,DESC+dst,read(m,src+at,n),n)
    args=(out,DESC,0,0,0,0,2,256,256,3);observe(EMIT,args);effect(m,c,EMIT,args);out=returned(c,EMIT,args)
    x,y,z=(floating(read(m,p+i))for i in(0x14,0x18,0x1C))
    for at,v in((0,math.trunc(x)),(2,math.trunc(projection.rounded(y+float(width//2)))),(4,math.trunc(z)),(6,extent),(8,extent),(10,alpha),(13,0)):put(m,q+at,U(v),1 if at in(10,13)else 2)
    observe(RENDER,(out,q));coords=tuple(bits(float(H(read(m,q+2*i,2))))for i in range(3));outs=outputs(c)
    observe(PROJECT,(*coords,*outs,bits(4000.0)))
    args=(MATRIX+read(m,FRAME_INDEX)*64,*coords,*outs);observe(TRANSFORM,args)
    for at,v in zip(outs,transformed(c)):put(m,at,v)
    effect(m,c,TRANSFORM,args)
    result,active=projection.project_reference(m,outs,transformed(c),mode=0);m=Memory(result)
    if active:
        emit(0xE7000000,0,False);address=read(m,VIEW_BASE)+read(m,FRAME_INDEX)*0x180+read(m,VIEW_INDEX,1)*16
        depth,w=floating(read(m,outs[2])),floating(read(m,outs[3]));scale,translation=H(read(m,address+0x44,2)),H(read(m,address+0x4C,2))
        v=projection.rounded(projection.rounded(float(translation)+projection.rounded(projection.rounded(depth/w)*float(scale)))*32.0)
        emit(0xEE000000,U(math.trunc(v)<<16),False);args=(out,q,read(m,outs[0]),read(m,outs[1]),read(m,outs[3]),1,0,0,0);observe(DRAW,args);effect(m,c,DRAW,args);out=returned(c,DRAW,args)
    emit(0xDE000000,SYMBOLS['D_80087408']);return m,calls,observations,packets,writes,U(out)

@lru_cache(maxsize=1)
def helper_code():
    receipt=json.loads((O/'helper-inventory-v9.json').read_bytes());assert receipt['passed'];result={}
    for name,pin in receipt['complete_helpers'].items():
        p=O/('original-helper-'+name+'.bin');assert sha(p)==pin['SHA256'];entry=int(pin['VA'],0);words=struct.unpack('>%dI'%pin['words'],p.read_bytes());result.update(zip(range(entry,entry+4*len(words),4),words))
    return result
class Oracle(FactoryOracle):
    def __init__(self,words,c,initial=None):
        super().__init__(words,fixture(c)if initial is None else initial,c,entry=ENTRY,s={},arguments=(OUTPUT,U(c.slot)),connected=helper_code());self.memory=Memory(self.memory);self.before=self.r[:];self.before_f=self.f[:];self.observations=[];self.packet_observations=[];self.root_writes=[]
    def put(self,p,v,n):
        super().put(p,v,n)
        if getattr(self,'recording',False)and getattr(self,'own_instruction',False)and ENTRY<=self.current_pc<ENTRY+512 and not STACK-640<=p<STACK+544:self.root_writes.append(('W',p,n,v&((1<<(8*n))-1)))
    def record_call(self,t):
        if t==PROJECT:a=(self.f[12],self.f[14],self.r[6],self.r[7],*(self.get(self.r[29]+i,4)for i in(16,20,24,28)))
        else:assert t in ARGC,hex(t);a=self.arguments(ARGC[t])
        a=tuple(map(U,a));self.calls.append((t,a));self.events.append(('CALL',t,a));self.observations.append((t,a,wire(self.memory)))
        if t in(PREPARE,DESCRIBE,RENDER,DRAW):
            p=a[{PREPARE:3,DESCRIBE:2,RENDER:1,DRAW:1}[t]];self.packet_observations.append((t,p,bytes(self.memory[p+i]for i in range(20))))
    def hook(self,t):
        assert t in(EMIT,TRANSFORM,DRAW),hex(t);a=self.calls[-1][1]
        if t==TRANSFORM:
            for at,v in zip(a[4:],transformed(self.case)):put(self.memory,at,v)
        effect(self.memory,self.case,t,a);value=returned(self.case,t,a)
        for i in range(5):put(self.memory,self.r[29]+4*i,0xB5000000+i)
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xA5000000+reg
        self.f[:20]=[0xA5000000+i for i in range(20)];self.r[2]=value;self.hi=0xA5000010;self.lo=0xA5000011
def compare(words,c,initial=None):
    initial=fixture(c)if initial is None else initial;want,calls,obs,packets,writes,result=reference(initial,c);m=Oracle(words,c,initial);m.run()
    assert public(m.memory)==public(want),(c,'public',[(hex(p),m.memory.get(p),want.get(p))for p in sorted(set(m.memory)|set(want))if not STACK-640<=p<STACK+544 and m.memory.get(p)!=want.get(p)][:8])
    assert m.r[2]==result,(c,'returned cursor',hex(m.r[2]),hex(result))
    assert m.calls==calls,(c,'calls',[(j,a,b)for j,(a,b)in enumerate(zip(m.calls,calls))if a!=b][:4],len(m.calls),len(calls))
    assert m.observations==obs,(c,'complete public callback snapshots')
    assert m.packet_observations==packets,(c,'all20 actual private packet bytes')
    assert m.root_writes==writes,(c,'root command writes',m.root_writes,writes)
    assert all(m.r[i]==m.before[i]for i in(*range(16,24),28,29,30,31))and m.f[20:]==m.before_f[20:],(c,'saved ABI')
    assert wire(m.memory)==bytes(m.memory[p]for p in KEYS),'public byte cache differs from literal memory'
    return m
def cases():
    frames=(0,255,256,32767,-1,-256,-32768)
    rows=[Case(seed=i,phase=8 if i&1 else 0,slot=(0,1,12,24,25)[i%5],width=i,active=3 if i&1 else-1,definition=i,frame=frames[i%7],position=i%5,asset=i%2,projection=i%7,mutation=i%11)for i in range(256)]
    rows +=[Case(seed=800+i,phase=8 if i&1 else 0,width=255,active=3,definition=69,frame=-32768,position=i%5,asset=i%2,projection=3,mutation=i)for i in range(11)]
    rows +=[Case(seed=900+i,gate=gate,alpha=alpha,slot=slot)for i,(gate,alpha,slot)in enumerate(((1,255,0),(255,0,-1),(255,255,0x7FFFFFFF),(0,0,0),(0,0,25)))]
    rows +=[Case(seed=950+i,asset=2,definition=11,width=width,projection=3,mutation=0)for i,width in enumerate((0,1,127,128,255))]
    return rows
def main():
    dest=O/'model-v10.json';assert not dest.exists();truth=struct.unpack('>128I',(O/'original-target.bin').read_bytes());raw=tuple(bound_blob(*payload(O/'candidate-v5-owner.o',FN),SYMBOLS));vis=set();rows=cases()
    assert SYMBOLS['D_800CC406']==BASE+0x136
    for j,c in enumerate(rows):
        for label,words in(('retail',truth),('raw',raw)):
            m=compare(words,c)
            if label=='retail':vis.update(m.visits)
        if j%25==0:print('CASES',j,flush=True)
    row=dict(passed=True,cases=len(rows),runs=2*len(rows),raw_words=len(raw),retail_words=128,frame=128,public_wire_bytes=len(KEYS),all_public_bytes_arguments_callbacks_returns_root_command_writes_saved_ABI_and20_packet_bytes_equal=True,all256_width_and_definition_bytes_covered=True,five_actual_original_helpers_connected=True,opaque_leaves=[hex(t)for t in(EMIT,TRANSFORM,DRAW)],source_descriptor_alias_live_copy_order_qualified=True,word_truncation_then_low_halfword_and_post_callback_positions_qualified=True,root_packet_SP_offset=108,retail_words_visited=sum(ENTRY<=p<ENTRY+512 for p in vis),unvisited_retail_indices=[i for i in range(128)if ENTRY+4*i not in vis],native_float_domain_finite_signed_word_conversions_only=True,source_installed=False,new_matching_credit=0)
    (O/'cases-v10.json').write_text(json.dumps([c.__dict__ for c in rows],indent=2)+'\n');dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
