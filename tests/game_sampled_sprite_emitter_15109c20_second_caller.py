"""Authentic second-producer six-word dispatch window, without claiming its complete behavior."""
from tools.experiments.game_sampled_sprite_emitter_15109c20_match import *
from tools.tests import game_sampled_sprite_emitter_15109c20_models as g
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
START,END=0x1510a250,0x1510a284

class Machine(g.Machine):
    def __init__(self,window,body,c):
        memory=g.fixture(c)
        g.put(memory,g.home(c)+0x110,g.EFFECT)
        memory[g.EFFECT+0x35]=1
        g.put(memory,SYMBOLS['D_80088C64']+4,ENTRY)
        FactoryOracle.__init__(self,window,memory,c,entry=START,s=SYMBOLS,arguments=(),
                               connected={END:0,**{ENTRY+4*i:w for i,w in enumerate(body)}})
        self.c=c;self.fcsr=g.initial_csr(c);self.condition=bool(self.fcsr&0x800000)
        self.r[19]=g.EFFECT+0x28;self.r[21]=g.direction(c);self.r[22]=g.POSITION
        self.r[23]=0;self.r[30]=0xdeadbeef
        self.before=self.r[:];self.before_f=self.f[:];self.counts=g.Counter();self.observations=[]
        self.buffers={'sprite':g.home(c)-168+0x20};self.actual_args=None
        self.code=WindowCode(self.code,self);self.code.ends=(END,)
    def record_call(self,t):
        if t==ENTRY:
            assert self.actual_args is None
            self.actual_args=tuple(map(g.U,self.arguments(6)))
            assert self.actual_args==(g.EFFECT,g.POSITION,0,0xdeadbeef,g.home(self.c)+0x9c,g.direction(self.c))
            self.entry_memory=dict(self.memory);self.entry_csr=self.fcsr
            self.entry_regs=self.r[:];self.entry_f=self.f[:]
        else: super().record_call(t)
    def verify_window(self):
        assert self.actual_args is not None and END in self.visits
        assert (self.observations,g.public(self.memory,self.c),self.fcsr)==g.reference(self.entry_memory,self.c,entry_csr=self.entry_csr)
        assert self.r[29]==self.entry_regs[29] and self.r[16:24]==self.entry_regs[16:24] and self.r[28:]==self.entry_regs[28:]
        assert self.f[20:]==self.entry_f[20:]

def main():
    original=struct.unpack('>173I',(O/'original-target.bin').read_bytes())
    b,r=payload(O/'selected-v9-generated.o',FN);selected=tuple(bound_blob(b,r,SYMBOLS));assert selected==original
    full=struct.unpack('>227I',(O/'original-second-caller.bin').read_bytes())
    i=(START-0x15109fb8)//4;window=full[i:i+13];assert len(window)==13 and window[-2]==0x0320f809
    seen=set();count=0
    for c in list(g.corpus())[::8]:
        qs=[]
        for body in (original,selected):
            q=Machine(window,body,c)
            try: q.run()
            except WindowBoundary: pass
            q.verify_window();qs.append(q)
        def state(q): return q.memory,q.r,q.f,q.hi,q.lo,q.fcsr,q.calls,q.observations,q.trace
        assert state(qs[0])==state(qs[1])
        seen.update(pc for pc in qs[0].visits if START<=pc<END);count+=1
    assert seen==set(range(START,END,4))
    row=dict(function=FN,caller='func_15109FB8',authentic_window_words=13,scenarios=count,executions=count*2,
             JALR='0x1510A27C',return_site='0x1510A284',actual_six_word_interface_and_live_saved_state=True,
             original_and_padded_child_equal=True,all_window_words_reached=True,
             complete_second_caller_semantics_not_claimed=True,source_installed=False,matching_credit=0)
    (O/'second-caller-window-v14.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

if __name__=='__main__': main()
