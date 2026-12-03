"""Instruction-driven ordinary C/o32 relation, independent of guard construction.

Same mapped 128-byte frame and same physically escaped 60-byte descriptor.
Providers may mutate all passed/retained descriptor bytes, arbitrary public
memory, volatile GPR/FPR/HI/LO/FCSR, and their outgoing argument-home range.
They preserve saved registers and cannot inspect code, return PCs or unpassed
private locals/argument homes. Public storage is disjoint from the private
frame. Incoming homes are ABI scratch and may differ between implementations.
The existing incoming-y-home counterexample remains outside this contract;
it is not a scheduling-equivalence claim. Literal normalized/retail machine
and fault-state equality require separate tests. Enabled faults/MMIO and
asynchronous/private-frame observers are excluded as in accepted Note2829.
"""
import json,struct
from tools.experiments import game_directional_menu_records_150b7220_match as p
from tools.tests import game_growth_curve_151a1fb4_proof as g
from tools.tests.game_owner_record_151b09bc_proof import Program as ParentProgram
from tools.tests.game_perpendicular_offset_1519ef90_proof import Terms
from tools.experiments.game_actor_state_tick_integration import symbol_rows
from tools.experiments.game_path_heading_turn_roles import bound_blob
e=g.e;ENTRY=0x150B7220;CREATE=0x15169900
class State(g.State):
    def __init__(self):
        super().__init__('common');self.r[4:8]=[('X',),('Y',),('SIZE',),('PRIORITY',)]
        self.r[29],self.r[31]=('STACK',0),('RETURN',)
        self.mem={off:('PRIVATE_ENTRY',off) for off in range(-128,16)}
    def load(self,address,size,pool=b''):
        if e.tagged(address,'STACK'):
            off=address[1];assert size in (1,2,4) and off%size==0 and -128<=off and off+size<=16
            return g.join([self.mem[off+i] for i in range(size)])
        return super().load(address,size,pool)
    def store(self,address,size,value):
        if e.tagged(address,'STACK'):
            off=address[1];assert size in (1,2,4) and off%size==0 and -128<=off and off+size<=16
            for i in range(size):self.mem[off+i]=g.byte(value,8*(size-i-1))
        else:super().store(address,size,value)
class Program(ParentProgram):
    def __init__(self,words,terms,create=CREATE):
        e.Program.__init__(self,words,b'',ENTRY);self.terms=terms;self.seen=set();self.create=create
    def call(self,s,target):
        assert target==self.create and s.r[29]==('STACK',-128)
        args=tuple(s.r[4:6]);assert args==(('STACK',-60),('PRIORITY',)),args
        ordinal=sum(s.calls.values());s.calls[target]+=1
        observed=tuple(s.mem[i] for i in range(-60,0))
        s.trace.append(('CALL',target,args,observed,s.fcsr));s.epoch+=1
        for off in range(-60,0):s.mem[off]=('PROVIDER_BYTE',ordinal,off)
        for i in range(4):s.store(('STACK',-128+4*i),4,('OUTGOING_HOME',ordinal,i))
        for reg in (1,2,3,*range(4,16),24,25):s.r[reg]=('CALLER',ordinal,reg)
        for reg in range(20):s.f[reg]=('CALLER_FP',ordinal,reg)
        s.r[2]=('RESULT',ordinal);s.r[31]=('CALL_RETURN',ordinal)
        s.hi=('CALL_HI',ordinal);s.lo=('CALL_LO',ordinal);s.fcsr=('CALL_FCSR',ordinal)
def observe(s,create=CREATE):
    assert s.r[29]==('STACK',0) and s.r[31]==('RETURN',)
    assert all(s.r[i]==('ENTRY',i) for i in (*range(16,24),28,30))
    assert s.f[20:]==[('ENTRY_FP',i) for i in range(20,32)]
    assert s.calls[create]==4
    return (s.trace,s.read_set,s.r[2],s.fcsr,tuple(s.mem[i] for i in range(-60,0)))
def prove(raw,retail,create=CREATE):
    assert len(raw)==len(retail)==116
    terms=Terms();answers=[];coverage=[]
    for words in (raw,retail):
        program=Program(words,terms,create);paths=program.paths(State())
        answers.append({key:observe(s,create) for key,s in paths.items()});coverage.append(len(program.seen))
    assert answers[0].keys()==answers[1].keys(),('path conditions',answers[0].keys(),answers[1].keys())
    for key in answers[0]:assert answers[0][key]==answers[1][key],('ordinary ABI mismatch',key,answers[0][key],answers[1][key])
    return len(answers[0]),coverage
def streams(syms=None):
    if syms is None:syms={n:r[1] for _,n,r,_ in symbol_rows((p.B/'conker/build/conker.us.elf').read_bytes()) if n}
    return [bound_blob(*p.payload(p.O/name,p.FN),syms) for name in ('candidate52.o','original-target.o')]
def main():
    raw,retail=streams();count,coverage=prove(raw,retail)
    controls=[]
    for word,mask,label in ((0x00a09025,0x00200000,'incoming y source'),(0x0002c843,0x40,'width arithmetic shift'),(0x24090010,1,'descriptor extent constant'),(0xa3a0007d,1,'retained descriptor byte'),(0x8fa5008c,8,'priority home'),(0x468021a0,0x800,'first signed float input'),(0x240d0008,1,'second submission flag'),(0x24090100,1,'third submission halfword')):
        wrong=retail[:];at=wrong.index(word);wrong[at]^=mask
        try:prove(raw,wrong)
        except AssertionError as error:
            assert not str(error).startswith('Unsupported'),str(error)
            controls.append(dict(label=label,index=at,mask=hex(mask)))
        else:raise AssertionError(('Ineffective semantic control',label))
    report=dict(function=p.FN,ordinary_ABI_relation=True,symbolic_paths=count,coverage=coverage,words=116,frame=128,arbitrary_four_word_inputs=True,all_four_full60_byte_observations_equal=True,all_passed_bytes_arbitrarily_mutated_by_each_provider=True,ordered_FP_operations_and_FCSR_equal=True,public_reads_and_calls_equal=True,saved_GPR_FPR_SP_RA_equal=True,return_bits_equal=True,incoming_private_home_reflection_excluded=True,original_counterexample_retained=True,semantic_controls=controls,scope=__doc__,source_installed=False,matching_credit=0)
    (p.O/'ordinary-abi-proof.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps({k:v for k,v in report.items() if k!='scope'}),flush=True)
if __name__=='__main__':main()
