"""Execute both complete original C wrappers with the complete new leaf connected."""
from dataclasses import replace
import itertools,json,struct
from tools.tests import game_actor_random_target_1514bc08_execution as e
from tools.experiments import game_actor_random_target_1514bc08_match as p
class Oracle(e.Oracle):
    def __init__(self,body,leaf,c,entry):
        super().__init__(body,c,entry=entry,arguments=(c.actor,),connected=dict(zip(range(e.ENTRY,e.ENTRY+4*len(leaf),4),leaf)));self.incoming=None;self.entered=None;self.leaf_start=None;self.leaf_fcsr=None
    def record_call(self,t):
        if t==e.ENTRY:
            a=tuple(self.arguments(2));assert a==(self.c.actor,self.c.actor+0x110);self.target_home=self.r[29];self.incoming=a;self.entered=dict(self.memory);self.leaf_start=len(self.fp_events);self.leaf_fcsr=self.fcsr;self.calls.append((t,a));self.events.append(('CALL',t,a))
        else:super().record_call(t)
def main():
    e.prepare();programs=e.streams();count=0;rows=[]
    for name,fn,entry in(('caller-first','func_1514BE00',0x1514be00),('caller-second','func_1514BF7C',0x1514bf7c)):
        original=list(struct.unpack('>8I',(p.O/('original-'+name+'.bin')).read_bytes()))
        for owner in('before-owner.o','selected-owner.o','before-generated.o','selected-generated.o'):
            body,refs=p.payload(p.O/owner,fn);assert p.bound_blob(body,refs,{p.FN:e.ENTRY})==original
        seen=set();cases=0
        for mask,choice,effects,rm in itertools.product(range(8),(0,1),(0,3,15),range(4)):
            c=e.Case(mask=mask,choice=choice,effects=effects,rm=rm,state=e.ACTOR+0x110,phase=8*(mask&1));models=[]
            for leaf in programs:
                m=Oracle(original,leaf,c,entry).run();want=e.reference(m.entered,c,home=e.STACK+c.phase-24)
                assert m.incoming==(c.actor,c.state)and e.public(m.memory,c)==want['public']and m.calls==[(e.ENTRY,m.incoming)]+want['calls']and m.fp_events[m.leaf_start:]==want['fp_events']and m.fcsr==want['fcsr']and m.r[2]==1
                models.append(m);seen|={v for v in m.visits if entry<=v<entry+32}
            a,b,z=models;assert a.memory==b.memory==z.memory and a.r==b.r==z.r and a.f==b.f==z.f and a.trace==b.trace==z.trace;cases+=1
        assert len(seen)==8;count+=cases;rows.append(dict(caller=fn,complete_parent_words=8,cases=cases,all_words_reached=True,actor_plus_0x110_two_pointer_interface=True,C_void_result_interface_unchanged=True,physical_leaf_V0_one_preserved=True))
    row=dict(cases=count,executions=3*count,incoming_edges=2,complete_callers=rows,both_raw_and_padded_caller_bodies_byte_unchanged=True,complete_new_leaf_connected=True,two_pointer_lanes_live_memory_calls_FP_and_return_qualified=True,opaque_random_services_in_this_caller_suite=True,source_installed=False,matching_credit=0)
    (p.O/'caller-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
