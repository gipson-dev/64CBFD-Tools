"""Run the original complete 45-word dispatcher with either complete target."""
from dataclasses import replace
from pathlib import Path
import itertools,json,struct,sys
from tools.experiments import game_linked_emitter_150faaec_match as p
R,O=p.R,p.O
from tools.tests import game_linked_emitter_150faaec_models as e
DISPATCH=0x15149264;UPDATE_TABLE=0x8008a4e8;CLEAN_TABLE=0x8008a4c0;CLEAN_CALLBACK=0x150ae790;CLEAN=0x1516972c;TICKS=0x800be9e4
def fixture(c,flag,lifetime,cleanup,skip=False):
    m=e.fixture(c);m[e.RECORD+13]=flag;e.put(m,e.RECORD+14,lifetime&65535,2);m[e.RECORD+16]=cleanup&255;m[e.RECORD+17]=255 if skip else 0x57
    e.put(m,UPDATE_TABLE+4*0x57,e.ENTRY);e.put(m,CLEAN_TABLE,CLEAN_CALLBACK);e.put(m,TICKS,1);return m
class Caller(e.Oracle):
    def __init__(self,body,leaf,c,memory):
        connected=dict(zip(range(e.ENTRY,e.ENTRY+4*len(leaf),4),leaf))
        e.FactoryOracle.__init__(self,body,memory,c,entry=DISPATCH,s={},arguments=(e.RECORD,),connected=connected)
        self.c=c;self.fcsr=c.rm;self.condition=False;self.counts={e.RNG:0,e.FRNG:0,e.POINT:0,e.EMIT:0};self.initial=dict(self.memory);self.initial_gpr=self.r[:];self.initial_fpr=self.f[:];self.physical_calls=[];self.caller_calls=[]
    def record_call(self,t):
        if t in (e.ENTRY,CLEAN_CALLBACK,CLEAN):
            a=tuple(map(e.U,self.arguments(1)));assert a==(e.RECORD,),(hex(t),a)
            self.caller_calls.append((t,a));self.events.append(('CALL',t,a));return
        super().record_call(t)
    def hook(self,t):
        if t not in (CLEAN_CALLBACK,CLEAN):return super().hook(t)
        for j in range(4):self.put(self.r[29]+4*j,0xb5000000+j,4)
        for reg in (1,2,3,*range(4,16),24,25):self.r[reg]=0xa5000000+reg
        self.f[:20]=[0xa5000000+j for j in range(20)];self.lo,self.hi=0xa5000010,0xa5000011
def main():
    e.prepare_fp();label='selected';report=json.loads((O/(label+'-report.json')).read_bytes());blob,refs=e.p.payload(e.R/report['raw_object'],e.p.FN)
    leaves=(struct.unpack('>126I',(O/'original-target.bin').read_bytes()),e.p.bound_blob(blob,refs,e.p.SYMBOLS));body=struct.unpack('>45I',(O/'original-func_15149264.bin').read_bytes())
    coverage=[set(),set()];count=0
    cases=[(e.Case(acc,seed,effects,rm,phase),flag,life,cleanup,False) for seed,acc,effects,rm,phase,flag,life,cleanup in itertools.product(range(4),(-1.,1.,2.125),(0,1,3),range(4),(0,8),(0,1),(60,-1),(-1,0))]
    cases += [(e.Case(seed=i,phase=8*(i&1)),i&1,60,-1,True)for i in range(8)]
    for c,flag,life,cleanup,skip in cases:
        initial=fixture(c,flag,life,cleanup,skip);at_leaf=dict(initial)
        if flag:e.put(at_leaf,e.RECORD+14,(life-1)&65535,2)
        want=dict(memory=e.public(at_leaf,c),calls=[],fcsr=c.rm,iterations=0) if skip else e.reference(at_leaf,c)
        after_life=((e.read({**at_leaf,**want['memory']},e.RECORD+14,2)^32768)-32768)
        parent_calls=[] if skip else [(e.ENTRY,(e.RECORD,))]
        if after_life<0:
            if cleanup==0:parent_calls.append((CLEAN_CALLBACK,(e.RECORD,)))
            parent_calls.append((CLEAN,(e.RECORD,)))
        for i,leaf in enumerate(leaves):
            q=Caller(body,leaf,c,initial).run();assert q.observable()==want,(c,flag,life,cleanup,skip,i,'connected contract');assert q.caller_calls==parent_calls
            assert all(q.r[k]==q.initial_gpr[k] for k in (*range(16,24),26,27,28,29,30,31)) and q.f[20:]==q.initial_fpr[20:]
            coverage[i]|=q.visits&set(range(DISPATCH,DISPATCH+180,4))
        count+=1
    row=dict(cases=count,executions=count*2,complete_original_dispatcher_words=45,reached_dispatcher_words=[len(v)for v in coverage],unreached_dispatcher_words=[[hex(a)for a in sorted(set(range(DISPATCH,DISPATCH+180,4))-v)]for v in coverage],callback_table_slot=0x57,one_word_callback_arguments_and_unused_result=True,original_and_raw_target_connected=True,complete_public_memory_logical_calls_FP_status_and_preserved_registers_equal=True,downstream_services_and_cleanup_callbacks_typed_opaque=True,private_workspace_pointer_values_abstracted=True,full_fault_or_hardware_or_gameplay_acceptance_claimed=False,source_installed=False,matching_credit=0)
    (O/'dispatcher-v4.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
