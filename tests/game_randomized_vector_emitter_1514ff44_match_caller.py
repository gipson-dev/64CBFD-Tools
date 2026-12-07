"""Execute both complete original parents across the typed emitter boundary."""
from tools.tests.game_randomized_vector_emitter_1514ff44_match_guest import *
import tools.tests.game_randomized_vector_emitter_1514ff44_match_guest as g
from unittest.mock import patch
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
PARENT=0x151d09a8;WRAPPER=0x1514fefc;TRIANGLE=0x1514f640;TRANSFORM=0x15145ea4;FLOOR=0x1504715c;OTHER=0x15153ccc;CREATE=0x15130280;ATTACH=0x151ceaac
ACTOR=0xa0000;CREATED=0xb0000
@dataclass(frozen=True)
class PointerCase(Case):
    basis:int=BASIS;settings:int=INPUT
class BoundaryCode(ProviderCode):
    def __getitem__(self,pc):
        if self.owner.active is not None and pc==self.owner.active['return_pc']:self.owner.root_return()
        return super().__getitem__(pc)
class Connected(Machine):
    def __init__(self,parent,words,child,c,absent,outcome,poison):
        self.parent=parent;self.parent_case=c;self.c=c;self.active=None;self.entries=[];self.root_records=[];self.counts={};self.observations=[];self.payloads=[];self.provider_returns=set();self.outcome=outcome;self.poison=poison;self.ordinal=0;self.defined=set()
        m=fixture(c);m.update({STACK+c.phase+i:(i*17+c.seed*13+165)&255 for i in range(-4096,256)})
        for base,n in((ACTOR,512),(CREATED,256)):m.update({base+i:(i*29+c.seed*11+90)&255 for i in range(n)})
        put(m,ACTOR+468,0 if absent else ACTOR+16)
        elf=(B/'conker/build/conker.us.elf').read_bytes()
        for address,n in((0x800a5480,12),(0x800ab06c,60)):
            at=elf_slot_offset(elf,address,n);m.update({address+i:v for i,v in enumerate(elf[at:at+n])})
        args=(ACTOR,INPUT,c.context,c.channel,c.extra)if parent==WRAPPER else(ACTOR,c.channel,c.extra)
        code=dict(zip(range(ENTRY,ENTRY+564,4),child));FactoryOracle.__init__(self,words,m,c,entry=parent,s=SYMBOLS,arguments=args,connected=code)
        self.before=self.r[:];self.before_f=self.f[:];self.initial=dict(self.memory);self.code=BoundaryCode(self.code,self)
    def put(self,p,v,n):
        super().put(p,v,n)
        if getattr(self,'own_instruction',False):self.defined.update(range(p,p+n))
    def record_call(self,t):
        if t==ENTRY:
            assert self.active is None;a=tuple(map(U,self.arguments(5)));self.calls.append((t,a));self.events.append(('CALL',t,a));self.entries.append(a)
            basis,settings,context,channel,extra=a;frame=65536-(self.code[ENTRY]&65535);self.vector=self.r[29]-frame+(self.code[ENTRY+38*4]&65535)
            self.c=PointerCase(**{k:getattr(self.parent_case,k)for k in Case.__dataclass_fields__},basis=basis,settings=settings)
            self.c=replace(self.c,phase=self.r[29]-STACK,context=context,channel=channel,extra=extra,home_mutation=0,real=0,alias=0)
            if self.parent==PARENT:
                assert basis==STACK+self.parent_case.phase-488+384 and settings==STACK+self.parent_case.phase-488+304
                required=set(range(64))-{38,39,48,50,51,57,58,59};assert {settings+i for i in required}<=self.defined
                assert {basis+i for i in({0}|set(range(4,44)))}<=self.defined
            else:assert basis==STACK+self.parent_case.phase-80+36 and settings==INPUT
            self.counts={v:0 for v in(GATE,RNG,REAL,VECTOR,EVENT)};self.observations=[];self.payloads=[]
            self.active=dict(wanted=reference(self.memory,self.c,self.vector),call=len(self.calls),g=self.r[:],f=self.f[:],return_pc=self.r[31],case=self.c)
            return
        if self.active is not None:return Machine.record_call(self,t)
        arity={TRIANGLE:2,TRANSFORM:4,FLOOR:2,OTHER:5,GATE:1,RNG:0,REAL:0,VECTOR:3,CREATE:6,ATTACH:5};assert t in arity,hex(t)
        a=tuple(map(U,self.arguments(arity[t])));self.calls.append((t,a));self.events.append(('CALL',t,a))
    def hook(self,t):
        if self.active is not None:return Machine.hook(self,t)
        a=self.calls[-1][1];value=0;self.ordinal+=1
        if t==TRIANGLE:
            for i in range(44):self.put(a[1]+i,0,1)
            for i in range(10):self.put(a[1]+4+i*4,bits((i-4)*.25),4)
        elif t==TRANSFORM:
            assert a[3]==2
            for j in range(2):
                out=self.get(a[1]+4*j,4)
                for i in range(3):self.put(out+4*i,bits((i+j+1)*.25),4)
        elif t==FLOOR:
            for i in range(36):self.put(a[0]+i,(i*7+self.parent_case.seed)&255,1)
        elif t==OTHER:pass
        elif t==GATE:value=self.parent_case.gate
        elif t==RNG:value=self.parent_case.seed%6
        elif t==REAL:value=bits(.25)
        elif t==VECTOR:
            for i in range(3):self.put(a[2]+i*4,fp('add',a[1],self.get(a[0]+4+i*4,4)),4)
            value=a[2]
        elif t==CREATE:value=CREATED if self.outcome else 0
        else:assert t==ATTACH;value=0x81234567
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=U(self.poison+r*0x10001)
        self.f[:20]=[U(self.poison+r*0x10001)for r in range(20)];self.hi,self.lo,self.condition=self.poison,U(~self.poison),True
        if t==REAL:self.f[0]=value
        else:self.r[2]=U(value)
    def root_return(self):
        a=self.active;m,calls,obs,packets,reason=a['wanted'];assert reason=='returned'
        assert public(self.memory,self.c)==public(m,self.c)
        assert self.calls[a['call']:]==calls and self.observations==obs and self.payloads==packets
        assert self.r[16:24]==a['g'][16:24]and self.r[26:]==a['g'][26:]and self.f[20:]==a['f'][20:]
        self.root_records.append((canonical_calls(calls),obs,packets))
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=U(self.poison+r*0x10001)
        self.f[:20]=[U(self.poison+r*0x10001)for r in range(20)];self.hi,self.lo,self.condition=self.poison,U(~self.poison),True
        self.c=self.parent_case;self.active=None
def canonical(m):
    floor=STACK+m.parent_case.phase-(80 if m.parent==WRAPPER else 488)
    return({a:v for a,v in m.memory.items()if a>=floor or not STACK+m.parent_case.phase-4096<=a<floor},canonical_calls(m.calls),m.root_records,m.r,m.f,m.hi,m.lo,m.condition)
def main():
    path=O/'caller-v37.json';assert not path.exists();programs=streams();saved=g.pointers
    def ptrs(c):return(c.basis,c.settings)if isinstance(c,PointerCase)else saved(c)
    executions=entries=0;seen={PARENT:set(),WRAPPER:set()};child_seen=set()
    with patch.object(g,'pointers',ptrs):
        # reference() uses globals from g; bind the same dynamic projection here.
        with patch.dict(globals(),pointers=ptrs):
            rows=[]
            for parent,gate,channel,mutation,poison in itertools.product((WRAPPER,PARENT),(0,1),(0,128,255),(0,31),(0,0xffffffff)):
                rows.append((parent,Case(gate=gate,channel=0xa5c30000|channel,mutation=mutation,seed=channel%6,phase=8*(channel%2),count_base=1,count_range=0),0,channel%2,poison))
            rows.extend((PARENT,Case(),1,x,0xffffffff)for x in(0,1))
            for i,(parent,c,absent,outcome,poison)in enumerate(rows):
                n=18 if parent==WRAPPER else 332;words=struct.unpack('>'+str(n)+'I',(O/'interfaces-v6'/('func_'+format(parent,'08X')+'.bin')).read_bytes());models=[]
                for child in programs:
                    m=Connected(parent,words,child,c,absent,outcome,poison).run_checked();assert m.reason=='returned'and m.active is None
                    assert all(m.r[r]==m.before[r]for r in(*range(16,24),28,29,30,31))and m.f[20:]==m.before_f[20:]
                    models.append(m);executions+=1;entries+=len(m.entries);seen[parent]|={p for p in m.visits if parent<=p<parent+4*n};child_seen|={p for p in m.visits if ENTRY<=p<ENTRY+564}
                assert state(models[0])==state(models[2]);assert canonical(models[0])==canonical(models[1])
                if i%20==0:print(json.dumps(dict(caller_cases=i+1,total=len(rows))),flush=True)
    assert len(seen[WRAPPER])==18 and len(seen[PARENT])==332 and len(child_seen)==138,(len(seen[WRAPPER]),len(seen[PARENT]),len(child_seen))
    controls=[]
    with patch.object(g,'pointers',ptrs):
        with patch.dict(globals(),pointers=ptrs):
            c=Case(channel=0xa5c300ff,count_base=1,count_range=0)
            words=struct.unpack('>18I',(O/'interfaces-v6/func_1514FEFC.bin').read_bytes())
            valid=Connected(WRAPPER,words,programs[0],c,0,1,0xffffffff).run_checked()
            for label,index,value in(('wrong-channel-byte',11,0x93a7005c),('wrong-fifth-home',7,0x8fae0058)):
                bad=list(words);bad[index]=value
                model=Connected(WRAPPER,tuple(bad),programs[0],c,0,1,0xffffffff).run_checked()
                assert canonical(model)!=canonical(valid),label;controls.append(label)
    q=dict(passed=True,cases=len(rows),executions=executions,connected_root_entries=entries,complete18_and332_word_original_parents_executed=True,parent_defined56_settings_and41_basis_bytes_checked=True,
           complete_original_normalized_parent_states_equal=True,raw_parent_live_bytes_calls_and_records_equal_under_vector_bijection=True,all16_full_o32_event_words_checked=True,
           reachable_child_body_words=138,three_divisor_break_words_separately_qualified_by_guest=True,effective_controls=controls,full_parent_GP_FP_liveness='interfaces-v6.json',all_volatile_GP_FP_HILO_returns_poisoned=True,triangle_transform_floor_other_emitter_gate_vector_factory_and_attach_are_typed_opaque=True,
           raw_physical_private_frame_identity_hardware_and_gameplay_not_claimed=True,source_installed=False,matching_credit=0)
    path.write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
