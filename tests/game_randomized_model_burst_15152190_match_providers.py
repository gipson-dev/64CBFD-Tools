"""Execute the actual model wrapper while bounding its unmatched constructor."""
from tools.tests.game_randomized_model_burst_15152190_match_guest import *
import itertools
UNDERLYING=0x1513264c
class Connected(Machine):
    def __init__(self,words,c,helper,raw=False):
        super().__init__(words,c,raw);self.code.update(zip(range(MODEL,MODEL+60,4),helper));self.forwarded=[]
    def record_call(self,target):
        if target==UNDERLYING:
            a=tuple(self.arguments(7));self.forwarded.append(a);self.calls.append((target,a));self.events.append(('CALL',target,a))
            expected=(packet_home(self.c,self.raw),3,255,0,0,self.c.flags&255,U(self.c.context));assert a==expected,(a,expected)
        else:super().record_call(target)
    def hook(self,target):
        if target!=UNDERLYING:return super().hook(target)
        # Supply the same precisely bounded model service at the forwarded entry.
        a=self.calls[-1][1];integer,flt=self.services.invoke(MODEL,(a[0],a[1],a[2],a[4],a[5],a[6]))
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=integer
    def verify_connected(self):
        ref=semantic(self.initial,self.c,self.raw)
        assert self.services.calls==ref.calls and self.services.records==ref.records and self.services.masks==ref.masks
        assert public(self.memory,self.c)==public(ref.memory,self.c)
        assert len(self.forwarded)==self.services.model_count
        assert all(self.r[r]==self.before[r]for r in(*range(16,24),28,29,30))and self.f[20:]==self.before_f[20:]
        return self
def main():
    dest=O/'providers-v25.json';assert not dest.exists()
    blob=(O/'inventory-v3/func_15132A4C.bin').read_bytes();assert len(blob)==60
    helper=struct.unpack('>15I',blob);count=entries=0;seen=set()
    for sample,mode,phase,fail in itertools.product(range(6),(0,255),(0,8),range(3)):
        c=Case(2,2,5,0x42820000,mode,255,0xa5c3e187,sample,0,phase,fail)
        machines=[Connected(w,c,helper,i==1).run().verify_connected()for i,w in enumerate(streams())]
        a,b,d=machines;assert state(a)==state(d)and a.trace==d.trace
        assert [args[1:]for args in a.forwarded]==[args[1:]for args in b.forwarded]
        count+=1;entries+=len(a.forwarded)*3;seen.update(a.visits)
    covered=sum(MODEL+4*i in seen for i in range(15));assert covered==15
    result=dict(passed=True,cases=count,executions=count*3,actual_wrapper_words_visited=covered,underlying_entries=entries,
      all_seven_forwarded_arguments_NULL_fourth_and_byte_priority_checked=True,
      original_normalized_full_connected_state_and_trace_equal=True,
      raw_defined_records_public_memory_and_saved_lifetimes_checked=True,
      actual15_word_wrapper_connected_unmatched256_word_constructor_bounded_not_converted=True,
      four_original_providers_inventory_hashes_pinned=True,integer_float_RNG_and_heading_services_bounded=True,
      source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
