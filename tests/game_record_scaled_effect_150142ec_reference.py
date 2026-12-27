"""Independent bounded gate/packed-float/payload semantics and literal MIPS traces."""
from tools.experiments import game_record_scaled_effect_150142ec_packet as target_packet
from pathlib import Path
from dataclasses import dataclass,replace
import itertools,json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
ENTRY=0x150142ec;SHAPE=0x1514462c;FACTORY=0x15149130;COPY=0x10022ec0
MODE=0x80082fa0;CONTEXT=0x800d2e4c;SELECTION=0x800be9f0;SCALE=0x80096680;POST=0x80096684
RECORD=0x30000;CTRL=0x32000;OUTPUT=0x50000
u32=lambda n:n&0xffffffff
signed=lambda n:((n&0xffffffff)^0x80000000)-0x80000000
class MemoryBoundary(Exception):pass
def get(m,p,n=4):
    p=u32(p)
    if p%n or any(p+i not in m for i in range(n)):raise MemoryBoundary(('R',p,n))
    return read(m,p,n)
def store(m,p,v,n=4):
    p=u32(p)
    if p%n or any(p+i not in m for i in range(n)):raise MemoryBoundary(('W',p,n))
    put(m,p,v,n)
@dataclass(frozen=True)
class Case:
    mode:int=0;mask:int=0;selection:int=0;first:int=0x8001ffff;second:int=0xffff8000;factor:int=0x40000000;pre:int=0x3dcccccd;post:int=0x3e4ccccd;outcome:int=1;mutation:int=0;phase:int=0;alias:int=0;flag:int=0;shape:int=0;fault:int=0
    @property
    def record(self):return SCALE-0x1c if self.alias==3 else RECORD
    @property
    def context(self):return self.record+5 if self.alias==4 else CTRL
    @property
    def output(self):return self.record if self.alias==1 else SCALE-40 if self.alias==2 else OUTPUT
def fixture(c):
    m={STACK+c.phase+i:(i*17+165)&255 for i in range(-1024,1024)}
    for p,n in((MODE-16,48),(CONTEXT-16,48),(SELECTION-16,48),(SCALE-64,192),(RECORD-32,192),(CTRL-16,128),(OUTPUT-32,320)):
        m.update({p+i:(i*29+90)&255 for i in range(n)})
    for p,v in((MODE,c.mode),(CONTEXT,c.context),(SELECTION,c.selection),(SCALE,c.pre),(POST,c.post)):put(m,p,v)
    m[CTRL+17]=c.mask
    for p,v in((c.record+0x1c,c.first),(c.record+0x20,c.second)):put(m,p,v)
    for off,v in((6,23),(8,-17),(10,11)):put(m,c.record+off,v,2)
    m[c.record+0x15]=(19<<2)|(c.shape&3);m[c.record+0x16]=c.flag
    holes={1:(CONTEXT,4),2:(c.context+17,1),3:(c.record+0x1c,4),4:(SCALE,4),5:(POST,4),6:(c.output+14,2),7:(c.output+53,1)}
    if c.fault:
        p,n=holes[c.fault]
        for i in range(n):m.pop(p+i,None)
    return m
def effect(m,c,t):
    if t==SHAPE and c.mutation&1:
        store(m,SCALE,0xbf800000);store(m,POST,0xbe800000)
        store(m,c.record+0x1c,0x12345678);store(m,c.record+0x20,0x87654321)
        m[c.record+0x16]^=0x80
    if t==SHAPE and c.mutation&2:
        store(m,MODE,2);store(m,CONTEXT,0);store(m,SELECTION,19)
    if t==FACTORY and c.mutation&4:
        store(m,SCALE,0x40000000);store(m,POST,0x40400000);m[c.record+0x16]^=0x5a
def initialize(m,p):
    store(m,p+14,300,2)
    for off,v in((16,255),(17,0x29),(18,255),(13,0),(19,0)):store(m,p+off,v,1)
    for i in range(16):store(m,p+20+i,0,1)
def public(m):return{p:v for p,v in m.items()if not STACK-2048<=p<STACK+2048}
class Semantics:
    def __init__(self,c,initial=None):self.c=c;self.m=fixture(c)if initial is None else dict(initial);self.calls=[];self.observed=[]
    def run(self):
        m=self.m;c=self.c;p=STACK+c.phase-24
        store(m,c.record+0x16,get(m,c.record+0x16,1)|4,1)
        if signed(get(m,MODE))>=2:return
        if get(m,get(m,CONTEXT)+17,1)&4 and get(m,SELECTION)==19:return
        a=get(m,c.record+0x1c);scale=floating(get(m,SCALE));b=get(m,c.record+0x20)
        values=[bits(float(v)*scale)for v in(a&65535,a>>16,b&65535,b>>16)]
        self.calls.append((SHAPE,(c.record,)));effect(m,c,SHAPE)
        scale=floating(get(m,POST));factor=floating(c.factor)
        values[:2]=[bits(floating(bits(floating(v)*factor))*scale)for v in values[:2]]
        packet=struct.pack('>6I',c.record,*values,0)
        self.calls.append((FACTORY,(300,0xffffffff,0x29,0xffffffff,0,0,24,255,0)));effect(m,c,FACTORY)
        if not c.outcome:return
        initialize(m,c.output)
        self.calls.append((COPY,(c.output+40,p,24)));self.observed.append(packet)
        for i,v in enumerate(packet):store(m,c.output+40+i,v,1)
class Oracle(FactoryOracle):
    def __init__(self,words,c):
        self.c=c;self.observed=[]
        super().__init__(words,fixture(c),c,entry=ENTRY,arguments=(c.record,))
        self.initial_gpr=self.r[:];self.initial_fpr=self.f[:]
    def get(self,p,n):get(self.memory,p,n);return super().get(p,n)
    def put(self,p,v,n):
        if self.recording and(p%n or any(p+i not in self.memory for i in range(n))):raise MemoryBoundary(('W',p,n))
        super().put(p,v,n)
    def record_call(self,t):
        assert t in(SHAPE,FACTORY,COPY),hex(t)
        a=tuple(map(u32,self.arguments({SHAPE:1,FACTORY:9,COPY:3}[t])));self.calls.append((t,a));self.events.append(('CALL',t,a))
        if t==COPY:self.observed.append(bytes(self.memory[a[1]+i]for i in range(a[2])))
    def hook(self,t):
        effect(self.memory,self.c,t)
        if t==SHAPE:result=0x87654321
        elif t==FACTORY:
            result=self.c.output if self.c.outcome else 0
            if result:initialize(self.memory,result)
        else:
            dest,source,size=self.calls[-1][1];assert size==24
            for i in range(size):store(self.memory,dest+i,get(self.memory,source+i,1),1)
            result=dest
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=u32(result)
        if t==SHAPE:self.f[0]=self.c.factor
def streams():
    target_packet.prepare()
    original=list(struct.unpack('>115I',(O/'original-function.bin').read_bytes()))
    raw,refs=payload(O/'qualified-owner.o','func_150142EC');syms={n:COPY if n=='memcpy'else int(n.rsplit('_',1)[1],16)for rows in refs.values()for _,n in rows};raw=bound_blob(raw,refs,syms)
    data,refs=payload(O/'replay-proposed-generic.o','func_150142EC');guarded=bound_blob(data,refs,syms);assert guarded==original
    return original,raw,guarded
def cases():
    for mode,mask,selection,outcome in itertools.product((0,1,2,0x7fffffff,0x80000000,0xffffffff),(0,4,255),(0,19,0xffffffff),(0,1)):
        yield Case(mode=mode,mask=mask,selection=selection,outcome=outcome)
    packed=(0,1,65535,0xffff0000,0x80008000,0xffffffff,0x12345678)
    for first,second,factor in itertools.product(packed,packed,(0,0x80000000,0x3f800000,0xbf800000,0x7f7fffff,1,0x7f800000,0x7fc12345)):
        yield Case(first=first,second=second,factor=factor,outcome=(first^second)&1)
    for flag in range(256):yield Case(flag=flag,first=(flag<<24)|flag)
    for mutation,alias,phase in itertools.product(range(1,8),range(5),(0,8)):
        yield Case(mutation=mutation,alias=alias,phase=phase,selection=19 if alias==4 else 0)
    for fault,mode,mask,selection in itertools.product(range(1,8),(0,2),(0,4),(0,19)):
        yield Case(fault=fault,mode=mode,mask=mask,selection=selection)
    retail=json.loads((O/'bindings.json').read_bytes())['retail_float_bits']
    for first,second in itertools.product(packed,packed):
        yield Case(first=first,second=second,pre=retail['D_80096680'],post=retail['D_80096684'])
def finish(m):
    try:m.run();return None
    except MemoryBoundary as e:return e.args
def state(m):return m.memory,m.r,m.f,m.hi,m.lo,m.trace,m.calls,m.events,m.current_pc,m.delay_of,m.all_accesses
def unreachable(words):
    dests={i+1+(((w&65535)^32768)-32768)for i,w in enumerate(words)if w>>26 in(1,4,5,6,7,20,21,22,23)}
    assert 27 not in dests and words[25]>>26==4 and words[26]==0x24020001
    dead={27}
    for mask,branch,target in((30,33,39),(40,44,49),(53,56,61),(62,66,71)):
        w=words[mask];assert w>>26==12 and w&65535==65535
        reg=w>>16&31;assert words[branch]>>26==1 and words[branch]>>16&31==1 and words[branch]>>21&31==reg
        assert branch+1+(((words[branch]&65535)^32768)-32768)==target
        assert not(dests&set(range(mask+1,branch+1)))
        assert not(dests&set(range(branch+2,target)))
        dead.update(range(branch+2,target))
    assert len(dead)==14
    return dead
def main():
    target_packet.prepare()
    replay(streams(), target_packet.installed())

def replay(ws, installed):
    dead=[unreachable(w)for w in ws];visits=[set(),set(),set()];count=faults=0
    for c in cases():
        model=Semantics(c)
        try:model.run();wanted=None
        except MemoryBoundary as e:wanted=e.args
        machines=[]
        for index,w in enumerate(ws):
            m=Oracle(w,c);failure=finish(m)
            assert(public(m.memory),m.calls,m.observed,failure)==(public(model.m),model.calls,model.observed,wanted),(index,c,'effects/calls/fault',m.calls,model.calls,failure,wanted)
            if failure is None:assert m.r[2]==1 and all(m.r[i]==m.initial_gpr[i]for i in(*range(16,24),26,27,28,29,30,31))and m.f[20:]==m.initial_fpr[20:]
            visits[index].update((p-ENTRY)//4 for p in m.visits if ENTRY<=p<ENTRY+460);machines.append(m)
        assert state(machines[0])==state(machines[2]),c
        count+=1;faults+=wanted is not None
    assert all(v==set(range(115))-d for v,d in zip(visits,dead)),[len(v)for v in visits]
    cuts=0
    for c in(Case(mode=2),Case(mask=4,selection=19),Case(),Case(mutation=7,alias=2,phase=8)):
        end=Oracle(ws[0],c);assert finish(end)is None
        for cut in range(end.all_accesses):
            pair=[]
            for w in(ws[0],ws[2]):
                m=Oracle(w,c);m.cut=cut
                try:m.run();raise AssertionError('missed access cutoff')
                except AccessBoundary:pair.append(m)
            assert state(pair[0])==state(pair[1]),(c,cut);cuts+=1
    q=dict(cases=count,executions=3*count,fault_cases=faults,raw_and_original_packet_public_effects_calls_and_faults_equal=True,original_guarded_complete_machine_and_trace_equal=True,words_per_stream=115,reachable_words_per_stream=[len(v)for v in visits],provably_unreachable_words_per_stream=14,unsigned_mask_correction_words_unreachable=13,no_incoming_edge_clone_words=1,access_cut_pairs=cuts,saved_state_and_return1_checked=True,hardware_FCSR_or_exception_EPC_claimed=False,source_installed=installed,matching_credit=0)
    (O/'replay-guest.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
