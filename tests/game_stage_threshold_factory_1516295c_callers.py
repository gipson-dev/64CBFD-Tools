"""Execute the full original caller, creator and byte-copy routines around each target."""
from tools.experiments import game_stage_threshold_factory_1516295c_match as p
from tools.tests import game_stage_threshold_factory_1516295c_guest as g
from tools.tests import game_stage_threshold_factory_1516295c_guest_qualification as gq
from tools.tests import game_stage_threshold_factory_1516295c_fp32 as fp
from dataclasses import dataclass
import itertools,json,struct
CALLER=0x15009990;ALLOC=0x15167a68
@dataclass(frozen=True)
class Case(gq.Case):
    index:int=0
def fixture(c,outer):
    m=g.fixture(c)
    if outer:
        for i in range(4):
            for name,v in [('D_80095B48',c.selector if i==c.index else i),('D_80095B4C',(250+i)&255),('D_80095B50',(171+i*37)&255)]:g.put(m,g.symbols()[name]+i,v,1)
    return m
def parameters(c,outer):
    return tuple(map(g.U,(g.OWNER,c.selector,(250+c.index)&255,2,300,12,-1,0,-1,1,1,255,1))) if outer else gq.arguments(c)
def expected(initial,c,outer):
    prior=g.args;g.args=lambda _c:parameters(c,outer)
    priorphase=c.phase
    # g.reference's target home is STACK+phase. Model an explicit target home
    # by shifting its module-local STACK only for this independent prediction.
    stack=g.STACK;g.STACK=stack-(72 if outer else 0)
    try:m,base,observations,env,result=g.reference(initial,c)
    finally:g.STACK=stack;g.args=prior
    calls=[(g.ENTRY,parameters(c,outer))] if outer else []
    if base:
        t,a=base[0];calls.append((t,a));calls.append((ALLOC,(53,a[4],g.U(a[2]+24),1,a[3],1)))
        if result:
            header=a[0];blob=observations[0][1];calls.append((g.COPY,(g.OUTPUT+14,header,6)))
            for i,b in enumerate(blob):m[g.OUTPUT+14+i]=b
            g.put(m,g.OUTPUT+20,a[1]);calls.append(base[1])
            if outer:
                calls.append((g.COPY,(g.OUTPUT+72,stack+c.phase-8,1)));m[g.OUTPUT+72]=initial[g.symbols()['D_80095B50']+c.index]
    return m,calls,env,result
class Machine(g.Machine):
    def __init__(self,words,c,outer,helper_code):
        self.c=c;self.outer=outer;self.env=g.Env(c.rm);memory=fixture(c,outer);code=dict(helper_code)
        if outer:
            code.update(zip(range(g.ENTRY,g.ENTRY+460,4),words));root=struct.unpack('>42I',(p.O/'original-caller-func_15009990.bin').read_bytes());entry=CALLER;args=(g.OWNER,c.index)
        else:root=words;entry=g.ENTRY;args=parameters(c,outer)
        g.FactoryOracle.__init__(self,root,memory,c,entry=entry,s=g.symbols(),arguments=args,connected=code);self.initial=dict(self.memory);self.before_f=self.f[:];self.observations=[]
    def record_call(self,target):
        counts={g.ENTRY:13,g.CREATE:5,g.COPY:3,ALLOC:6};assert target in counts,hex(target)
        a=tuple(map(g.U,self.arguments(counts[target])));self.calls.append((target,a));self.events.append(('CALL',target,a))
        if target==g.CREATE:self.observations.append((target,g.data(self.memory,a[0],6),self.env.flags))
        if target==g.COPY:self.observations.append((target,g.data(self.memory,a[1],a[2]),self.env.flags))
    def hook(self,target):
        assert target==ALLOC,hex(target)
        if self.c.mutation&2:
            for name in g.TABLES:
                for i in range(5):g.put(self.memory,g.symbols()[name]+4*i,0x7fc01234+i)
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for reg in (1,2,3,*range(4,16),24,25):self.r[reg]=0xa5000000+reg
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=g.OUTPUT if self.c.outcome else 0
def main():
    saved=p.O;p.O=saved/'callers-fp';p.O.mkdir(exist_ok=True)
    try:fp.prepare()
    finally:p.O=saved
    helper_code={};rows=json.loads((p.O/'original-helpers.json').read_bytes())
    for row in rows:
        blob=(p.O/('original-helper-'+row['function']+'.bin')).read_bytes();assert p.sha(p.O/('original-helper-'+row['function']+'.bin'))==row['sha256'];entry=int(row['address'],16);helper_code.update(zip(range(entry,entry+len(blob),4),struct.unpack('>'+str(len(blob)//4)+'I',blob)))
    caller=(p.O/'original-caller-func_15009990.bin').read_bytes();assert len(caller)==168 and struct.unpack_from('>I',caller)[0]==0x27bdffb8 and struct.unpack_from('>I',caller,128)[0]==0xa3af0040
    streams=[g.bound_blob(*p.payload(p.O/name,p.FN),g.symbols()) for name in ('original-target.o','normalized-target.o','selected-generic.o','selected-generated.o','actual-selected-make/src/game_18D770.c.o','selected-owner.o')]
    totals={};coverage=set()
    for outer in (False,True):
        count=0
        for selector,value,outcome,rm,mutation,index in itertools.product((0,1,2,3,4,5,255),(fp.bits(9.),fp.bits(13.),fp.bits(17.)),(0,1),range(4),(0,6),range(4) if outer else (0,)):
            c=Case(selector=selector,value=value,outcome=outcome,rm=rm,mutation=mutation,seed=index,phase=(rm&1)*8,index=index);models=[]
            for i,words in enumerate(streams):
                m=Machine(words,c,outer,helper_code).run();wanted,calls,env,result=expected(m.initial,c,outer)
                public=lambda memory:{a:b for a,b in memory.items() if not g.STACK-1024<=a<g.STACK+1024}
                assert m.calls==calls and public(m.memory)==public(wanted) and m.env.flags==env.flags,(outer,count,i,c,'connected result')
                if not outer:assert m.r[2]==result
                assert m.r[29]==g.STACK+c.phase and m.r[16:24]==m.before[16:24] and m.r[28:]==m.before[28:] and m.f[20:]==m.before_f[20:]
                models.append(m);coverage.update(m.visits)
            a=models[0]
            for b in models[1:5]:assert gq.state(a)==gq.state(b),(outer,count,'literal equality')
            assert a.memory==models[-1].memory and a.calls==models[-1].calls and a.observations==models[-1].observations
            count+=1
        totals['full_caller' if outer else 'target_helpers']=count
    assert all(any(entry<=v<entry+row['words']*4 for v in coverage) for row in rows for entry in (int(row['address'],16),))
    report=dict(function=p.FN,full_original_caller_words=42,original_creator_words=32,original_Init_memcpy_words=11,streams=6,root_cases=totals,guest_executions=sum(totals.values())*6,full_caller_executions=totals['full_caller']*6,original_helper_code_executed=True,creator_metadata6_and_owner_pointer_checked=True,payload48_and_caller_extra_byte_checked=True,caller_table_index_domain=[0,3],actual_allocation_size_for_caller=73,allocator_outcome_and_global_mutations=True,allocator_volatile_register_clobbers=True,all5_literal_states_equal=True,raw_public_memory_and_calls_equal=True,masked_SSE_only=True,hardware_runtime_claim=False,source_installed=False,matching_credit=0)
    (p.O/'callers.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
