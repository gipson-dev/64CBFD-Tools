from tools.experiments import game_matrix_effect_150c8730_packet as target_packet
"""Independent attachment/matrix effect contract, literal machine and fault cuts."""
from dataclasses import dataclass
from functools import lru_cache
import itertools,json,math,struct
from tools.experiments import game_matrix_effect_150c8730_compile as m
from tools.tests import game_axis_quad_vertices_150db2d8_guest as q
O=m.O;R=m.R;ENTRY=0x150C8730;GU=0x151EFEB8;DEC=0x1503E5F8;FACT=0x15073118
CONTEXT,ACTOR,ATTACH,MATRICES,EFFECT,OTHER=0x20000,0x30000,0x40000,0x50000,0x60000,0x70000
PAGE=0x800BE9C0;CONSTANT=0x800A04F0;STACK=q.STACK
bits,floating,put,read,u32=q.bits,q.floating,q.put,q.read,q.u32
@lru_cache(maxsize=1)
def rom():return (R/'conker/conker.us.bin').read_bytes()
@dataclass(frozen=True)
class Case:
    kind:int=20
    height:int=bits(12.)
    attached:int=1
    page:int=0
    seed:int=0
    rm:int=0
    phase:int=0
    mutation:int=0
    alias:int=0
    private:int=0
    connected:int=0
    gu:int=0
def output(c):
    return (EFFECT,ACTOR,STACK+c.phase-192+0x2C,CONSTANT-0xB8)[c.alias]
def values(c):
    return [bits(x)for x in(1.25+c.seed,-2.5,3.75,15.5,90.25+c.seed*.125,-30.75,1.,2.,3.)]
def fixture(c):
    mem={}
    for p,n in((CONTEXT,128),(ACTOR,0x400),(ATTACH,32),(MATRICES,128),(EFFECT,256),(OTHER,0x400),(STACK+c.phase-2048,2560),(CONSTANT-192,512),(PAGE,1)):
        for i in range(n):mem.setdefault(p+i,(i*29+c.seed*11+90)&255)
    put(mem,ACTOR+0x2D0,ATTACH if c.attached else 0);put(mem,ACTOR+0x84,c.kind,2);put(mem,ATTACH+8,c.height);put(mem,CONTEXT+0x34,MATRICES);mem[PAGE]=c.page
    raw=rom()[0x244FB0:0x244FC0]
    for i,v in enumerate(raw):mem[CONSTANT+i]=v
    # Two independent, exact signed 16.16 matrices, including negative fractions.
    for page in range(2):
        vals=[((i-7)*(page+1)*32768)for i in range(16)]
        for i,v in enumerate(vals):put(mem,MATRICES+page*64+2*i,(v>>16)&65535,2);put(mem,MATRICES+page*64+32+2*i,v&65535,2)
    return mem
def matrix(mem,p):
    return [bits((((read(mem,p+2*i,2)<<16|read(mem,p+32+2*i,2))^0x80000000)-0x80000000)/65536.)for i in range(16)]
def mutation(mem,c,stage,home):
    if c.mutation and stage==GU:mem[PAGE]=255-c.page;put(mem,CONTEXT+0x34,MATRICES+64);put(mem,ACTOR+0x84,0,2)
    if c.private and stage==GU:put(mem,home+4,OTHER)
    if c.mutation and stage==DEC:
        for i,x in enumerate((6.5,7.25,-8.5)):put(mem,CONSTANT+4*i,bits(x))
def public(mem,c):return {a:v for a,v in mem.items()if not STACK+c.phase-2048<=a<STACK+c.phase+512}
def reference(initial,c,home=None,initial_fcsr=None):
    mem=dict(initial);home=STACK+c.phase if home is None else home;frame=home-192;calls=[];ops=[];csr=c.rm if initial_fcsr is None else initial_fcsr
    attach=read(mem,ACTOR+0x2D0);kind=read(mem,ACTOR+0x84,2)if attach else 0
    if not attach or not(kind==35 or kind==20 and floating(read(mem,attach+8))>10.):return public(mem,c),calls,ops,csr,0,[]
    put(mem,home+4,ACTOR);p=read(mem,CONTEXT+0x34)+(0 if mem[PAGE]else 64);mat=matrix(mem,p);calls.append((GU,(frame+0x64,p)))
    for i,v in enumerate(mat):put(mem,frame+0x64+4*i,v)
    mutation(mem,c,GU,home)
    for i,v in((3,0),(7,0),(11,0),(15,bits(1.))):put(mem,frame+0x64+4*i,v)
    snapshot=[read(mem,frame+0x64+4*i)for i in range(16)]
    offsets=(0x60,0x5C,0x58,0x48,0x44,0x40,0x54,0x50,0x4C)
    calls.append((DEC,(frame+0x64,*(frame+x for x in offsets))))
    for off,v in zip(offsets,values(c)):put(mem,frame+off,v)
    mutation(mem,c,DEC,home)
    calls.append((FACT,(read(mem,home+4),0xFFFFFFFF,0x4E,0,0,0,0,*(read(mem,CONSTANT+4*i)for i in range(3)),200)))
    effect=output(c)
    # Ordered loads and stores preserve guest-only overlapping output/home cases.
    for src,dst in((0x60,0x14),(0x5C,0x18),(0x58,0x1C),(0x48,0xB8),(0x44,0x40)):
        put(mem,effect+dst,read(mem,frame+src))
    rz=read(mem,frame+0x40);ry=read(mem,effect+0x40);put(mem,effect+0xC4,rz)
    def calc(a,b,fn):
        nonlocal csr
        ops.append((fn,a,b,csr));v,flags=q.arithmetic(a,b,fn,csr&3);csr=(csr&~0x3F000)|flags;return v
    angle=calc(calc(ry,bits(90.),1),read(mem,CONSTANT+12),2);ops.append((13,angle,0,csr));angle,flags=q.trunc(angle);csr=(csr&~0x3F000)|flags
    put(mem,effect+0x76,angle&65535,2);put(mem,effect+0x7A,angle&65535,2)
    return public(mem,c),calls,ops,csr,1,[snapshot]
class Machine(q.Machine):
    def __init__(self,words,c,memory=None,entry=ENTRY,arguments=None,connected=None):
        code=dict(connected or{})
        if c.gu:code.update(zip(range(GU,GU+180,4),struct.unpack_from('>45I',rom(),0x21D368)))
        super().__init__(words,c,fixture(c)if memory is None else memory,entry=entry,arguments=(CONTEXT,ACTOR)if arguments is None else arguments,connected=code)
        self.observations=[]
    def execute(self,w):
        n=len(self.fp_operations);super().execute(w)
        if not ENTRY<=self.current_pc<ENTRY+416:del self.fp_operations[n:]
    def record_call(self,t):
        a=tuple(map(u32,self.arguments({GU:2,DEC:10,FACT:11}[t])));self.calls.append((t,a));self.events.append(('CALL',t,a))
    def hook(self,t):
        a=self.calls[-1][1];value=0
        if t==GU:
            for i,v in enumerate(matrix(self.memory,a[1])):put(self.memory,a[0]+4*i,v)
        elif t==DEC:
            self.observations.append([read(self.memory,a[0]+4*i)for i in range(16)])
            for p,v in zip(a[1:],values(self.c)):put(self.memory,p,v)
        else:assert t==FACT;value=output(self.c)
        mutation(self.memory,self.c,t,self.home)
        for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xA5000000+i
        self.f[:20]=[0xA5000000+i for i in range(20)];self.hi,self.lo=0xA5000010,0xA5000011;self.r[2]=u32(value)
def streams():
    result=[list(struct.unpack('>104I',(O/'original-function.bin').read_bytes()))]
    for f in('qualified-owner.o','replay-proposed-generic.o','replay-proposed-generated.o'):
        b,refs=m.payload(O/f,m.FN);result.append(m.bound_blob(b,refs,m.symbol_table))
    assert result[0]==result[2]==result[3] and sum(a!=b for a,b in zip(result[0],result[1]))==7
    return result
def observable(x):return public(x.memory,x.c),x.calls,x.fp_operations,x.fcsr,x.r[2],x.observations
def check(words,c):
    x=Machine(words,c).run();want=reference(x.initial,c);got=observable(x)
    assert got==want,dict(case=str(c),parts=[a==b for a,b in zip(got,want)],calls=x.calls,want_calls=want[1],FP=x.fp_operations,want_FP=want[2],csr=x.fcsr,want_csr=want[3])
    assert all(x.r[i]==x.before[i]for i in(*range(16,24),28,29,30,31))and x.f[20:]==x.before_f[20:]
    return x
def cases():
    rows=[Case(kind=k,height=h,attached=a,page=p,rm=rm,phase=phase,seed=phase)for k,h,a,p,rm,phase in itertools.product((0,20,35,65535),(bits(10.),bits(10.25),bits(-1.)),(0,1),(0,1,255),range(4),(0,8))]
    rows.extend(Case(height=h,rm=rm)for h,rm in itertools.product((0x7FC00000,0x7F800000,0xFF800000),range(4)))
    rows.extend(Case(kind=35,mutation=1,alias=a,private=p,rm=rm,seed=7,phase=8)for a,p,rm in itertools.product(range(4),(0,1),range(4)))
    rows.extend(Case(kind=35,gu=1,page=p,phase=phase)for p,phase in itertools.product((0,1),(0,8)))
    return rows
def main():
    target_packet.prepare()
    programs=streams();rows=cases();seen=set()
    for c in rows:
        models=[check(w,c)for w in programs];assert q.state(models[0])==q.state(models[2])==q.state(models[3]);assert models[0].trace==models[1].trace;seen.update(x for x in models[0].visits if ENTRY<=x<ENTRY+416)
    prefixes=0
    for c in(Case(attached=0),Case(height=bits(10.)),Case(),Case(kind=35,mutation=1,alias=2,private=1),Case(kind=35,alias=3)):
        full=Machine(programs[0],c).run()
        for cut in range(full.all_accesses):
            models=[]
            for words in(programs[0],programs[2],programs[3]):
                x=Machine(words,c);x.cut=cut
                try:x.run();raise AssertionError('missing access cut')
                except q.AccessBoundary:models.append(x)
            assert q.state(models[0])==q.state(models[1])==q.state(models[2]);prefixes+=1
    controls=[]
    for label,index,word,c in [('wrong-kind35',18,0x24010024,Case(kind=35)),('wrong-second-page',25,0x2C4E0000,Case()),('wrong-matrix-column',53,0xE7A00074,Case()),('wrong-effect-type',66,0x2406004F,Case()),('wrong-output',76,0xE4440018,Case()),('wrong-angle-coefficient',91,0xC42A04F8,Case())]:
        bad=programs[0][:];assert bad[index]!=word;bad[index]=word
        try:check(bad,c);raise RuntimeError('ineffective '+label)
        except AssertionError as e:assert not any(s in str(e).lower()for s in('opcode','unmapped','unknown')),str(e)
        controls.append(label)
    missing=sorted(set(range(ENTRY,ENTRY+416,4))-seen)
    receipt=dict(cases_per_stream=len(rows),streams=4,executed_words=len(seen),unreachable_words=[hex(x)for x in missing],fault_prefix_triples=prefixes,raw_public_memory_calls_FP_FCSR_trace_equal=True,normalized_full_private_states_equal=True,raw_physical_register_parity_not_claimed=True,actual45word_guMtxL2F_cases=4,opaque_decomposition_and_factory=True,guest_only_output_home_and_global_aliases=True,effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0)
    (O/'replay-guest.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt),flush=True);return receipt
if __name__=='__main__':main()
