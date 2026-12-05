"""Connect all 43 original handwritten RNG words and the actual 64-bit seed."""
import itertools,json,struct
from tools.tests import game_random_effect_constructor_1514ad9c_execution as e
from tools.experiments import game_random_effect_constructor_1514ad9c_match as p
from tools.tests.test_game_random_selector_outputs_match import SEEDS
class Connected(e.Oracle):
    def execute(self,w):
        op,rs,rt,rd,sh,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63;mask=(1<<64)-1
        if op==0 and fn==27:
            # DIVU is a word operation even when a preceding RNG leaves a
            # full 64-bit value in V0. Only the low 32 bits participate.
            numerator,denominator=e.U(self.r[rs]),e.U(self.r[rt]);assert denominator
            self.lo,self.hi=numerator//denominator,numerator%denominator
            return
        if op in(55,63)or op==0 and fn in(37,38,56,58,60,62,63):
            prior=self.own_instruction;self.own_instruction=True;self.dispatched_word=w
            try:
                if op in(55,63):
                    address=e.U(self.r[rs]+((w&65535)^32768)-32768);assert address%8==0
                    if op==55:self.r[rt]=self.get(address,8)
                    else:self.put(address,self.r[rt],8)
                else:
                    value=self.r[rt]&mask
                    if fn in(37,38):value=(self.r[rs]|self.r[rt])if fn==37 else(self.r[rs]^self.r[rt])
                    elif fn in(56,60):value<<=sh+(32 if fn==60 else 0)
                    elif fn in(58,62):value>>=sh+(32 if fn==62 else 0)
                    else:value=(value if value<1<<63 else value-(1<<64))>>(sh+32)
                    self.r[rd]=value&mask
                self.r[0]=0
            finally:self.own_instruction=prior
        else:
            before=self.r[:];super().execute(w);dest=rt if op in(9,12,13,15,32,33,35,36,37)else rd if op==0 and fn in(0,2,3,33,35,36,42,43,16,18)else None
            for i,value in enumerate(before):
                if i!=dest and value>0xffffffff:self.r[i]=value
    def hook(self,t):
        if t==e.FACTORY:return e.Oracle.hook(self,t)
        raise AssertionError(('Unexpected opaque helper',hex(t)))
def code():
    out={}
    for name,at,n in(('rng-int',e.RNG,18),('rng-float',e.FRNG,25)):out.update(zip(range(at,at+4*n,4),struct.unpack('>%dI'%n,(p.O/('original-'+name+'.bin')).read_bytes())))
    return out
def main():
    e.prepare();programs=e.streams();connected=code();seen=set();count=0;writes=set();parities=set()
    for seed,effects,rm,outcome in itertools.product(SEEDS,range(4),range(4),(0,e.OUTPUT)):
        c=e.Case(effects=effects,rm=rm,outcome=outcome);memory=e.fixture(c);e.put(memory,e.SEED,seed,8);models=[]
        for words in programs:
            m=Connected(words,c,memory,connected=connected).run();want=e.reference(m.initial,c,connected=True)
            assert e.observable(m)==e.wanted(want),(hex(seed),effects,rm,'connected contract')
            models.append(m);seen|=m.visits&set(connected);writes|={a for kind,a,n,v in m.trace if kind=='W'and n==8}
        a,b,z=models;assert a.memory==b.memory==z.memory and a.r==b.r==z.r and a.f==b.f==z.f and e.canonical_trace(a)==e.canonical_trace(b,True)==e.canonical_trace(z) and a.fp_events==b.fp_events==z.fp_events;count+=1
    assert seen==set(connected)and writes=={e.SEED}
    class WrongWideDivision(Connected):
        def execute(self,w):
            if w>>26==0 and w&63==27:
                numerator,denominator=self.r[w>>21&31],self.r[w>>16&31];self.lo,self.hi=numerator//denominator,numerator%denominator;return
            return super().execute(w)
    c=e.Case();bad=WrongWideDivision(programs[0],c,e.fixture(c),connected=connected).run();want=e.reference(bad.initial,c,connected=True)
    assert bad.packets!=[want['packet']]and e.observable(bad)!=e.wanted(want),'Ineffective full-width DIVU control'
    row=dict(cases=count,executions=3*count,original_integer_rng_words=18,original_float_rng_words=25,all43_helper_words_reached=True,actual_helpers_only_write_seed64=True,independent_seed_recurrence_and_float_scale_reference=True,all_four_rounding_modes=True,all_fixed_random_call_lanes_and_provider_outcomes=True,word_DIVU_low32_qualified=True,incorrect_full64_DIVU_control_rejected=True,full_public_private_memory_registers_accesses_calls_FP_FCSR_and_result_equal=True,helpers_receive_no_extra_matching_credit=True,opaque_callback_havoc_qualified_separately=True,hardware_FP_traps_or_timing_not_claimed=True,source_installed=False,matching_credit=0)
    (p.O/'helper-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
