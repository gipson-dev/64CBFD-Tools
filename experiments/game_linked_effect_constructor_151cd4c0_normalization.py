from tools.experiments import game_linked_effect_constructor_151cd4c0_packet as target_packet
"""Account for every non-control instruction by its symbolic data-flow role.

The full two-path proof separately establishes dependency/call ordering. This
multiset identifies only frame placement, register allocation and independent
scheduling; it is not an instruction-fault equivalence claim.
"""
from collections import Counter
import json,sys
from tools.tests import game_linked_effect_constructor_151cd4c0_symbolic as s
g=s.g
class Traced(s.Machine):
    def __init__(self,words,success,frame):
        super().__init__(words,success);self.frame=frame;self.roles=[]
    def address(self,p):
        for offset,name in((0x38,'saved_s0'),(0x3C,'saved_ra')):
            if p==s.S-self.frame+offset:return('private_save',name)
        for offset in range(0,0x2C,4):
            if p==s.S-self.frame+offset:return('outgoing_word',offset)
        return p
    def execute(self,i):
        w=self.words[i];op,rs,rt,rd=w>>26,w>>21&31,w>>16&31,w>>11&31
        imm=w&65535;off=imm if imm<32768 else imm-65536
        if w==0:role=('nop',)
        elif op==0:role=('integer',w&63,self.r[rs],self.r[rt])
        elif op==15:role=('lui',imm)
        elif op==9:
            role=('frame_adjust',off>0)if rs==29 and rt==29 else('address',s.plus(self.r[rs],off))
        elif op in(33,35,36,49):role=('load',op,self.address(s.plus(self.r[rs],off)),self.load(s.plus(self.r[rs],off),{33:2,35:4,36:1,49:4}[op]))
        elif op in(40,41,43,57):role=('store',{40:1,41:2,43:4,57:4}[op],self.address(s.plus(self.r[rs],off)),self.f[rt]if op==57 else self.r[rt])
        elif op==17:
            if rs==4:role=('mtc1',self.r[rt])
            elif rs==20:role=('cvt.s.w',self.f[rd])
            else:role=('mul.s',self.f[rd],self.f[rt])
        else:raise AssertionError((i,hex(w)))
        self.roles.append(role);super().execute(i)
def main(label='complete-effect-first-explicit'):
    target_packet.prepare()
    original,raw,_=g.load(label);s.compare(original,raw)
    a=Traced(original,1,184).run();b=Traced(raw,1,192).run()
    missing=Counter(a.roles)-Counter(b.roles);extra=Counter(b.roles)-Counter(a.roles)
    q=dict(raw_words=len(raw),retail_words=len(original),raw_frame=192,retail_frame=184,non_control_instruction_counts=[len(a.roles),len(b.roles)],closed_dataflow_instruction_multiset_equal=not missing and not extra,missing=[(repr(k),v)for k,v in missing.items()],extra=[(repr(k),v)for k,v in extra.items()],two_path_symbolic_proof_passed=True,named_objects_absolute_addresses_identical=True,saved_slots_and_outgoing_homes_classified_by_role=True,source_installed=target_packet.installed(),matching_credit=0)
    (g.O/'replay-normalization-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
    assert not missing and not extra
    return q
