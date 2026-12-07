"""Connect the original handwritten integer distance approximation, no mocks."""
from tools.tests.game_actor_distance_trigger_1515fc60_match_guest import *
import re

def helper_words():
    text=(O/'provider-inputs-v23/conker/asm/DAE10.s').read_text();a=text.index('glabel func_150AD960\n');z=text.index('endlabel func_150AD960',a)
    words=tuple(int(m[1],16)for m in re.finditer(r'/\*\s+[0-9A-F]+\s+[0-9A-F]+\s+([0-9A-F]{8})\s+\*/',text[a:z]));assert len(words)==14
    return words

class Connected(Machine):
    def __init__(self,words,c):
        super().__init__(words,c);self.code.update(zip(range(QUERY,QUERY+56,4),helper_words()))
    def execute(self,word):
        if word>>26==0 and word&63 in(0x20,0x22):
            rs,rt,rd=word>>21&31,word>>16&31,word>>11&31
            value=S(self.r[rs])+(S(self.r[rt])if word&63==0x20 else -S(self.r[rt]))
            assert -2147483648<=value<=2147483647,'Trapping signed arithmetic outside bounded provider cases'
            self.r[rd]=U(value);self.r[0]=0
        else:super().execute(word)

def main():
    assert not(O/'fc60-connected-v24.json').exists();truth=struct.unpack('>78I',(O/'original-fc60-v8.bin').read_bytes());d,refs=payload(O/'selected-fc60-v35-owner.o',FN);raw=tuple(bound_blob(d,refs,SYMBOLS));assert raw==truth
    cases=0;covered=set()
    for x in(-32768.75,-99.75,-1.5,-0.0,FLOAT(1),0.0,1.75,32767.5):
        for origin in(-32768,-1,0,1,32767):
            dx,dz=abs(int(x)-origin),abs(int(-x)+origin);answer=max(dx,dz)+(min(dx,dz)+1)//2
            for threshold in(-32768,0,1,32767):
                for units in(0,100,0x80000081):
                    for caller in(0,1):
                        c=Case(units=units,threshold=threshold,result=answer,xbits=BITS(x),zbits=BITS(-x),origin_x=origin,origin_z=-origin if origin!=-32768 else 32767,caller=caller,phase=8*caller)
                        # The asymmetric signed-halfword endpoint uses its actual origin.
                        dx,dz=abs(int(x)-H(c.origin_x)),abs(int(-x)-H(c.origin_z));c=replace(c,result=max(dx,dz)+(min(dx,dz)+1)//2)
                        a,b=[Connected(w,c).run().verify()for w in(truth,raw)]
                        assert(a.memory,a.r,a.f,a.hi,a.lo,a.condition,a.calls)==(b.memory,b.r,b.f,b.hi,b.lo,b.condition,b.calls)
                        covered|=a.visits;cases+=1
    result=dict(passed=True,cases=cases,executions=2*cases,original_provider_words=14,original_provider_executed_words=len(set(range(QUERY,QUERY+56,4))&covered),integer_only_four_argument_O32_provider=True,formula='max(abs(dx),abs(dz)) + ceil(min(abs(dx),abs(dz))/2)',finite_position_truncation_before_call=True,signed_arithmetic_overflow_or_provider_traps_claimed=False,other_four_activation_providers_opaque=True,source_installed=False,matching_credit=0)
    (O/'fc60-connected-v24.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)

if __name__=='__main__':main()
