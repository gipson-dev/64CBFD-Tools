"""Independent constructor contract, live callback effects and mixed ABI lanes."""
from dataclasses import dataclass,replace
import itertools,json,struct
from tools.experiments import game_effect_constructor_151be850_match as p
from tools.tests.game_effect_constructor_151be850_programs import streams
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests import game_actor_corner_quad_1506e2cc_fp32 as fp
ENTRY=p.ENTRY;INIT=0x1510f800;QUERY=0x1510fd20;POLAR=0x151436b4;FACTORY=0x15157010;FALLBACK=0x151beee0;COPY=0x10022ec0;CONTEXT=0x150a49f4
POSITION,STATE,OUTPUT,SURFACE,MARK=0x30000,0x31000,0x50000,0x60000,0x70000
KINDS,SCALE,STATEPTR,SCENE=0x800aa8b0,0x800aa8dc,0x800d2e4c,0x800be9f0
FLOATS=(0,0x80000000,1,0x80000001,0x3fc00000,0xbfc00000,0x7f800000,0xff800000,0x7fc12345,0xffc23456,0x4effffff,0xcf000000)
FINITE=(0,0x80000000,0x3fc00000,0xbfc00000,0x447a1000,0xc47a1000)
PADDING={5,0x2e,0x2f,0x39,0x3a,0x3b,0x42,0x43,0x54,0x55,0x56,0x57}
U=lambda n:n&0xffffffff

@dataclass(frozen=True)
class Case:
    mode:int=0;flag:int=0;field64:int=255;angle:int=0x3f123456;state:int=4;scene:int=7;outcome:int=1;effects:int=0;seed:int=0;phase:int=0;fcsr:int=0;connected:bool=False;finite:bool=False;surface:int=SURFACE;position:int=POSITION

def args(c):return tuple(map(U,(c.position,c.angle,c.field64,c.flag,c.mode,0xff,1)))

def prepare():
    rom=p.R/'conker/conker.us.bin';assert p.sha(rom)==json.loads((p.B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin'];blob=rom.read_bytes()
    assert blob[0x24f370:0x24f374]==bytes((3,1,2,0))
    for name,entry,n in(('context',INIT,8),('polar',POLAR,34),('fallback',FALLBACK,122),('factory',FACTORY,109),('copy',COPY,11),('caller',0x15013d38,44)):
        off=entry-0x10000000 if entry<0x15000000 else entry-0x15000000+0x2d4b0
        data=blob[off:off+4*n];path=p.O/('original-'+name+'.bin')
        if path.exists():assert path.read_bytes()==data
        else:path.write_bytes(data)
    where=p.O/'fp-reference';where.mkdir(exist_ok=True);fp.O=where;fp.target_packet.TOOLROOT=p.TOOLROOT;fp.prepare()

def fixture(c):
    h=STACK+c.phase;m={h+i:(i*17+c.seed*13+165)&255 for i in range(-4096,768)}
    for at,n in((POSITION-16,48),(STATE,64),(OUTPUT-16,0x160),(MARK,16),(KINDS,4),(SCALE,4),(STATEPTR,4),(SCENE,4)):
        m.update({at+i:(i*29+c.seed*11+90)&255 for i in range(n)})
    vals=FINITE if c.finite else FLOATS
    for j in range(3):put(m,POSITION+4*j,vals[(c.seed+j)%len(vals)])
    for j,v in enumerate((3,1,2,0)):m[KINDS+j]=v
    put(m,SCALE,0x3c8efa35);put(m,STATEPTR,STATE);put(m,SCENE,U(c.scene));m[STATE+25]=c.state&255
    return m

def public(m,c):
    h=STACK+c.phase;return{a:v for a,v in m.items()if not h-4096<=a<h+768}

def effect(m,c,stage,frame):
    vals=FINITE if c.finite else FLOATS;ordinal={INIT:0,QUERY:1,POLAR:2,FACTORY:3,FALLBACK:3,COPY:4}[stage]
    put(m,MARK+4*(ordinal%4),0x13579bdf+ordinal)
    enabled=bool(c.effects&({INIT:1,QUERY:2,POLAR:4,FACTORY:16,FALLBACK:16,COPY:32}[stage]))
    if enabled and stage in(INIT,QUERY,POLAR):
        for j in range(3):put(m,c.position+4*j,vals[(c.seed+j+ordinal+2)%len(vals)])
        if stage!=INIT:
            for j in range(3):m[KINDS+j]=(5+j+ordinal)&255
            put(m,SCALE,0x3f800001);put(m,SCENE,0 if c.scene==7 else 7)
    if c.effects&8 and stage in(QUERY,POLAR):
        # An unpassed argument-home change is a guest-only case.
        put(m,frame+212,U(c.flag^0xff));put(m,frame+216,(c.mode+1)%3)
    if enabled and stage==FACTORY:
        # The descriptor escapes inside the complete 108-byte object; the
        # copied 24-byte prefix includes its first four descriptor bytes.
        for i in range(108):m[frame+84+i]^=(i*7+0x55)&255

def offset_values(c):
    vals=FINITE if c.finite else FLOATS;return tuple(vals[(c.seed+j+3)%len(vals)]for j in range(3))

def reference(initial,c,home=None):
    h=STACK+c.phase if home is None else home;frame=h-200;m=dict(initial);calls=[];packets=[];copies=[];fcsr=c.fcsr;fp_events=[]
    for j,v in enumerate(args(c)[1:4],1):put(m,h+4*j,v)
    def op(a,b,fn):
        nonlocal fcsr
        value,flags=fp.operation(a,b,fn,fcsr&3);fp_events.append((fn,a,b,fcsr&3,value,flags));fcsr=fp.update_fcsr(fcsr,flags);return value
    def call(t,a):
        calls.append((t,tuple(map(U,a))));effect(m,c,t,frame)
    call(INIT,(0,))
    if c.connected:calls.append((CONTEXT,(0,)))
    x,z=op(read(m,c.position),0,13),op(read(m,c.position+8),0,13);call(QUERY,(x,z))
    mode=m[h+19]
    if mode>=3:return dict(public=public(m,c),calls=calls,packets=packets,copies=copies,result=0,fcsr=fcsr,fp_events=fp_events)
    if m[read(m,STATEPTR)+25]&4 or mode==2:
        kinds=bytes(m[KINDS+i]for i in range(3));angle=read(m,h+4);field64=m[h+11];pos=tuple(read(m,c.position+4*j)for j in range(3));scaled=op(angle,read(m,SCALE),2)
        call(POLAR,(scaled,0,0x421c0000,frame+68));off=offset_values(c)
        launch=(op(read(m,c.position),off[0],0),op(op(read(m,c.position+4),off[1],0),0x42200000,1),op(read(m,c.position+8),off[2],0))
        base=frame+104;desc={i:initial[base+i]for i in range(88)}
        for at,v in((0,(0x10 if m[h+15]else 0)|14),(1,1),(2,6 if read(m,SCENE)==7 else 2),(3,0),(4,255),(0x2c,0),(0x2d,8),(0x38,kinds[m[h+19]]),(0x40,0),(0x41,0),*[(i,255)for i in range(0x30,0x38)]):desc[at]=v
        put(desc,6,300,2)
        for at,v in((8,162),(12,8),(16,0),(20,0x620405),(24,0x40200),(28,20),(32,55),(36,128),(40,32),(60,0),*[(0x44+4*j,pos[j])for j in range(3)],(0x50,c.surface)):put(desc,at,v)
        packet=bytes(desc[i]for i in range(88));packets.append(packet)
        context={i:initial[frame+84+i]for i in range(108)}
        for at,v in((0,angle),*[(4+4*j,launch[j])for j in range(3)]):put(context,at,v)
        context[16]=field64
        for i,v in enumerate(packet):context[20+i]=v
        for i,v in context.items():m[frame+84+i]=v
        call(FACTORY,(base,0,0x3f800000,3,255,24,255,1));result=OUTPUT if c.outcome else 0
        if result:
            payload=bytes(m[frame+84+i]for i in range(24));copies.append(payload);call(COPY,(OUTPUT+0x120,frame+84,24))
            for i,v in enumerate(payload):m[OUTPUT+0x120+i]=v
    else:
        call(FALLBACK,(read(m,h+4),c.position,3,255,mode,m[h+15],c.surface,255,1));result=OUTPUT if c.outcome else 0
    return dict(public=public(m,c),calls=calls,packets=packets,copies=copies,result=result,fcsr=fcsr,fp_events=fp_events)

class Oracle(FactoryOracle):
    def __init__(self,words,c,memory=None,entry=ENTRY,connected=None,arguments=None):
        code={}if connected is None else dict(connected)
        if c.connected:
            for name,at,n in(('context',INIT,8),('copy',COPY,11)):code.update(zip(range(at,at+4*n,4),struct.unpack('>%dI'%n,(p.O/('original-'+name+'.bin')).read_bytes())))
        super().__init__(words,fixture(c)if memory is None else memory,c,entry=entry,connected=code,arguments=args(c)if arguments is None else arguments)
        self.c=c;self.fcsr=c.fcsr;self.condition=bool(c.fcsr&0x800000);self.initial=dict(self.memory);self.initial_gpr=self.r[:];self.initial_fpr=self.f[:];self.packets=[];self.copies=[];self.fp_events=[]
    def execute(self,w):
        op=w>>26;rs,rt,rd,fd,fn=w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==17 and(rs==16 and fn in(0,1,2,13)or rs==20 and fn==32):
            a,b=self.f[rd],self.f[rt]if fn not in(13,32)else 0;value,flags=fp.operation(a,b,fn,self.fcsr&3);self.fp_events.append((fn,a,b,self.fcsr&3,value,flags));self.fcsr=fp.update_fcsr(self.fcsr,flags);self.f[fd]=value;return
        if op not in(34,38,42,46):return super().execute(w)
        prior=self.own_instruction;self.own_instruction=True;self.dispatched_word=w
        try:
            at=U(self.r[rs]+((w&65535)^32768)-32768);base=at&~3;lane=at&3
            if op==34:
                n=4-lane;v=self.get(at,n);self.r[rt]=U(v<<(8*lane))|(self.r[rt]&((1<<(8*lane))-1))
            elif op==38:
                n=lane+1;v=self.get(base,n);self.r[rt]=(self.r[rt]&U(~((1<<(8*n))-1)))|v
            elif op==42:self.put(at,self.r[rt]>>(8*lane),4-lane)
            else:self.put(base,self.r[rt]&((1<<(8*(lane+1)))-1),lane+1)
            self.r[0]=0
        finally:self.own_instruction=prior
    def record_call(self,t):
        counts={INIT:1,CONTEXT:1,QUERY:2,POLAR:4,FACTORY:8,FALLBACK:9,COPY:3};assert t in counts,hex(t);a=list(self.arguments(counts[t]))
        if t==POLAR:a[:2]=self.f[12],self.f[14]
        if t==FALLBACK:a[0]=self.f[12]
        a=tuple(map(U,a));self.calls.append((t,a));self.events.append(('CALL',t,a))
        if t==FACTORY:self.packets.append(bytes(self.memory[a[0]+i]for i in range(88)))
        if t==COPY:
            self.copies.append(bytes(self.memory[a[1]+i]for i in range(24)))
            if self.c.connected:effect(self.memory,self.c,COPY,self.target_home-200)
    def hook(self,t):
        c=self.c;a=self.calls[-1][1];stage=INIT if t==CONTEXT else t;effect(self.memory,c,stage,self.target_home-200)
        if stage==POLAR:
            for j,v in enumerate(offset_values(c)):put(self.memory,a[3]+4*j,v)
        elif stage==COPY:
            data=bytes(self.memory[a[1]+i]for i in range(a[2]))
            for i,v in enumerate(data):self.memory[a[0]+i]=v
        value=c.surface if stage==QUERY else(OUTPUT if c.outcome else 0)if stage in(FACTORY,FALLBACK)else 0xdeadbeef
        for j in range(4):self.put(self.r[29]+4*j,0xb5000000+j,4)
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=0xa5000000+j
        self.r[2]=U(value);self.f[:20]=[0x3f000000+j for j in range(20)];self.hi,self.lo=0xa5000010,0xa5000011

def check(words,c):
    m=Oracle(words,c).run();want=reference(m.initial,c)
    assert public(m.memory,c)==want['public'],(c,'public')
    assert m.calls==want['calls']and m.packets==want['packets']and m.copies==want['copies']and m.r[2]==want['result'],(c,'ABI/packet/result',m.calls,want['calls'])
    assert m.fp_events==want['fp_events']and m.fcsr==want['fcsr'],(c,'FP operations')
    assert all(m.r[i]==m.initial_gpr[i]for i in(*range(16,24),26,27,28,29,30,31))and m.f[20:]==m.initial_fpr[20:]
    return m

def cases():
    for n,(mode,flag,scene,state,effects,outcome)in enumerate(itertools.product((0,1,2,3,255),(0,1,255),(0,7),(0,4),(0,1,2,4,16,31),(0,1))):
        yield Case(mode=0xabcd0000|mode,flag=0xabcd0000|flag,field64=0xdead0000|(n&255),state=state,scene=scene,outcome=outcome,effects=effects,seed=n%12,phase=8*(n&1),fcsr=(n%4)|0x800000,angle=FLOATS[n%12],connected=bool(n&1),surface=SURFACE if n%3 else 0)
    for byte in range(256):
        yield Case(mode=byte,state=0,seed=byte%12,connected=True)
        yield Case(mode=byte%3,flag=byte,field64=byte,state=byte,seed=byte%12,effects=23,fcsr=byte%4,angle=FLOATS[byte%12])

def main():
    prepare();programs=streams();covered=set();helpers={INIT:set(),COPY:set()};count=0
    for c in cases():
        a,b,n=[check(w,c)for w in programs]
        assert a.memory==n.memory and a.r==n.r and a.f==n.f and a.trace==n.trace and a.fp_events==n.fp_events
        assert public(a.memory,c)==public(b.memory,c)and a.calls==b.calls==n.calls and a.packets==b.packets==n.packets and a.copies==b.copies==n.copies
        # Reordered raw temporaries and access prefixes are not a literal-state claim.
        covered|={v for v in a.visits if ENTRY<=v<ENTRY+720}
        for at,size in((INIT,32),(COPY,44)):helpers[at]|={v for v in a.visits if at<=v<at+size}
        count+=1
    assert len(covered)==180 and len(helpers[INIT])==8 and len(helpers[COPY])==11,(len(covered),{k:len(v)for k,v in helpers.items()})
    row=dict(cases=count,executions=3*count,all180_leaf_words_reached=True,connected_original_helper_words=[8,11],seven_incoming_mixed_pointer_A1_float_and_byte_lanes=True,nine_argument_F12_fallback=True,all256_mode_flag_field64_and_state_bytes=True,context_and_query_precede_invalid_mode_return=True,descriptor_bytes=88,construction_bytes=108,copied_payload_bytes=24,copied_tail_is_live_descriptor_header=True,retained_arbitrary_descriptor_bytes=12,live_position_after_context_query_and_polar=True,guest_only_incoming_home_changes=True,escaped_full_construction_callback_havoc=True,raw_ABI_public_memory_packets_and_FP_operations_equal=True,normalized_complete_memory_registers_calls_and_ordered_accesses_equal=True,concrete_FP_model='masked SSE binary32 with four rounding modes',opaque_query_polar_factory_fallback_contracts_not_complete_implementations=True,portable_FP_traps_hardware_timing_or_gameplay_not_claimed=True,source_installed=False,matching_credit=0)
    (p.O/'execution-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
