"""Complete original 348-word dispatcher and actual range selector call the new leaf."""
from tools.experiments.game_sprite_draw_15169a48_match import *
import tools.tests.game_sprite_draw_15169a48_match_guest as g
from dataclasses import dataclass,replace
import inspect,itertools
PARENT=0x151674f8;RANGE=0x15168f84;BEFORE=0x15601000;AFTER=0x15601100
DESC=SYMBOLS['D_8008B4A8'];HEADS=SYMBOLS['D_800DCE50'];DEPTH=SYMBOLS['D_800DD190'];ITER=SYMBOLS['D_800DD198']
COLUMN=94
@dataclass(frozen=True)
class Case(g.Case):
    address:int=g.INPUT;row:int=0;shape:int=2;draw_mode:int=0;stages:int=1;budget:int=1000;clear_next:int=0;selector:int=4
g.input_address=lambda c:c.address if hasattr(c,'address') else g.INPUT
def effect(memory,c,target,args,home,ordinal):
    value=g.service(memory,c,target,args,home,ordinal)
    if c.clear_next and target==g.COMBINER:g.put(memory,c.address+8,0)
    return value
scope=dict(vars(g),service=effect)
text=inspect.getsource(g.reference).replace('def reference(initial,c,home=None):','def reference_at(initial,c,home=None,cursor_argument=OUTPUT):')
assert 'cursor=OUTPUT' in text;text=text.replace('cursor=OUTPUT','cursor=cursor_argument');exec(compile(text,'<qualified-root-reference-with-caller-cursor>','exec'),scope)
reference_at=scope['reference_at']
def fixture(c, elf=None):
    if elf is None:
        elf = (B/'conker/build/conker.us.elf').read_bytes()
    m=g.fixture(c);at=elf_slot_offset(elf,DESC,104*52)
    for i,v in enumerate(elf[at:at+104*52]):m[DESC+i]=v
    for col in range(104):g.put(m,DESC+col*52+8,g.ENTRY if col==COLUMN else 0)
    d=DESC+COLUMN*52
    for off,value in ((0x10,0x80123400 if c.stages else 0),(0x14,BEFORE if c.stages else 0),
        (0x20,AFTER if c.stages else 0),(0x24,0x80123500 if c.stages else 0)):
        g.put(m,d+off,value)
    m[d+0x30]=c.draw_mode
    for i in range(2*104):g.put(m,HEADS+i*4,0)
    for i in range(16):g.put(m,ITER+i*4,0xcc000000+i)
    m[DEPTH]=0
    for i in range(4):g.put(m,SYMBOLS['D_800BE9C8']+i*4,g.OUTPUT)
    m[SYMBOLS['D_800BE9C0']]=c.seed%4;g.put(m,SYMBOLS['D_800BEBA4'],c.budget)
    g.put(m,SYMBOLS['D_8003C8E0'],0);m[SYMBOLS['D_800D2DAB']]=0
    for i in range(0x80):m[SYMBOLS['D_800DD1B0']+i]=0xa5
    original=bytes(m[g.INPUT+i] for i in range(76));nodes=[g.INPUT+i*0x100 for i in range(c.shape)]
    for i,p in enumerate(nodes):
        for j,v in enumerate(original):m[p+j]=v
        for j in range(-16,112):m.setdefault(p+j,(j*13+i*17+7)&255)
        g.put(m,p+8,nodes[i+1] if i+1<len(nodes) else 0);m[p+0x42]^=i*51
    g.put(m,HEADS+c.row*0x1a0+COLUMN*4,nodes[0] if nodes else 0)
    return m,nodes
def range_value(selector):return {0:(1,65),1:(66,79),2:(80,88),3:(89,92),5:(97,99),6:(100,101)}.get(g.U(selector),(93,96))
class Parent(g.Machine):
    def __init__(self,words,leaf,range_words,c,memory,nodes):
        code={g.ENTRY+i*4:w for i,w in enumerate(leaf)}
        code.update({RANGE+i*4:w for i,w in enumerate(range_words)})
        super().__init__(words,c,entry=PARENT,connected=code,arguments=(g.OUTPUT,c.selector,g.U(c.view),c.row))
        self.memory=dict(memory);self.initial=dict(memory);self.c=c;self.parent_case=c
        self.r[4:8]=[g.OUTPUT,g.U(c.selector),g.U(c.view),c.row];self.before=self.r[:]
        self.nodes=nodes;self.allowed=set(nodes);self.active=None;self.home=g.STACK+c.phase
        self.parent_events=[];self.called=[];self.completed=[];self.leaf_start=0;self.obs_start=0;self.pending_return=None;self.range_args=[]
    def record_call(self,target):
        if target==RANGE:
            a=tuple(map(g.U,self.arguments(3)))
            assert a[0]==g.U(self.parent_case.selector) and a[1]!=a[2] and all(x&3==0 for x in a[1:])
            self.range_args.append(a);self.parent_events.append((target,a));return
        if target in (BEFORE,AFTER):
            a=tuple(map(g.U,self.arguments(4 if target==BEFORE else 3)))
            assert a[1]==COLUMN and a[-1]==g.U(g.H(self.parent_case.view)),('Bad stage arguments',a)
            self.parent_events.append((target,a));return
        if target==g.ENTRY:
            a=tuple(map(g.U,self.arguments(3)));assert a[1] in self.allowed and a[2]==g.U(g.H(self.parent_case.view)),('Bad draw callback args',a)
            self.c=replace(self.parent_case,address=a[1]);self.active=a
            self.home=self.r[29];self.leaf_start=len(self.calls);self.obs_start=len(self.observations)
            self.expected=reference_at(self.memory,self.c,self.home,a[0]);self.called.append(a);return
        super().record_call(target)
    def hook(self,target):
        if target in (BEFORE,AFTER):
            a=self.parent_events[-1][1];g.put(self.memory,a[0],0xaa000000|int(target==AFTER));g.put(self.memory,a[0]+4,COLUMN);value=a[0]+8
        else:
            assert target in g.ARITY
            value=effect(self.memory,self.c,target,self.calls[-1][1],self.home,len(self.calls)-self.leaf_start)
        for i in range(4):self.put(self.r[29]+i*4,0xb5000000+i,4)
        for reg in (1,2,3,*range(4,16),24,25):self.r[reg]=g.U(0xa5000000+reg+self.c.seed*0x10000)
        self.f[:20]=[0xa5000000+i for i in range(20)];self.r[2]=value
        self.hi,self.lo,self.condition=0xa5000010,0xa5000011,True
    def execute(self,w):
        pc=self.current_pc
        if self.pending_return is not None and not g.ENTRY<=pc<g.ENTRY+540:
            assert self.r[2]==self.pending_return,('Truncated callback result',self.r[2],self.pending_return)
            self.pending_return=None
        if pc==g.ENTRY+130*4:
            m,calls,obs,value=self.expected
            assert g.public(self.memory,self.c)==g.public(m,self.c),('Subentry public memory',self.c)
            assert self.calls[self.leaf_start:]==calls and self.observations[self.obs_start:]==obs,('Subentry calls/observations',self.c)
            assert self.r[2]==value;self.completed.append(self.active);self.pending_return=value
        super().execute(w)
def public(memory):return {p:v for p,v in memory.items() if not g.STACK-4096<=p<g.STACK+2048}
def state(m):return public(m.memory),m.r,m.f,m.calls,m.observations,m.parent_events,m.called,m.completed
def cases():
    for seed,(row,shape,mode,stages,budget) in enumerate(itertools.product((0,1),(0,1,2),(0,1,2),(0,1),(0,1000))):
        yield Case(seed=seed,flags=(seed*37)&255,mutation=(seed//3)%8,row=row,shape=shape,draw_mode=mode,stages=stages,budget=budget,clear_next=seed%2,view=(-32768,-1,0,32767)[seed%4])
    for selector in (0,1,2,3,4,5,6,0xffffffff,0x12345678):
        yield Case(seed=7,flags=63,shape=2,draw_mode=1,selector=selector,clear_next=1,view=0x12348001)
def main():
    dest=O/'callers-v18.json';assert not dest.exists()
    parent=struct.unpack('>348I',(O/'func_151674F8-original-v8.bin').read_bytes())
    rows=list(csv.DictReader((B/'conker/retail_layout.us.txt').open()));r=next(r for r in rows if r['function']=='func_15168F84')
    rom=(C/'conker.us.bin').read_bytes();assert hashlib.sha256(rom).hexdigest()==json.loads((B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin']
    start,end=int(r['address'],0),int(r['end'],0);blob=rom[start-0x15000000+0x2d4b0:end-0x15000000+0x2d4b0]
    at=elf_slot_offset((B/'conker/build/conker.us.elf').read_bytes(),start,len(blob))
    assert (B/'conker/build/conker.us.elf').read_bytes()[at:at+len(blob)]==blob
    (O/'func_15168F84-original-v18.bin').write_bytes(blob);range_words=struct.unpack('>'+str(len(blob)//4)+'I',blob)
    programs=g.streams();coverage=set();counts=[0,0,0];count=0
    for c in cases():
        memory,nodes=fixture(c);models=[]
        for i,leaf in enumerate(programs):
            m=Parent(parent,leaf,range_words,c,memory,nodes).run()
            assert len(m.range_args)==1 and m.memory[DEPTH]==0
            a=m.range_args[0];assert tuple(g.read(m.memory,p) for p in a[1:])==range_value(c.selector)
            if c.budget==1000:
                first,last=range_value(c.selector);expected=nodes if first<=COLUMN<last else []
                assert [a[1] for a in m.called]==expected,(c,m.called,expected)
            assert m.pending_return is None and len(m.completed)==len(m.called)
            coverage|=m.visits;counts[i]+=len(m.called);models.append(m)
        assert state(models[0])==state(models[1])==state(models[2]),c
        assert g.state(models[0])==g.state(models[2]);count+=1
    sites={0x151677f8,0x151678b0};assert sites<=coverage
    controls=[];c=Case(seed=3,flags=63,shape=2,draw_mode=1,stages=1,clear_next=1)
    memory,nodes=fixture(c);truth=Parent(parent,programs[0],range_words,c,memory,nodes).run()
    damaged=dict(memory);g.put(damaged,DESC+COLUMN*52+8,0)
    wrong=Parent(parent,programs[1],range_words,c,damaged,nodes).run();assert state(wrong)!=state(truth);controls.append('missing-actual-registration')
    bad=list(parent)
    for va in (0x151677fc,0x151678b4):
        i=(va-PARENT)//4;assert bad[i]>>26==43;bad[i]&=~(31<<16)
    wrong=Parent(tuple(bad),programs[1],range_words,c,memory,nodes).run();assert state(wrong)!=state(truth);controls.append('lost-retained-next-in-delay-slot')
    bad=list(parent)
    for va in (0x151677f4,0x151678ac):
        i=(va-PARENT)//4;assert bad[i]==0x02002825;bad[i]=0x02802825
    try:Parent(tuple(bad),programs[1],range_words,c,memory,nodes).run()
    except AssertionError:controls.append('descriptor-instead-of-node')
    else:raise AssertionError('Wrong callback object survived')
    bad=list(programs[1]);bad[134]=0x304200ff
    try:Parent(parent,tuple(bad),range_words,c,memory,nodes).run()
    except AssertionError:controls.append('truncated-callback-result')
    else:raise AssertionError('Truncated result survived')
    result=dict(passed=True,cases=count,executions=count*3,root_invocations_per_stream=counts,
        complete_original_parent_words=348,complete_original_range_words=len(range_words),
        both_actual_slot8_call_sites=[hex(x) for x in sorted(sites)],actual_descriptor_column=94,
        actual_ROM_and_frozen_ELF_registration_qualified=True,actual_selector_ranges_and_both_rows_qualified=True,
        every_root_subentry_matches_independent_reference_with_actual_cursor_record_home_and_view=True,
        complete_parent_public_state_and_legal_continuations_equal=True,
        effective_controls=controls,unvisited_parent_indices=[i for i in range(348) if PARENT+i*4 not in coverage],
        before_after_and_graphics_providers_remain_explicit_bounded_contracts=True,
        no_parent_matching_credit_added=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
