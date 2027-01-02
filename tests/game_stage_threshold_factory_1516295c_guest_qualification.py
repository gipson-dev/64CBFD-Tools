"""Full literal-stream agreement, cached-read correspondence and access cuts."""
from tools.tests import game_stage_threshold_factory_1516295c_guest as g
from tools.tests import game_stage_threshold_factory_1516295c_fp32 as fp
from dataclasses import asdict,dataclass
import itertools,json
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
BASE_ARGS=g.args
@dataclass(frozen=True)
class Case(g.Case):
    argument_override:tuple=()
def arguments(c):return getattr(c,'argument_override',()) or BASE_ARGS(c)
def cases():
    yield from g.cases()
    values=(0,1,127,128,255,32767,32768,65535,0x7fffffff,0x80000000,0xffffffff)
    for index,value,outcome,rm in itertools.product(range(13),values,(0,1),range(4)):
        c=Case(selector=2,value=fp.bits(13.),outcome=outcome,rm=rm,seed=index%5,mutation=7,phase=8);a=list(BASE_ARGS(c));a[index]=value
        yield Case(**dict(asdict(c),argument_override=tuple(a)))
def state(m):return (m.memory,m.r,m.f,m.hi,m.lo,m.calls,m.observations,m.trace,m.env.flags,m.current_pc,m.delay_of,m.visits)
def main():
    from tools.experiments import game_stage_threshold_factory_1516295c_match as p
    saved=p.O;p.O=saved/'qualification-fp';p.O.mkdir(exist_ok=True)
    try:fp.prepare()
    finally:p.O=saved
    g.args=arguments
    try:
        names=('original-target.o','normalized-target.o','selected-generic.o','selected-generated.o','actual-selected-make/src/game_18D770.c.o','selected-owner.o')
        streams=[g.bound_blob(*p.payload(p.O/name,p.FN),g.symbols()) for name in names]
        assert all(len(s)==115 for s in streams) and all(s==streams[0] for s in streams[:5]);count=reads=0;seen=[set() for s in streams]
        for c in cases():
            models=[]
            for i,words in enumerate(streams):
                m=g.Machine(words,c).run();expected,calls,obs,env,result=g.reference(m.initial,c)
                assert m.calls==calls and m.observations==obs,(count,c,'provider')
                public=lambda memory:{a:b for a,b in memory.items() if not g.STACK-1024<=a<g.STACK+1024}
                assert public(m.memory)==public(expected) and m.r[2]==result and m.env.flags==env.flags,(count,c,'public')
                assert m.r[29]==g.STACK+c.phase and m.r[16:24]==m.before[16:24] and m.r[28:]==m.before[28:] and m.f[20:]==m.before_f[20:]
                models.append(m);seen[i].update(m.visits)
            a=models[0]
            for b in models[1:5]:assert state(a)==state(b),(count,'literal')
            raw=models[-1];slot=g.STACK+c.phase-32;removed=[t for t in a.trace if t[0]=='R' and t[1]==slot and t[2]==4]
            assert len(removed)<=1 and [t for t in a.trace if not(t[0]=='R' and t[1]==slot and t[2]==4)]==raw.trace,(count,'cache-read trace')
            assert a.memory==raw.memory and a.calls==raw.calls and a.observations==raw.observations and a.env.flags==raw.env.flags
            assert (a.current_pc,a.delay_of,a.visits)==(raw.current_pc,raw.delay_of,raw.visits),(count,'raw control flow')
            reads+=len(removed);count+=1
        cuts=0
        for c in (Case(selector=255),Case(value=fp.bits(9.),outcome=0),Case(value=fp.bits(11.),mutation=7,phase=8),Case(value=fp.bits(13.),mutation=7,rm=3),Case(value=fp.bits(17.),mutation=7,rm=2)):
            whole=g.Machine(streams[0],c).run()
            for cut in range(whole.all_accesses):
                models=[]
                for words in streams[:5]:
                    m=g.Machine(words,c);m.cut=cut
                    try:m.run();raise AssertionError('Missing fault cut')
                    except AccessBoundary:pass
                    models.append(m)
                assert all(state(m)==state(models[0]) for m in models[1:]),(c,cut)
                cuts+=1
        report=dict(function=p.FN,cases=count,streams=6,literal_streams=5,executions=count*6,all48_payload_and6_header_bytes_checked=True,all13_parameter_positions_varied=True,all5_literal_memory_register_FCSR_PC_and_access_traces_equal=True,raw_control_flow_and_public_semantics_equal=True,raw_access_trace_equals_retail_minus_one_initialized_read=True,restored_local_reads_observed=reads,original_and_normalized_fault_prefix_quintuples=cuts,visited_words=[len(s) for s in seen],masked_SSE_only=True,R4300_hardware_exception_emulation=False,raw_fault_prefix_parity_claimed=False,source_installed=False,matching_credit=0)
        (p.O/'guest-qualification.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
    finally:g.args=BASE_ARGS
if __name__=='__main__':main()
