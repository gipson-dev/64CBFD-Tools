from tools.experiments import game_linked_effect_constructor_151cd4c0_packet as target_packet
"""Bound the original 61-word caller and its known five-argument child ABI."""
from dataclasses import replace
import itertools,json,struct,sys
from tools.tests import game_linked_effect_constructor_151cd4c0_guest as g
OWNER=0x27000;IDENTITY=0x28000;ALTERNATE=0x29000;RETIRE=0x151CE47C;PARENT=0x151CD3CC
class Caller(g.Oracle):
    def __init__(self,child,c,helpers,mode):
        self.case=c;self.mode=mode;self.observed=[];self.argcalls=[];self.buffer_addresses=[]
        m=g.fixture(c);a=g.arguments(c)
        for base,n in((OWNER-16,112),(IDENTITY,16),(ALTERNATE-16,64)):m.update({base+i:(i*13+19)&255 for i in range(n)})
        g.put(m,OWNER+0x28,a[0]);g.put(m,OWNER+0x2C,a[2]);g.put(m,OWNER+0x30,g.OBJECT if mode in(2,3,4)else 0)
        g.put(m,OWNER+0x34,a[1],1);g.put(m,OWNER+0x0C,a[3],1);g.put(m,OWNER+1,a[4],1)
        g.put(m,IDENTITY,a[2]^(1 if mode==1 else 0))
        commands=(0x17,0x17,0x17,0x18,0x23,0x7F)
        command=commands[mode]|0xFACA0000
        words=struct.unpack('>61I',(g.O/'original-func_151cd3cc.bin').read_bytes())
        code=dict(helpers);code.update(zip(range(g.ENTRY,g.ENTRY+len(child)*4,4),child))
        g.TriangleOracle.__init__(self,words,m,phase=c.phase,entry=PARENT,arguments=(OWNER,IDENTITY,command),connected=code)
    def record_call(self,t):
        if t==g.ENTRY:
            a=tuple(self.arguments(5));assert a==g.arguments(self.case);self.calls.append((t,a));self.argcalls.append((t,a));return
        if t==RETIRE:
            a=self.r[4];self.calls.append((t,a));return
        super().record_call(t)
    def hook(self,t):
        if t==RETIRE:
            assert self.r[4]==g.OBJECT
            self.put(g.OBJECT+0x30,0,1);self.put(g.OBJECT+0x1E,(self.get(g.OBJECT+0x1E,2)&~2)|8,2)
            for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xA5000000+i
            return
        super().hook(t)
        if t==g.LOWER and self.case.mutation:self.put(OWNER+0x28,ALTERNATE,4)
def main(label='complete-effect-first-explicit'):
    target_packet.prepare()
    original,raw,helpers=g.load(label);cases=0;coverage=[set(),set()]
    for c in g.cases():
        c=replace(c,args=(c.args[0]&255,c.args[1],c.args[2]&255,c.args[3]&255))
        for mode in range(6):
            a=Caller(original,c,helpers,mode).run();b=Caller(raw,c,helpers,mode).run()
            assert a.calls==b.calls and a.argcalls==b.argcalls,(c,mode,'calls')
            assert g.public(a.memory)==g.public(b.memory),(c,mode,'public bytes')
            if mode==0:
                assert any(row[0]==g.ENTRY for row in a.calls)
                assert g.get(a.memory,OWNER+0x30)==(g.OBJECT if c.success else 0)
                ptr=ALTERNATE if c.mutation else g.arguments(c)[0];assert g.get(a.memory,ptr+0x14,1)==0
            else:assert not any(row[0]==g.ENTRY for row in a.calls)
            coverage[0].update(a.visits);coverage[1].update(b.visits);cases+=1
    rom=(g.R/'conker/conker.us.bin').read_bytes();jal=0x0C000000|((g.ENTRY>>2)&0x3FFFFFF)
    from tools.experiments.game_actor_classifier_candidates import sections
    game_address,game_bytes=sections(g.O/'baseline/conker/build/conker.us.elf')['.game']
    prepared_start=0x2D4B0+game_address-0x15000000
    sites=[game_address+i-prepared_start for i in range(prepared_start,prepared_start+len(game_bytes)-3,4)if struct.unpack_from('>I',rom,i)[0]==jal]
    assert sites==[0x151CD428],sites
    q=dict(cases=cases,executions=2*cases,original_caller_words=61,caller_coverage=[len({x for x in s if PARENT<=x<PARENT+244})for s in coverage],target_coverage=[len({x for x in s if g.ENTRY<=x<g.ENTRY+436})for s in coverage],all_recorded_calls_arguments_and_public_bytes_equal=True,narrowed_variant_and_channel_and_caller_context=True,full_word_identity_and_pointer_return=True,post_factory_source_reload_qualified=True,prepared_Game_aligned_JAL_sites=list(map(hex,sites)),computed_reference_absence_not_claimed=True,retire_and_allocator_and_bzero_explicit_providers=True,source_installed=target_packet.installed(),matching_credit=0)
    (g.O/'replay-caller-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
    return q
